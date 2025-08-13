import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

@dataclass
class BotSettings:
    """Настройки бота"""
    token: str
    database_path: str = "barbershop.db"
    
    @classmethod
    def from_env(cls) -> 'BotSettings':
        token = os.getenv('BOT_TOKEN')
        if not token:
            raise ValueError("BOT_TOKEN environment variable is required")
        
        database_path = os.getenv('DATABASE_PATH', "barbershop.db")
        return cls(token=token, database_path=database_path)

@dataclass
class ScheduleSettings:
    """Настройки расписания"""
    available_times: List[str] = None
    days_ahead: int = 4
    
    def __post_init__(self):
        if self.available_times is None:
            self.available_times = ["10:00", "12:00", "14:00", "16:00", "18:00", "20:00"]
        
        # Возможность переопределить из переменных окружения
        days_env = os.getenv('SCHEDULE_DAYS_AHEAD')
        if days_env:
            self.days_ahead = int(days_env)

# Глобальные настройки
bot_settings = BotSettings.from_env()
schedule_settings = ScheduleSettings()