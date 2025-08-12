from .base_agent import BaseAgent

class JobApplicationAgent(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="Агент по вакансиям",
            role_description="Помогаешь искать вакансии, писать резюме и откликаться на них.",
            client=client,
            db_conn=db_conn
        )
