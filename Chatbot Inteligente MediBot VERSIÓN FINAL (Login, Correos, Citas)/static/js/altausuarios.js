//Archivo que se encarga del correcto funcionamiento de la alta de usuarios en las pantallas de administración
document.addEventListener('DOMContentLoaded', () => {
    const rolSelect = document.getElementById('rol');
    const camposPaciente = document.getElementById('campos-paciente');
    const camposMedico = document.getElementById('campos-medico');
    const form = document.getElementById('formulario-usuario');
    const mensaje = document.getElementById('mensaje');

    // Mostrar/ocultar campos según el rol
    rolSelect.addEventListener('change', () => {
        const rol = rolSelect.value;
        camposPaciente.style.display = (rol === 'Paciente') ? 'block' : 'none';
        camposMedico.style.display = (rol === 'Médico') ? 'block' : 'none';

        // Hacer requeridos los campos específicos si se muestra la sección
        document.getElementById('apellido').required = (rol === 'Paciente');
        document.getElementById('fecha_nacimiento').required = (rol === 'Paciente');
        document.getElementById('especialidad').required = (rol === 'Médico');
        document.getElementById('horario').required = (rol === 'Médico');
    });

    // Enviar formulario al backend
    form.addEventListener('submit', (event) => {
        event.preventDefault(); // Evitar envío normal
        mensaje.textContent = 'Guardando...';

        const datosUsuario = {
            nombre: document.getElementById('nombre').value,
            correo: document.getElementById('correo').value,
            contraseña: document.getElementById('contraseña').value,
            telefono: document.getElementById('telefono').value,
            rol: rolSelect.value,
        };

        // Añadir datos específicos según el rol
        if (datosUsuario.rol === 'Paciente') {
            datosUsuario.apellido = document.getElementById('apellido').value;
            datosUsuario.fecha_nacimiento = document.getElementById('fecha_nacimiento').value;
            datosUsuario.direccion = document.getElementById('direccion').value;
        } else if (datosUsuario.rol === 'Médico') {
            datosUsuario.apellido = document.getElementById('apellido_medico').value;
            datosUsuario.especialidad = document.getElementById('especialidad').value;
            datosUsuario.horario_disponible = document.getElementById('horario_disponible').value;
            // Podrías necesitar el correo del médico aquí también si es diferente al de usuario
            // datosUsuario.correo_medico = datosUsuario.correo; 
        }

        // Llamada fetch a una nueva ruta del backend
        fetch('/api/altausuarios', { // Necesitarás crear esta ruta en app.py
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(datosUsuario)
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                mensaje.textContent = `❌ Error: ${data.error}`;
                mensaje.style.color = 'red';
            } else {
                mensaje.textContent = `✅ Usuario ${data.rol} guardado con éxito (ID: ${data.id_usuario})`;
                mensaje.style.color = 'green';
                form.reset(); // Limpiar formulario
                camposPaciente.style.display = 'none'; // Ocultar campos específicos
                camposMedico.style.display = 'none';
            }
        })
        .catch(error => {
            mensaje.textContent = `❌ Error de conexión: ${error}`;
            mensaje.style.color = 'red';
        });
    });

    // Aquí podrías añadir lógica para cargar y mostrar usuarios existentes en una tabla
});