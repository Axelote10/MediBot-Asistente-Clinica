# database.py
import mysql.connector
import config  # Importa la configuración de config.py
from datetime import datetime, time, date, timedelta

# --- CONFIGURACIÓN DE CONEXIÓN ---

db_config = config.DB_CONFIG

def get_db_connection():
    """Crea y devuelve una nueva conexión a la base de datos."""
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"Error al conectar a la DB: {err}")
        # En una aplicación real, esto se registraría en un log
        return None

# --- FUNCIONES DE LOGIN Y PRUEBA ---

def get_user_for_login(correo, password):
    """Verifica credenciales y devuelve datos del usuario, incluyendo id_rol."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor(dictionary=True)
        # MODIFICADO: Ahora seleccionamos id_rol y nombre_rol
        cursor.execute(
            """
            SELECT u.id_usuario, u.nombre, u.id_rol, r.nombre_rol 
            FROM usuarios u
            JOIN roles r ON u.id_rol = r.id_rol
            WHERE u.correo = %s AND u.contraseña = %s
            """,
            (correo, password)
        )
        return cursor.fetchone()
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def get_permissions_for_user(id_usuario):
    """Obtiene una lista de todos los permisos (como strings) para un usuario."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor()
        # NUEVA FUNCIÓN: Obtiene permisos uniéndose a través de las 4 tablas
        cursor.execute(
            """
            SELECT p.nombre_permiso
            FROM permisos p
            JOIN rol_permiso rp ON p.id_permiso = rp.id_permiso
            JOIN roles r ON rp.id_rol = r.id_rol
            JOIN usuarios u ON r.id_rol = u.id_rol
            WHERE u.id_usuario = %s
            """,
            (id_usuario,)
        )
        # Convertir la lista de tuplas (ej. [('GESTIONAR_CITAS',), ...]) a una lista simple
        permisos = [row[0] for row in cursor.fetchall()]
        return permisos
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def test_connection():
    """Prueba la conexión y devuelve el primer registro de citas."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")

        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM citas LIMIT 1;")
        resultado = cursor.fetchone()

        # Convertir tipos no serializables a string
        if resultado:
            for key in resultado:
                if isinstance(resultado[key], (bytes, bytearray)):
                    resultado[key] = resultado[key].decode()
                elif isinstance(resultado[key], (datetime, date, time, timedelta)):
                    resultado[key] = str(resultado[key])
        return resultado
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

# --- FUNCIONES DE OBTENCIÓN DE LISTAS (GET) ---

def get_all_citas():
    """Obtiene una lista de todas las citas con datos de paciente y usuario."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                c.id_cita, u.nombre, p.apellido, u.correo, c.id_medico, 
                p.direccion, p.telefono, p.fecha_nacimiento,
                c.fecha AS fecha_cita, c.hora AS hora_cita, c.motivo, c.estado
            FROM citas c
            JOIN pacientes p ON c.id_paciente = p.id_paciente
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            ORDER BY c.fecha DESC, c.hora DESC
        """)
        citas = cursor.fetchall()
        
        # Formatear fechas y horas para JSON
        for row in citas:
            if row.get('fecha_cita'):
                row['fecha_cita'] = row['fecha_cita'].strftime('%Y-%m-%d')
            if row.get('fecha_nacimiento'):
                row['fecha_nacimiento'] = row['fecha_nacimiento'].strftime('%Y-%m-%d')
            if isinstance(row.get('hora_cita'), timedelta):
                total_seconds = int(row['hora_cita'].total_seconds())
                horas, minutos = divmod(total_seconds // 60, 60)
                row['hora_cita'] = f"{horas:02d}:{minutos:02d}"
            elif isinstance(row.get('hora_cita'), time):
                row['hora_cita'] = row['hora_cita'].strftime('%H:%M')
            else:
                row['hora_cita'] = str(row['hora_cita'])
        return citas
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def get_all_pacientes():
    """Obtiene una lista de todos los pacientes con datos de usuario."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")

        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                u.id_usuario, u.nombre, u.correo,
                p.id_paciente, p.apellido, p.fecha_nacimiento, p.direccion, p.telefono
            FROM pacientes p
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            JOIN roles r ON u.id_rol = r.id_rol
            WHERE r.nombre_rol = 'Paciente'
            ORDER BY u.nombre
        """)
        pacientes = cursor.fetchall()
        for p in pacientes:
            if p.get('fecha_nacimiento'):
                p['fecha_nacimiento'] = p['fecha_nacimiento'].strftime('%Y-%m-%d')
        return pacientes
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def get_all_medicos():
    """Obtiene una lista de todos los médicos con datos de usuario."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                u.id_usuario, u.nombre, u.correo, 
                m.id_medico, m.apellido, m.especialidad, m.horario_disponible, m.telefono
            FROM medicos m
            JOIN usuarios u ON m.id_usuario = u.id_usuario
            JOIN roles r ON u.id_rol = r.id_rol
            WHERE r.nombre_rol = 'Médico'
            ORDER BY u.nombre, m.apellido
        """)
        return cursor.fetchall()
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def get_all_usuarios():
    """Obtiene una lista de todos los usuarios (para gestión de usuarios)."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")

        cursor = conn.cursor(dictionary=True)
        
        # 🟢 CORRECCIÓN: Usamos JOIN para obtener el nombre del rol desde la tabla 'roles'
        #    y lo renombramos como 'rol' para que el frontend lo entienda.
        cursor.execute("""
            SELECT 
                u.id_usuario, 
                u.nombre, 
                u.correo, 
                u.telefono, 
                r.nombre_rol AS rol 
            FROM usuarios u
            LEFT JOIN roles r ON u.id_rol = r.id_rol
            ORDER BY u.nombre
        """)
        return cursor.fetchall()

    except Exception as e:
        # Es buena práctica imprimir el error en el servidor para depurar
        print(f"Error en get_all_usuarios: {e}") 
        return None # O relanzar la excepción: raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def get_cita_details_for_email(id_cita):
    """Obtiene los detalles de una cita y paciente para enviar un correo."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT u.nombre, p.apellido, u.correo, c.id_medico, c.fecha, c.hora, c.motivo
            FROM citas c
            JOIN pacientes p ON c.id_paciente = p.id_paciente
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            WHERE c.id_cita = %s
        """, (id_cita,))
        cita_data = cursor.fetchone()
        if not cita_data:
            raise Exception("Cita no encontrada")
        
        # Formatear datos para el correo
        cita_data['nombre_completo'] = f"{cita_data['nombre']} {cita_data['apellido']}".strip()
        cita_data['fecha'] = cita_data['fecha'].strftime('%Y-%m-%d')
        if isinstance(cita_data.get('hora'), timedelta):
            total_seconds = int(cita_data['hora'].total_seconds())
            horas, minutos = divmod(total_seconds // 60, 60)
            cita_data['hora'] = f"{horas:02d}:{minutos:02d}"
        elif isinstance(cita_data.get('hora'), time):
            cita_data['hora'] = cita_data['hora'].strftime('%H:%M')
            
        return cita_data
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def find_patient_by_email(correo_paciente):
    """Busca un paciente por su email y devuelve sus datos."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.id_paciente, u.nombre, p.apellido, u.correo
            FROM pacientes p 
            JOIN usuarios u ON p.id_usuario = u.id_usuario 
            WHERE u.correo = %s
        """, (correo_paciente,))
        return cursor.fetchone()
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def check_cita_conflict(fecha, hora, id_medico, id_cita_to_exclude=None):
    """Verifica si ya existe una cita en el mismo horario. Devuelve True si hay conflicto."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor()
        query = "SELECT id_cita FROM citas WHERE fecha = %s AND hora = %s AND id_medico = %s"
        params = [fecha, hora, id_medico]
        
        if id_cita_to_exclude:
            query += " AND id_cita != %s"
            params.append(id_cita_to_exclude)
            
        cursor.execute(query, tuple(params))
        return cursor.fetchone() is not None # Devuelve True si encuentra algo (conflicto)
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

# --- FUNCIONES DE CREACIÓN (POST) ---

def create_new_user(data):
    """Crea un nuevo usuario y su rol (Paciente o Médico) desde la pantalla de admin."""
    conn = None
    cursor = None
    rol = data.get('rol')
    nombre = data.get('nombre')
    correo = data.get('correo')
    contraseña = data.get('contraseña')
    telefono = data.get('telefono')
    rol_string = data.get('rol') # Ej: 'Paciente', 'Médico'

    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor(dictionary=True)

        # 1. Verificar si el correo ya existe
        cursor.execute("SELECT id_rol FROM roles WHERE nombre_rol = %s", (rol_string,))
        rol_obj = cursor.fetchone()
        if not rol_obj:
            raise Exception(f"El rol '{rol_string}' no es válido.")
        id_rol_nuevo = rol_obj['id_rol']

        # 2. Insertar en la tabla 'usuarios'
        cursor.execute(
            "INSERT INTO usuarios (nombre, correo, contraseña, telefono, id_rol) VALUES (%s, %s, %s, %s, %s)",
            (nombre, correo, contraseña, telefono, id_rol_nuevo)
        )
        id_usuario_nuevo = cursor.lastrowid
        
        # 3. Insertar en tabla específica según el rol
        if rol_string == 'Paciente':
            apellido = data.get('apellido')
            fecha_nacimiento = data.get('fecha_nacimiento')
            direccion = data.get('direccion')
            cursor.execute(
                "INSERT INTO pacientes (id_usuario, apellido, fecha_nacimiento, direccion, telefono) VALUES (%s, %s, %s, %s, %s)",
                (id_usuario_nuevo, apellido, fecha_nacimiento, direccion, telefono)
            )
        elif rol_string == 'Médico':
            apellido = data.get('apellido')
            especialidad = data.get('especialidad')
            horario_disponible = data.get('horario_disponible')
            cursor.execute(
                "INSERT INTO medicos (id_usuario, apellido, especialidad, horario_disponible, telefono) VALUES (%s, %s, %s, %s, %s)",
                (id_usuario_nuevo, apellido, especialidad, horario_disponible, telefono)
            )
        
        conn.commit()
        return id_usuario_nuevo # Éxito
        
    except mysql.connector.Error as db_err:
        if conn: conn.rollback()
        raise db_err # Relanza el error de DB
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def create_new_paciente_from_chat(data):
    """Crea un nuevo Paciente y Usuario desde el chatbot."""
    conn = None
    cursor = None
    nombre = data.get('nombre')
    apellido = data.get('apellido')
    correo = data.get('correo')
    fecha_nacimiento = data.get('fecha_nacimiento')
    direccion = data.get('direccion')
    telefono = data.get('telefono')

    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor(dictionary=True)

        # 1. Obtener el ID del rol 'Paciente'
        cursor.execute("SELECT id_rol FROM roles WHERE nombre_rol = 'Paciente'")
        rol_data = cursor.fetchone()
        
        if not rol_data:
            # Fallback de seguridad: si no encuentra el rol, asumimos ID 1 (o lanzamos error)
            # Asegúrate de que tu tabla 'roles' tenga el rol 'Paciente'
            raise Exception("Error interno: El rol 'Paciente' no está definido en la base de datos.")
            
        id_rol_paciente = rol_data['id_rol']

        # 2. Insertar en la tabla 'usuarios' USANDO id_rol
        # (Ya no usamos la columna 'rol', ahora es 'id_rol')
        cursor.execute(
            "INSERT INTO usuarios (nombre, correo, contraseña, id_rol) VALUES (%s, %s, %s, %s)",
            (nombre, correo, 'paciente123', id_rol_paciente) # Contraseña temporal
        )
        id_usuario_nuevo = cursor.lastrowid

        # 3. Insertar en la tabla 'pacientes' (Esto se queda igual)
        cursor.execute(
            """INSERT INTO pacientes (id_usuario, apellido, fecha_nacimiento, direccion, telefono) 
               VALUES (%s, %s, %s, %s, %s)""",
            (id_usuario_nuevo, apellido, fecha_nacimiento, direccion, telefono)
        )
        conn.commit()
        
        # Devolver el ID del *paciente*
        cursor.execute("SELECT id_paciente FROM pacientes WHERE id_usuario = %s", (id_usuario_nuevo,))
        nuevo_paciente = cursor.fetchone()
        return nuevo_paciente['id_paciente']

    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def create_new_cita(id_paciente, id_medico, date, time, motivo):
    """Inserta una nueva cita en la base de datos."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO citas (id_paciente, id_medico, fecha, hora, motivo) VALUES (%s, %s, %s, %s, %s)",
            (id_paciente, id_medico, date, time, motivo)
        )
        conn.commit()
        return cursor.lastrowid # Devuelve el ID de la nueva cita
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def save_chat_message(id_usuario, mensaje_usuario, respuesta_chatbot):
    """Guarda un mensaje del chatbot en la base de datos."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor()
        query = "INSERT INTO mensajeschatbot (id_usuario, mensaje_usuario, respuesta_chatbot) VALUES (%s, %s, %s)"
        cursor.execute(query, (id_usuario, mensaje_usuario, respuesta_chatbot))
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        print(f"Error al guardar mensaje en DB: {e}")
        # No relanzamos la excepción para no interrumpir el chat si solo falla el guardado
        return False
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()


# --- FUNCIONES DE ACTUALIZACIÓN (PUT) ---

def update_usuario(id_usuario, data):
    """Actualiza datos básicos de un usuario y propaga el teléfono."""
    conn = None
    cursor = None
    nombre = data.get('nombre')
    correo = data.get('correo')
    telefono = data.get('telefono')
    
    try:
        conn = get_db_connection()
        if conn is None: raise Exception("No se pudo conectar a la base de datos")
        cursor = conn.cursor(dictionary=True)
        
        # Usamos JOIN para obtener el nombre del rol desde la tabla 'roles'
        #    ya que la columna 'rol' en 'usuarios' ya no existe.
        cursor.execute("""
            SELECT r.nombre_rol as rol 
            FROM usuarios u 
            JOIN roles r ON u.id_rol = r.id_rol 
            WHERE u.id_usuario = %s
        """, (id_usuario,))
        usuario = cursor.fetchone()
        
        if not usuario:
            raise Exception("Usuario no encontrado")
        
        rol_actual = usuario['rol']

        # 2. Actualizar 'usuarios' (Sin columna rol, sin check de rowcount)
        cursor.execute(
            "UPDATE usuarios SET nombre = %s, correo = %s, telefono = %s WHERE id_usuario = %s",
            (nombre, correo, telefono, id_usuario)
        )

        # 3. Propagar teléfono
        if rol_actual == 'Paciente':
            cursor.execute("UPDATE pacientes SET telefono = %s WHERE id_usuario = %s", (telefono, id_usuario))
        elif rol_actual == 'Médico':
            cursor.execute("UPDATE medicos SET telefono = %s WHERE id_usuario = %s", (telefono, id_usuario))
        
        conn.commit()
        return True

    except mysql.connector.Error as db_err:
        if conn: conn.rollback()
        if db_err.errno == 1062:
            raise Exception("El correo electrónico ya está en uso por otro usuario.")
        raise db_err
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def update_paciente(id_usuario, data):
    conn = None
    cursor = None
    nombre = data.get('nombre')
    apellido = data.get('apellido')
    fecha_nacimiento = data.get('fecha_nacimiento')
    direccion = data.get('direccion')
    telefono = data.get('telefono')
    
    try:
        conn = get_db_connection()
        if conn is None: raise Exception("No DB")
        cursor = conn.cursor()
        
        # Validar rol usando JOIN con la tabla 'roles'
        cursor.execute("""
            SELECT u.id_usuario 
            FROM usuarios u 
            JOIN roles r ON u.id_rol = r.id_rol 
            WHERE u.id_usuario = %s AND r.nombre_rol = 'Paciente'
        """, (id_usuario,))
        
        if not cursor.fetchone():
            raise Exception("Paciente no encontrado")

        # 2. Actualizar 'usuarios'
        cursor.execute("UPDATE usuarios SET nombre = %s, telefono = %s WHERE id_usuario = %s", 
                       (nombre, telefono, id_usuario))

        # 3. Actualizar 'pacientes'
        cursor.execute(
            "UPDATE pacientes SET apellido = %s, fecha_nacimiento = %s, direccion = %s, telefono = %s WHERE id_usuario = %s",
            (apellido, fecha_nacimiento, direccion, telefono, id_usuario)
        )
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def update_medico(id_usuario, data):
    conn = None
    cursor = None
    nombre = data.get('nombre')
    apellido = data.get('apellido')
    especialidad = data.get('especialidad')
    horario_disponible = data.get('horario_disponible')
    telefono = data.get('telefono')

    try:
        conn = get_db_connection()
        if conn is None: raise Exception("No DB")
        cursor = conn.cursor()

        # Validar rol usando JOIN con la tabla 'roles'
        cursor.execute("""
            SELECT u.id_usuario 
            FROM usuarios u 
            JOIN roles r ON u.id_rol = r.id_rol 
            WHERE u.id_usuario = %s AND r.nombre_rol = 'Médico'
        """, (id_usuario,))
        
        if not cursor.fetchone():
            raise Exception("Médico no encontrado")

        # 2. Actualizar 'usuarios'
        cursor.execute("UPDATE usuarios SET nombre = %s, telefono = %s WHERE id_usuario = %s", 
                       (nombre, telefono, id_usuario))
       
        # 3. Actualizar 'medicos'
        cursor.execute(
            "UPDATE medicos SET apellido = %s, especialidad = %s, horario_disponible = %s, telefono = %s WHERE id_usuario = %s",
            (apellido, especialidad, horario_disponible, telefono, id_usuario)
        )
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def update_cita_from_chatbot(id_cita, data):
    """Actualiza una cita desde el chatbot (solo 3 campos)."""
    conn = None
    cursor = None
    fecha = data.get('fecha_cita')
    hora = data.get('hora_cita')
    motivo = data.get('motivo')

    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE citas SET fecha = %s, hora = %s, motivo = %s WHERE id_cita = %s",
            (fecha, hora, motivo, id_cita)
        )
        if cursor.rowcount == 0:
            raise Exception("Cita no encontrada") # 404
            
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def update_cita_from_gestion(id_cita, data):
    """Actualiza una cita desde la pantalla de gestión (todos los campos)."""
    conn = None
    cursor = None
    id_medico = data.get('id_medico')
    fecha = data.get('fecha_cita')
    hora = data.get('hora_cita')
    motivo = data.get('motivo')
    estado = data.get('estado')

    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE citas SET id_medico = %s, fecha = %s, hora = %s, motivo = %s, estado = %s WHERE id_cita = %s",
            (id_medico, fecha, hora, motivo, estado, id_cita)
        )
        if cursor.rowcount == 0:
            raise Exception("Cita no encontrada") # 404
            
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()


# --- FUNCIONES DE ELIMINACIÓN (DELETE) ---

def delete_user(id_usuario):
    """Elimina un usuario (y sus datos en cascada)."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
        
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_usuario,))
        if cursor.rowcount == 0:
            raise Exception("Usuario no encontrado") # 404
            
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

def delete_cita(id_cita):
    """Elimina una cita específica."""
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if conn is None:
            raise Exception("No se pudo conectar a la base de datos")
            
        cursor = conn.cursor()
        cursor.execute("DELETE FROM citas WHERE id_cita = %s", (id_cita,))
        if cursor.rowcount == 0:
            raise Exception("Cita no encontrada") # 404
            
        conn.commit()
        return True
    except Exception as e:
        if conn: conn.rollback()
        raise e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()