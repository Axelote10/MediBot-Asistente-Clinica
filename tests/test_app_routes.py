# tests/test_app_routes.py
import json
import database as db # Importamos db para crear datos de prueba

# --- Pruebas de Login (main_routes.py) ---
def login_admin(client):
    """Inicia sesión como el administrador de prueba creado en conftest."""
    return client.post('/login', data={
        'correo': 'admin_test@example.com',
        'password': 'admin123'
    }, follow_redirects=True)

def test_login_admin_exitoso(client):
    """Prueba el login de un admin (rol permitido)."""
    response = login_admin(client)
    # Al seguir redirecciones, deberíamos llegar a la gestión de citas (código 200)
    # O verificar que en la historia hubo un 302.
    assert response.status_code == 200 
    # Verificamos que cargó la página de gestión (buscando texto del HTML)
    assert b'Gesti\xc3\xb3n de Citas' in response.data or b'Gestion de Citas' in response.data

def test_login_paciente_denegado(client):
    """Prueba el login de un paciente (rol denegado)."""
    # Creamos un paciente temporal
    db.create_new_user({
        'nombre': 'Pac Test', 'correo': 'test_paciente_login@example.com',
        'contraseña': '123', 'telefono': '000', 'rol': 'Paciente',
        'apellido': 'T', 'fecha_nacimiento': '2000-01-01', 'direccion': 'X'
    })
    
    response = client.post('/login', data={
        'correo': 'test_paciente_login@example.com',
        'password': '123'
    })
    
    assert response.status_code == 200
    assert b'Acceso denegado' in response.data
    
    # Limpieza manual de este usuario específico
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE correo = 'test_paciente_login@example.com'")
    conn.commit()
    conn.close()

# --- Pruebas de Gestión de Usuarios (admin_routes.py) ---

def test_alta_usuario_exitoso(client):
    """Prueba crear un nuevo usuario (Administrador) exitosamente."""
    login_admin(client) # 1. INICIAR SESIÓN PRIMERO

    nuevo_usuario = {
        "nombre": "Test User",
        "correo": "test_user_valido@example.com",
        "contraseña": "test123",
        "telefono": "1234567890",
        "rol": "Administrador"
    }
    
    response = client.post('/api/usuarios', json=nuevo_usuario)
    assert response.status_code == 201 
    assert response.get_json()['mensaje'] == 'Usuario Administrador creado con éxito'

def test_alta_usuario_correo_duplicado(client):
    """Prueba crear un usuario con un correo que ya existe."""
    login_admin(client) # 1. INICIAR SESIÓN PRIMERO

    # Usar el correo del admin que ya existe
    usuario_duplicado = {
        "nombre": "Duplicado",
        "correo": "axelcarrillojuarez@gmail.com", 
        "contraseña": "12345",
        "rol": "Administrador"
    }
    
    response = client.post('/api/usuarios', json=usuario_duplicado)
    assert response.status_code == 409
    assert 'registrado' in response.get_json()['error']

# --- Pruebas de Consulta (Read) ---

def test_api_get_pacientes_exitoso(client):
    login_admin(client) # 1. INICIAR SESIÓN
    response = client.get('/api/pacientes')
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)

def test_api_get_medicos_exitoso(client):
    login_admin(client) # 1. INICIAR SESIÓN
    response = client.get('/api/medicos')
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)

# --- Pruebas de Error (Update / Delete) ---

def test_actualizar_paciente_no_encontrado(client):
    login_admin(client) # 1. INICIAR SESIÓN
    datos = {"nombre": "F", "apellido": "I", "fecha_nacimiento": "2000-01-01", "direccion": "X", "telefono": "0"}
    response = client.put('/api/paciente/999999', json=datos)
    assert response.status_code == 404
    assert 'no encontrado' in response.get_json()['error']

def test_eliminar_medico_no_encontrado(client):
    login_admin(client) # 1. INICIAR SESIÓN
    response = client.delete('/api/medico/999999')
    assert response.status_code == 404
    assert 'Usuario no encontrado' in response.get_json()['error']

# --- Pruebas de Flujo de Chatbot (chatbot_routes.py) ---

def test_chatbot_agendar_cita_paciente_nuevo(client):
    """Prueba que la API pida registrar un paciente nuevo."""
    cita_request = {
        "date": "2025-12-01", "time": "10:00",
        "nombre_paciente": "Paciente Nuevo Test",
        "correo_paciente": "paciente_nuevo@test.com", # Correo que no existe
        "motivo": "Test", "id_medico": 3
    }
    
    response = client.post('/agendar-cita', json=cita_request)
    
    assert response.status_code == 200 # Esperamos 200 para que el JS pueda leer el JSON
    json_data = response.get_json()
    assert 'accion_requerida' in json_data
    assert json_data['accion_requerida'] == 'registrar_paciente'

def test_chatbot_registrar_paciente_exitoso(client):
    """Prueba el registro de paciente desde el chatbot."""
    # Esta ruta es pública, no necesita login_admin
    nuevo_paciente = {
        "nombre": "Test Registro",
        "apellido": "Chatbot",
        "correo": "test_registro@test.com",
        "fecha_nacimiento": "2020-01-01",
        "direccion": "Calle Falsa 123",
        "telefono": "1234567890"
    }
    
    response = client.post('/api/registrar-paciente', json=nuevo_paciente)
    
    # Si falla con 500, imprimimos el error para depurar
    if response.status_code == 500:
        print(f"ERROR 500: {response.get_json()}")

    assert response.status_code == 201
    assert 'id_paciente' in response.get_json()

def test_chatbot_editar_cita_conflicto_horario(client):
    """Prueba que no se pueda editar una cita a un horario ya ocupado."""
    # --- Setup: Crear 2 pacientes y 2 citas con el mismo médico ---
    # (Usamos un correo de prueba que setup_teardown_db limpiará)
    id_usuario = db.create_new_user({
        "nombre": "Test Cita", "correo": "test_cita_conflict@test.com", 
        "contraseña": "123", "rol": "Paciente", "apellido": "Test", "fecha_nacimiento": "2020-01-01"
    })
    id_paciente = db.find_patient_by_email("test_cita_conflict@test.com")['id_paciente']
    id_medico_prueba = 3 # Asumimos que el médico 3 existe
    
    # Cita 1 (la que ya existe)
    id_cita_existente = db.create_new_cita(id_paciente, id_medico_prueba, "2025-12-20", "11:00", "Cita Existente")
    # Cita 2 (la que vamos a intentar editar)
    id_cita_a_editar = db.create_new_cita(id_paciente, id_medico_prueba, "2025-12-20", "12:00", "Cita a Mover")
    
    # --- Acción: Intentar mover Cita 2 al horario de Cita 1 ---
    edit_data = {
        "fecha_cita": "2025-12-20",
        "hora_cita": "11:00", # Horario de la Cita 1
        "motivo": "Intento de Conflicto"
    }
    
    response = client.put(f'/api/cita/{id_cita_a_editar}', json=edit_data)
    
    # --- Assert: Esperamos un error 409 (Conflicto) ---
    assert response.status_code == 409
    json_data = response.get_json()
    assert 'error' in json_data
    assert 'Ya hay otra cita' in json_data['error']

def test_chatbot_cancelar_cita_exitoso(client):
    """Prueba que se pueda cancelar una cita exitosamente."""
    # --- Setup: Crear 1 paciente y 1 cita ---
    id_usuario = db.create_new_user({
        "nombre": "Test Cancelar", "correo": "test_cita_cancel@test.com", 
        "contraseña": "123", "rol": "Paciente", "apellido": "Test", "fecha_nacimiento": "2020-01-01"
    })
    id_paciente = db.find_patient_by_email("test_cita_cancel@test.com")['id_paciente']
    id_medico_prueba = 3
    
    id_cita_a_cancelar = db.create_new_cita(id_paciente, id_medico_prueba, "2025-12-21", "10:00", "Cita a Cancelar")
    
    # --- Acción: Enviar petición DELETE ---
    response = client.delete(f'/api/cita/{id_cita_a_cancelar}')
    
    # --- Assert: Esperamos un 200 OK ---
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'message' in json_data
    assert 'cancelada correctamente' in json_data['message']

# --- Pruebas CRUD: Pacientes (Caso 13 y 14) ---
def test_editar_paciente_exito(client):
    """
    Caso 13: Editar Paciente (Éxito)
    Estrategia: Creamos un paciente temporal, obtenemos su ID y luego lo editamos.
    """
    login_admin(client) # Requiere permisos

    # 1. Setup: Crear un paciente para editar
    paciente_data = {
        "nombre": "Paciente Original",
        "correo": "paciente_edit@test.com",
        "contraseña": "123",
        "telefono": "0000000000",
        "rol": "Paciente",
        "apellido": "Test",
        "fecha_nacimiento": "2000-01-01",
        "direccion": "Dir Original"
    }
    # Creamos y obtenemos el ID real
    id_creado = db.create_new_user(paciente_data)

    # 2. Acción: Editar
    datos_nuevos = {
        "nombre": "Carlos",
        "apellido": "Ramírez",
        "telefono": "8112345678",
        "direccion": "Calle Falsa 123",
        "fecha_nacimiento": "1995-05-05" # Importante enviar todos los campos requeridos por update_paciente
    }
    
    response = client.put(f'/api/paciente/{id_creado}', json=datos_nuevos)

    # 3. Verificación
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Paciente actualizado correctamente'


def test_eliminar_paciente_exito(client):
    """
    Caso 14: Eliminar Paciente (Éxito)
    Estrategia: Crear un paciente temporal y luego borrarlo.
    """
    login_admin(client)

    # 1. Setup
    paciente_data = {
        "nombre": "Paciente Borrar",
        "correo": "paciente_del@test.com",
        "contraseña": "123",
        "telefono": "111",
        "rol": "Paciente",
        "apellido": "Test",
        "fecha_nacimiento": "2000-01-01",
        "direccion": "X"
    }
    id_creado = db.create_new_user(paciente_data)

    # 2. Acción: Eliminar
    response = client.delete(f'/api/paciente/{id_creado}')

    # 3. Verificación
    assert response.status_code == 200
    assert 'eliminados' in response.get_json()['message']

# --- Pruebas CRUD: Médicos (Caso 15 y 16) ---

def test_editar_medico_exito(client):
    """
    Caso 15: Editar Médico (Éxito)
    """
    login_admin(client)

    # 1. Setup: Crear médico
    medico_data = {
        "nombre": "Dr Original",
        "correo": "medico_edit@test.com",
        "contraseña": "123",
        "telefono": "555",
        "rol": "Médico",
        "apellido": "Pérez",
        "especialidad": "General",
        "horario_disponible": "Mañanas"
    }
    id_creado = db.create_new_user(medico_data)

    # 2. Acción: Editar
    datos_nuevos = {
        "nombre": "Dr. Juan",
        "apellido": "Pérez",
        "telefono": "8181818181",
        "especialidad": "Pediatría General",
        "horario_disponible": "Lunes a Viernes 9:00-17:00"
    }

    response = client.put(f'/api/medico/{id_creado}', json=datos_nuevos)

    # 3. Verificación
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Médico actualizado correctamente'

def test_eliminar_medico_exito(client):
    """
    Caso 16: Eliminar Médico (Éxito)
    """
    login_admin(client)

    # 1. Setup
    medico_data = {
        "nombre": "Dr Borrar",
        "correo": "medico_del@test.com",
        "contraseña": "123",
        "telefono": "666",
        "rol": "Médico",
        "apellido": "X",
        "especialidad": "X",
        "horario_disponible": "X"
    }
    id_creado = db.create_new_user(medico_data)

    # 2. Acción: Eliminar
    response = client.delete(f'/api/medico/{id_creado}')

    # 3. Verificación
    assert response.status_code == 200
    assert 'eliminados' in response.get_json()['message']