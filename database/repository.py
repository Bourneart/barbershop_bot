import sqlite3
from typing import List, Optional
from datetime import datetime

from database.models import Appointment
from config.settings import bot_settings

class DatabaseRepository:
    """Репозиторий для работы с базой данных"""
    
    def __init__(self, db_path: str = bot_settings.database_path):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self) -> None:
        """Инициализация базы данных"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    username TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    appointment_date TEXT NOT NULL,
                    appointment_time TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(appointment_date, appointment_time)
                )
            """)
            conn.commit()
    
    def create_appointment(self, appointment: Appointment) -> bool:
        """Создание записи на прием"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO appointments 
                    (user_id, username, phone, appointment_date, appointment_time)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    appointment.user_id,
                    appointment.username,
                    appointment.phone,
                    appointment.appointment_date,
                    appointment.appointment_time
                ))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False
    
    def get_booked_times(self, date: str) -> List[str]:
        """Получение забронированного времени для конкретной даты"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT appointment_time FROM appointments WHERE appointment_date = ?",
                (date,)
            )
            return [row[0] for row in cursor.fetchall()]
    
    def is_time_available(self, date: str, time: str) -> bool:
        """Проверка доступности времени"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT COUNT(*) FROM appointments WHERE appointment_date = ? AND appointment_time = ?",
                (date, time)
            )
            return cursor.fetchone()[0] == 0
    
    def get_user_appointments(self, user_id: int) -> List[Appointment]:
        """Получение записей пользователя"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM appointments WHERE user_id = ? ORDER BY appointment_date, appointment_time",
                (user_id,)
            )
            return [
                Appointment(
                    id=row['id'],
                    user_id=row['user_id'],
                    username=row['username'],
                    phone=row['phone'],
                    appointment_date=row['appointment_date'],
                    appointment_time=row['appointment_time'],
                    created_at=datetime.fromisoformat(row['created_at'])
                )
                for row in cursor.fetchall()
            ]