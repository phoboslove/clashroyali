from .base_agent import BaseAgent

class HRAgent(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="HR",
            role_description="Ты специалист по подбору персонала и управлению кадрами.",
            client=client,
            db_conn=db_conn
        )
