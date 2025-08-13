from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List

from services.booking_service import BookingService
from utils.date_utils import DateUtils

class InlineKeyboards:
    """Класс для создания inline клавиатур"""
    
    def __init__(self):
        self.booking_service = BookingService()
        self.date_utils = DateUtils()
    
    @staticmethod
    def get_start_keyboard() -> InlineKeyboardMarkup:
        """Стартовая клавиатура"""
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📅 Записаться", callback_data="booking_start")]
            ]
        )
        return keyboard
    
    def get_dates_keyboard(self) -> InlineKeyboardMarkup:
        """Клавиатура с доступными датами"""
        available_dates = self.booking_service.get_available_dates()
        
        buttons = []
        for date in available_dates:
            formatted_date = self.date_utils.format_date_for_display(date)
            buttons.append([
                InlineKeyboardButton(
                    text=formatted_date,
                    callback_data=f"date_{date}"
                )
            ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        return keyboard
    
    def get_times_keyboard(self, selected_date: str) -> InlineKeyboardMarkup:
        """Клавиатура с доступным временем"""
        available_times = self.booking_service.get_available_times(selected_date)
        
        # Группируем кнопки по 3 в ряд
        time_buttons = []
        current_row = []
        
        for time in available_times:
            current_row.append(
                InlineKeyboardButton(
                    text=time,
                    callback_data=f"time_{selected_date}_{time}"
                )
            )
            
            if len(current_row) == 3:
                time_buttons.append(current_row)
                current_row = []
        
        # Добавляем оставшиеся кнопки
        if current_row:
            time_buttons.append(current_row)
        
        # Добавляем кнопку "Назад"
        time_buttons.append([
            InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_dates")
        ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=time_buttons)
        return keyboard