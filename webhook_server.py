import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')
CHAT_ID = os.getenv('CHAT_ID')
TELEGRAM_API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

def send_telegram_message(message):
    """Sends a message to the configured Telegram chat."""
    if not BOT_TOKEN or not CHAT_ID:
        print("Error: BOT_TOKEN or CHAT_ID not found in environment variables.")
        return False

    payload = {
        'chat_id': CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown' 
    }
    
    try:
        response = requests.post(TELEGRAM_API_URL, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"Failed to send message: {e}")
        return False

@app.route('/webhook', methods=['POST'])
def webhook():
    """Endpoint to receive signals from TradingView."""
    print("----- New Request Received -----")
    print(f"Headers: {request.headers}")
    print(f"Raw Data: {request.get_data(as_text=True)}")

    message = None

    # 1. Try JSON
    if request.is_json:
        data = request.get_json()
        message = data.get('text') or data.get('message')
    
    # 2. If no JSON or empty message, use raw text
    if not message:
        # Get raw data as string
        message = request.get_data(as_text=True)

    # 3. If still empty, default message
    if not message:
        message = "Signal received (Empty Body)"

    print(f"Extracted Message: {message}")

    success = send_telegram_message(message)

    if success:
        return "Message sent", 200
    else:
        return "Failed to send", 500

@app.route('/', methods=['GET'])
def index():
    """Health check endpoint."""
    return "TradingView Webhook Server is Running!"

if __name__ == '__main__':
    # Running on 0.0.0.0 to be accessible, port 5001
    app.run(host='0.0.0.0', port=5001)
