import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

TOKEN = "8235422614:AAENlAUBgynH2oD9fNSUIRcwRWHxn4-Haec"

bot = Bot(TOKEN)
dp = Dispatcher()

# ================= STATES =================
class TestState(StatesGroup):
    language = State()
    category = State()
    count = State()
    question = State()

# ================= SAVOLLAR =================
tests = {
    "coding": [
        {"q": "Python nima?", "options": ["Til", "O‘yin", "OS"], "a": "Til"},
        {"q": "HTML nima?", "options": ["Til", "Belgilash", "Server"], "a": "Belgilash"},
        {"q": "CSS nima qiladi?", "options": ["Mantiq", "Dizayn", "Server"], "a": "Dizayn"},
        {"q": "JS nima?", "options": ["Til", "Brauzer", "OS"], "a": "Til"},
        {"q": "Backend nima?", "options": ["Old qism", "Server", "Dizayn"], "a": "Server"},
    ],
    "english": [
        {"q": "Apple?", "options": ["Olma", "Banan", "Uzum"], "a": "Olma"},
        {"q": "Go?", "options": ["Bor", "Kel", "Ko‘r"], "a": "Bor"},
        {"q": "Big?", "options": ["Katta", "Kichik", "Yangi"], "a": "Katta"},
        {"q": "Fast?", "options": ["Sekin", "Tez", "Yomon"], "a": "Tez"},
        {"q": "Good?", "options": ["Yaxshi", "Yomon", "Qiyin"], "a": "Yaxshi"},
    ],
    "math": [
        {"q": "5 + 5 = ?", "options": ["9", "10", "11"], "a": "10"},
        {"q": "9 × 3 = ?", "options": ["18", "27", "21"], "a": "27"},
        {"q": "12 − 4 = ?", "options": ["6", "8", "9"], "a": "8"},
        {"q": "6 × 6 = ?", "options": ["30", "36", "42"], "a": "36"},
        {"q": "20 ÷ 4 = ?", "options": ["4", "5", "6"], "a": "5"},
    ]
}

users = {}

# ================= START =================
@dp.message(Command("start"))
async def start(msg: Message, state: FSMContext):
    await state.set_state(TestState.language)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇺🇿 O‘zbek")],
            [KeyboardButton(text="🇬🇧 English")],
            [KeyboardButton(text="🇷🇺 Русский")]
        ],
        resize_keyboard=True
    )
    await msg.answer("🌍 Tilni tanlang:", reply_markup=kb)

# ================= LANGUAGE =================
@dp.message(TestState.language)
async def language(msg: Message, state: FSMContext):
    await state.update_data(language=msg.text)
    await state.set_state(TestState.category)

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💻 Coding")],
            [KeyboardButton(text="🇬🇧 English")],
            [KeyboardButton(text="➗ Matematika")]
        ],
        resize_keyboard=True
    )
    await msg.answer("📚 Yo‘nalishni tanlang:", reply_markup=kb)

# ================= CATEGORY =================
@dp.message(TestState.category)
async def category(msg: Message, state: FSMContext):
    cat_map = {
        "💻 Coding": "coding",
        "🇬🇧 English": "english",
        "➗ Matematika": "math"
    }
    await state.update_data(category=cat_map[msg.text])
    await state.set_state(TestState.count)

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="5"), KeyboardButton(text="10"), KeyboardButton(text="20")]],
        resize_keyboard=True
    )
    await msg.answer("🔢 Nechta savol yechasiz?", reply_markup=kb)

# ================= COUNT =================
@dp.message(TestState.count)
async def count(msg: Message, state: FSMContext):
    data = await state.get_data()
    user_id = msg.from_user.id

    users[user_id] = {
        "category": data["category"],
        "limit": int(msg.text),
        "index": 0,
        "score": 0,
        "money": 0
    }

    await state.set_state(TestState.question)
    await send_question(msg)

# ================= SEND QUESTION =================
async def send_question(msg: Message):
    user = users[msg.from_user.id]
    questions = tests[user["category"]]

    if user["index"] >= user["limit"]:
        await msg.answer(
            f"🏁 TEST TUGADI!\n\n"
            f"✅ To‘g‘ri javoblar: {user['score']}\n"
            f"💰 Jami pul: {user['money']} so‘m"
        )
        return

    q = questions[user["index"] % len(questions)]

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=o)] for o in q["options"]],
        resize_keyboard=True
    )

    await msg.answer(
        f"⏱ 10 soniya!\n\n❓ {q['q']}",
        reply_markup=kb
    )

# ================= ANSWER =================
@dp.message(TestState.question)
async def answer(msg: Message):
    user = users[msg.from_user.id]
    q = tests[user["category"]][user["index"] % len(tests[user["category"]])]

    if msg.text == q["a"]:
        user["score"] += 1
        user["money"] += 5000
        await msg.answer("✅ To‘g‘ri! +5000 so‘m")
    else:
        await msg.answer(f"❌ Noto‘g‘ri! To‘g‘ri javob: {q['a']}")

    user["index"] += 1
    await send_question(msg)

# ================= RUN =================
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
