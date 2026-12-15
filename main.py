import os
import telebot
from flask import Flask, request, abort

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# Estado del bot: True = activo (borra), False = dormido (no borra)
bot_activo = False

# Lista de libros vistos (se mantiene en memoria mientras el servidor esté despierto)
libros_vistos = set()

host_url = os.getenv('RENDER_EXTERNAL_URL')
if host_url:
    webhook_url = f"{host_url}/webhook"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)

# --- COMANDOS EN EL CHAT PRIVADO CON EL BOT ---
@bot.message_handler(commands=['borrar'])
def activar_bot(message):
    global bot_activo
    # Solo permitir en chat privado (no en grupos)
    if message.chat.type == 'private':
        bot_activo = True
        bot.send_message(message.chat.id, "✅ Bot ACTIVADO. Ahora borrará libros repetidos en el grupo.")

@bot.message_handler(commands=['dormir'])
def dormir_bot(message):
    global bot_activo
    if message.chat.type == 'private':
        bot_activo = False
        bot.send_message(message.chat.id, "😴 Bot DORMIDO. No borrará nada hasta que envíes /borrar.")

# --- MANEJO DE ARCHIVOS EN EL GRUPO ---
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    try:
        doc = message.document
        nombre = doc.file_name or "sin_nombre"
        tamano = doc.file_size or 0
        mime = doc.mime_type or "desconocido"
        uid = doc.file_unique_id or "sin_uid"

        # Huella única: cambia si cambia formato, tamaño o ID único
        huella = f"{uid}|{nombre}|{tamano}|{mime}"

        chat_id = message.chat.id
        message_id = message.message_id

        # Si el bot está dormido, solo guarda la huella, no borra nada
        if not bot_activo:
            libros_vistos.add(huella)
            print(f"[DORMIDO] Libro registrado sin borrar: {nombre}")
            return

        # Si está activo, revisa si ya existe
        if huella in libros_vistos:
            bot.delete_message(chat_id, message_id)
            print(f"[ACTIVO] Libro repetido borrado: {nombre}")
        else:
            libros_vistos.add(huella)
            print(f"[ACTIVO] Libro nuevo guardado: {nombre}")

    except Exception as e:
        print(f"Error en manejar_documentos: {e}")

# --- WEBHOOK Y SALUD ---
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
