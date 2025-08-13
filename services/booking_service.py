from typing import List, Optional

from database.repository import DatabaseRepository
from database.models import Appointment
from utils.date_utils import DateUtils
from config.settings import schedule_settings

class BookingService:
    """Сервис для работы с записями"""
    
    def __init__(self):
        self.repository = DatabaseRepository()
        self.date_utils = DateUtils()
    
    def get_available_dates(self) -> List[str]:
        """Получение доступных дат для записи"""
        all_dates = self.date_utils.get_next_dates(schedule_settings.days_ahead)
        available_dates = []
        
        for date in all_dates:
            if self.has_available_times(date):
                available_dates.append(date)
        
        return available_dates
    
    def get_available_times(self, date: str) -> List[str]:
        """Получение доступного времени для конкретной даты"""
        booked_times = self.repository.get_booked_times(date)
        return [
            time for time in schedule_settings.available_times 
            if time not in booked_times
        ]
    
    def has_available_times(self, date: str) -> bool:
        """Проверка наличия свободного времени в дату"""
        return len(self.get_available_times(date)) > 0
    
    def create_appointment(self, user_id: int, username: str, phone: str, 
                          date: str, time: str) -> bool:
        """Создание новой записи"""
        appointment = Appointment(
            user_id=user_id,
            username=username,
            phone=phone,
            appointment_date=date,
            appointment_time=time
        )
        return self.repository.create_appointment(appointment)
    
    def is_time_available(self, date: str, time: str) -> bool:
        """Проверка доступности конкретного времени"""
        return self.repository.is_time_available(date, time)