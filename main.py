import os
import telebot
import sqlite3
from flask import Flask, request, abort

# 1. Configuración
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# 2. Base de datos (Crea un archivo para recordar los libros)
def init_db():
    conn = sqlite3.connect('libros.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS libros (nombre TEXT UNIQUE)''')
    conn.commit()
    conn.close()

init_db()

# 3. Webhook
host_url = os.getenv('RENDER_EXTERNAL_URL')
if host_url:
    webhook_url = f"{host_url}/webhook"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)

# 4. Lógica: Recibir libro, revisar si existe, borrar si es repetido
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    try:
        nombre_libro = message.document.file_name
        chat_id = message.chat.id
        message_id = message.message_id

        conn = sqlite3.connect('libros.db')
        cursor = conn.cursor()

        try:
            # Intenta guardar el nombre del libro
            cursor.execute("INSERT INTO libros (nombre) VALUES (?)", (nombre_libro,))
            conn.commit()
            print(f"Libro nuevo guardado: {nombre_libro}")
            
        except sqlite3.IntegrityError:
            # Si el nombre ya estaba en la base de datos, se borra
            bot.delete_message(chat_id, message_id)
            print(f"Libro repetido borrado: {nombre_libro}")
            
        finally:
            conn.close()

    except Exception as e:
        print(f"Error: {e}")

# 5. Rutas del servidor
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
