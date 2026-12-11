import os
import telebot
from flask import Flask, request, abort

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# --- CONFIGURACIÓN AUTOMÁTICA DEL WEBHOOK ---
@app.before_request
def set_webhook_on_startup():
    # Esto se ejecuta una sola vez, al arrancar el servidor
    if not hasattr(app, 'webhook_set'):
        host_url = os.getenv('RENDER_EXTERNAL_URL')
        if host_url:
            webhook_url = f"{host_url}/webhook"
            bot.remove_webhook()
            bot.set_webhook(url=webhook_url)
            app.webhook_set = True

# --- TU LÓGICA DE LIBROS (MANTÉN LA QUE YA TENÍAS) ---
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    # AQUÍ PEGA TU CÓDIGO DE DETECTAR Y BORRAR LIBROS REPETIDOS
    pass 

# --- RUTAS DEL SERVIDOR ---
@app.route('/webhook', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        abort(403)

@app.route('/', methods=['GET'])
def health():
    return "Bot funcionando y Webhook configurado automáticamente", 200
