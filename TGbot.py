# TGbot.py
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

# Импортируем твой бэкенд (app.py) — он должен содержать:
# save_to_rag(name, description, address=None, phone=None, email=None)
# rag_search(query)
# search_similar_businesses(query, top_k=5)
# (опционально) orchestrator — экземпляр или класс с методом handle(text, **kwargs)
from app import save_to_rag, rag_search, search_similar_businesses

# Попытка импортировать orchestrator (если он есть в app.py)
try:
    from app import orchestrator as app_orchestrator
except Exception:
    app_orchestrator = None

# --- Настройка логирования ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Вставь сюда токен бота (замени строку) ---
TELEGRAM_TOKEN = "8246968501:AAHsEir1Bmg7sckxM-BjaLscmJvV-RJh2cE"

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

# -----------------------
# /start
# -----------------------
@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я AI-бот с RAG.\n"
        "Команды:\n"
        "/add <Название>|<Описание>|<Адрес>|<Телефон>|<Email> — добавить бизнес\n"
        "/search <запрос> — поиск по базе через RAG\n"
        "/similar <текст> — найти похожие бизнесы\n\n"
        "Или просто пришли сообщение — я постараюсь ответить."
    )

# -----------------------
# /add
# -----------------------
@dp.message(Command("add"))
async def cmd_add(message: Message):
    # Ожидаем команду с аргументами: /add Name|Description|Address|Phone|Email
    text = message.text or ""
    parts = text.split(" ", 1)
    if len(parts) < 2 or not parts[1].strip():
        await message.answer("Использование:\n/add Название|Описание|Адрес|Телефон|Email\n\n"
                             "Пример:\n/add Cafe XYZ|Небольшая кофейня|ул. Пушкина 1|+77001234567|a@b.com")
        return

    data = [p.strip() for p in parts[1].split("|")]
    # заполняем недостающие поля None
    while len(data) < 5:
        data.append(None)
    name, description, address, phone, email = data[:5]

    try:
        # Вызов блокирующей функции в отдельном потоке
        business_id = await asyncio.to_thread(save_to_rag, name, description, address, phone, email)
        await message.answer(f"✅ Бизнес добавлен с id = {business_id}")
    except Exception as e:
        logger.exception("Ошибка в /add")
        await message.answer(f"❌ Ошибка при добавлении: {e}")

# -----------------------
# /search
# -----------------------
@dp.message(Command("search"))
async def cmd_search(message: Message):
    text = message.text or ""
    parts = text.split(" ", 1)
    if len(parts) < 2 or not parts[1].strip():
        await message.answer("Использование:\n/search <текст запроса>")
        return

    query = parts[1].strip()
    await message.answer("🔎 Ищу — это может занять пару секунд...")

    try:
        answer = await asyncio.to_thread(rag_search, query, 3)
        await message.answer(f"🔍 Результат:\n{answer}")
    except Exception as e:
        logger.exception("Ошибка в /search")
        await message.answer(f"❌ Ошибка при поиске: {e}")

# -----------------------
# /similar
# -----------------------
@dp.message(Command("similar"))
async def cmd_similar(message: Message):
    text = message.text or ""
    parts = text.split(" ", 1)
    if len(parts) < 2 or not parts[1].strip():
        await message.answer("Использование:\n/similar <описание бизнеса>")
        return

    query = parts[1].strip()
    await message.answer("🔎 Ищу похожие бизнесы...")

    try:
        results = await asyncio.to_thread(search_similar_businesses, query, 5)
        if not results:
            await message.answer("Ничего не найдено.")
            return

        lines = []
        for r in results:
            # r может быть RealDictRow или кортеж — пытаемся аккуратно получить поля
            try:
                name = r.get("name") if hasattr(r, "get") else r[0]
                desc = r.get("description") if hasattr(r, "get") else (r[1] if len(r) > 1 else "")
                sim = r.get("similarity") if hasattr(r, "get") else (r[-1] if isinstance(r[-1], (int, float)) else None)
            except Exception:
                name = str(r)
                desc = ""
                sim = None

            if sim is not None:
                lines.append(f"{name} — {desc}\nСхожесть: {round(sim, 3)}")
            else:
                lines.append(f"{name} — {desc}")

        # отправляем, разбивая на части если длинный текст
        msg = "Похожие бизнесы:\n\n" + "\n\n".join(lines)
        # Telegram лимит — 4096 символов; если длинный — отправим частями
        if len(msg) <= 4000:
            await message.answer(msg)
        else:
            for chunk_start in range(0, len(msg), 4000):
                await message.answer(msg[chunk_start:chunk_start+4000])
    except Exception as e:
        logger.exception("Ошибка в /similar")
        await message.answer(f"❌ Ошибка при поиске похожих: {e}")

# -----------------------
# Обработка простого текста (fallback)
# -----------------------
@dp.message()
async def handle_text(message: Message):
    text = message.text or ""
    await message.chat.do('typing')  # покажем «печатает» (async)
    try:
        if app_orchestrator:
            # если есть оркестратор — используем его (в отдельном потоке)
            answer = await asyncio.to_thread(app_orchestrator.handle, text)
        else:
            # fallback — rag_search
            answer = await asyncio.to_thread(rag_search, text, 3)

        # защитим от None
        if not answer:
            answer = "Ничего не найдено или пустой ответ."
        # разбиваем длинный ответ по 4000 символов
        for i in range(0, len(answer), 4000):
            await message.answer(answer[i:i+4000])
    except Exception as e:
        logger.exception("Ошибка в обработчике текста")
        await message.answer(f"❌ Ошибка при обработке запроса: {e}")

# -----------------------
# Запуск бота
# -----------------------
async def main():
    logger.info("Бот стартует...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    # Проверка: замените токен перед запуском
    if TELEGRAM_TOKEN := TELEGRAM_TOKEN if 'TELEGRAM_TOKEN' in globals() else None:
        pass
    # actual token is TELEGRAM_TOKEN variable above
    asyncio.run(main())

