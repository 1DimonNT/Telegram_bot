import requests
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

print(f"Token: {TOKEN[:10]}...")
print(f"Chat ID: {CHAT_ID}")

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
data = {
    "chat_id": CHAT_ID,
    "text": "✅ Тест уведомления! Бот работает!"
}

try:
    response = requests.post(url, data=data, timeout=10)
    print(response.json())
except Exception as e:
    print(f"Ошибка: {e}")