# routes/chatbot_routes.py
from flask import Blueprint, jsonify, request, session
import database as db  # Importa nuestro módulo de base de datos
import config          # Importa nuestras claves secretas
import google.generativeai as genai

# Importaciones para el correo
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 1. Definir el Blueprint
chatbot_bp = Blueprint('chatbot_bp', __name__)

# 2. Configuración de Gemini y Modelo (Lógica movida de app.py)
try:
    genai.configure(api_key=config.GEMINI_API_KEY) 
    modelo = genai.GenerativeModel('gemini-2.5-flash') 
except Exception as e:
    print(f"ERROR: No se pudo configurar la API de Gemini. Revisa config.py. Error: {e}")
    modelo = None

# --- 3. FUNCIÓN DE NOTIFICACIONES A TRÁVES DE GMAIL ---
def enviar_correo_gmail(destinatario, asunto, mensaje_html):
    remitente = 'axelote594@gmail.com'
    password = config.GMAIL_PASSWORD # Usa config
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
        print(f"✅ Correo enviado a {destinatario}")
    except Exception as e:
        print(f"❌ Error al enviar correo: {e}")


# --- CONFIGURACIÓN DE GEMINI ---
try:
    genai.configure(api_key=config.GEMINI_API_KEY) 
    modelo = genai.GenerativeModel('gemini-2.5-flash') 
except Exception as e:
    print(f"ERROR: No se pudo configurar la API de Gemini. Revisa config.py. Error: {e}")
    modelo = None


# =====================================================================
# 4. RUTAS API PARA CHATBOT (MediBot)
# =====================================================================

@chatbot_bp.route('/preguntar', methods=['POST'])
def preguntar():
    if not modelo:
        return jsonify({'error': 'Error: El modelo de IA no está disponible.'}), 500
        
    data = request.get_json()
    mensaje_usuario = data.get('mensaje')
    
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
    mensaje_con_contexto = prompt_context + "\n\nUsuario: " + mensaje_usuario + "\nAsistente:"

    try:
        respuesta = modelo.generate_content(mensaje_con_contexto)
        mensaje_bot = respuesta.text.strip()
        
        # Guardar chat en segundo plano (sin esperar a la DB para responder)
        # Usamos la función de la base de datos
        db.save_chat_message(session.get('user_id'), mensaje_usuario, mensaje_bot) 
        
        return jsonify({'respuesta': mensaje_bot})
    except Exception as e:
        return jsonify({'error': f'Error al generar respuesta: {str(e)}'}), 500

@chatbot_bp.route('/agendar-cita', methods=['POST'])
def chatbot_agendar_cita():
    data = request.get_json()
    correo_paciente = data.get('correo_paciente')
    date = data.get('date')
    time = data.get('time')
    id_medico = data.get('id_medico')
    motivo = data.get('motivo')
    
    try:
        # 1. Buscar paciente
        paciente_data = db.find_patient_by_email(correo_paciente)

        if not paciente_data:
            # Si no existe, pedir registro
            return jsonify({
                'accion_requerida': 'registrar_paciente', 
                'mensaje': 'No encontramos a ningún paciente con ese correo. Por favor, completa el registro.'
            }), 200 # 200 para que el front lea el JSON

        # 2. Si existe, verificar conflicto de horario
        if db.check_cita_conflict(date, time, id_medico):
            return jsonify({'error': 'Ya hay una cita para ese médico en esa fecha y hora.'}), 409

        # 3. Crear la cita
        id_paciente = paciente_data['id_paciente']
        id_cita = db.create_new_cita(id_paciente, id_medico, date, time, motivo)
        
        # 4. Enviar Correo
        nombre_completo = f"{paciente_data['nombre']} {paciente_data['apellido']}".strip()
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
        enviar_correo_gmail(correo_paciente, asunto, mensaje_html)

        return jsonify({'message': 'Cita agendada correctamente', 'id_cita': id_cita}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@chatbot_bp.route('/api/registrar-paciente', methods=['POST'])
def chatbot_registrar_paciente():
    try:
        id_paciente_nuevo = db.create_new_paciente_from_chat(request.get_json())
        return jsonify({
            'mensaje': 'Paciente registrado con éxito.', 
            'id_paciente': id_paciente_nuevo
        }), 201
    except Exception as e:
        if "Duplicate entry" in str(e):
             return jsonify({'error': 'El correo electrónico ya está registrado.'}), 409
        return jsonify({'error': str(e)}), 500

@chatbot_bp.route('/api/cita/<int:id_cita>', methods=['PUT', 'DELETE'])
def manejar_cita_chatbot(id_cita):
    
    # --- LÓGICA DE EDICIÓN (PUT) ---
    if request.method == 'PUT':
        data = request.get_json()
        fecha = data.get('fecha_cita')
        hora = data.get('hora_cita')
        motivo = data.get('motivo')

        if not all([fecha, hora, motivo]):
            return jsonify({'error': 'Faltan datos para la actualización.'}), 400

        try:
            cita_data = db.get_cita_details_for_email(id_cita)
            id_medico = cita_data['id_medico']
            
            if db.check_cita_conflict(fecha, hora, id_medico, id_cita_to_exclude=id_cita):
                return jsonify({'error': 'Ya hay otra cita agendada en esa fecha y hora.'}), 409

            db.update_cita_from_chatbot(id_cita, data)
            
            nombre_completo = f"{cita_data['nombre']} {cita_data['apellido']}".strip()
            correo_destinatario = cita_data['correo']
            asunto = "✏️ Tu Cita médica ha sido modificada"
            mensaje_html = f"""
            <!DOCTYPE html>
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
            if "Cita no encontrada" in str(e):
                return jsonify({'error': str(e)}), 404
            return jsonify({'error': str(e)}), 500

    # --- LÓGICA DE CANCELACIÓN (DELETE) ---
    if request.method == 'DELETE':
        try:
            cita_data = db.get_cita_details_for_email(id_cita)
            nombre_completo = cita_data['nombre_completo']
            correo_destinatario = cita_data['correo']

            db.delete_cita(id_cita)
            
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
            if "Cita no encontrada" in str(e):
                return jsonify({'error': str(e)}), 404
            return jsonify({'error': str(e)}), 500
        
        
# --- RUTAS DE PRUEBA Y GUARDADO ---

@chatbot_bp.route('/probar-conexion')
def probar_conexion():
    try:
        resultado = db.test_connection()
        return jsonify({"conexion": "exitosa", "primer_registro": resultado}), 200
    except Exception as e:
        return jsonify({"conexion": "fallida", "error": str(e)}), 500

@chatbot_bp.route('/guardar-mensaje', methods=['POST'])
def guardar_mensaje():
    data = request.get_json()
    try:
        db.save_chat_message(
            session.get('user_id'), # Usa el ID de la sesión
            data.get('mensaje_usuario'), 
            data.get('respuesta_chatbot')
        )
        return jsonify({'message': 'Mensaje guardado correctamente'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
