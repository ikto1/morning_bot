import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID"))
THREAD_ID = int(os.getenv("THREAD_ID", 0))
CITY = os.getenv("CITY", "Chelyabinsk")

TIMEZONE = "Asia/Yekaterinburg"
