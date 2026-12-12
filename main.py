import os
import telebot
from flask import Flask, request, abort

# 1. Cargar el token
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

if not TOKEN:
    print("ERROR CRÍTICO: No se encontró el TELEGRAM_BOT_TOKEN en las variables de entorno.")
    exit(1)

bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

# 2. Configurar el Webhook (Usando la URL que Render asigna)
host_url = os.getenv('RENDER_EXTERNAL_URL')
if host_url:
    webhook_url = f"{host_url}/webhook"
    bot.remove_webhook()
    bot.set_webhook(url=webhook_url)
    print(f"WEBHOOK CONFIGURADO CORRECTAMENTE EN: {webhook_url}")

# 3. TU LÓGICA DE LIBROS
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    # AQUÍ PEGA TU CÓDIGO DE DETECTAR Y BORRAR LIBROS
    # Si no tienes código aquí, el bot recibirá los libros pero no hará nada.
    print("Libro recibido:", message.document.file_name)
    pass 

# 4. Recibir mensajes de Telegram
@app.route('/webhook', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return '', 200
    else:
        abort(403)

# 5. Ruta para que Render detecte que el servidor está vivo
@app.route('/', methods=['GET'])
def health():
    return "Bot funcionando correctamente", 200

# 6. Arrancar la app (Aunque Render usa Gunicorn, esto ayuda en pruebas locales)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))
