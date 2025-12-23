import telebot, random, time
from config import TOKEN, GROUP_ID, THREAD_ID
from texts import morning_greetings, night_greetings, ERROR_MESSAGES
from utils import logger, get_weather_data, load_from_file, MemeCache

bot = telebot.TeleBot(TOKEN)
all_memes = load_from_file("data/memes.txt", ["https://base64.guru/assets/images/logo.png"])
jokes = load_from_file("data/jokes.txt", ["Шутка по умолчанию"])
meme_cache = MemeCache()

def send_morning():
    text, icon = get_weather_data()
    msg = f"{random.choice(morning_greetings)}\n\n{text}\n\n{random.choice(jokes)}"
    if icon:
        bot.send_photo(GROUP_ID, icon, caption=msg, message_thread_id=THREAD_ID)
    else:
        bot.send_message(GROUP_ID, msg, message_thread_id=THREAD_ID)

def send_night():
    text, _ = get_weather_data()
    msg = f"{random.choice(night_greetings)}\n\n{text}"
    bot.send_message(GROUP_ID, msg, message_thread_id=THREAD_ID)

@bot.message_handler(commands=['test'])
def test(m):
    bot.reply_to(m, "✅ Бот в норме!")
