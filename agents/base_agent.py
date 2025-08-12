class BaseAgent:
    def __init__(self, name, role_description, client=None, db_conn=None):
        self.name = name
        self.role_description = role_description
        self.client = client
        self.db_conn = db_conn

    def process_request(self, query):
        """
        Здесь будет основная логика ответа агента.
        Пока просто возвращаем текст с ролью и запросом.
        """
        return f"[{self.name}] {self.role_description}\nЗапрос: {query}"
