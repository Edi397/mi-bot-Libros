import telebot
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)

seen_files = {}

# Esto detecta cualquier cosa que no sea texto (documentos, fotos, videos, etc.)
@bot.message_handler(content_types=['document', 'video', 'audio', 'photo', 'voice'])
def handle_document(message):
    chat_id = message.chat.id
    if chat_id not in seen_files:
        seen_files[chat_id] = {}

    # Intenta obtener el ID del archivo dependiendo de lo que sea
    file_unique_id = None
    if message.document:
        file_unique_id = message.document.file_unique_id
    elif message.video:
        file_unique_id = message.video.file_unique_id
    elif message.audio:
        file_unique_id = message.audio.file_unique_id
    elif message.photo:
        file_unique_id = message.photo[-1].file_unique_id # La foto más grande
    elif message.voice:
        file_unique_id = message.voice.file_unique_id

    if file_unique_id in seen_files[chat_id]:
        try:
            bot.delete_message(chat_id, message.message_id)
            bot.send_message(chat_id, f"⚠️ Oye {message.from_user.first_name}, este archivo ya estaba en el grupo. Lo he borrado para no repetir.", reply_to_message_id=seen_files[chat_id][file_unique_id])
        except Exception as e:
            print(f"No se pudo borrar: {e}")
    else:
        seen_files[chat_id][file_unique_id] = message.message_id

def keep_alive():
    server = HTTPServer(('0.0.0.0', 8080), BaseHTTPRequestHandler)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()

keep_alive()

print("Bot encendido y vigilando archivos...")
bot.infinity_polling()
