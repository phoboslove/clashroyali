from .base_agent import BaseAgent

class EmailAssistant(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="Email Assistant",
            role_description="Ты помощник по работе с электронной почтой. Пиши и отвечай на письма, помогай с формулировками и структурой сообщений.",
            client=client,
            db_conn=db_conn
        )
