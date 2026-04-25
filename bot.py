import re
import json
import requests
import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

# ========== FLASK FOR RENDER ==========
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "Bot is running!", 200

def run_flask():
    port = int(os.environ.get('PORT', 10000))
    flask_app.run(host='0.0.0.0', port=port, debug=False)

# ========== BOT CONFIG ==========
BOT_TOKEN = "8771071391:AAEfXgfjjxukETaPPVlhf3UYXwIO-0ZO1kc"
API_URL = "https://api.vectorxo.online/lookup"
API_KEY = "vectorxo"
DEV = "@venom_xhere"

class AadharFinderBot:
    async def fetch_aadhar_data(self, mobile):
        try:
            params = {"key": API_KEY, "mobile": mobile}
            resp = requests.get(API_URL, params=params, timeout=12)
            
            if resp.status_code == 200:
                data = resp.json()
                if data and isinstance(data, list) and len(data) > 0:
                    d = data[0]
                    return {
                        "mobile": d.get('mobile', mobile),
                        "name": d.get('name', 'N/A'),
                        "alternate": d.get('alt', 'N/A'),
                        "address": d.get('address', 'N/A'),
                        "aadhaar": d.get('id', 'N/A'),
                        "circle": d.get('circle', 'N/A'),
                        "email": d.get('email', 'N/A')
                    }
            return None
        except:
            return None

finder = AadharFinderBot()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🔍 NUMBER INFO BOT\n\n"
        f"Send /num 9896489638\n\n"
        f"👨‍💻 {DEV}",
        parse_mode=ParseMode.MARKDOWN
    )

async def num(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /num 9896489638")
        return
    
    mobile = context.args[0]
    if not mobile.isdigit() or len(mobile) != 10:
        await update.message.reply_text("Send 10-digit number only")
        return
    
    loading = await update.message.reply_text("🔍 Fetching details...")
    
    data = await finder.fetch_aadhar_data(mobile)
    
    if not data:
        await loading.edit_text(f"❌ No details found for {mobile}")
        return
    
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    await loading.delete()
    await update.message.reply_text(f"```json\n{json_str}\n```\n\n👨‍💻 {DEV}", parse_mode=ParseMode.MARKDOWN)

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return  # CHUP rahega

def main():
    # Start Flask thread
    threading.Thread(target=run_flask, daemon=True).start()
    
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("num", num))
    app.add_handler(MessageHandler(filters.COMMAND, unknown))
    
    print("🔥 BOT STARTED!")
    app.run_polling()

if __name__ == '__main__':
    main()