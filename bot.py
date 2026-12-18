import os
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo,
    InlineQueryResultArticle, InputTextMessageContent
)

BOT_TOKEN = "9034299185:AAGAiFwGSRRvYOYGXoq5aamQ-sQmCaNoZSc"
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
        code = args[1]
        creator_name = code.split("_")[0]
        test_link = f"{WEB_APP_URL}?data={code}"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Testni boshlash", web_app=WebAppInfo(url=test_link))],
            [InlineKeyboardButton(text="✨ O'z testimni tuzish", web_app=WebAppInfo(url=WEB_APP_URL))]
        ])
        await message.answer(
            f"🔥 <b>{creator_name} sizni sinovga chaqirdi!</b>\n\n"
            f"Uni qanchalik yaxshi bilasiz? 10 ta savolga javob bering va natijangizni bilib oling! 👇",
            parse_mode="HTML",
            reply_markup=kb
        )
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Testni boshlash", web_app=WebAppInfo(url=WEB_APP_URL))]
        ])
        await message.answer(
            f"👋 Salom, <b>{message.from_user.first_name}</b>!\n\n"
            "Do'stlaringiz sizni qanchalik yaxshi biladi? "
            "O'zingiz haqingizda 10 ta savolga javob bering, testni do'stlarga yuboring va natijalarni bilib oling!",
            parse_mode="HTML",
            reply_markup=kb
        )

@dp.inline_query()
async def inline_handler(inline_query: types.InlineQuery):
    query = inline_query.query
    if query.startswith("share_"):
        code = query.replace("share_", "")
        creator_name = code.split("_")[0]
        test_link = f"{WEB_APP_URL}?data={code}"

        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Testni boshlash", web_app=WebAppInfo(url=test_link))],
            [InlineKeyboardButton(text="✨ O'z testimni tuzish", web_app=WebAppInfo(url=WEB_APP_URL))]
        ])

        result = InlineQueryResultArticle(
            id="1",
            title=f"{creator_name}ning do'stlik testini yuborish",
            description="Do'stingizga test havolasini jo'natish uchun bosing",
            input_message_content=InputTextMessageContent(
                message_text=(
                    f"🔥 <b>{creator_name} sizni sinovga chaqirdi!</b>\n\n"
                    f"Uni qanchalik yaxshi bilasiz? 10 ta savolga javob bering va natijangizni bilib oling! 👇"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb
        )
        await inline_query.answer([result], cache_time=1)
    elif query.startswith("result_"):
        parts = query.replace("result_", "").split("_")
        creator_name = parts[0] if len(parts) > 0 else "Do'stim"
        score = parts[1] if len(parts) > 1 else "0"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Men ham sinab ko'raman", web_app=WebAppInfo(url=WEB_APP_URL))]
        ])
        result = InlineQueryResultArticle(
            id="2",
            title=f"Natijani ulashish ({score}/10)",
            description="To'plagan balingizni do'stingizga yuboring",
            input_message_content=InputTextMessageContent(
                message_text=(
                    f"🏆 Men <b>{creator_name}</b>ning do'stlik testidan <b>{score}/10</b> ball to'pladim!\n\n"
                    f"Siz ham o'zingizni sinab ko'ring 👇"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb
        )
        await inline_query.answer([result], cache_time=1)

@dp.message(Command("send"), F.from_user.id == ADMIN_ID)
async def broadcast(message: types.Message):
    text = message.text.replace("/send", "").strip()
    if not text:
        return await message.answer("Xabar matnini yozing. Masalan:\n<code>/send Yangi savollar qo'shildi!</code>", parse_mode="HTML")
    
    count = 0
    for uid in list(users_db):
        try:
            await bot.send_message(uid, text)
            count += 1
        except Exception:
            pass
    await message.answer(f"✅ Xabar {count} ta foydalanuvchiga yuborildi.")

async def check_sub_api(request):
    user_id = int(request.query.get("user_id", 0))
    headers = {"Access-Control-Allow-Origin": "*"}
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        is_sub = member.status in ["member", "administrator", "creator"]
        return web.json_response({"subscribed": is_sub}, headers=headers)
    except Exception:
        return web.json_response({"subscribed": False}, headers=headers)

async def health_check(request):
    return web.Response(text="Bot is running!")

async def main():
    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/check_sub", check_sub_api)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    await web.TCPSite(runner, "0.0.0.0", port).start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
