
# =====================================================================
# 1. RUTAS API PARA GESTIÓN (PANTALLAS DE ADMINISTRACIÓN)
# =====================================================================

# --- API de Citas (Gestión) ---
# routes/admin_routes.py
from flask import Blueprint, jsonify, request
import database as db  # Importa tu módulo de base de datos
from datetime import datetime, time, date, timedelta # Necesario para formatear fechas

# Definimos el Blueprint
admin_bp = Blueprint('admin_bp', __name__)
@admin_bp.route('/api/citas', methods=['GET'])
def api_citas():
    try:
        citas = db.get_all_citas()
        return jsonify(citas)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/api/gestion/cita/<int:id_cita>', methods=['PUT']) 
def api_actualizar_cita_gestion(id_cita):
    data = request.get_json()
    try:
        if not all([data.get('id_medico'), data.get('fecha_cita'), data.get('hora_cita'), data.get('estado')]):
            return jsonify({'error': 'Faltan campos obligatorios.'}), 400
        
        # Verificar conflicto de horario
        if db.check_cita_conflict(data.get('fecha_cita'), data.get('hora_cita'), data.get('id_medico'), id_cita_to_exclude=id_cita):
            return jsonify({'error': 'Ya hay una cita para ese médico en esa fecha y hora.'}), 409

        db.update_cita_from_gestion(id_cita, data)
        return jsonify({'message': 'Cita actualizada correctamente desde gestión'}), 200
    
    except Exception as e:
        if "Cita no encontrada" in str(e):
            return jsonify({'error': str(e)}), 404
        return jsonify({'error': str(e)}), 500

# --- API de Pacientes (Gestión) ---

@admin_bp.route('/api/pacientes', methods=['GET']) #Originalmente se definían como @app.route (......), ahora como estamos usando blueprints se usa admin_bp.route
def api_pacientes():
    try:
        pacientes = db.get_all_pacientes()
        return jsonify(pacientes)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/api/paciente/<int:id_usuario>', methods=['PUT'])
def api_actualizar_paciente(id_usuario):
    try:
        db.update_paciente(id_usuario, request.get_json())
        return jsonify({'message': 'Paciente actualizado correctamente'}), 200
    except Exception as e:
        if "Usuario no encontrado" in str(e):
            return jsonify({'error': str(e)}), 404
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/api/paciente/<int:id_usuario>', methods=['DELETE'])
def api_eliminar_paciente(id_usuario):
    try:
        db.delete_user(id_usuario) # La DB se encarga de la cascada
        return jsonify({'message': 'Paciente y sus registros asociados eliminados'}), 200
    except Exception as e:
        if "Usuario no encontrado" in str(e):
            return jsonify({'error': str(e)}), 404
        return jsonify({'error': str(e)}), 500

# --- API de Médicos (Gestión) ---

@admin_bp.route('/api/medicos', methods=['GET'])
def api_medicos():
    try:
        medicos = db.get_all_medicos()
        return jsonify(medicos)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/api/medico/<int:id_usuario>', methods=['PUT'])
def api_actualizar_medico(id_usuario):
    try:
        db.update_medico(id_usuario, request.get_json())
        return jsonify({'message': 'Médico actualizado correctamente'}), 200
    except Exception as e:
        if "Médico no encontrado" in str(e):
            return jsonify({'error': str(e)}), 404
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/api/medico/<int:id_usuario>', methods=['DELETE'])
def api_eliminar_medico(id_usuario):
    try:
        db.delete_user(id_usuario) # La DB se encarga de la cascada
        return jsonify({'message': 'Médico y sus registros asociados eliminados'}), 200
    except Exception as e:
        if "Usuario no encontrado" in str(e):
            return jsonify({'error': str(e)}), 404
        return jsonify({'error': str(e)}), 500

# --- API de Usuarios (Gestión y Alta) ---

@admin_bp.route('/api/usuarios', methods=['GET', 'POST'])
def api_usuarios():
    # --- CREAR NUEVO USUARIO (POST) ---
    if request.method == 'POST':
        data = request.get_json()
        rol = data.get('rol')
        
        # Validación básica
        if not all([data.get('nombre'), data.get('correo'), data.get('contraseña'), rol]):
            return jsonify({'error': 'Nombre, correo, contraseña y rol son obligatorios.'}), 400
        
        # Validación de campos específicos de rol
        if rol == 'Paciente' and not all([data.get('apellido'), data.get('fecha_nacimiento')]):
            return jsonify({'error': 'Apellido y fecha de nacimiento son obligatorios para pacientes.'}), 400
        if rol == 'Médico' and not all([data.get('apellido'), data.get('especialidad'), data.get('horario_disponible')]):
            return jsonify({'error': 'Apellido, especialidad y horario son obligatorios para médicos.'}), 400
            
        try:
            id_nuevo = db.create_new_user(data)
            return jsonify({
                'mensaje': f'Usuario {rol} creado con éxito', 
                'id_usuario': id_nuevo,
                'rol': rol
            }), 201
        except Exception as e:
            if "El correo electrónico ya está registrado" in str(e):
                return jsonify({'error': str(e)}), 409
            return jsonify({'error': str(e)}), 500

    # --- OBTENER TODOS LOS USUARIOS (GET) ---
    try:
        usuarios = db.get_all_usuarios()
        return jsonify(usuarios)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
#Actualizar usuario
@admin_bp.route('/api/usuario/<int:id_usuario>', methods=['PUT'])
def api_actualizar_usuario(id_usuario):
    data = request.get_json()
    if not all([data.get('nombre'), data.get('correo')]):
        return jsonify({'error': 'Nombre y Correo son obligatorios.'}), 400
    
    try:
        db.update_usuario(id_usuario, data)
        return jsonify({'message': 'Usuario actualizado correctamente'}), 200
    except Exception as e:
        if "Usuario no encontrado" in str(e):
            return jsonify({'error': str(e)}), 404
        if "El correo electrónico ya está en uso" in str(e):
            return jsonify({'error': str(e)}), 409
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/api/usuario/<int:id_usuario>', methods=['DELETE'])
def api_eliminar_usuario(id_usuario):
    try:
        db.delete_user(id_usuario)
        return jsonify({'message': 'Usuario y todos sus registros asociados eliminados'}), 200
    except Exception as e:
        if "Usuario no encontrado" in str(e):
            return jsonify({'error': str(e)}), 404
        return jsonify({'error': str(e)}), 500
