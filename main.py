import telebot
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

# Configuración del Bot
BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)

# Memoria para guardar los archivos
seen_files = {}

# Función para detectar archivos duplicados
@bot.message_handler(content_types=['document'])
def handle_document(message):
    chat_id = message.chat.id
    if chat_id not in seen_files:
        seen_files[chat_id] = {}

    file_unique_id = message.document.file_unique_id

    if file_unique_id in seen_files[chat_id]:
        try:
            bot.delete_message(chat_id, message.message_id)
            bot.send_message(chat_id, f"⚠️ Oye {message.from_user.first_name}, este libro ya estaba en el grupo. Lo he borrado para no repetir.", reply_to_message_id=seen_files[chat_id][file_unique_id])
        except Exception as e:
            print(f"No se pudo borrar: {e}")
    else:
        seen_files[chat_id][file_unique_id] = message.message_id

# Función para mantener viva la página web falsa en Render
def keep_alive():
    server = HTTPServer(('0.0.0.0', 8080), BaseHTTPRequestHandler)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()

# Encendemos el servidor web falso y luego el bot
keep_alive()

print("Bot encendido y vigilando...")
bot.infinity_polling()
