from aiogram import types, Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from keyboards.inline import InlineKeyboards

# Создаем Router для обработчиков
router = Router()
keyboards = InlineKeyboards()

@router.message(Command("start"))
async def start_command(message: types.Message):
    """Обработчик команды /start"""
    await message.answer(
        "🏪 Добро пожаловать в наш барбершоп!\n"
        "Выберите действие:",
        reply_markup=keyboards.get_start_keyboard()
    )

def register_start_handlers(dp):
    """Регистрация обработчиков старта"""
    dp.include_router(router)