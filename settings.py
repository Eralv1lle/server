from dotenv import load_dotenv
from os import getenv

load_dotenv()

BOT_TOKEN = getenv("BOT_TOKEN")
CHAT_IDS = [1999317423]
smtp_server = getenv('SMTP_SERVER', 'smtp.gmail.com')
smtp_port = int(getenv('SMTP_PORT', 587))
smtp_username = getenv('SMTP_USERNAME')
smtp_password = getenv('SMTP_PASSWORD')