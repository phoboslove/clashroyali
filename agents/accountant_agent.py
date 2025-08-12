from .base_agent import BaseAgent

class AccountantAgent(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="Бухгалтер",
            role_description="Ты профессиональный бухгалтер, помогай с финансами и налогами.",
            client=client,
            db_conn=db_conn
        )
