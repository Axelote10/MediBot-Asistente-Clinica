# tests/conftest.py
import pytest
import sys
import os

# Añadir la carpeta raíz del proyecto al path de Python
# Esto permite que pytest encuentre 'app.py', 'database.py', etc.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app as flask_app # Importa tu 'app' principal
import database as db # Importa tu módulo de base de datos

@pytest.fixture
def app():
    """Crea y configura una nueva instancia de la app para cada prueba."""
    flask_app.config.update({
        "TESTING": True,
    })
    # Aquí podrías reconfigurar la DB para usar una DB de prueba si quisieras
    yield flask_app

@pytest.fixture
def client(app):
    """Un cliente de pruebas para simular peticiones HTTP."""
    return app.test_client()

@pytest.fixture(autouse=True)
def setup_teardown_db():
    """Limpia la base de datos ANTES y DESPUÉS de cada prueba."""
    # --- CÓDIGO DE SETUP (ANTES DE LA PRUEBA) ---
    # Limpiamos cualquier usuario de prueba que se haya quedado
    try:
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE correo LIKE 'test_user_valido@example.com'")
        cursor.execute("DELETE FROM usuarios WHERE correo LIKE 'test_user_invalido@example.com'")
        conn.commit()
    except Exception as e:
        print(f"Error en setup de DB: {e}")
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()
    
    yield # Aquí es donde se ejecuta la prueba

    # --- CÓDIGO DE TEARDOWN (DESPUÉS DE LA PRUEBA) ---
    # Limpiamos de nuevo para dejar la DB limpia
    try:
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE correo LIKE 'test_user_valido@example.com'")
        cursor.execute("DELETE FROM usuarios WHERE correo LIKE 'test_user_invalido@example.com'")
        conn.commit()
    except Exception as e:
        print(f"Error en teardown de DB: {e}")
    finally:
        if 'cursor' in locals() and cursor: cursor.close()
        if 'conn' in locals() and conn: conn.close()