# tests/conftest.py
import pytest
import sys
import os

# Añadir la carpeta raíz al path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app as flask_app
import database as db

@pytest.fixture
def app():
    flask_app.config.update({
        "TESTING": True,
        "SECRET_KEY": "test_secret_key" # Necesario para las sesiones
    })
    yield flask_app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(autouse=True)
def setup_teardown_db():
    """Prepara la DB con un Admin de prueba y limpia después."""
    
    # Lista de correos que usaremos en las pruebas
    test_emails = [
        'admin_test@example.com',       # El admin para loguearse
        'test_user_valido@example.com',
        'test_user_invalido@example.com',
        'paciente_nuevo@test.com',
        'test_registro@test.com',
        'test_cita_conflict@test.com',
        'test_cita_cancel@test.com'
    ]

    def clean():
        try:
            conn = db.get_db_connection()
            cursor = conn.cursor()
            for email in test_emails:
                cursor.execute("DELETE FROM usuarios WHERE correo = %s", (email,))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error limpiando DB: {e}")

    # 1. Limpieza inicial
    clean()

    # 2. Crear el Usuario Administrador para las pruebas
    try:
        conn = db.get_db_connection()
        cursor = conn.cursor()
        # Asumimos que id_rol=3 es Administrador. Ajusta si es diferente en tu DB.
        cursor.execute("""
            INSERT INTO usuarios (nombre, correo, contraseña, telefono, id_rol) 
            VALUES (%s, %s, %s, %s, 3)
        """, ('Admin Test', 'admin_test@example.com', 'admin123', '0000000000'))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error creando admin de prueba: {e}")

    yield # Ejecutar la prueba

    # 3. Limpieza final
    clean()