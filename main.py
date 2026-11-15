import telebot
import os

BOT_TOKEN = os.environ.get('BOT_TOKEN')
bot = telebot.TeleBot(BOT_TOKEN)

seen_files = {}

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

print("Bot encendido y vigilando...")
bot.infinity_polling()
