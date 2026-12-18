import os
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
    InlineQueryResultArticle,
    InputTextMessageContent
)

BOT_TOKEN = "9034299185:AAGAiFwGSRRvYOYGXoq5aamQ-sQmCaNoZSc"
BOT_USERNAME = "mening_dostlik_testim_bot"
WEB_APP_URL = "https://nuriddinquvondiqov99.github.io/test-bot/"
CHANNEL_ID = -1003343307186
ADMIN_ID = 246249400

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
users_db = set()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    users_db.add(message.from_user.id)
    args = message.text.split(maxsplit=1)
    
    if len(args) > 1 and "_" in args[1]:
        data_code = args[1]
        creator_name = data_code.split("_")[0]
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="🚀 Testni boshlash",
                web_app=WebAppInfo(url=f"{WEB_APP_URL}?data={data_code}")
            )],
            [InlineKeyboardButton(
                text="✨ O'z testimni tuzish",
                web_app=WebAppInfo(url=WEB_APP_URL)
            )]
        ])
        await message.answer(
            f"🎯 <b>{creator_name}</b> sizni do'stlik testiga taklif qildi!\n\n"
            f"10 ta savolga javob bering va uni qanchalik yaxshi bilishingizni sinab ko'ring 👇",
            reply_markup=kb,
            parse_mode="HTML"
        )
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="🎯 Testni boshlash",
                web_app=WebAppInfo(url=WEB_APP_URL)
            )]
        ])
        await message.answer(
            "👋 <b>Kim yaqin? | Do'stlik testi</b> botiga xush kelibsiz!\n\n"
            "Do'stlaringiz sizni qanchalik yaxshi bilishini bilishni xohlaysizmi? "
            "Pastdagi tugmani bosing va 10 ta savoldan iborat shaxsiy testingizni tuzing 👇",
            reply_markup=kb,
            parse_mode="HTML"
        )

@dp.message(Command("send"))
async def cmd_broadcast(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Xabar matnini yozing. Masalan:\n<code>/send Salom hammaga!</code>", parse_mode="HTML")
        return
    text_to_send = parts[1]
    sent = 0
    for uid in list(users_db):
        try:
            await bot.send_message(uid, text_to_send)
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            pass
    await message.answer(f"✅ Xabar {sent} ta foydalanuvchiga yuborildi.")

@dp.inline_query()
async def inline_handler(query: types.InlineQuery):
    q_text = query.query.strip()
    results = []
    
    if q_text.startswith("share_"):
        code = q_text.replace("share_", "", 1)
        creator = code.split("_")[0] if "_" in code else "Do'stingiz"
        start_link = f"https://t.me/{BOT_USERNAME}?start={code}"
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="🚀 Testni boshlash",
                url=start_link
            )],
            [InlineKeyboardButton(
                text="✨ O'z testimni tuzish",
                url=f"https://t.me/{BOT_USERNAME}"
            )]
        ])
        results.append(
            InlineQueryResultArticle(
                id="share_test_1",
                title=f"📤 {creator}ning do'stlik testini yuborish",
                description="Do'stingizga test taklifini yuborish uchun ustiga bosing",
                input_message_content=InputTextMessageContent(
                    message_text=(
                        f"🎯 <b>{creator}</b> sizni do'stlik testiga chaqirdi!\n\n"
                        f"Uni qanchalik yaxshi bilasiz? 10 ta savolga javob berib sinab ko'ring 👇"
                    ),
                    parse_mode="HTML"
                ),
                reply_markup=kb
            )
        )
    elif q_text.startswith("result_"):
        parts = q_text.split("_")
        creator = parts[1] if len(parts) > 1 else "Do'stim"
        score = parts[2] if len(parts) > 2 else "0"
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="🎯 Men ham test tuzaman",
                url=f"https://t.me/{BOT_USERNAME}"
            )]
        ])
        results.append(
            InlineQueryResultArticle(
                id="share_res_1",
                title=f"🏆 Natijamni ulashish ({score}/10 ball)",
                description=f"{creator}ning testidan to'plagan natijangizni yuboring",
                input_message_content=InputTextMessageContent(
                    message_text=(
                        f"🏆 Men <b>{creator}</b>ning do'stlik testidan <b>{score}/10</b> ball to'pladim!\n\n"
                        f"Siz ham o'z testingizni tuzib do'stlaringizni sinab ko'ring 👇"
                    ),
                    parse_mode="HTML"
                ),
                reply_markup=kb
            )
        )
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="🎯 Testni boshlash",
                url=f"https://t.me/{BOT_USERNAME}"
            )]
        ])
        results.append(
            InlineQueryResultArticle(
                id="default_share_1",
                title="🎯 Do'stlik testini yuborish",
                description="Do'stlaringizni sinash uchun bosing",
                input_message_content=InputTextMessageContent(
                    message_text="🎯 <b>Kim yaqin? | Do'stlik testi</b>\n\nO'z testingizni tuzing va do'stlaringizga yuboring 👇",
                    parse_mode="HTML"
                ),
                reply_markup=kb
            )
        )
        
    await query.answer(results, cache_time=1, is_personal=True)

async def check_sub_handler(request):
    user_id = request.query.get("user_id")
    is_sub = False
    if user_id and user_id.isdigit():
        try:
            member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=int(user_id))
            if member.status in ["creator", "administrator", "member"]:
                is_sub = True
        except Exception:
            pass
    return web.json_response(
        {"subscribed": is_sub},
        headers={"Access-Control-Allow-Origin": "*"}
    )

async def health_handler(request):
    return web.Response(text="OK - Bot is running")

async def start_server():
    app = web.Application()
    app.router.add_get("/", health_handler)
    app.router.add_get("/check_sub", check_sub_handler)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await start_server()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
