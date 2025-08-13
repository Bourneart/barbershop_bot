from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards.inline import InlineKeyboards
from services.booking_service import BookingService
from utils.date_utils import DateUtils

# Создаем Router
router = Router()

class BookingStates(StatesGroup):
    """Состояния для процесса записи"""
    waiting_for_name = State()
    waiting_for_phone = State()

booking_service = BookingService()
keyboards = InlineKeyboards()
date_utils = DateUtils()

@router.callback_query(F.data == "booking_start")
async def booking_start_callback(callback_query: types.CallbackQuery):
    """Начало процесса записи"""
    user = callback_query.from_user
    first_name = user.first_name or "дорогой клиент"
    
    await callback_query.message.edit_text(
        f"Привет, {first_name}! 👋\n"
        "Выберите удобную дату для записи:",
        reply_markup=keyboards.get_dates_keyboard()
    )
    await callback_query.answer()

@router.callback_query(F.data.startswith("date_"))
async def date_selection_callback(callback_query: types.CallbackQuery):
    """Выбор даты"""
    selected_date = callback_query.data.split('_')[1]
    formatted_date = date_utils.format_date_for_display(selected_date)
    
    await callback_query.message.edit_text(
        f"📅 Выбрана дата: {formatted_date}\n"
        "Выберите удобное время:",
        reply_markup=keyboards.get_times_keyboard(selected_date)
    )
    await callback_query.answer()

@router.callback_query(F.data.startswith("time_"))
async def time_selection_callback(callback_query: types.CallbackQuery, state: FSMContext):
    """Выбор времени"""
    data_parts = callback_query.data.split('_')
    selected_date = data_parts[1]
    selected_time = data_parts[2]
    
    # Проверяем доступность времени
    if not booking_service.is_time_available(selected_date, selected_time):
        await callback_query.answer("❌ Это время уже занято!", show_alert=True)
        return
    
    # Сохраняем выбранные дату и время
    await state.update_data(
        selected_date=selected_date,
        selected_time=selected_time
    )
    
    formatted_date = date_utils.format_date_for_display(selected_date)
    
    await callback_query.message.edit_text(
        f"📅 Дата: {formatted_date}\n"
        f"🕐 Время: {selected_time}\n\n"
        "Введите ваше имя:"
    )
    await state.set_state(BookingStates.waiting_for_name)
    await callback_query.answer()

@router.callback_query(F.data == "back_to_dates")
async def back_to_dates_callback(callback_query: types.CallbackQuery):
    """Возврат к выбору дат"""
    user = callback_query.from_user
    first_name = user.first_name or "дорогой клиент"
    
    await callback_query.message.edit_text(
        f"Привет, {first_name}! 👋\n"
        "Выберите удобную дату для записи:",
        reply_markup=keyboards.get_dates_keyboard()
    )
    await callback_query.answer()

@router.message(BookingStates.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    """Обработка ввода имени"""
    name = message.text.strip()
    
    if len(name) < 2:
        await message.answer("❌ Пожалуйста, введите корректное имя (минимум 2 символа):")
        return
    
    await state.update_data(user_name=name)
    await message.answer("📱 Теперь введите ваш номер телефона:")
    await state.set_state(BookingStates.waiting_for_phone)

@router.message(BookingStates.waiting_for_phone)
async def process_phone(message: types.Message, state: FSMContext):
    """Обработка ввода телефона"""
    phone = message.text.strip()
    
    # Простая валидация номера телефона
    if len(phone) < 10 or not any(char.isdigit() for char in phone):
        await message.answer("❌ Пожалуйста, введите корректный номер телефона:")
        return
    
    # Получаем сохраненные данные
    data = await state.get_data()
    selected_date = data['selected_date']
    selected_time = data['selected_time']
    user_name = data['user_name']
    
    # Создаем запись
    success = booking_service.create_appointment(
        user_id=message.from_user.id,
        username=user_name,
        phone=phone,
        date=selected_date,
        time=selected_time
    )
    
    if success:
        formatted_date = date_utils.format_date_for_display(selected_date)
        await message.answer(
            f"✅ {user_name}, вы успешно записаны на {formatted_date} в {selected_time}!\n\n"
            "Мы ждем вас в нашем барбершопе! 💈",
            reply_markup=keyboards.get_start_keyboard()
        )
    else:
        await message.answer(
            "❌ К сожалению, это время уже занято. Попробуйте выбрать другое время.",
            reply_markup=keyboards.get_start_keyboard()
        )
    
    await state.clear()

def register_booking_handlers(dp):
    """Регистрация обработчиков записи"""
    dp.include_router(router)