import asyncio
import json
import os
from urllib.parse import quote
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo,
    InlineQueryResultArticle, InputTextMessageContent
)

TOKEN = "9034299185:AAGAiFwGSRRvYOYGXoq5aamQ-sQmCaNoZSc"
WEBAPP_URL = "https://nuriddinquvondiqov99.github.io/test-bot/"
THUMB_URL = "https://nuriddinquvondiqov99.github.io/test-bot/image_92de02ef%20(1).jpg"
BOT_USERNAME = "mening_dostlik_testim_bot"
CHANNEL_ID = -1003343307186
CHANNEL_LINK = "https://t.me/+8uYtZpOYxaViN2Iy"
ADMIN_ID = 246249400

bot = Bot(token=TOKEN)
dp = Dispatcher()

DB_FILE = "data.json"

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"users": [], "tests": {}}

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

db = load_db()

def save_user(uid):
    if uid not in db["users"]:
        db["users"].append(uid)
        save_db(db)

def get_sorted_lb(test_key):
    entries = db["tests"].get(test_key, {})
    lb = [{"uid": k, "name": v["name"], "score": v["score"]} for k, v in entries.items()]
    lb.sort(key=lambda x: x["score"], reverse=True)
    return lb

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    save_user(message.from_user.id)
    args = message.text.split(maxsplit=1)
    if len(args) > 1 and "_" in args[1]:
        payload = args[1]
        parts = payload.split("_")
        creator_name = parts[0]
        url = f"{WEBAPP_URL}?data={quote(payload)}"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Testni boshlash", web_app=WebAppInfo(url=url))],
            [InlineKeyboardButton(text="✍️ O'z testimni tuzish", web_app=WebAppInfo(url=WEBAPP_URL))]
        ])
        await message.answer(
            f"👋 Salom, <b>{message.from_user.first_name}</b>!\n\n"
            f"Do'stingiz <b>{creator_name}</b> siz uchun maxsus 10 ta savollik test tuzdi.\n"
            f"Uni qanchalik yaxshi bilishingizni sinab ko'ring 👇",
            reply_markup=kb,
            parse_mode="HTML"
        )
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Testni boshlash", web_app=WebAppInfo(url=WEBAPP_URL))]
        ])
        await message.answer(
            f"👋 Salom, <b>{message.from_user.first_name}</b>!\n\n"
            f"<b>«Kim yaqin?»</b> do'stlik testiga xush kelibsiz!\n"
            f"Avval Nuriddinning 10 ta savoliga javob bering, so'ng o'z testingizni tuzib do'stlaringizga yuboring 👇",
            reply_markup=kb,
            parse_mode="HTML"
        )

@dp.inline_query()
async def inline_handler(query: types.InlineQuery):
    q = query.query.strip()
    results = []
    if q.startswith("share_"):
        payload = q[6:]
        parts = payload.split("_")
        creator_name = parts[0] if parts else "Do'stingiz"
        deep_link = f"https://t.me/{BOT_USERNAME}?start={quote(payload)}"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Testni boshlash", url=deep_link)]
        ])
        results.append(InlineQueryResultArticle(
            id="share_test_1",
            title=f"📤 {creator_name}ning do'stlik testini yuborish",
            description="Do'stingizga test taklifini yuborish uchun ustiga bosing",
            thumbnail_url=THUMB_URL,
            input_message_content=InputTextMessageContent(
                message_text=(
                    f"🎯 <b>{creator_name}ni qanchalik yaxshi bilasiz?</b>\n\n"
                    f"10 ta qiziqarli savolga javob bering va reytingda nechanchi o'rinni olishingizni ko'ring! 👇"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb
        ))
    elif q.startswith("result_"):
        parts = q.split("_")
        creator_name = parts[1] if len(parts) > 1 else "Do'stim"
        score = parts[2] if len(parts) > 2 else "0"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 O'z testimni tuzish", url=f"https://t.me/{BOT_USERNAME}")]
        ])
        results.append(InlineQueryResultArticle(
            id="share_res_1",
            title=f"🏆 Natijamni ulashish ({score}/10 ball)",
            description=f"{creator_name}ning testidan {score}/10 ball to'pladim!",
            thumbnail_url=THUMB_URL,
            input_message_content=InputTextMessageContent(
                message_text=(
                    f"🏆 Men <b>{creator_name}</b>ning do'stlik testidan <b>{score}/10 ball</b> to'pladim!\n\n"
                    f"Siz ham o'zingiz haqingizda test tuzib, do'stlaringizni sinab ko'ring 👇"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb
        ))
    await query.answer(results, cache_time=1, is_personal=True)

@dp.message(Command("send"))
async def cmd_send(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    text = message.text.replace("/send", "", 1).strip()
    if not text and not message.reply_to_message:
        await message.answer("Xabar matnini yozing. Masalan:\n<code>/send Salom hammaga!</code>", parse_mode="HTML")
        return
    sent = 0
    for uid in list(db["users"]):
        try:
            if message.reply_to_message:
                await message.reply_to_message.copy_to(uid)
            else:
                await bot.send_message(uid, text, parse_mode="HTML")
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            pass
    await message.answer(f"✅ Xabar <b>{sent}</b> ta foydalanuvchiga yuborildi!", parse_mode="HTML")

def cors_headers():
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type"
    }

async def handle_options(request):
    return web.Response(headers=cors_headers())

async def handle_home(request):
    return web.Response(text="Bot is running 24/7!", headers=cors_headers())

async def check_sub(request):
    uid = request.query.get("user_id")
    is_sub = False
    if uid and uid.isdigit():
        try:
            member = await bot.get_chat_member(CHANNEL_ID, int(uid))
            if member.status in ["member", "administrator", "creator"]:
                is_sub = True
        except Exception:
            is_sub = True
    return web.json_response({"subscribed": is_sub}, headers=cors_headers())

async def api_info(request):
    key = request.query.get("key", "")
    uid = request.query.get("uid", "0")
    lb = get_sorted_lb(key)
    my_score = None
    if uid and uid != "0" and key in db["tests"] and uid in db["tests"][key]:
        my_score = db["tests"][key][uid]["score"]
    return web.json_response({"leaderboard": lb, "my_score": my_score}, headers=cors_headers())

async def api_submit(request):
    try:
        data = await request.json()
        key = str(data.get("key", ""))
        owner_id = str(data.get("owner_id", ""))
        creator_name = str(data.get("creator_name", "Do'stingiz"))
        uid = str(data.get("user_id", ""))
        uname = str(data.get("user_name", "Do'stingiz"))
        score = int(data.get("score", 0))

        if key not in db["tests"]:
            db["tests"][key] = {}

        already = uid in db["tests"][key]
        if not already:
            db["tests"][key][uid] = {"name": uname, "score": score}
            save_db(db)

            if owner_id.isdigit() and int(owner_id) != int(uid) if uid.isdigit() else True:
                try:
                    lb = get_sorted_lb(key)
                    rank = next((i + 1 for i, r in enumerate(lb) if r["uid"] == uid), 1)
                    await bot.send_message(
                        int(owner_id),
                        f"🔔 <b>Yangi natija!</b>\n\n"
                        f"👤 <b>{uname}</b> sizning (<i>{creator_name}</i>) testingizni yechdi!\n"
                        f"🎯 To'plagan bali: <b>{score}/10</b>\n"
                        f"🏆 Reytingdagi o'rni: <b>{rank}-o'rin</b>",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass

        lb = get_sorted_lb(key)
        return web.json_response({"ok": True, "leaderboard": lb}, headers=cors_headers())
    except Exception as e:
        return web.json_response({"ok": False, "error": str(e)}, headers=cors_headers())

async def main():
    app = web.Application()
    app.router.add_route("OPTIONS", "/{tail:.*}", handle_options)
    app.router.add_get("/", handle_home)
    app.router.add_get("/check_sub", check_sub)
    app.router.add_get("/api/info", api_info)
    app.router.add_post("/api/submit", api_submit)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
