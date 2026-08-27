import asyncio
import logging
import re
import os
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile
import aiohttp
from bs4 import BeautifulSoup
import phonenumbers
from phonenumbers import carrier, geocoder, timezone
import requests

# === ТВОИ ДАННЫЕ ===
BOT_TOKEN = "8878240502:AAFRFZqxqdN0O5vu1IDgYB15bhHtleOEMP4"
ADMIN_ID = 2131297532  # твой ID

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
last_result = ""

# === КОМАНДА /START ===
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.answer(
        "✅ **Бот-пробив активен!**\n\n"
        "🔍 `/scan @username` — инфо по пользователю (ID, имя, аватар)\n"
        "📞 `/phone +79001234567` — оператор, регион, проверка в базах\n"
        "📧 `/email mail@mail.ru` — утечки (haveibeenpwned)\n"
        "🔗 `/social @username` — поиск аккаунтов в соцсетях (через Maigret)\n"
        "🧠 `/ask вопрос` — эмуляция нейросети\n"
        "💾 `/save` — выгрузить результат в .txt\n"
        "🗑 `/clear` — очистить историю",
        parse_mode="Markdown"
    )

# === /SCAN (Telegram) ===
@dp.message(Command("scan"))
async def scan_cmd(message: types.Message):
    global last_result
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Укажи ник: /scan @username")
        return
    username = args[1].strip().replace("@", "")
    await message.answer(f"🔍 Ищу @{username}...")
    result = f"📌 Результат скана @{username}\n{'='*40}\n"

    try:
        user = await bot.get_chat(f"@{username}")
        result += (
            f"🆔 ID: {user.id}\n"
            f"📛 Имя: {user.first_name or '—'}\n"
            f"📝 Фамилия: {user.last_name or '—'}\n"
            f"👤 Ник: @{user.username or '—'}\n"
            f"👥 Тип: {user.type}\n"
        )
        if user.photo:
            result += f"🖼 Аватар: https://t.me/i/userpic/320/{user.username}.jpg\n"
    except:
        result += "❌ Не найден в Telegram\n"

    last_result = result
    await message.answer(result)

# === /PHONE (локальное определение + проверка) ===
@dp.message(Command("phone"))
async def phone_cmd(message: types.Message):
    global last_result
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Укажи номер: /phone +79001234567")
        return
    phone_raw = args[1].strip()
    result = f"📞 Поиск по номеру {phone_raw}\n{'='*40}\n"
    clean = phone_raw.replace("+", "").replace(" ", "").replace("-", "")

    # Оператор и регион локально
    if len(clean) == 11 and clean.startswith('7'):
        code = clean[1:4]
        operators = {
            '900': 'Ростелеком', '903': 'Билайн', '905': 'Билайн', '906': 'Билайн',
            '910': 'МТС', '911': 'МТС', '912': 'МТС', '913': 'МТС', '914': 'МТС',
            '915': 'МТС', '916': 'МТС', '917': 'МТС', '918': 'МТС', '919': 'МТС',
            '920': 'Мегафон', '921': 'Мегафон', '922': 'Мегафон', '923': 'Мегафон',
            '924': 'Мегафон', '925': 'Мегафон', '926': 'Мегафон', '927': 'Мегафон',
            '928': 'Мегафон', '929': 'Мегафон',
            '930': 'МТС', '931': 'МТС', '932': 'МТС', '933': 'МТС', '934': 'МТС',
            '935': 'МТС', '936': 'МТС', '937': 'МТС', '938': 'МТС', '939': 'МТС',
            '950': 'МТС', '951': 'МТС', '952': 'МТС', '953': 'МТС', '954': 'МТС',
            '955': 'МТС', '956': 'МТС', '957': 'МТС', '958': 'МТС', '959': 'МТС',
            '960': 'Билайн', '961': 'Билайн', '962': 'Билайн', '963': 'Билайн',
            '964': 'Билайн', '965': 'Билайн', '966': 'Билайн', '967': 'Билайн',
            '968': 'Билайн', '969': 'Билайн',
            '980': 'Мегафон', '981': 'Мегафон', '982': 'Мегафон', '983': 'Мегафон',
            '984': 'Мегафон', '985': 'Мегафон', '986': 'Мегафон', '987': 'Мегафон',
            '988': 'Мегафон', '989': 'Мегафон'
        }
        operator = operators.get(code, 'Неизвестный оператор')
        result += f"📡 Оператор: {operator}\n"
        result += f"🌍 Страна: Россия\n"
        # Проверка в открытых базах (бесплатно)
        try:
            resp = requests.get(f"https://api.techiavo.com/check?phone={phone_raw}", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("found"):
                    result += f"🔎 Найден в базах: {data.get('name', 'имя не указано')}\n"
        except:
            result += "⚠️ Проверка в базах временно недоступна\n"
    else:
        result += "❌ Некорректный номер. Введите в формате +79001234567\n"

    last_result = result
    await message.answer(result)

# === /EMAIL ===
@dp.message(Command("email"))
async def email_cmd(message: types.Message):
    global last_result
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Укажи email: /email mail@mail.ru")
        return
    email = args[1].strip()
    result = f"📧 Поиск по email {email}\n{'='*40}\n"

    try:
        resp = requests.get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}", timeout=10)
        if resp.status_code == 200:
            breaches = resp.json()
            result += f"🔓 Утечек: {len(breaches)}\n"
            for br in breaches[:5]:
                result += f"  - {br['Name']} ({br['BreachDate']})\n"
        elif resp.status_code == 404:
            result += "✅ Не найден в утечках\n"
        else:
            result += f"⚠️ Ошибка (HTTP {resp.status_code})\n"
    except:
        result += "⚠️ Ошибка запроса\n"

    last_result = result
    await message.answer(result)

# === /SOCIAL (поиск по соцсетям через Maigret) ===
@dp.message(Command("social"))
async def social_cmd(message: types.Message):
    global last_result
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Укажи ник: /social @username")
        return
    username = args[1].strip().replace("@", "")
    await message.answer(f"🔍 Ищу аккаунты {username} в соцсетях...")
    result = f"🌐 Аккаунты @{username} в соцсетях\n{'='*40}\n"

    try:
        # Используем публичный Maigret API
        url = f"https://maigret-api.herokuapp.com/api/search?username={username}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=15) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    sites = data.get('sites', {})
                    found = False
                    for site, info in list(sites.items())[:10]:
                        if info.get('status'):
                            link = info.get('url')
                            if link:
                                result += f"  ✅ {site}: {link}\n"
                                found = True
                    if not found:
                        result += "❌ Аккаунтов не найдено\n"
                else:
                    result += "⚠️ Сервис временно недоступен\n"
    except:
        result += "⚠️ Ошибка запроса к Maigret\n"

    last_result = result
    await message.answer(result)

# === /ASK (эмуляция нейросети) ===
@dp.message(Command("ask"))
async def ask_cmd(message: types.Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Напиши вопрос: /ask текст")
        return
    question = args[1].strip()
    await message.answer(
        f"🧠 **Эмуляция нейросети:**\n"
        f"Вопрос: {question}\n"
        f"Ответ: Я бот-пробив, а не ChatGPT. Но я могу найти информацию, если она есть в открытых источниках. "
        f"Попробуй команды /scan, /phone, /email, /social."
    )

# === /SAVE ===
@dp.message(Command("save"))
async def save_cmd(message: types.Message):
    global last_result
    if not last_result:
        await message.answer("❌ Нет данных для сохранения.")
        return
    filename = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(last_result)
    await message.answer_document(FSInputFile(filename))
    await message.answer("✅ Файл отправлен.")

# === /CLEAR ===
@dp.message(Command("clear"))
async def clear_cmd(message: types.Message):
    global last_result
    last_result = ""
    await message.answer("🗑 История очищена.")

# === /HELP ===
@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer(
        "📌 **Команды бота:**\n"
        "/scan @username — инфо по нику (ID, аватар)\n"
        "/phone +79001234567 — оператор, регион, базы\n"
        "/email mail@mail.ru — утечки\n"
        "/social @username — поиск в соцсетях\n"
        "/ask вопрос — эмуляция нейросети\n"
        "/save — сохранить результат\n"
        "/clear — очистить историю\n"
        "/help — эта справка"
    )

# === ЗАПУСК ===
async def main():
    logging.basicConfig(level=logging.INFO)
    print("✅ Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
