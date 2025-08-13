from datetime import datetime, timedelta
from typing import List

class DateUtils:
    """Утилиты для работы с датами"""
    
    @staticmethod
    def get_next_dates(days_count: int = 4) -> List[str]:
        """Получение следующих дат для записи"""
        dates = []
        current_date = datetime.now()
        
        for i in range(1, days_count + 1):
            next_date = current_date + timedelta(days=i)
            dates.append(next_date.strftime("%d.%m.%Y"))
        
        return dates
    
    @staticmethod
    def format_date_for_display(date_str: str) -> str:
        """Форматирование даты для отображения"""
        try:
            date_obj = datetime.strptime(date_str, "%d.%m.%Y")
            weekdays = {
                0: "Пн", 1: "Вт", 2: "Ср", 3: "Чт", 
                4: "Пт", 5: "Сб", 6: "Вс"
            }
            weekday = weekdays[date_obj.weekday()]
            return f"{date_str} ({weekday})"
        except ValueError:
            return date_str