import os
import telebot
from flask import Flask, request, abort

# 1. Configuración inicial
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# 2. Configurar el Webhook automáticamente al arrancar
# Render usa gunicorn, así que esto se ejecuta al iniciar el servidor
with app.app_context():
    host_url = os.getenv('RENDER_EXTERNAL_URL')
    if host_url:
        webhook_url = f"{host_url}/webhook"
        bot.remove_webhook()
        bot.set_webhook(url=webhook_url)
        print(f"Webhook configurado en: {webhook_url}")

# 3. TU LÓGICA DE LIBROS
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    # AQUÍ DEBES PEGAR TU CÓDIGO DE DETECTAR Y BORRAR LIBROS
    # (La lógica que ya tenías programada)
    pass 

# 4. La ruta que recibe los mensajes de Telegram
@app.route('/webhook', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        abort(403)

# 5. Página de salud (para que Render sepa que está vivo)
@app.route('/', methods=['GET'])
def health():
    return "Bot funcionando correctamente", 200
