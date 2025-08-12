from .base_agent import BaseAgent

class AdminAgent(BaseAgent):
    def __init__(self, client=None, db_conn=None):
        super().__init__(
            name="Администратор",
            role_description="Ты главный администратор, управляешь всеми процессами и координируешь других агентов.",
            client=client,
            db_conn=db_conn
        )
