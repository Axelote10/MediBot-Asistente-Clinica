# utils/security.py
from functools import wraps
from flask import session, jsonify, abort

def permission_required(permiso):
    """
    Un decorador para verificar si el usuario en sesión tiene un permiso específico.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Obtener la lista de permisos de la sesión
            permisos_usuario = session.get('permisos', [])
            
            # Verificar si el permiso requerido está en la lista
            if permiso not in permisos_usuario:
                # Si no lo tiene, devolver un error 403 (Prohibido)
                return jsonify({'error': 'Acceso prohibido. No tienes los permisos necesarios.'}), 403
            
            # Si tiene el permiso, ejecutar la ruta normalmente
            return f(*args, **kwargs)
        return decorated_function
    return decorator