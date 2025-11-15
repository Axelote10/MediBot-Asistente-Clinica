# tests/test_app_routes.py
import json

# --- Pruebas de Login (main_routes.py) ---

def test_login_admin_exitoso(client):
    """Prueba el login de un admin (rol permitido)."""
    # Ya tenemos un usuario con rol de admin 'axelcarrillojuarez@gmail.com' con pass 'CHATBOT123' en nuestra DB
    response = client.post('/login', data={
        'correo': 'axelcarrillojuarez@gmail.com',
        'password': 'CHATBOT123'
    }, follow_redirects=False) # No seguir la redirección

    # 302 es el código para "Redirección"
    assert response.status_code == 302
    # Verificar que redirige a la página correcta
    assert '/gestion-citas' in response.headers['Location']

def test_login_paciente_denegado(client):
    """Prueba el login de un paciente (rol denegado)."""
    # Tenemos ya un paciente 'axelyahircarrillo@gmail.com' con pass 'paciente123' en nuestra DB
    response = client.post('/login', data={
        'correo': 'axelyahircarrillo@gmail.com',
        'password': 'paciente123'
    })
    
    # 200 OK significa que recargó la página de login
    assert response.status_code == 200
    # Verificar que el HTML de respuesta contiene el mensaje de error
    assert b'Acceso denegado' in response.data

# --- Pruebas de Gestión de Usuarios (admin_routes.py) ---

def test_alta_usuario_exitoso(client):
    """Prueba crear un nuevo usuario (Administrador) exitosamente."""
    nuevo_usuario = {
        "nombre": "Test User",
        "correo": "test_user_valido@example.com",
        "contraseña": "test123",
        "telefono": "1234567890",
        "rol": "Administrador"
    }
    
    response = client.post('/api/usuarios', json=nuevo_usuario)
    
    assert response.status_code == 201 # 201 = Created
    json_data = response.get_json()
    assert 'mensaje' in json_data
    assert json_data['mensaje'] == 'Usuario Administrador creado con éxito'

def test_alta_usuario_correo_duplicado(client):
    """Prueba crear un usuario con un correo que ya existe."""
    # Usar el correo del admin que ya debe existir
    usuario_duplicado = {
        "nombre": "Test User Duplicado",
        "correo": "axelcarrillojuarez@gmail.com", # Correo ya existente
        "contraseña": "CHATBOT123",
        "rol": "Administrador"
    }
    
    response = client.post('/api/usuarios', json=usuario_duplicado)
    
    assert response.status_code == 409 # 409 = Conflict
    json_data = response.get_json()
    assert 'error' in json_data
    assert json_data['error'] == 'El correo electrónico ya está registrado.'

# --- Pruebas de Edición y Eliminación (a añadir) ---
# Aquí puedes añadir más pruebas para las rutas PUT y DELETE
# por ejemplo: test_editar_paciente_no_encontrado(client), etc.