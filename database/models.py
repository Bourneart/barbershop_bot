from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Appointment:
    """Модель записи на прием"""
    user_id: int
    username: str
    phone: str
    appointment_date: str
    appointment_time: str
    created_at: Optional[datetime] = None
    id: Optional[int] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()