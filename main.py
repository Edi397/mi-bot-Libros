import os
import telebot
from flask import Flask, request, abort

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# Guardaremos una "huella" única: nombre + tamaño
libros_vistos = set()

host_url = os.getenv('RENDER_EXTERNAL_URL')
if host_url:
    webhook_url = f"{host_url}/webhook"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)

@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    try:
        nombre_libro = message.document.file_name
        tamano = message.document.file_size

        # Creamos la huella única combinando nombre y tamaño
        huella = f"{nombre_libro}_{tamano}"

        chat_id = message.chat.id
        message_id = message.message_id

        if huella in libros_vistos:
            # Si la huella ya existe, es exactamente el mismo archivo
            bot.delete_message(chat_id, message_id)
            print(f"Libro repetido borrado: {nombre_libro}")
        else:
            # Si es nuevo, lo guarda
            libros_vistos.add(huella)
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
