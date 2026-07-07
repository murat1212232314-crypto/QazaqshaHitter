import asyncio
import os
import json
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery
)
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

KASPI_NUMBER = "87757265542"

ADMIN_ID = 8439858639

CHANNEL_ID = -1003905015403


bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()


DATABASE = "vip_users.json"


def load_vip():
    try:
        with open(DATABASE, "r", encoding="utf-8") as file:
            data = json.load(file)

            if isinstance(data, list):
                new_data = {}

                for user in data:
                    new_data[str(user)] = "2099-01-01"

                save_vip(new_data)
                return new_data

            return data

    except:
        return {}


def save_vip(users):
    with open(DATABASE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)


VIP_USERS = load_vip()


menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="🎵 Каталог песен"),
            KeyboardButton(text="💎 Подписка")
        ],
        [
            KeyboardButton(text="✅ Я оплатил"),
            KeyboardButton(text="🆔 Мой ID")
        ],
        [
            KeyboardButton(text="📞 Поддержка")
        ]
    ],
    resize_keyboard=True
)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🎵 <b>Qazaqsha Hitter VIP</b>\n\n"
        "🔥 Лучшие казахские хиты\n\n"
        "💎 Подписка 30 дней — 690 ₸\n\n"
        "Выбери раздел 👇",
        reply_markup=menu
    )


@dp.message(Command("id"))
async def get_id(message: Message):
    await message.answer(
        f"🆔 Твой ID:\n<code>{message.from_user.id}</code>"
    )


@dp.message(Command("stats"))
async def stats(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    count = len(VIP_USERS)

    await message.answer(
        "📊 <b>Qazaqsha Hitter VIP</b>\n\n"
        f"👥 Клиентов: {count}\n"
        f"💰 Доход: {count * 690} ₸"
    )


@dp.message(Command("users"))
async def users(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    if not VIP_USERS:
        await message.answer(
            "👥 Клиентов пока нет"
        )
        return

    text = "👥 <b>VIP клиенты:</b>\n\n"

    for user_id, date in VIP_USERS.items():
        text += (
            f"🆔 <code>{user_id}</code>\n"
            f"📅 До: {date}\n\n"
        )

    await message.answer(text)


@dp.message(Command("check"))
async def check_user(message: Message):

    if message.from_user.id != ADMIN_ID:
        return

    args = message.text.split()

    if len(args) < 2:
        await message.answer(
            "Используй:\n/check ID"
        )
        return

    user_id = args[1]

    if user_id not in VIP_USERS:
        await message.answer(
            "❌ Пользователь не найден"
        )
        return

    date = VIP_USERS[user_id]

    await message.answer(
        "✅ VIP найден\n\n"
        f"🆔 ID: {user_id}\n"
        f"📅 До: {date}"
    )@dp.message(lambda m: m.text == "💎 Подписка")
async def subscribe(message: Message):
    await message.answer(
        "💎 <b>Qazaqsha Hitter VIP</b>\n\n"
        "🔥 Казахские хиты\n"
        "⏳ Срок: 30 дней\n"
        "💰 Цена: 690 ₸\n\n"
        "Kaspi:\n"
        f"<code>{KASPI_NUMBER}</code>\n\n"
        "После оплаты нажми:\n"
        "✅ Я оплатил"
    )


@dp.message(lambda m: m.text == "✅ Я оплатил")
async def paid(message: Message):
    await message.answer(
        "📸 Отправь скрин оплаты.\n"
        "После проверки откроем доступ 🎵"
    )


@dp.message(lambda m: m.photo)
async def get_photo(message: Message):

    user_id = message.from_user.id

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Выдать VIP",
                    callback_data=f"vip_{user_id}"
                )
            ]
        ]
    )

    await bot.send_photo(
        ADMIN_ID,
        message.photo[-1].file_id,
        caption=(
            "💰 Новый чек\n\n"
            f"🆔 ID: {user_id}"
        ),
        reply_markup=keyboard
    )

    await message.answer(
        "✅ Чек отправлен администратору"
    )


@dp.callback_query(lambda c: c.data.startswith("vip_"))
async def give_vip(callback: CallbackQuery):

    user_id = callback.data.split("_")[1]

    end_date = datetime.now() + timedelta(days=30)

    VIP_USERS[user_id] = end_date.strftime("%Y-%m-%d")

    save_vip(VIP_USERS)

    invite = await bot.create_chat_invite_link(
        chat_id=CHANNEL_ID,
        member_limit=1
    )

    await bot.send_message(
        int(user_id),
        "🎉 <b>VIP доступ открыт!</b>\n\n"
        "⏳ Срок: 30 дней\n\n"
        f"🔗 Войти в канал:\n{invite.invite_link}"
    )

    await callback.answer("VIP выдан!")


@dp.message(lambda m: m.text == "🎵 Каталог песен")
async def catalog(message: Message):

    user_id = str(message.from_user.id)

    if user_id in VIP_USERS:

        end = datetime.strptime(
            VIP_USERS[user_id],
            "%Y-%m-%d"
        )

        if datetime.now() < end:

            invite = await bot.create_chat_invite_link(
                chat_id=CHANNEL_ID,
                member_limit=1
            )

            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="🚀 Открыть VIP канал",
                            url=invite.invite_link
                        )
                    ]
                ]
            )

            await message.answer(
                "🎵 <b>Qazaqsha Hitter VIP</b>\n\n"
                "✅ Доступ активен",
                reply_markup=keyboard
            )
            return

    await message.answer(
        "🔒 Доступ закрыт.\n"
        "Оформи подписку 💎"
    )


@dp.message(lambda m: m.text == "🆔 Мой ID")
async def my_id(message: Message):
    await message.answer(
        f"🆔 Твой ID:\n<code>{message.from_user.id}</code>"
    )


@dp.message(lambda m: m.text == "📞 Поддержка")
async def support(message: Message):
    await message.answer(
        "📞 Поддержка:\n@zurab_h12"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())