import os
import asyncio
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.client.default import DefaultBotProperties

from aiogram.utils.keyboard import (
    ReplyKeyboardMarkup, KeyboardButton,
    ReplyKeyboardBuilder,
    InlineKeyboardMarkup, InlineKeyboardButton
)

from aiogram.utils.formatting import Text, Bold, Italic

# ===================== НАСТРОЙКИ =====================

load_dotenv()
TG_TOKEN = os.getenv("TOKEN")

ALLOWED_UPDATES = ["message", "edited_message"]

bot = Bot(
    TG_TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)

dp = Dispatcher()

# ===================== ПРОСТЕ СОСТОЯННЯ =====================

user_state: dict[int, dict] = {}

# ===================== КЛАВІАТУРИ =====================

main_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Привіт"), KeyboardButton(text="Погода")],
        [KeyboardButton(text="Про бота")],
        [KeyboardButton(text="Контакти / Локація")],
        [KeyboardButton(text="Показати inline")],
        [KeyboardButton(text="Приховати клавіатуру")]
    ],
    resize_keyboard=True
)

builder = ReplyKeyboardBuilder()
builder.button(text="Надіслати телефон", request_contact=True)
builder.button(text="Надіслати локацію", request_location=True)
builder.button(text="Назад")
builder.adjust(1)
contact_location_kb = builder.as_markup(resize_keyboard=True)

inline_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="GitHub", url="https://github.com")],
        [InlineKeyboardButton(text="Підтвердити дію", callback_data="confirm")]
    ]
)

# ===================== КОМАНДИ =====================

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_state[message.from_user.id] = {}
    text = Text(
        Bold("Вітаю!"), "\n",
        "Це демонстраційний Telegram-бот.\n",
        Italic("Всі кнопки нижче мають практичне призначення.")
    )
    await message.answer(text.as_html(), reply_markup=main_kb)

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    text = Text(
        Bold("Допомога").as_marked_section(
            "Навігація через кнопки",
            "Збір контакту та локації",
            "Inline-підтвердження дій",
            marker="✔ "
        )
    )
    await message.answer(text.as_html(), reply_markup=main_kb)

@dp.message(Command("about"))
async def cmd_about(message: types.Message):
    text = Text(
        Bold("Можливості бота").as_marked_section(
            "HTML-форматування",
            "as_marked_section",
            "as_list",
            "Reply та Inline клавіатури",
            marker="• "
        ),
        "\n",
        Bold("Команди").as_list(
            "/start – запуск",
            "/help – допомога",
            "/about – інформація"
        )
    )
    await message.answer(text.as_html(), reply_markup=main_kb)

# ===================== ЛОГІКА КНОПОК =====================

@dp.message(F.text == "Привіт")
async def hi_handler(message: types.Message):
    user_state.setdefault(message.from_user.id, {})
    user_state[message.from_user.id]["greeted"] = True

    await message.answer(
        Text(
            Bold("Привіт!"), "\n",
            f"Радий Вас бачити, {message.from_user.first_name}."
        ).as_html(),
        reply_markup=main_kb
    )

@dp.message(F.text == "Погода")
async def weather_handler(message: types.Message):
    await message.answer(
        Text(
            Bold("Погода"), "\n",
            "Сервіс погоди не підключений.\n",
            Italic("Це демонстрація логіки кнопки.")
        ).as_html(),
        reply_markup=main_kb
    )

@dp.message(F.text == "Контакти / Локація")
async def show_contacts(message: types.Message):
    await message.answer(
        Text(
            Bold("Надішліть контакт або локацію"), "\n",
            "Дані використовуються лише для демонстрації."
        ).as_html(),
        reply_markup=contact_location_kb
    )

@dp.message(F.text == "Назад")
async def back_to_menu(message: types.Message):
    await message.answer(
        "Повертаю головне меню",
        reply_markup=main_kb
    )

# ===================== CONTACT / LOCATION =====================

@dp.message(F.contact)
async def contact_handler(message: types.Message):
    user_state.setdefault(message.from_user.id, {})
    user_state[message.from_user.id]["contact"] = message.contact.phone_number

    await message.answer(
        Text(
            Bold("Контакт збережено"), "\n",
            f"Телефон: {message.contact.phone_number}"
        ).as_html(),
        reply_markup=main_kb
    )

@dp.message(F.location)
async def location_handler(message: types.Message):
    user_state.setdefault(message.from_user.id, {})
    user_state[message.from_user.id]["location"] = (
        message.location.latitude,
        message.location.longitude
    )

    await message.answer(
        Text(
            Bold("Локацію збережено"), "\n",
            "Дякую, координати отримано."
        ).as_html(),
        reply_markup=main_kb
    )

# ===================== INLINE =====================

@dp.message(F.text == "Показати inline")
async def show_inline(message: types.Message):
    await message.answer(
        "<b>Підтвердіть дію:</b>",
        reply_markup=inline_kb
    )

@dp.callback_query(F.data == "confirm")
async def inline_confirm(callback: types.CallbackQuery):
    state = user_state.get(callback.from_user.id, {})

    if "contact" in state or "location" in state:
        msg = "Ваші дані успішно оброблено."
    else:
        msg = "Ви ще не надсилали жодних даних."

    await callback.answer("Готово")
    await callback.message.answer(
        Text(
            Bold("Результат"), "\n",
            msg
        ).as_html()
    )

# ===================== UI =====================

@dp.message(F.text == "Приховати клавіатуру")
async def hide_kb(message: types.Message):
    await message.answer(
        "Клавіатуру приховано",
        reply_markup=types.ReplyKeyboardRemove()
    )

@dp.message()
async def unknown(message: types.Message):
    await message.answer(
        "Невідома команда. Скористайтесь кнопками.",
        reply_markup=main_kb
    )

# ===================== ЗАПУСК =====================

async def main():
    print("Бот запускається...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, allowed_updates=ALLOWED_UPDATES)

if __name__ == "__main__":
    asyncio.run(main())
