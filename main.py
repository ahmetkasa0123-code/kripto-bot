from fastapi import FastAPI, Request
import os, logging, requests

# — Logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# — Telegram Ayarları
# Güvenlik notu: Tokenları kod içinde tutmak yerine environment variable kullanmak daha güvenlidir.
BOT_TOKEN   = "8154127903:AAG33RAXtVyZlfq3TCN-_YIzG-LqgiHidAI"
CHAT_ID_1   = os.getenv('CHAT_ID', '-4732057884') # Varsayılan Kanal/Grup
CHAT_ID_2   = "-1003340445813"                     # "Kripto sinyal |izmir" Grubu

app = FastAPI()

def send_telegram_message(token: str, chat_id: str, text: str):
    """Telegram'a mesaj gönderir"""
    if not chat_id:
        logger.warning("Chat ID tanımlı değil, mesaj gönderilemedi.")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    try:
        resp = requests.post(url, data=payload)
        if resp.status_code == 200:
            logger.info(f"Mesaj Telegram'a ({chat_id}) iletildi.")
        else:
            logger.error(f"Telegram hatası ({resp.status_code}): {resp.text}")
    except Exception as e:
        logger.error(f"Telegram gönderim hatası: {e}")

async def extract_message(request: Request):
    try:
        # Önce JSON deniyoruz
        body_json = await request.json()
        return body_json.get('text') or body_json.get('message') or str(body_json)
    except Exception:
        # JSON değilse, raw body (text) olarak alıyoruz
        body_bytes = await request.body()
        return body_bytes.decode('utf-8')

@app.post("/webhook")
async def webhook_1(request: Request):
    """
    1. Kanal/Grup için Webhook Endpoint
    URL: /webhook
    """
    msg_text = await extract_message(request)
    if not msg_text:
        msg_text = "⚠️ Boş sinyal alındı (Empty Payload)"

    logger.info(f"[Webhook 1] Sinyal: {msg_text}")
    send_telegram_message(BOT_TOKEN, CHAT_ID_1, msg_text)
    return {"status": "success", "target": "channel_1"}

@app.post("/webhook_group")
async def webhook_2(request: Request):
    """
    2. Grup için Webhook Endpoint
    URL: /webhook_group
    """
    msg_text = await extract_message(request)
    if not msg_text:
        msg_text = "⚠️ Boş sinyal alındı (Empty Payload)"

    logger.info(f"[Webhook 2] Sinyal: {msg_text}")
    
    # Eğer CHAT_ID_2 tanımlı değilse uyarı verir
    if not CHAT_ID_2:
        logger.warning("UYARI: CHAT_ID_2 tanımlı değil! Lütfen koddaki veya .env dosyasındaki CHAT_ID_2 değerini doldurun.")
        return {"status": "error", "message": "CHAT_ID_2 not configured"}

    send_telegram_message(BOT_TOKEN, CHAT_ID_2, msg_text)
    return {"status": "success", "target": "channel_2"}

@app.get("/")
def root():
    return {
        "message": "TradingView Webhook Server Running...",
        "endpoints": [
            "/webhook (Sends to CHAT_ID)",
            "/webhook_group (Sends to CHAT_ID_2)"
        ]
    }

if __name__ == "__main__":
    import uvicorn
    # 0.0.0.0 ile dış dünyaya açık, port 8080
    uvicorn.run(app, host="0.0.0.0", port=8080)
