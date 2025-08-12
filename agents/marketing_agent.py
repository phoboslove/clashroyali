from .base_agent import BaseAgent

class MarketingAgent(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="Маркетолог",
            role_description="Ты эксперт по маркетингу, давай идеи для рекламы и анализа рынка.",
            client=client,
            db_conn=db_conn
        )
