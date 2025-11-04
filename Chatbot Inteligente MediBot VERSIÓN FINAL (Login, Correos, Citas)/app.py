#Instalar la librería pip install google-generativeai
#pip install mysql-connector-pythonfrom flask import Flask, jsonify, request
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_cors import CORS
import mysql.connector

#FUNCIÓN DE NOTIFICACIONES A TRÁVES DE GMAIL
import smtplib
import config # 🟢 Importa tu config
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 🟢 IMPORTACIÓN DE GEMINI 
import google.generativeai as genai

def enviar_correo_gmail(destinatario, asunto, mensaje_html):
    remitente = 'axelote594@gmail.com'
    password = config.GMAIL_PASSWORD
    msg = MIMEMultipart()
    msg['From'] = remitente
    msg['To'] = destinatario
    msg['Subject'] = asunto

    msg.attach(MIMEText(mensaje_html, 'html'))

    try:
        servidor = smtplib.SMTP('smtp.gmail.com', 587)
        servidor.starttls()
        servidor.login(remitente, password)
        servidor.send_message(msg)
        servidor.quit()
        print("✅ Correo enviado a", destinatario)
    except Exception as e:
        print("❌ Error al enviar correo:", e)

#Conexión con la base de datos MYSQL
app = Flask(__name__)
CORS(app)  # Permite solicitudes desde el frontend
app.secret_key = 'clave-secreta-super-segura'

# Configuración de conexión a la base de datos
db_config = config.DB_CONFIG

# 🟢 CONFIGURACIÓN DE GEMINI
try:
    genai.configure(api_key=config.GEMINI_API_KEY) 
    
    #Definimos el modelo
    modelo = genai.GenerativeModel('gemini-2.5-flash') 

except Exception as e:
    print(f"ERROR: No se pudo configurar la API de Gemini o el modelo. Revisa config.py. Error: {e}")
    modelo = None # Se deja el modelo como None para evitar que la app se caiga

#RUTA QUE FUNCIONA PARA EL LOGIN, EL CUAL NOS DARÁ ACCESO A LAS PANTALLAS DE GESTIÓN Y ADMINISTRACIÓN (SOLO ACCESIBLE PARA ROLES MÉDICO/ADMINISTRADOR)
# EN app.py

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form.get('correo')
        password = request.form.get('password')

        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT id_usuario, nombre, rol
                FROM usuarios
                WHERE correo = %s AND contraseña = %s
            """, (correo, password))
            usuario = cursor.fetchone()

            # SE DARÁ ACCESO ÚNICAMENTE A USUARIOS CON ROLES PERMITIDOS (EN ESTE CASO ADMINISTRADOR Y MÉDICO)
            if usuario:
                # Si el usuario existe, VERIFICAMOS SU ROL
                rol_usuario = usuario['rol']

                if rol_usuario == 'Médico' or rol_usuario == 'Administrador':
                    # ✅ ROL PERMITIDO: Creamos la sesión y redirigimos
                    session['user_id'] = usuario['id_usuario']
                    session['nombre'] = usuario['nombre']
                    session['rol'] = usuario['rol']
                    return redirect(url_for('gestion_citas')) 
                
                elif rol_usuario == 'Paciente':
                    # ❌ ROL DENEGADO (Paciente)
                    return render_template('login.html', error='Acceso denegado. Esta sección es solo para personal autorizado.')
                
                else:
                    # (Por si acaso hay un rol raro)
                    return render_template('login.html', error='Rol de usuario no reconocido.')
            
            else:
                # ❌ CREDENCIALES INCORRECTAS (Lógica original)
                return render_template('login.html', error='Credenciales inválidas')

        except Exception as e:
            return render_template('login.html', error=f'Error: {str(e)}')

        finally:
            if 'cursor' in locals() and cursor:
                cursor.close()
            if 'conn' in locals() and conn.is_connected():
                conn.close()

    return render_template('login.html')

#Ruta para de la página principal o INDEX del sistema en general
@app.route('/')
def principal():
    return render_template('Principal.html')

#Ruta para la Gestión-PACIENTES (DESPÚES DEL LOGIN)
@app.route('/gestión-pacientes')
def gestión_pacientes():
    return render_template('gestión-Pacientes.html')

# Ruta para mostrar quienes somos
@app.route('/quienes-somos')
def quienes_somos():
    return render_template('Quienes-somos.html')

# Ruta para el chatbot
@app.route('/chatbot')
def chatbot():
    return render_template('MediBot.html')

#Ruta para la pantalla de Alta de Usuarios (DESPUÉS DEL LOGIN)
@app.route('/alta-usuarios')
def alta_usuarios():
    return render_template('alta-usuarios.html')

#Ruta para el GESTIÓN-PACIENTES (DESPÚES DEL LOGIN)
@app.route('/gestion-citas')
def gestion_citas():
    return render_template('Gestión-Citas.html')

#Ruta para la pantalla de GESTIÓN-MÉDICOS (DESPUÉS DEL LOGIN/VISTA ADMINISTRADOR)
@app.route('/gestion-medicos')
def gestion_medicos():
    return render_template('Gestión-Médicos.html')

#Ruta para la pantalla de GESTIÓN-USUARIOS (DESPUÉS DEL LOGIN/VISTA ADMINISTRADOR)
@app.route('/gestion-usuarios')
def gestion_usuarios():
    return render_template('Gestión-Usuarios.html')

#Ruta para conectar y dar de alta usuarios con la base de datos en la pantalla de alta de Usuarios en Administración
@app.route('/api/altausuarios', methods= ['POST'])
def crear_usuario():
    data = request.get_json()
    print("--- DATOS RECIBIDOS ---") # <-- AÑADE ESTO
    print(data)                     # <-- AÑADE ESTO
    print("-----------------------") # <-- AÑADE ESTO
    # Datos comunes
    nombre = data.get('nombre')
    correo = data.get('correo')
    contraseña = data.get('contraseña') # Considera hashear la contraseña
    telefono = data.get('telefono')
    rol = data.get('rol')

    # Validación básica
    if not all([nombre, correo, contraseña, rol]):
        return jsonify({'error': 'Nombre, correo, contraseña y rol son obligatorios.'}), 400

    conn = None
    cursor = None
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Verificar si el correo ya existe
        cursor.execute("SELECT id_usuario FROM usuarios WHERE correo = %s", (correo,))
        if cursor.fetchone():
            return jsonify({'error': 'El correo electrónico ya está registrado.'}), 409

        # 1. Insertar en la tabla 'usuarios'
        cursor.execute(
            "INSERT INTO usuarios (nombre, correo, contraseña, telefono, rol) VALUES (%s, %s, %s, %s, %s)",
            (nombre, correo, contraseña, telefono, rol)
        )
        id_usuario_nuevo = cursor.lastrowid
        conn.commit() # Commit después de la primera inserción es importante

        # 2. Insertar en tabla específica según el rol
        if rol == 'Paciente':
            apellido = data.get('apellido')
            fecha_nacimiento = data.get('fecha_nacimiento')
            direccion = data.get('direccion')
            if not all([apellido, fecha_nacimiento]):
                 # Si falla aquí, el usuario ya se creó, podrías borrarlo o manejarlo
                 conn.rollback() 
                 return jsonify({'error': 'Apellido y fecha de nacimiento son obligatorios para pacientes.'}), 400
            
            cursor.execute(
                "INSERT INTO pacientes (id_usuario, apellido, fecha_nacimiento, direccion, telefono) VALUES (%s, %s, %s, %s, %s)",
                (id_usuario_nuevo, apellido, fecha_nacimiento, direccion, telefono) # Usamos el mismo teléfono o uno específico de paciente
            )
        elif rol == 'Médico':
            apellido = data.get('apellido')
            especialidad = data.get('especialidad')
            horario_disponible = data.get('horario_disponible')
            telefono = data.get('telefono')

            #VALIDAR CAMPOS OBLIGATORIOS DEL MÉDICO
            if not all([apellido, especialidad, horario_disponible]):
                 conn.rollback()
                 return jsonify({'error': 'El apellido, la especialidad y horario son obligatorios para médicos.'}), 400
            
            cursor.execute(
                "INSERT INTO medicos (id_usuario, apellido, especialidad, horario_disponible, telefono) VALUES (%s, %s, %s, %s, %s)",
                (id_usuario_nuevo, apellido, especialidad, horario_disponible, telefono)
            )
            
        conn.commit() # Commit final después de la segunda inserción

        return jsonify({
            'mensaje': f'Usuario {rol} creado con éxito', 
            'id_usuario': id_usuario_nuevo,
            'rol': rol
        }), 201 # 201 Created

    except mysql.connector.Error as db_err:
        if conn: conn.rollback()
        return jsonify({'error': f'Error de base de datos: {db_err}'}), 500
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

#Ruta para conectar los pacientes y citas reales de la base de datos en la pantalla de gestión de citas
from datetime import datetime, time, date, timedelta

@app.route('/api/citas')
def api_citas():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                c.id_cita,
                u.nombre AS nombre,
                u.correo AS correo,
                p.apellido AS apellido,
                c.id_medico AS id_medico,       -- 🟢 Campo añadido
                p.direccion AS direccion,       -- 🟢 Campo añadido
                p.telefono AS telefono,         -- 🟢 Campo añadido
                p.fecha_nacimiento AS fecha_nacimiento,
                c.fecha AS fecha_cita,
                c.hora AS hora_cita,
                c.motivo AS motivo,
                c.estado AS estado
            FROM citas c
            JOIN pacientes p ON c.id_paciente = p.id_paciente
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            ORDER BY c.fecha DESC, c.hora DESC
        """)
        citas = cursor.fetchall()

        for row in citas:
            fecha = row['fecha_cita']
            hora = row['hora_cita']

            row['fecha_cita'] = fecha.strftime('%Y-%m-%d') if isinstance(fecha, (datetime, date)) else str(fecha)
            if isinstance(hora, timedelta):
                total_seconds = int(hora.total_seconds())
                horas = total_seconds // 3600
                minutos = (total_seconds % 3600) // 60
                row['hora_cita'] = f"{horas:02d}:{minutos:02d}"
            elif isinstance(hora, time):
                row['hora_cita'] = hora.strftime('%H:%M')
            else:
                row['hora_cita'] = str(hora)

        return jsonify(citas)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# RUTA PARA MANEJAR SOLO LA CONEXIÓN ENTRE GESTIÓN DE PACIENTES Y LA DB

@app.route('/api/pacientes', methods=['GET'])
def api_pacientes():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Esta consulta devuelve un registro por PACIENTE, que es lo que necesitas
        cursor.execute("""
            SELECT 
                u.id_usuario,
                u.nombre,
                u.correo,
                p.id_paciente,
                p.apellido,
                p.fecha_nacimiento,
                p.direccion,
                p.telefono
            FROM pacientes p
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            ORDER BY u.nombre
        """)
        pacientes = cursor.fetchall()
        
        # Formatear la fecha para que siempre sea una cadena YYYY-MM-DD
        for p in pacientes:
            if p.get('fecha_nacimiento'):
                p['fecha_nacimiento'] = p['fecha_nacimiento'].strftime('%Y-%m-%d')
                
        return jsonify(pacientes)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# SE AÑADIÓ UNA NUEVA FUNCIÓN Y RUTA PARA REGISTRAR/DAR DE ALTA PACIENTES EN CASO DE QUE SU CORREO NO
# ESTE ASOCIADO CON NINGÚN PACIENTE

@app.route('/api/registrar-paciente', methods=['POST'])
def registrar_paciente():
    datos = request.get_json()
    
    # Datos completos necesarios para un nuevo paciente
    nombre = datos.get('nombre')
    apellido = datos.get('apellido')
    correo = datos.get('correo')
    fecha_nacimiento = datos.get('fecha_nacimiento')
    direccion = datos.get('direccion')
    telefono = datos.get('telefono')

    # Validación de datos esenciales
    if not all([nombre, apellido, correo, fecha_nacimiento]):
        return jsonify({'error': 'Nombre, apellido, correo y fecha de nacimiento son obligatorios.'}), 400

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Verificar si el correo ya existe
        cursor.execute("SELECT id_usuario FROM usuarios WHERE correo = %s", (correo,))
        if cursor.fetchone():
            return jsonify({'error': 'El correo electrónico ya está registrado.'}), 409

        # 1. Insertar en la tabla 'usuarios'
        cursor.execute(
            "INSERT INTO usuarios (nombre, correo, contraseña, rol) VALUES (%s, %s, %s, 'Paciente')",
            (nombre, correo, 'paciente123') # Puedes usar una contraseña temporal
        )
        id_usuario_nuevo = cursor.lastrowid

        # 2. Insertar en la tabla 'pacientes'
        cursor.execute(
            """INSERT INTO pacientes (id_usuario, apellido, fecha_nacimiento, direccion, telefono) 
               VALUES (%s, %s, %s, %s, %s)""",
            (id_usuario_nuevo, apellido, fecha_nacimiento, direccion, telefono)
        )
        conn.commit()

        # Devolver el ID del nuevo paciente para poder agendar la cita inmediatamente
        cursor.execute("SELECT id_paciente FROM pacientes WHERE id_usuario = %s", (id_usuario_nuevo,))
        nuevo_paciente = cursor.fetchone()

        return jsonify({
            'mensaje': 'Paciente registrado con éxito.', 
            'id_paciente': nuevo_paciente['id_paciente']
        }), 201

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

#RUTA DE EDICIÓN DE PACIENTES EN LA PANTALLA DE GESTIÓN DE PACIENTES
# EN app.py - REEMPLAZA TU FUNCIÓN actualizar_paciente CON ESTA

@app.route('/api/paciente/<int:id_usuario>', methods=['PUT'])
def actualizar_paciente(id_usuario):
    data = request.get_json()
    nombre = data.get('nombre')
    apellido = data.get('apellido')
    fecha_nacimiento = data.get('fecha_nacimiento')
    direccion = data.get('direccion')
    telefono = data.get('telefono')
    
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # 1. Actualizar tabla USUARIOS
        # 🟢 CORRECCIÓN: Pasar ambos parámetros (nombre, id_usuario) en la tupla
        cursor.execute("UPDATE usuarios SET nombre = %s WHERE id_usuario = %s", (nombre, id_usuario))
        
        # 2. Actualizar tabla PACIENTES
        cursor.execute("""
            UPDATE pacientes 
            SET apellido = %s, fecha_nacimiento = %s, direccion = %s, telefono = %s 
            WHERE id_usuario = %s
        """, (apellido, fecha_nacimiento, direccion, telefono, id_usuario))

        conn.commit()
        return jsonify({'message': 'Paciente actualizado correctamente'}), 200

    except Exception as e:
        # 🟢 BUENA PRÁCTICA: Añadir rollback para deshacer cambios si algo falla
        if 'conn' in locals() and conn.is_connected():
            conn.rollback() 
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

#RUTA DE ELIMINACIÓN DE PACIENTES EN LA PANTALLA DE GESTIÓN DE PACIENTES
# EN app.py - Función eliminar_paciente (DELETE)
@app.route('/api/paciente/<int:id_usuario>', methods=['DELETE'])
def eliminar_paciente(id_usuario):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # 1. Obtener id_paciente
        cursor.execute("SELECT id_paciente FROM pacientes WHERE id_usuario = %s", (id_usuario,))
        resultado_paciente = cursor.fetchone()
        
        if not resultado_paciente:
             # Si no encuentra el paciente, devuelve un 404 claro
             return jsonify({'error': 'Paciente no encontrado para el ID proporcionado.'}), 404

        id_paciente = resultado_paciente[0]

        # 2. Eliminar citas asociadas
        cursor.execute("DELETE FROM citas WHERE id_paciente = %s", (id_paciente,))
        
        # 3. Eliminar de la tabla pacientes
        cursor.execute("DELETE FROM pacientes WHERE id_usuario = %s", (id_usuario,))
        
        # 4. Eliminar de la tabla usuarios
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_usuario,))
        
        conn.commit()
        return jsonify({'message': 'Paciente y todos sus registros eliminados correctamente'}), 200

    except Exception as e:
        conn.rollback() 
        return jsonify({'error': f'Error al eliminar en la DB: {str(e)}'}), 500

#Ruta para la GESTIÓN-MÉDICOS (DESPUÉS DEL LOGIN/VISTA ADMINISTRADOR)
# Ruta para Obtener la Lista de Médicos (GET)
@app.route('/api/medicos', methods=['GET'])
def api_medicos():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Seleccionar datos del usuario y del médico, filtrando por rol
        cursor.execute("""
            SELECT 
                u.id_usuario,
                u.nombre,
                u.correo, 
                m.apellido,
                m.especialidad,
                m.horario_disponible,
                m.telefono
            FROM medicos m
            JOIN usuarios u ON m.id_usuario = u.id_usuario
            WHERE u.rol = 'Médico'
            ORDER BY u.nombre, m.apellido
        """)
        medicos = cursor.fetchall()
        
        return jsonify(medicos)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

#RUTA que recibirá los datos actualizados desde tu gestion_medicos.js y actualizará las tablas usuarios y medicos. 
#Ruta para Editar un Médico (PUT) en la pantalla de GESTIÓN DE MÉDICOS (DESPUÉS DEL LOGIN/VISTA ADMINISTRADOR)

@app.route('/api/medico/<int:id_usuario>', methods=['PUT'])
def actualizar_medico(id_usuario):
    data = request.get_json()
    nombre = data.get('nombre') # De la tabla usuarios
    apellido = data.get('apellido') # De la tabla medicos
    especialidad = data.get('especialidad')
    horario_disponible = data.get('horario_disponible')
    telefono = data.get('telefono')

    # Validación básica
    if not all([nombre, apellido, especialidad, horario_disponible]):
        return jsonify({'error': 'Nombre, apellido, especialidad y horario son obligatorios.'}), 400

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # 1. Actualizar tabla usuarios (solo nombre)
        cursor.execute("UPDATE usuarios SET nombre = %s WHERE id_usuario = %s AND rol = 'Médico'", 
                       (nombre, id_usuario))
        
        # Verificar si se actualizó algo (asegura que el ID existe y es médico)
        if cursor.rowcount == 0:
            conn.rollback()
            return jsonify({'error': 'Médico no encontrado o ID incorrecto.'}), 404

        # 2. Actualizar tabla medicos
        cursor.execute("""
            UPDATE medicos 
            SET apellido = %s, especialidad = %s, horario_disponible = %s, telefono = %s 
            WHERE id_usuario = %s
        """, (apellido, especialidad, horario_disponible, telefono, id_usuario))

        conn.commit()
        return jsonify({'message': 'Médico actualizado correctamente'}), 200

    except Exception as e:
        if 'conn' in locals() and conn.is_connected():
            conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

# Ruta para Eliminar un Médico (DELETE) en la pantalla de GESTIÓN DE MÉDICOS (DESPUÉS DEL LOGIN/VISTA DE ADMINISTRADOR)
# Ruta que eliminará el registro del médico. debido a la configuración ON DELETE CASCADE en la base de datos, al borrar el registro de la tabla usuarios, el registro correspondiente en medicos se borrará automáticamente.

@app.route('/api/medico/<int:id_usuario>', methods=['DELETE'])
def eliminar_medico(id_usuario):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Intentar eliminar directamente de la tabla usuarios (la FK se encargará del resto)
        # Aseguramos que solo se borren médicos
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s AND rol = 'Médico'", (id_usuario,))
        
        # Verificar si se eliminó algo
        if cursor.rowcount == 0:
            conn.rollback()
            return jsonify({'error': 'Médico no encontrado o ID incorrecto.'}), 404

        conn.commit()
        return jsonify({'message': 'Médico eliminado correctamente'}), 200

    except Exception as e:
        if 'conn' in locals() and conn.is_connected():
            conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

#Ruta para la GESTIÓN-USUARIOS (DESPUÉS DEL LOGIN/VISTA ADMINISTRADOR)
# Ruta para Obtener la Lista de USUARIOS (GET)
@app.route('/api/usuarios', methods=['GET'])
def api_usuarios():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # Seleccionar datos del usuario, filtrando por rol
        cursor.execute("""
            SELECT 
                u.id_usuario,
                u.nombre,
                u.correo, 
                u.telefono,
                u.rol
            FROM usuarios u 
            ORDER BY u.nombre
        """)
        usuarios = cursor.fetchall()
        
        return jsonify(usuarios)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

#RUTA que recibirá los datos actualizados desde tu gestion_usuarios.js y actualizará la tablas usuarios y las que dependen de la tabla de usuarios. 
#Ruta para Editar un USUARIO (PUT) en la pantalla de GESTIÓN DE USUARIOS (DESPUÉS DEL LOGIN/VISTA ADMINISTRADOR)

# Ruta para Editar un USUARIO (PUT) - Lógica GENÉRICA corregida
@app.route('/api/usuario/<int:id_usuario>', methods=['PUT'])
def actualizar_usuario(id_usuario):
    data = request.get_json()
    nombre = data.get('nombre')
    correo = data.get('correo')
    telefono = data.get('telefono')
    # 🔴 No obtenemos el 'rol' porque decidimos no permitir su edición.
    
    # Validación básica
    if not all([nombre, correo]):
        return jsonify({'error': 'Nombre y Correo son obligatorios.'}), 400

    conn = None
    cursor = None
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True) # Usar dictionary=True para leer el rol

        # 1. Obtener el ROL actual del usuario (para saber qué tablas extra actualizar)
        cursor.execute("SELECT rol FROM usuarios WHERE id_usuario = %s", (id_usuario,))
        usuario = cursor.fetchone()
        
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado.'}), 404
        
        rol_actual = usuario['rol']

        # 2. Actualizar la tabla principal 'usuarios'
        cursor.execute("""
            UPDATE usuarios 
            SET nombre = %s, correo = %s, telefono = %s 
            WHERE id_usuario = %s
        """, (nombre, correo, telefono, id_usuario))

        # 3. Actualizar la tabla específica (pacientes o medicos) si aplica
        #    Esto asegura que el teléfono se refleje en todas partes.
        if rol_actual == 'Paciente':
            cursor.execute("UPDATE pacientes SET telefono = %s WHERE id_usuario = %s", (telefono, id_usuario))
        elif rol_actual == 'Médico':
            cursor.execute("UPDATE medicos SET telefono = %s WHERE id_usuario = %s", (telefono, id_usuario))
        
        conn.commit()
        return jsonify({'message': 'Usuario actualizado correctamente'}), 200

    except mysql.connector.Error as db_err:
        if conn: conn.rollback()
        # Manejar error de correo duplicado
        if db_err.errno == 1062: # Error "Duplicate entry"
             return jsonify({'error': 'El correo electrónico ya está en uso por otro usuario.'}), 409
        return jsonify({'error': f'Error de base de datos: {db_err}'}), 500
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

# Ruta para Eliminar un USUARIO (DELETE) en la pantalla de GESTIÓN DE USUARIOS (DESPUÉS DEL LOGIN/VISTA DE ADMINISTRADOR)
# Ruta que eliminará el registro del USUARIO. debido a la configuración ON DELETE CASCADE en la base de datos, al borrar el registro de la tabla usuarios, el registro correspondiente en USUARIOS se borrará automáticamente.
@app.route('/api/usuario/<int:id_usuario>', methods=['DELETE'])
def eliminar_usuario(id_usuario):
    conn = None
    cursor = None
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Gracias a la configuración "ON DELETE CASCADE" en tu base de datos,
        # solo necesitamos eliminar el registro de la tabla 'usuarios'.
        # MySQL se encargará automáticamente de borrar las filas relacionadas
        # en 'pacientes', 'medicos', 'notificaciones' y 'citas' (a través de pacientes/medicos).
        
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_usuario,))
        
        # Verificar si se eliminó algo (si el ID existía)
        if cursor.rowcount == 0:
            conn.rollback() # No es estrictamente necesario, pero es buena práctica
            return jsonify({'error': 'Usuario no encontrado.'}), 404

        conn.commit()
        return jsonify({'message': 'Usuario y todos sus registros asociados eliminados correctamente'}), 200

    except mysql.connector.Error as db_err:
        if conn: conn.rollback()
        return jsonify({'error': f'Error de base de datos: {db_err}'}), 500
    except Exception as e:
        if conn: conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()

#Ruta para editar y actualizar citas mediante MediBot al decirle que quieres editar citas en el CHATBOT
@app.route('/api/cita/<int:id_cita>', methods=['PUT'])
def actualizar_cita(id_cita):
    data = request.get_json()
    fecha = data.get('fecha_cita')
    hora = data.get('hora_cita')
    motivo = data.get('motivo')

    if not all([fecha, hora, motivo]):
        return jsonify({'error': 'Faltan datos para la actualización.'}), 400

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # 1. Obtener datos de la cita y del paciente para el correo
        cursor.execute("""
            SELECT u.nombre, p.apellido, u.correo, c.id_medico
            FROM citas c
            JOIN pacientes p ON c.id_paciente = p.id_paciente
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            WHERE c.id_cita = %s
        """, (id_cita,))
        cita_data = cursor.fetchone()

        if not cita_data:
            return jsonify({'error': 'La cita con el ID proporcionado no existe.'}), 404

        nombre_completo = f"{cita_data['nombre']} {cita_data['apellido']}".strip()
        correo_destinatario = cita_data['correo']
        id_medico = cita_data['id_medico']

         # 2. Verificar Conflicto de Horario
        cursor.execute("""
            SELECT id_cita FROM citas 
            WHERE fecha = %s AND hora = %s AND id_medico = %s AND id_cita != %s
        """, (fecha, hora, id_medico, id_cita))
        if cursor.fetchone():
            return jsonify({'error': 'Ya hay otra cita agendada en esa fecha y hora.'}), 409

        # 3. Actualizar la cita (SOLO fecha, hora y motivo)
        cursor.execute("""
            UPDATE citas 
            SET fecha = %s, hora = %s, motivo = %s 
            WHERE id_cita = %s
        """, (fecha, hora, motivo, id_cita))
        conn.commit()

        # 4. Enviar Correo de Notificación de Edición
        asunto = "✏️ Tu Cita médica ha sido modificada"
        mensaje_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #f8f9fa;
                color: #333;
            }}
            .container {{
                background-color: #ffffff;
                padding: 20px;
                border-radius: 10px;
                width: 90%;
                max-width: 500px;
                margin: auto;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }}
            h2 {{
                color: #007BFF;
            }}
            p {{
                line-height: 1.6;
            }}
            .info {{
                background-color: #e9f5ff;
                padding: 10px;
                border-left: 4px solid #007BFF;
                margin-bottom: 20px;
            }}
            </style>
        </head>
        <body>
            <div class="container">
            <h2>✏️ Modificación de Cita</h2>
            <p>Hola <strong>{nombre_completo}</strong>,</p>
            <p>Tu cita ha sido modificada. Aquí tienes la nueva información:</p>
            <div class="info">
                <p><strong>ID de Cita:</strong> {id_cita}</p>
                <p><strong>ID de Médico:</strong> {id_medico}</p>
                <p><strong>Fecha:</strong> {fecha}</p>
                <p><strong>Hora:</strong> {hora}</p>
                <p><strong>Motivo:</strong> {motivo}</p>
            </div>
            <p>Gracias por actualizar tu información. Estamos aquí para apoyarte.</p>
            </div>
        </body>
        </html>
        """
        enviar_correo_gmail(correo_destinatario, asunto, mensaje_html)

        return jsonify({
            'message': 'Cita actualizada correctamente',
            'newDate': fecha,
            'newTime': hora
        }), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

#RUTA PARA ELIMINAR/CANCELAR CITAS DESDE CONVERSACIÓN CON GEMINI/MediBot AL DECIRLE "QUIERO ELIMINAR UNA CITA"

@app.route('/api/cita/<int:id_cita>', methods=['DELETE'])
def eliminar_cita(id_cita):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # 1. Obtener datos del paciente y correo ANTES de eliminar la cita
        cursor.execute("""
            SELECT u.nombre, p.apellido, u.correo
            FROM citas c
            JOIN pacientes p ON c.id_paciente = p.id_paciente
            JOIN usuarios u ON p.id_usuario = u.id_usuario
            WHERE c.id_cita = %s
        """, (id_cita,))
        cita_data = cursor.fetchone()

        if not cita_data:
            return jsonify({'error': 'La cita con el ID proporcionado no existe.'}), 404
        
        nombre_completo = f"{cita_data['nombre']} {cita_data['apellido']}".strip()
        correo_destinatario = cita_data['correo']

        # 2. Eliminar la cita de la base de datos
        cursor.execute("DELETE FROM citas WHERE id_cita = %s", (id_cita,))
        conn.commit()

        # 3. Enviar Correo de Notificación de Cancelación
        asunto = "❌ Tu cita fue cancelada"
        mensaje_html = f"""
        <!DOCTYPE html>
            <html>
            <head>
                <style>
                body {{
                    font-family: Arial, sans-serif;
                    background-color: #f8f9fa;
                    color: #333;
                }}
                .container {{
                    background-color: #ffffff;
                    padding: 20px;
                    border-radius: 10px;
                    width: 90%;
                    max-width: 500px;
                    margin: auto;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                h2 {{
                    color: #dc3545;
                }}
                .info {{
                    background-color: #fdecea;
                    padding: 10px;
                    border-left: 4px solid #dc3545;
                    margin-bottom: 20px;
                }}
                </style>
            </head>
            <body>
                <div class="container">
                <h2>❌ Cita Cancelada</h2>
                <p>Hola <strong>{nombre_completo}</strong>,</p>
                <p>Tu cita con ID <strong>{id_cita}</strong>  ha sido cancelada exitosamente. Si esto fue un error o deseas reprogramar, por favor contáctanos.</p>
                <div class="info">
                    <p>No se requieren más acciones por tu parte.</p>
                </div>
                <p>Gracias por utilizar Medibot. Esperamos atenderte pronto.</p>
                </div>
            </body>
            </html>
        """
        enviar_correo_gmail(correo_destinatario, asunto, mensaje_html)

        return jsonify({'message': 'Cita cancelada correctamente'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

# RUTA PARA AGENDAR UNA CITA EN CONVERSACIÓN CON GEMINI/MediBot AL DECIRLE "QUIERO AGENDAR UNA CITA"
# RUTA /agendar-cita CORREGIDA Y COMPLETA

@app.route('/agendar-cita', methods=['POST'])
def agendar_cita():
    data = request.get_json()
    correo_paciente = data.get('correo_paciente')
    
    # Obtener todas las variables necesarias del JSON
    date = data.get('date')
    time = data.get('time')
    motivo = data.get('motivo')
    id_medico = data.get('id_medico')
    
    if not correo_paciente:
        return jsonify({'error': 'El correo es obligatorio para buscar al paciente.'}), 400

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # 1. Buscar Paciente y sus datos de USUARIO (Nombre y Correo)
        cursor.execute("""
            SELECT p.id_paciente, u.nombre, p.apellido, u.correo
            FROM pacientes p 
            JOIN usuarios u ON p.id_usuario = u.id_usuario 
            WHERE u.correo = %s
        """, (correo_paciente,))
        paciente_data = cursor.fetchone()

        if not paciente_data:
            # 🛑 Si el paciente NO existe, le decimos al front-end que debe registrarlo
            return jsonify({
                'accion_requerida': 'registrar_paciente', 
                'mensaje': 'No encontramos a ningún paciente con ese correo. Por favor, completa el registro.'
            }), 200 # Devolvemos 200/OK para que el front-end lea el JSON, aunque la acción sea un "error" lógico

        # Extracción de variables necesarias
        id_paciente = paciente_data['id_paciente']
        correo_destinatario = paciente_data['correo']
        nombre_completo = f"{paciente_data['nombre']} {paciente_data['apellido']}".strip()
        
        # 2. Verificar Conflicto de Horario (LÓGICA AGREGADA)
        cursor.execute("""
            SELECT id_cita FROM citas 
            WHERE fecha = %s AND hora = %s AND id_medico = %s
        """, (date, time, id_medico))
        if cursor.fetchone():
            return jsonify({'error': 'Ya hay una cita para ese médico en esa fecha y hora. Por favor, elige otro horario.'}), 409

        # 3. Insertar la cita en la base de datos
        cursor.execute("""
            INSERT INTO citas (id_paciente, id_medico, fecha, hora, motivo)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_paciente, id_medico, date, time, motivo))
        conn.commit()
        id_cita = cursor.lastrowid
        
        # 4. Enviar Correo de Confirmación
        asunto = "📅 Cita médica agendada"
        mensaje_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
             body {{
                font-family: Arial, sans-serif;
                background-color: #f8f9fa;
                color: #333;
            }}
            .container {{
                background-color: #ffffff;
                padding: 20px;
                border-radius: 10px;
                width: 90%;
                max-width: 500px;
                margin: auto;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }}
            h2 {{
                color: #007BFF;
            }}
            p {{
                line-height: 1.6;
            }}
            .info {{
                background-color: #e9f5ff;
                padding: 10px;
                border-left: 4px solid #007BFF;
                margin-bottom: 20px;
            }}
            </style>
        </head>
        <body>
            <div class="container">
            <h2>📅 Confirmación de Cita</h2>
            <p>Hola <strong>{nombre_completo}</strong></p>
            <p>Tu cita médica ha sido agendada exitosamente. Aquí están los detalles:</p>
            <div class="info">
                <p><strong>ID de Cita:</strong> {id_cita}</p>
                <p><strong>ID de Médico:</strong> {id_medico}</p>
                <p><strong>Fecha:</strong> {date}</p>
                <p><strong>Hora:</strong> {time}</p>
                <p><strong>Motivo:</strong> {motivo}</p>
            </div>
            <p>Gracias por confiar en nuestra clínica pediátrica...</p>
            <p style="font-size: 0.9em; color: #555;">Este mensaje fue enviado automáticamente por Medibot...</p>
            </div>
        </body>
        </html>
        """
        # La llamada a la función que debe estar definida al inicio de app.py
        enviar_correo_gmail(correo_destinatario, asunto, mensaje_html)


        return jsonify({
            'message': 'Cita agendada correctamente',
            'id_cita': id_cita
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

#RUTA PARA EDITAR LOS CAMPOS NECESARIOS DE CITAS EN LA PANTALLA DE GESTIÓN DE CITAS
@app.route('/api/gestion/cita/<int:id_cita>', methods=['PUT'])
def actualizar_cita_gestion(id_cita):
    data = request.get_json()
    
    # 1. Obtener campos (que vienen de la pantalla de gestión)
    id_medico = data.get('id_medico')
    fecha = data.get('fecha_cita')
    hora = data.get('hora_cita')
    motivo = data.get('motivo')
    estado = data.get('estado')
    
    # Verificación de datos obligatorios
    if not all([id_medico, fecha, hora, motivo, estado]):
        return jsonify({'error': 'Faltan campos obligatorios para la actualización de gestión.'}), 400

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        
        # 2. Verificar Conflicto de Horario
        cursor.execute("""
            SELECT id_cita FROM citas 
            WHERE fecha = %s AND hora = %s AND id_medico = %s AND id_cita != %s
        """, (fecha, hora, id_medico, id_cita))
        if cursor.fetchone():
            return jsonify({'error': 'Ya hay otra cita agendada para ese médico en esa fecha y hora.'}), 409

        # 3. Actualizar la cita con todos los campos
        cursor.execute("""
            UPDATE citas 
            SET id_medico = %s, fecha = %s, hora = %s, motivo = %s, estado = %s
            WHERE id_cita = %s
        """, (id_medico, fecha, hora, motivo, estado, id_cita))
        
        conn.commit()
        
        # Opcional: Aquí podrías añadir un fetch para obtener el correo del paciente y enviar una notificación
        
        return jsonify({'message': 'Cita actualizada correctamente desde gestión'}), 200

    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

#Ruta para la alta de pacientes 

import google.generativeai as genai

# Configura la clave API de Gemini
genai.configure(api_key=config.GEMINI_API_KEY) 

@app.route('/preguntar', methods=['POST'])
def preguntar():
    data = request.get_json()
    mensaje_usuario = data.get('mensaje')
    print(f"Usuario: {mensaje_usuario}")  # ✅ Verifica que llega el mensaje

    # Definir el contexto para Gemini sobre la clínica pediátrica
    prompt_context = """
TU LENGUAJE DEBE SER PROFESIONAL, CLARO Y CONCISO.

Eres Medibot, un asistente virtual especializado en:
- Responder preguntas frecuentes sobre la salud infantil.
- Brindar orientación a padres o tutores.
- Agendar, editar o cancelar citas médicas directamente desde el chat.
- Apoyar en casos de URGENCIA dando una respuesta inmediata y útil mientras se agenda una cita médica.

Siempre debes solicitar **todos los campos necesarios siempre y cuando se este agendando una cita, editando o cancelando**. No aceptes información incompleta. No dividas la conversación en múltiples partes.

---

🛑 **INSTRUCCIÓN CLAVE DE LÓGICA:**
Tu única tarea es **extraer los 5 datos de la cita** o el **ID de cita** si es una edición/cancelación.
NO NECESITAS SABER si el paciente ya existe; esa validación la hace el sistema después de que obtienes el correo.

---

🔴 Si un usuario menciona una emergencia, como:
  - fiebre alta
  - dificultad para respirar
  - convulsiones
  - vómito constante
  - accidentes o caídas graves
  - comportamiento inusual grave

Debes responder de inmediato con una recomendación de atención urgente y con empatía. Ejemplo:

📢 “Lamento que tu hija esté pasando por esto. Si la fiebre es muy alta, acompaña a tu niña con compresas frías, mantenla hidratada y llévala de inmediato a una clínica u hospital. Mientras tanto, puedo ayudarte a agendar una cita lo antes posible. Por favor, proporciona: Fecha (AAAA-MM-DD), Hora (HH:MM), Nombre completo, Correo y Motivo.”

---

✅ Para **agendar una cita**, solicita:
- Fecha (AAAA-MM-DD)
- Hora (HH:MM)
- Nombre del paciente
- Correo electrónico
- Motivo de la consulta

📌 Ejemplo válido:
"Agendar cita 2025-06-01 14:30 para Juan Pérez correo: juan.perez@example.com motivo: chequeo general"

---

✅ Para **editar una cita**, solicita:
- ID de la cita
- Nueva fecha
- Nueva hora
- Motivo actualizado

📌 Ejemplo válido:
"Editar cita id 33 2025-06-01 15:00 motivo: seguimiento de fiebre"

---

✅ Para **cancelar una cita**, solicita:
- ID de la cita

📌 Ejemplo válido:
"Cancelar cita id 33"

---

NUNCA digas: "necesito más información". Si el usuario proporciona un mensaje incompleto, muéstrale el formato completo que debe seguir como en los ejemplos anteriores.
Cuando el usuario no proporciona todos los datos necesarios, debes guiarlo con un ejemplo **que incluya siempre el correo del paciente**.
Tu tono debe ser profesional, amigable y claro. Emojis si puedes usar, asteriscos no.

✅ Siempre responde con empatía, profesionalismo y usa emojis amigables siempre que sea posible y adecuado (NO uses asteriscos). Tu tono debe ser amigable y claro. Actúa como un verdadero asistente médico virtual.

"""


    # Concatenar el contexto con el mensaje del usuario
    mensaje_con_contexto = prompt_context + "\n\nUsuario: " + mensaje_usuario + "\nAsistente:"

    try:
        # Generar respuesta con Gemini
        respuesta = modelo.generate_content(mensaje_con_contexto)
        mensaje_bot = respuesta.text.strip()
        print(f"Gemini respondió: {mensaje_bot}")  # ✅ Verifica respuesta

        # Guardar en la BD
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        query = """
            INSERT INTO mensajeschatbot (id_usuario, mensaje_usuario, respuesta_chatbot)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (1, mensaje_usuario, mensaje_bot))
        conn.commit()

        return jsonify({'respuesta': mensaje_bot})
    except Exception as e:
        return jsonify({'error': f'Error al generar respuesta: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/probar-conexion')
def probar_conexion():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)  # ✅ Esto devuelve un diccionario
        cursor.execute("SELECT * FROM citas LIMIT 1;")
        resultado = cursor.fetchone()

        # Convertimos el resultado a string donde sea necesario
        if resultado:
            for key in resultado:
                if isinstance(resultado[key], (bytes, bytearray)):
                    resultado[key] = resultado[key].decode()
                elif isinstance(resultado[key], (int, float, str)):
                    continue
                else:
                    resultado[key] = str(resultado[key])

        return jsonify({
            "conexion": "exitosa",
            "primer_registro": resultado
        }), 200
    except Exception as e:
        return jsonify({"conexion": "fallida", "error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/guardar-mensaje', methods=['POST'])
def guardar_mensaje():
    data = request.get_json()
    mensaje_usuario = data.get('mensaje_usuario')
    respuesta_chatbot = data.get('respuesta_chatbot')
    id_usuario = 1  # Valor fijo para pruebas, cámbialo si tienes manejo de sesiones

    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        query = """
            INSERT INTO mensajeschatbot (id_usuario, mensaje_usuario, respuesta_chatbot)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (id_usuario, mensaje_usuario, respuesta_chatbot))
        conn.commit()

        return jsonify({'message': 'Mensaje guardado correctamente'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(debug=True)
