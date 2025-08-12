# app.py
import os
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
from openai import OpenAI
from orchestrator import Orchestrator

# --- Настройка через .env (опционально) ---
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # поставь в .env или прямо сюда
client = OpenAI(api_key=OPENAI_API_KEY)

# --- Импорт агентов (т.е. твоя папка agents должна экспортировать эти классы) ---
from agents import (
    EmailAssistant,
    RentalAssistant,
    MarketingAgent,
    JobApplicationAgent,
    AccountantAgent
)

# --- Подключение к базе ---
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres.cpadfgiwbwcyqieyohzu")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Aassww2222")
DB_HOST = os.getenv("DB_HOST", "aws-1-eu-west-2.pooler.supabase.com")
DB_PORT = int(os.getenv("DB_PORT", 6543))

def get_db_connection():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

# --- Инициализация таблиц (включая векторное поле) ---
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS business_info (
            id SERIAL PRIMARY KEY,
            name TEXT,
            description TEXT,
            address TEXT,
            phone TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS business_vectors (
            id SERIAL PRIMARY KEY,
            business_id INT REFERENCES business_info(id) ON DELETE CASCADE,
            embedding vector(1536)
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

# --- Эмбеддинги и RAG ---
def generate_embedding(text: str):
    resp = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    return resp.data[0].embedding

def save_to_rag(name: str, description: str, address: str = None, phone: str = None, email: str = None):
    embedding = generate_embedding(description)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO business_info (name, description, address, phone, email, created_at)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id;
    """, (name, description, address, phone, email, datetime.now()))
    business_id = cur.fetchone()[0]
    cur.execute("""
        INSERT INTO business_vectors (business_id, embedding)
        VALUES (%s, %s);
    """, (business_id, embedding))
    conn.commit()
    cur.close()
    conn.close()
    return business_id

def rag_search(query: str, top_k: int = 3):
    query_emb = generate_embedding(query)
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT b.*, 1 - (bv.embedding <=> %s::vector) AS similarity
        FROM business_info b
        JOIN business_vectors bv ON b.id = bv.business_id
        ORDER BY similarity DESC
        LIMIT %s;
    """, (query_emb, top_k))
    results = cur.fetchall()
    cur.close()
    conn.close()

    context = "\n".join([f"{r['name']}: {r['description']}" for r in results])
    messages = [
        {"role": "system", "content": "Ты отвечаешь, используя только этот контекст:\n" + context},
        {"role": "user", "content": query}
    ]
    resp = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages
    )
    return resp.choices[0].message.content

def search_similar_businesses(query_text: str, top_k: int = 5):
    query_emb = generate_embedding(query_text)
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT b.*, 1 - (bv.embedding <=> %s::vector) AS similarity
        FROM business_vectors bv
        JOIN business_info b ON b.id = bv.business_id
        ORDER BY bv.embedding <=> %s::vector
        LIMIT %s;
    """, (query_emb, query_emb, top_k))
    results = cur.fetchall()
    cur.close()
    conn.close()
    return results

# --- Инициализация базы при импорте (можно оставить) ---
init_db()

# --- Создаём агентов и передаём в оркестратор ---
# Импорт orchestrator локально (чтобы последовательность импортов была явной)
from orchestrator import Orchestrator

# Открываем соединение, создаём экземпляры агентов, передаём их в orchestrator
_conn = get_db_connection()
_agents = {
    "email": EmailAssistant(client=client, db_conn=_conn),
    "rental": RentalAssistant(client=client, db_conn=_conn),
    "marketing": MarketingAgent(client=client, db_conn=_conn),
    "job": JobApplicationAgent(client=client, db_conn=_conn),
    "accounting": AccountantAgent(client=client, db_conn=_conn),
}

# Создаём Orchestrator с уже-инстанцированными агентами
orchestrator = Orchestrator(db_conn=_conn, agents=_agents)

# Закрываем временное соединение (агенты при необходимости могут открывать свои соединения)
_conn.close()
