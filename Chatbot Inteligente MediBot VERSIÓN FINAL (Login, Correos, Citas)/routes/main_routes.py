# =====================================================================
# 1. RUTAS DE NAVEGACIÓN (HTML)
# =====================================================================
# routes/main_routes.py
from flask import (
    Blueprint, render_template, request, redirect, url_for, session, jsonify
)
import database as db  # Importa tu módulo de base de datos

# Definimos el Blueprint
# Le decimos dónde están los templates (HTML) y static (CSS/JS)
main_bp = Blueprint(
    'main_bp', __name__,
    template_folder='../templates',
    static_folder='../static'
)

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form.get('correo')
        password = request.form.get('password')

        try:
            # 🟢 Llama a la función de la base de datos
            usuario = db.get_user_for_login(correo, password)
            
            if usuario:
                rol_usuario = usuario['rol']
                if rol_usuario == 'Médico' or rol_usuario == 'Administrador':
                    session['user_id'] = usuario['id_usuario']
                    session['nombre'] = usuario['nombre']
                    session['rol'] = usuario['rol']
                    return redirect(url_for('main_bp.gestion_citas')) 
                else:
                    return render_template('login.html', error='Acceso denegado. Esta sección es solo para personal autorizado.')
            else:
                return render_template('login.html', error='Credenciales inválidas')
        
        except Exception as e:
            return render_template('login.html', error=f'Error: {str(e)}')

    return render_template('login.html')

@main_bp.route('/') #Originalmente se definían como @app.route (......), ahora como estamos usando blueprints se usa main_bp.route
def principal():
    return render_template('Principal.html')

@main_bp.route('/gestión-pacientes')
def gestión_pacientes():
    return render_template('gestión-Pacientes.html')

@main_bp.route('/quienes-somos')
def quienes_somos():
    return render_template('Quienes-somos.html')

@main_bp.route('/chatbot')
def chatbot():
    return render_template('MediBot.html')

@main_bp.route('/alta-usuarios')
def alta_usuarios():
    return render_template('alta-usuarios.html')

@main_bp.route('/gestion-citas')
def gestion_citas():
    return render_template('Gestión-Citas.html')

@main_bp.route('/gestion-medicos')
def gestion_medicos():
    return render_template('Gestión-Médicos.html')

@main_bp.route('/gestion-usuarios')
def gestion_usuarios():
    return render_template('Gestión-Usuarios.html')
