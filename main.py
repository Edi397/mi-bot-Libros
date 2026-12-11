import os
import telebot
from flask import Flask, request, abort

# 1. Aquí va tu token. En Render lo configuraremos como variable de entorno.
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# 2. AQUÍ VA TU LÓGICA DE LIBROS
# (Aquí debes pegar la función que ya tenías programada para detectar y borrar libros repetidos)
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    # Tu código para guardar el archivo y borrar si está repetido va aquí.
    # No lo borres, solo asegúrate de que esté dentro de esta función.
    pass 

# 3. La "puerta" por donde Telegram enviará los mensajes
@app.route('/webhook', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        abort(403)

# 4. Una página de prueba para saber si el servidor está vivo
@app.route('/')
def health():
    return "Bot funcionando", 200

# 5. La "orden" que le da la dirección a Telegram
@app.route('/set_webhook')
def set_webhook():
    host_url = os.getenv('RENDER_EXTERNAL_URL')
    if host_url:
        webhook_url = f"{host_url}/webhook"
        bot.remove_webhook()
        success = bot.set_webhook(url=webhook_url)
        if success:
            return f"Webhook configurado exitosamente en: {webhook_url}", 200
    return "Error", 500
