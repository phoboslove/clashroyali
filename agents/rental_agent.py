from .base_agent import BaseAgent

class RentalAssistant(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="Агент по аренде",
            role_description="Ты помощник по вопросам аренды недвижимости: ищи, подбирай, оценивай варианты.",
            client=client,
            db_conn=db_conn
        )
