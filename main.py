import os
import threading
import telebot
from flask import Flask, request, abort

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# Huella completa: file_unique_id + nombre + tamaño + mime_type
huellas_vistas = set()

# Candado para procesar un archivo a la vez y no mezclar ráfagas
lock = threading.Lock()

host_url = os.getenv('RENDER_EXTERNAL_URL')
if host_url:
    webhook_url = f"{host_url}/webhook"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)

@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    try:
        doc = message.document
        nombre = doc.file_name or "sin_nombre"
        tamano = doc.file_size or 0
        mime = doc.mime_type or "desconocido"
        uid = doc.file_unique_id or "sin_uid"

        # Huella completa: si cambia extensión, MIME, tamaño o uid, es otro archivo
        huella = f"{uid}|{nombre}|{tamano}|{mime}"

        chat_id = message.chat.id
        message_id = message.message_id

        with lock:
            if huella in huellas_vistas:
                bot.delete_message(chat_id, message_id)
                print(f"BORRADO duplicado exacto: {nombre} ({mime}, {tamano} bytes)")
            else:
                huellas_vistas.add(huella)
                print(f"GUARDADO nuevo: {nombre} ({mime}, {tamano} bytes)")

    except Exception as e:
        print(f"Error en manejar_documentos: {e}")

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
    return "Bot funcionando", 200
