# app.py (Versión Limpia)
from flask import Flask
from flask_cors import CORS
import config

# --- IMPORTAR LOS BLUEPRINTS ---
from routes.main_routes import main_bp
from routes.admin_routes import admin_bp
from routes.chatbot_routes import chatbot_bp

# --- CONFIGURACIÓN DE LA APLICACIÓN ---
app = Flask(__name__)
CORS(app)
app.secret_key = config.APP_SECRET_KEY # Deberías mover tu secret_key a config.py

# --- REGISTRAR LOS BLUEPRINTS ---
app.register_blueprint(main_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(chatbot_bp)

# --- INICIO DE LA APLICACIÓN ---
if __name__ == '__main__':
    app.run(debug=True)