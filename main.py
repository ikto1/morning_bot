import telebot, time, threading, pytz, requests, random
from datetime import datetime
import os
from dotenv import load_dotenv
from telebot import types

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID"))
THREAD_ID = int(os.getenv("THREAD_ID", 8))

bot = telebot.TeleBot(TOKEN)
tz = pytz.timezone('Asia/Yekaterinburg')

db = {
    "rep": {}, "xp": {}, "nicks": {}, "sex": {}, "bank": {}, 
    "farm_time": {}, "harem": {}, "marry": {}, 
    "energy": {}, "inv": {}, "kids": {}, "clown": {"id": None, "date": None}
}
active_users = {}
RANKS = ["Новичок", "Постоянный", "Местный", "Авторитет", "Олигарх", "Бог Чатa"]

ITEMS = {
    "кольцо": {"price": 1000, "desc": "Нужно для брака"},
    "маска": {"price": 500, "desc": "+20% к шансу грабежа"},
    "виагра": {"price": 300, "desc": "Восстанавливает 100% энергии"}
}

JOKES = ["— Дорогой, я вчера видела твою секретаршу...", "На приеме у сексопатолога...", "Программист и девушка..."]
last_joke = None

def get_unique_joke():
    global last_joke
    available = [j for j in JOKES if j != last_joke]
    joke = random.choice(available)
    last_joke = joke
    return joke

RP_ALL = {
    "обнять": "🫂 {u1} обнял {u2}", "кусь": "🦷 {u1} укусил {u2}", "поцеловать": "💋 {u1} поцеловал {u2}",
    "трахнуть": "🔞 {u1} оттрахал {u2}", "куни": "🍭 {u1} сделал куни {u2}", "порка": "🧨 {u1} выпорол {u2}",
    "фистинг": "👊 {u1} устроил fisting {u2}", "грудь": "🍒 {u1} помял грудь {u2}", "тык": "👉 {u1} тыкнул {u2}",
    "шлепнуть": "🍑 {u1} шлепнул {u2}", "отсосать": "👄 {u1} отсосал(а) у {u2}", "на колени": "🧎 {u1} поставил {u2} на колени",
    "засос": "🍓 {u1} поставил засос {u2}", "связать": "⛓ {u1} связал {u2}", "лизнуть": "👅 {u1} лизнул {u2}"
}

def get_d(uid, key, default=0):
    if uid not in db[key]: db[key][uid] = default
    return db[key][uid]

def get_name(uid, name): return db["nicks"].get(uid, name)

def get_weather():
    try:
        r = requests.get("https://api.open-meteo.com/v1/forecast?latitude=55.15&longitude=61.43&current_weather=true", timeout=5).json()
        return f"🌡 В Челябинске {r['current_weather']['temperature']}°C"
    except: return "⚠️ Погода недоступна"

def spend_energy(uid, amount=20):
    current = get_d(uid, "energy", 100)
    if current < amount: return False
    db["energy"][uid] = current - amount
    return True

@bot.message_handler(func=lambda m: True)
def text_h(message):
    if not message.text: return
    uid, uname, text = message.from_user.id, message.from_user.first_name, message.text.lower().strip()
    active_users[uid] = uname
    db["xp"][uid] = get_d(uid, "xp") + 1
    db["energy"][uid] = min(100, get_d(uid, "energy", 100) + 1)

    if text in ["меню", "/menu", "start", "/start"]:
        m = types.InlineKeyboardMarkup(row_width=2)
        m.add(
            types.InlineKeyboardButton("👤 Профиль", callback_data="p"),
            types.InlineKeyboardButton("🚜 Ферма", callback_data="f"),
            types.InlineKeyboardButton("🔞 РП Команды", callback_data="m_rp"),
            types.InlineKeyboardButton("🎰 Игры", callback_data="m_games"),
            types.InlineKeyboardButton("🛒 Магазин", callback_data="m_shop"),
            types.InlineKeyboardButton("❤️ Семья", callback_data="m_family"),
            types.InlineKeyboardButton("🌦 Погода", callback_data="w")
        )
        bot.send_message(message.chat.id, "♂ **ГАЧИ МЕНЮ** ♂\n╼╼╼╼╼╼╼╼╼╼╼╼╼╼╼╼\n🔹 **Ник:** " + get_name(uid, uname) + "\n🔹 **Ранг:** " + RANKS[min(get_d(uid, "xp")//50, 5)], reply_markup=m, parse_mode="Markdown", message_thread_id=THREAD_ID)
        return

    if text == "магазин":
        txt = "🛒 **МАГАЗИН:**\n"
        for k, v in ITEMS.items(): txt += f"• {k} - {v['price']}💎\n"
        bot.send_message(message.chat.id, txt, message_thread_id=THREAD_ID)
        return

    if text.startswith("купить "):
        item = text.replace("купить ", "").strip()
        if item in ITEMS and get_d(uid, "rep") >= ITEMS[item]["price"]:
            db["rep"][uid] -= ITEMS[item]["price"]
            if item == "виагра": db["energy"][uid] = 100
            else: 
                inv = get_d(uid, "inv", [])
                inv.append(item); db["inv"][uid] = inv
            bot.reply_to(message, f"✅ Куплено: {item}")
        return

    if text == "колесо":
        res = random.choice(["+200💎", "-100💎", "ЛОХ", "Ничего"])
        if "+" in res: db["rep"][uid] = get_d(uid, "rep", 100) + 200
        bot.reply_to(message, f"🎡 Результат: {res}")
        return

    if text == "казино":
        if get_d(uid, "rep") < 50: return bot.reply_to(message, "Нужно 50💎")
        db["rep"][uid] -= 50
        res = [random.choice(["🍒", "💎", "7️⃣"]) for _ in range(3)]
        bot.reply_to(message, f"🎰 | {' | '.join(res)} |" + ("\n🎉 +500💎!" if len(set(res))==1 else ""))
        if len(set(res)) == 1: db["rep"][uid] += 500
        return

    if message.reply_to_message:
        target = message.reply_to_message.from_user
        t_id, t_name = target.id, get_name(target.id, target.first_name)
        u_name = get_name(uid, uname)
        if text == "брак":
            if "кольцо" not in get_d(uid, "inv", []): return bot.reply_to(message, "Нужно кольцо!")
            m = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("💍 Да", callback_data=f"ma_{uid}_{t_id}"), types.InlineKeyboardButton("❌ Нет", callback_data="ma_no"))
            bot.send_message(message.chat.id, f"💖 {t_name}, {u_name} предлагает брак!", reply_markup=m, message_thread_id=THREAD_ID)
        if text == "грабить":
            if not spend_energy(uid, 35): return bot.reply_to(message, "Нет сил!")
            if random.random() < (0.6 if "маска" in get_d(uid, "inv", []) else 0.35):
                loot = random.randint(50, 250); db["rep"][t_id] -= loot; db["rep"][uid] += loot
                bot.reply_to(message, f"🔫 Украл {loot}💎")
            else: bot.reply_to(message, "👮 Попался!")
        if text in RP_ALL:
            if spend_energy(uid, 15): bot.send_message(message.chat.id, RP_ALL[text].format(u1=u_name, u2=t_name), message_thread_id=THREAD_ID)

    if text in ["gay", "/gay"]:
        target = active_users.get(random.choice(list(active_users.keys())), "Кто-то")
        bot.reply_to(message, f"🏳️‍🌈 Гей дня: {target}")
    if text == "анекдот": bot.send_message(message.chat.id, f"📢 {get_unique_joke()}", message_thread_id=THREAD_ID)
    if text == "погода": bot.send_message(message.chat.id, get_weather(), message_thread_id=THREAD_ID)
    if text == "профиль":
        bot.send_message(message.chat.id, f"👤 **{get_name(uid, uname)}**\n💎 Репа: {get_d(uid, 'rep', 100)}\n⚡️ Энергия: {get_d(uid, 'energy', 100)}%", parse_mode="Markdown", message_thread_id=THREAD_ID)

@bot.callback_query_handler(func=lambda call: True)
def cb(call):
    uid, chat_id = call.from_user.id, call.message.chat.id
    if call.data == "p": bot.send_message(chat_id, f"👤 Репа: {get_d(uid, 'rep', 100)} | Энергия: {get_d(uid, 'energy', 100)}%", message_thread_id=THREAD_ID)
    elif call.data == "f":
        now = time.time()
        if now - get_d(uid, "farm_time") < 3600: bot.answer_callback_query(call.id, "🚜 Растет!", show_alert=True)
        else:
            g = random.randint(60, 180); db["rep"][uid] = get_d(uid, "rep", 100) + g; db["farm_time"][uid] = now
            bot.answer_callback_query(call.id, f"🚜 +{g}💎!", show_alert=True)
    elif call.data == "m_rp": bot.send_message(chat_id, "🔞 **РП:** трахнуть, куни, порка, фистинг, грудь, засос, отсосать, на колени, связать, обнять, кусь", message_thread_id=THREAD_ID)
    elif call.data == "m_games": bot.send_message(chat_id, "🎰 **ИГРЫ:** колесо, казино, грабить, вызвать [ставка]", message_thread_id=THREAD_ID)
    elif call.data == "m_shop": bot.send_message(chat_id, "🛒 **МАГАЗИН:** кольцо, маска, виагра (пиши 'купить [вещь]')", message_thread_id=THREAD_ID)
    elif call.data == "m_family": bot.send_message(chat_id, "❤️ **СЕМЬЯ:** брак, завести ребенка, в гарем", message_thread_id=THREAD_ID)
    elif call.data == "w": bot.answer_callback_query(call.id, get_weather(), show_alert=True)
    elif call.data.startswith("ma_"):
        if "no" not in call.data:
            _, u1, u2 = call.data.split("_")
            if int(u2) == uid: db["marry"][int(u1)] = int(u2); db["marry"][int(u2)] = int(u1); bot.edit_message_text("❤️ Вы в браке!", chat_id, call.message.message_id)
    bot.answer_callback_query(call.id)

def auto_tasks():
    while True:
        try:
            if datetime.now(tz).minute == 0:
                bot.send_message(GROUP_ID, f"📢 **АНЕКДОТ ЧАСА:**\n\n{get_unique_joke()}", message_thread_id=THREAD_ID)
                time.sleep(61)
            time.sleep(30)
        except: time.sleep(10)

threading.Thread(target=auto_tasks, daemon=True).start()
bot.infinity_polling()
