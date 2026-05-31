import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import httpx

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Store user language
user_languages = {}

# ─── TEXTS ────────────────────────────────────────────────────────────────────

TEXTS = {
    "ru": {
        "welcome": "🌿 Привет! Я бот MINT - Lounge Bar.\n\nВыберите, что вас интересует:",
        "menu_label": "📋 Меню",
        "book_label": "🪑 Забронировать стол",
        "hours_label": "🕐 Часы работы",
        "address_label": "📍 Адрес",
        "ask_label": "💬 Задать вопрос",
        "back_label": "🔙 Главное меню",
        "book_text": "🪑 *Бронирование столика*\n\nНажмите кнопку ниже, чтобы забронировать стол. Это займёт 1 минуту! 🌿",
        "book_btn": "🔗 Забронировать стол",
        "hours_text": "🕐 *Часы работы*\n\nМы открыты каждый день:\n\n🌙 *18:00 — 03:00*\n\nДо встречи в MINT! 🌿",
        "address_text": "📍 *Наш адрес*\n\n🏠 דרך העצמאות 84, Haifa, Israel\n\n🕐 Режим работы: 18:00 — 03:00",
        "maps_btn": "🗺 Открыть в Google Maps",
        "ask_text": "💬 Напишите ваш вопрос, и я отвечу!\n\nНапример: «Есть ли вегетарианские блюда?»",
        "menu_text": """📋 *Меню MINT - Lounge Bar*

🍟 *ЗАКУСКИ*
Чипсы MINT (чеснок, зелень, пармезан) — 44 ₪
Классические чипсы — 35 ₪
Поттатос MINT — 44 ₪
Дольки батата — 41 ₪
Эдамамэ — 41 ₪
Начос мексиканские — 42 ₪

🥗 *САЛАТЫ*
Салат Халуми — 67 ₪
Капрезе — 58 ₪
Рокет с козьим сыром — 67 ₪
Цезарь с курицей — 71 ₪
Греческий салат — 57 ₪

🍝 *ПАСТА*
Лингвини с асадо — 86 ₪
Лингвини Розе — 65 ₪
Фунги (сливочные грибы) — 69 ₪

🐟 *РЫБА И МОРЕПРОДУКТЫ*
Фиш & Чипс — 69 ₪
Креветки в масле и вине — 97 ₪
Крустящие креветки — 71 ₪
Кальмары на лабане — 72 ₪

🍔 *БУРГЕРЫ*
Асадо бургер — 71 ₪
MINT Black Burger — 94 ₪
Классический бургер — 77 ₪

🥩 *МЯСНЫЕ БЛЮДА*
Шашлык антрекот — 98 ₪
Стейк Денвер — 112 ₪
Шницели и чипсы — 71 ₪
Шаурма-бис — 72 ₪

🍮 *ДЕСЕРТЫ* — все по 52 ₪
Сырники, Шоколадный фондан, Пистачное пай
Тирамису, Мусс йогурт-малина, Чизкейк с клубникой

🍹 *КОКТЕЙЛИ* — 52–57 ₪
🍷 *ВИНА* — от 164 ₪ бутылка / 43 ₪ бокал

🔗 Полное меню: https://menu.tafryt.co.il/1653b9""",
    },
    "en": {
        "welcome": "🌿 Hello! I'm the MINT - Lounge Bar bot.\n\nWhat would you like to know?",
        "menu_label": "📋 Menu",
        "book_label": "🪑 Book a Table",
        "hours_label": "🕐 Opening Hours",
        "address_label": "📍 Address",
        "ask_label": "💬 Ask a Question",
        "back_label": "🔙 Main Menu",
        "book_text": "🪑 *Table Reservation*\n\nClick the button below to book a table. It takes just 1 minute! 🌿",
        "book_btn": "🔗 Book a Table",
        "hours_text": "🕐 *Opening Hours*\n\nWe are open every day:\n\n🌙 *6:00 PM — 3:00 AM*\n\nSee you at MINT! 🌿",
        "address_text": "📍 *Our Address*\n\n🏠 84 HaAtzmaut Rd, Haifa, Israel\n\n🕐 Hours: 6:00 PM — 3:00 AM",
        "maps_btn": "🗺 Open in Google Maps",
        "ask_text": "💬 Type your question and I'll answer it!\n\nFor example: 'Do you have vegetarian options?'",
        "menu_text": """📋 *MINT - Lounge Bar Menu*

🍟 *SNACKS*
MINT Fries (garlic, herbs, parmesan) — 44 ₪
Classic Fries — 35 ₪
MINT Potatoes — 44 ₪
Sweet Potato Wedges — 41 ₪
Edamame — 41 ₪
Mexican Nachos — 42 ₪

🥗 *SALADS*
Halloumi Salad — 67 ₪
Caprese — 58 ₪
Rocket & Goat Cheese — 67 ₪
Chicken Caesar — 71 ₪
Greek Salad — 57 ₪

🍝 *PASTA*
Linguini with Asado — 86 ₪
Linguini Rose — 65 ₪
Funghi Mushroom Cream — 69 ₪

🐟 *SEAFOOD*
Fish & Chips — 69 ₪
Butter & Wine Shrimp — 97 ₪
Crispy Shrimp — 71 ₪
Calamari on Labaneh — 72 ₪

🍔 *BURGERS*
Asado Burger — 71 ₪
MINT Black Burger — 94 ₪
Classic Burger — 77 ₪

🥩 *MEAT*
Rib Skewers — 98 ₪
Denver Steak — 112 ₪
Schnitzel Bites — 71 ₪
Shawarma Bites — 72 ₪

🍮 *DESSERTS* — all 52 ₪
Syrniki, Chocolate Fondant, Pistachio Pie
Tiramisu, Yogurt-Raspberry Mousse, Strawberry Cheesecake

🍹 *COCKTAILS* — 52–57 ₪
🍷 *WINE* — from 164 ₪ bottle / 43 ₪ glass

🔗 Full menu: https://menu.tafryt.co.il/1653b9""",
    },
    "he": {
        "welcome": "🌿 שלום! אני הבוט של MINT - לאונג' בר.\n\nבמה אוכל לעזור?",
        "menu_label": "📋 תפריט",
        "book_label": "🪑 הזמנת שולחן",
        "hours_label": "🕐 שעות פעילות",
        "address_label": "📍 כתובת",
        "ask_label": "💬 שאל שאלה",
        "back_label": "🔙 תפריט ראשי",
        "book_text": "🪑 *הזמנת שולחן*\n\nלחץ על הכפתור להזמנת שולחן. זה לוקח רק דקה! 🌿",
        "book_btn": "🔗 להזמנה",
        "hours_text": "🕐 *שעות פעילות*\n\nאנחנו פתוחים כל יום:\n\n🌙 *18:00 — 03:00*\n\nנשמח לראותכם ב-MINT! 🌿",
        "address_text": "📍 *הכתובת שלנו*\n\n🏠 דרך העצמאות 84, חיפה\n\n🕐 שעות: 18:00 — 03:00",
        "maps_btn": "🗺 פתח ב-Google Maps",
        "ask_text": "💬 כתוב את שאלתך ואענה לך!\n\nלדוגמה: 'יש אפשרויות צמחוניות?'",
        "menu_text": """📋 *תפריט MINT - לאונג' בר*

🍟 *נשנושים*
צ'יפס MINT — 44 ₪
צ'יפס קלאסי — 35 ₪
פוטטוס MINT — 44 ₪
פלחי בטטה — 41 ₪
אדממה — 41 ₪
נאצ'וס מקסיקני — 42 ₪

🥗 *סלטים*
סלט חלומי — 67 ₪
קפרזה — 58 ₪
סלט רוקט עזים — 67 ₪
סלט קיסר עוף — 71 ₪
סלט יווני — 57 ₪

🍝 *פסטה*
לינגוויני אסאדו — 86 ₪
לינגוויני רוזה — 65 ₪
פונגי שמנת פטריות — 69 ₪

🐟 *פירות ים*
פיש אנד צ'יפס — 69 ₪
שרימפס חמאה ויין — 97 ₪
קריספי שרימפס — 71 ₪
קלמרי על לאבנה — 72 ₪

🍔 *המבורגרים*
אסאדו בורגר — 71 ₪
MINT Black Burger — 94 ₪
המבורגר קלאסי — 77 ₪

🥩 *בשרים*
שיפודי אונטריב — 98 ₪
סטייק דנבר קאט — 112 ₪
שניצלונים וצ'יפס — 71 ₪
שוורמה ביס — 72 ₪

🍮 *קינוחים* — כולם 52 ₪
סירניקי, מנג'ט שוקולד, קראק פאי פיסטוק
טירמיסו, עוגת יוגורט פטל, עוגת גבינה תות

🍹 *קוקטיילים* — 52–57 ₪
🍷 *יינות* — מ-164 ₪ בקבוק / 43 ₪ כוס

🔗 תפריט מלא: https://menu.tafryt.co.il/1653b9""",
    },
}

BOOKING_URL = "https://ontopo.com/ru/il/page/23827261"
MAPS_URL_RU = "https://maps.google.com/?q=דרך+העצמאות+84+Haifa"
MAPS_URL_EN = "https://maps.google.com/?q=84+HaAtzmaut+Rd+Haifa"
MAPS_URL_HE = "https://maps.google.com/?q=דרך+העצמאות+84+חיפה"

MAPS_URLS = {"ru": MAPS_URL_RU, "en": MAPS_URL_EN, "he": MAPS_URL_HE}

AI_SYSTEM = """You are a helpful assistant for MINT - Lounge Bar in Haifa, Israel.
Address: 84 HaAtzmaut Rd (דרך העצמאות 84), Haifa, Israel 3303404.
Hours: Every day 18:00–03:00.
Booking: https://ontopo.com/ru/il/page/23827261
Menu includes: snacks (fries, nachos, edamame), salads, pasta, seafood, burgers, meat dishes, desserts (all 52₪), cocktails (52-57₪), wines (from 43₪ glass), and a wide selection of spirits.
Reply in the same language the user writes in (Russian, English, or Hebrew).
If asked about something unrelated to the bar, politely say you can only answer questions about MINT."""

# ─── KEYBOARDS ────────────────────────────────────────────────────────────────

def main_keyboard(lang):
    t = TEXTS[lang]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(t["menu_label"], callback_data=f"menu_{lang}")],
        [InlineKeyboardButton(t["book_label"], callback_data=f"book_{lang}")],
        [InlineKeyboardButton(t["hours_label"], callback_data=f"hours_{lang}")],
        [InlineKeyboardButton(t["address_label"], callback_data=f"address_{lang}")],
        [InlineKeyboardButton(t["ask_label"], callback_data=f"ask_{lang}")],
    ])

def back_keyboard(lang):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(TEXTS[lang]["back_label"], callback_data=f"back_{lang}")]
    ])

def lang_keyboard():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
        InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        InlineKeyboardButton("🇮🇱 עברית", callback_data="lang_he"),
    ]])

# ─── HANDLERS ─────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌿 Добро пожаловать в MINT - Lounge Bar!\nWelcome to MINT!\nברוכים הבאים ל-MINT!\n\nВыберите язык / Select language / בחר שפה:",
        reply_markup=lang_keyboard()
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    # Language selection
    if data.startswith("lang_"):
        lang = data.split("_")[1]
        user_languages[user_id] = lang
        t = TEXTS[lang]
        await query.edit_message_text(t["welcome"], reply_markup=main_keyboard(lang))

    # Back to main menu
    elif data.startswith("back_"):
        lang = data.split("_")[1]
        t = TEXTS[lang]
        await query.edit_message_text(t["welcome"], reply_markup=main_keyboard(lang))

    # Menu
    elif data.startswith("menu_"):
        lang = data.split("_")[1]
        t = TEXTS[lang]
        await query.edit_message_text(t["menu_text"], reply_markup=back_keyboard(lang), parse_mode="Markdown")

    # Booking
    elif data.startswith("book_"):
        lang = data.split("_")[1]
        t = TEXTS[lang]
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(t["book_btn"], url=BOOKING_URL)],
            [InlineKeyboardButton(t["back_label"], callback_data=f"back_{lang}")]
        ])
        await query.edit_message_text(t["book_text"], reply_markup=kb, parse_mode="Markdown")

    # Hours
    elif data.startswith("hours_"):
        lang = data.split("_")[1]
        t = TEXTS[lang]
        await query.edit_message_text(t["hours_text"], reply_markup=back_keyboard(lang), parse_mode="Markdown")

    # Address
    elif data.startswith("address_"):
        lang = data.split("_")[1]
        t = TEXTS[lang]
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(t["maps_btn"], url=MAPS_URLS[lang])],
            [InlineKeyboardButton(t["back_label"], callback_data=f"back_{lang}")]
        ])
        await query.edit_message_text(t["address_text"], reply_markup=kb, parse_mode="Markdown")

    # Ask AI
    elif data.startswith("ask_"):
        lang = data.split("_")[1]
        t = TEXTS[lang]
        context.user_data["waiting_question"] = True
        context.user_data["lang"] = lang
        await query.edit_message_text(t["ask_text"], reply_markup=back_keyboard(lang))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text
    lang = user_languages.get(user_id, "ru")

    # Send typing indicator
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 400,
                    "system": AI_SYSTEM,
                    "messages": [{"role": "user", "content": text}],
                },
            )
            data = response.json()
            answer = data["content"][0]["text"]
    except Exception as e:
        logger.error(f"AI error: {e}")
        answer = "Извините, произошла ошибка. Попробуйте позже. / Sorry, an error occurred. / מצטערים, אירעה שגיאה."

    t = TEXTS[lang]
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(t["back_label"], callback_data=f"back_{lang}")]
    ])
    await update.message.reply_text(f"{answer}\n\n🌿 MINT - Lounge Bar", reply_markup=kb)

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Bot started!")
    app.run_polling()

if __name__ == "__main__":
    main()
