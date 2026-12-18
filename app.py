import os
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, InlineQueryResultArticle, InputTextMessageContent

TOKEN = "9034299185:AAGAiFwGSRRvYOYGXoq5aamQ-sQmCaNoZSc"
WEBAPP_URL = "https://nuriddinquvondiqov99.github.io/test-bot/"
THUMB_URL = "https://nuriddinquvondiqov99.github.io/test-bot/image_92de02ef%20(1).jpg"
BOT_USERNAME = "mening_dostlik_testim_bot"
CHANNEL_ID = -1003343307186
ADMIN_ID = 246249400

bot = Bot(token=TOKEN)
dp = Dispatcher()
users = set()

@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    users.add(message.from_user.id)
    args = message.text.split()
    if len(args) > 1:
        param = args[1]
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Testni boshlash", web_app=WebAppInfo(url=f"{WEBAPP_URL}?data={param}"))],
            [InlineKeyboardButton(text="✍️ O'z testimni tuzish", web_app=WebAppInfo(url=WEBAPP_URL))]
        ])
        await message.answer("👋 Do'stingiz sizga maxsus do'stlik testini yubordi!\n\nUni qanchalik yaxshi bilishingizni sinab ko'rish uchun quyidagi tugmani bosing:", reply_markup=kb)
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Testni boshlash", web_app=WebAppInfo(url=WEBAPP_URL))]
        ])
        await message.answer("👋 Salom! Do'stlaringiz sizni qanchalik yaxshi bilishini bilmoqchimisiz?\n\nQuyidagi tugmani bosib testni boshlang:", reply_markup=kb)

@dp.inline_query()
async def inline_handler(query: types.InlineQuery):
    q = query.query
    results = []
    if q.startswith("share_"):
        code = q.replace("share_", "", 1)
        name = code.split("_")[0] if "_" in code else "Do'stingiz"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Testni boshlash", url=f"https://t.me/{BOT_USERNAME}?start={code}")],
            [InlineKeyboardButton(text="✍️ O'z testimni tuzish", url=f"https://t.me/{BOT_USERNAME}")]
        ])
        results.append(InlineQueryResultArticle(
            id="share_test",
            title=f"🎯 {name}ning do'stlik testini yuborish",
            description="Do'stingizga test taklifini yuborish uchun ustiga bosing",
            thumbnail_url=THUMB_URL,
            input_message_content=InputTextMessageContent(
                message_text=f"🤔 <b>{name}ni qanchalik yaxshi bilasiz?</b>\n\n10 ta savolga javob bering va haqiqiy do'st ekanligingizni isbotlang! 👇",
                parse_mode="HTML"
            ),
            reply_markup=kb
        ))
    elif q.startswith("result_"):
        parts = q.split("_")
        creator = parts[1] if len(parts) > 1 else "Do'stingiz"
        score = parts[2] if len(parts) > 2 else "0"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Men ham o'zimni sinab ko'raman", url=f"https://t.me/{BOT_USERNAME}")]
        ])
        results.append(InlineQueryResultArticle(
            id="share_res",
            title=f"🏆 Natijani ulashish ({score}/10 ball)",
            description="Natijangizni do'stingizga yuborish uchun bosing",
            thumbnail_url=THUMB_URL,
            input_message_content=InputTextMessageContent(
                message_text=f"🎉 Men <b>{creator}</b>ning do'stlik testidan <b>{score}/10</b> ball to'pladim!\n\nSiz ham o'z bilimingizni sinab ko'ring 👇",
                parse_mode="HTML"
            ),
            reply_markup=kb
        ))
    await query.answer(results, cache_time=1, is_personal=True)

@dp.message(Command("send"))
async def broadcast_cmd(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    text = message.text.replace("/send", "", 1).strip()
    if not text:
        await message.answer("Xabar matnini yozing: /send Salom!")
        return
    count = 0
    for uid in list(users):
        try:
            await bot.send_message(uid, text)
            count += 1
        except Exception:
            pass
    await message.answer(f"✅ Xabar {count} ta foydalanuvchiga yuborildi.")

async def handle_home(request):
    return web.Response(text="Bot is running!", status=200)

async def handle_check_sub(request):
    user_id = request.query.get("user_id")
    if not user_id:
        return web.json_response({"subscribed": False})
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=int(user_id))
        is_sub = member.status in ["member", "administrator", "creator"]
        return web.json_response({"subscribed": is_sub})
    except Exception:
        return web.json_response({"subscribed": False})

async def main():
    app = web.Application()
    app.router.add_get("/", handle_home)
    app.router.add_get("/check_sub", handle_check_sub)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
