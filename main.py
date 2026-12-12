import os
import telebot
from flask import Flask, request, abort

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# Aquí guardaremos los IDs únicos de los archivos
libros_vistos = set()

host_url = os.getenv('RENDER_EXTERNAL_URL')
if host_url:
    webhook_url = f"{host_url}/webhook"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)

@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    try:
        # Usamos el file_unique_id (el código único del archivo en Telegram)
        file_id = message.document.file_unique_id
        nombre_libro = message.document.file_name
        chat_id = message.chat.id
        message_id = message.message_id

        if file_id in libros_vistos:
            # Si el ID ya está en la lista, es un duplicado exacto
            bot.delete_message(chat_id, message_id)
            print(f"Libro repetido borrado: {nombre_libro}")
        else:
            # Si el ID es nuevo, lo guarda en la lista
            libros_vistos.add(file_id)
            print(f"Libro nuevo guardado: {nombre_libro}")

    except Exception as e:
        print(f"Error: {e}")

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
