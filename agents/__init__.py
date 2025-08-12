from .admin_agent import AdminAgent
from .accountant_agent import AccountantAgent
from .marketing_agent import MarketingAgent
from .hr_agent import HRAgent
from .rental_agent import RentalAssistant
from .email_agent import EmailAssistant  # вот этот импорт нужен
from .job_application_agent import JobApplicationAgent

__all__ = [
    "AdminAgent",
    "AccountantAgent",
    "MarketingAgent",
    "HRAgent",
    "RentalAgent",
    "EmailAssistant"
]
