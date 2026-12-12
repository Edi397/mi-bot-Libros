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

# 3. LÓGICA DE LIBROS Y BORRADO
@bot.message_handler(content_types=['document'])
def manejar_documentos(message):
    try:
        # 1. Obtenemos los datos del archivo
        file_name = message.document.file_name
        chat_id = message.chat.id
        message_id = message.message_id

        print(f"Libro recibido: {file_name}")

        # 2. LÓGICA DE COMPARACIÓN (Aquí debes poner cómo detectas el repetido)
        # ---------------------------------------------------------
        # EJEMPLO: Si tienes una lista de libros, aquí buscarías si ya está.
        # Si usas una base de datos, aquí harías la consulta.
        
        # Por ahora, para probar que el bot SÍ puede borrar, 
        # vamos a hacer que borre cualquier archivo que se llame igual.
        # (Más adelante ajustamos tu lógica real).
        
        es_repetido = False 
        # AQUÍ VA TU CÓDIGO REAL DE BASE DE DATOS (ej: es_repetido = consultar_db(file_name))
        
        # ---------------------------------------------------------

        if es_repetido:
            # Si el libro ya está, lo borra
            bot.delete_message(chat_id, message_id)
            print(f"¡Libro repetido borrado!: {file_name}")
            
            # Opcional: enviar mensaje de aviso (se borra solo en 10 segundos)
            msg = bot.send_message(chat_id, f"⚠️ El libro '{file_name}' ya estaba en el grupo. Eliminado.")
            # (Si quieres que el aviso se borre solo, requeriría otra función, por ahora déjalo así).
        else:
            # Si no está repetido, lo guardas en tu base de datos
            # guardar_en_db(file_name)
            print(f"Libro nuevo: {file_name}")
            
    except Exception as e:
        print(f"Error en el bot: {e}")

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
