// ==================================================================
// ** NUEVO: Variables para manejar el estado de la conversación **
// ==================================================================
let estadoConversacion = 'inicio'; // Puede ser 'inicio' o 'registrando'
let datosCitaTemporal = {}; // Guarda los datos de la cita mientras se registra al paciente

function guardarMensaje(mensaje_usuario, mensaje_bot) {
    fetch('http://127.0.0.1:5000/guardar-mensaje', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            mensaje_usuario: mensaje_usuario,
            respuesta_chatbot: mensaje_bot
        })
    })
    .then(response => response.json())
    .then(data => console.log('Conversación guardada:', data))
    .catch(error => console.error('Error al guardar conversación:', error));
}

// ==================================================================
// ** MODIFICADO: La función sendMessage ahora es más inteligente **
// ==================================================================
function sendMessage() {
    const userInput = document.getElementById('user-input');
    const message = userInput.value.trim();

    if (message === "") return;

    addMessage(message, 'user');
    userInput.value = "";

    // ** LÓGICA NUEVA: Comprobar si estamos en medio de un registro **
    if (estadoConversacion === 'registrando') {
        const datosRegistro = message.split(',');
        if (datosRegistro.length < 4) {
            addMessage("Por favor, proporciona todos los datos en el orden correcto: Apellido, Fecha de Nacimiento (YYYY-MM-DD), Dirección y Teléfono, separados por comas. \n\n*Ejemplo: Carrillo Juárez, 2005-01-04, Rincón de los Sabinos #111, 8135093723*", 'bot');
            return; // Esperamos a que el usuario corrija
        }
        // Si los datos son correctos, llamamos a la función para registrar y agendar
        registrarYAgendar(datosRegistro);
        return; // Detenemos aquí para no enviar a Gemini
    }

    // --- Flujo normal de la conversación ---
    
    // Intención: Agendar cita
    if (message.toLowerCase().includes("agendar cita")) {
        const fechaMatch = message.match(/\d{4}-\d{2}-\d{2}/);
        const horaMatch = message.match(/\d{2}:\d{2}/);
        const nombreMatch = message.match(/para\s(.*)\s+correo/i); // Corregido para capturar mejor el nombre
        const correoMatch = message.match(/correo[:\s]+([^\s]+)/i);
        const motivoMatch = message.match(/motivo[:\s]+(.+)/i);

        if (fechaMatch && horaMatch && nombreMatch && correoMatch && motivoMatch) {
            const nombrePaciente = nombreMatch[1].trim();
            const correoPaciente = correoMatch[1].trim();
            const motivo = motivoMatch[1].trim();
            scheduleAppointment(fechaMatch[0], horaMatch[0], nombrePaciente, correoPaciente, motivo);
            return;
        } else {
            addMessage("Por favor proporciona todos los datos con el formato correcto. \n\n*Ejemplo: Agendar cita 2025-05-01 10:00 para Juan Pérez correo juan@gmail.com motivo: Revisión general*", 'bot');
            return;
        }
    }

    // Intención: Editar cita
    if (message.toLowerCase().includes("editar cita")) {
        const idMatch = message.match(/id\s+(\d+)/i);
        const fechaMatch = message.match(/\d{4}-\d{2}-\d{2}/);
        const horaMatch = message.match(/\d{2}:\d{2}/);
        const motivoMatch = message.match(/motivo[:\s]+(.+)/i);

        if (idMatch && fechaMatch && horaMatch && motivoMatch) {
            editAppointment(parseInt(idMatch[1]), fechaMatch[0], horaMatch[0], motivoMatch[1].trim());
            return;
        } else {
            addMessage("Formato incorrecto. Ejemplo: Editar cita id 33 2025-06-01 15:00 motivo: seguimiento de fiebre", 'bot');
            return;
        }
    }
    
    // Intención: Cancelar cita
    if (message.toLowerCase().includes("cancelar cita")) {
        const idMatch = message.match(/id\s+(\d+)/i);
        if (idMatch) {
            cancelAppointment(parseInt(idMatch[1]));
            return;
        } else {
            addMessage("Formato incorrecto. Ejemplo: Cancelar cita id 33", 'bot');
            return;
        }
    }

    // Si no es una acción específica, se envía a Gemini
    fetch('/preguntar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensaje: message })
    })
    .then(response => response.json())
    .then(data => {
        const respuesta = data.respuesta;
        addMessage(respuesta, 'bot');
        guardarMensaje(message, respuesta);
    })
    .catch(error => {
        console.error('Error al comunicarse con el backend:', error);
        addMessage("Hubo un error al contactar al servidor.", 'bot');
    });
}

function closeChat() {
    window.location.href = "/"; 
}

// ==================================================================
// ** MODIFICADO: La función scheduleAppointment ahora cambia el estado **
// ==================================================================
function scheduleAppointment(date, time, nombrePaciente, correoPaciente, motivo) {
    const appointmentData = {
        date: date,
        time: time,
        nombre_paciente: nombrePaciente,
        correo_paciente: correoPaciente,
        motivo: motivo,
        id_medico: 3
    };

    fetch('http://127.0.0.1:5000/agendar-cita', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(appointmentData),
    })
    .then(response => response.json())
    .then(data => {
        if (data.accion_requerida === 'registrar_paciente') {
            addMessage("Veo que eres un paciente nuevo. Para continuar, por favor, proporciona los siguientes datos en este orden y separados por comas: Apellido, Fecha de Nacimiento (YYYY-MM-DD), Dirección, Teléfono.                                   \n\nEjemplo: Carrillo Juárez, 2005-01-04, Rincón de los Sabinos #111, 8135093723", 'bot');
            // ** CAMBIO CLAVE: Guardamos el estado y los datos **
            estadoConversacion = 'registrando';
            datosCitaTemporal = appointmentData;
        } else if (data.error) {
            addMessage(`❌ No se pudo agendar: ${data.error}`, 'bot');
        } else {
            addMessage(`✅ Cita agendada exitosamente. ID de Cita: ${data.id_cita}`, 'bot');
        }
    })
    .catch(error => {
        addMessage('❌ Error de conexión al intentar agendar la cita.', 'bot');
        console.error('Error:', error);
    });
}

// ==================================================================
// ** NUEVO: Función para registrar al paciente y luego agendar la cita **
// ==================================================================
function registrarYAgendar(datosRegistro) {
    const nombreCompleto = datosCitaTemporal.nombre_paciente;
    const partesNombre = nombreCompleto.split(' ');
    const nombre = partesNombre[0];
    
    const nuevoPaciente = {
        nombre: nombre,
        apellido: datosRegistro[0].trim(),
        correo: datosCitaTemporal.correo_paciente,
        fecha_nacimiento: datosRegistro[1].trim(),
        direccion: datosRegistro[2].trim(),
        telefono: datosRegistro[3].trim()
    };

    // 1. Llamada para registrar al nuevo paciente
    fetch('http://127.0.0.1:5000/api/registrar-paciente', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(nuevoPaciente)
    })
    .then(response => response.json())
    .then(dataRegistro => {
        if (dataRegistro.error) {
            addMessage(`❌ Error en el registro: ${dataRegistro.error}`, 'bot');
            estadoConversacion = 'inicio'; // Reseteamos el estado
            return;
        }

        addMessage(`✅ ¡Registro exitoso! Ahora procesando tu cita...`, 'bot');
        
        // 2. Si el registro fue exitoso, volvemos a llamar a scheduleAppointment.
        // Como el paciente ya existe, esta vez agendará la cita directamente.
        scheduleAppointment(
            datosCitaTemporal.date,
            datosCitaTemporal.time,
            datosCitaTemporal.nombre_paciente,
            datosCitaTemporal.correo_paciente,
            datosCitaTemporal.motivo
        );

        // Reseteamos el estado para la próxima conversación
        estadoConversacion = 'inicio';
        datosCitaTemporal = {};
    })
    .catch(error => {
        addMessage('❌ Hubo un error de conexión durante el registro.', 'bot');
        estadoConversacion = 'inicio';
    });
}

// ------------------------------------------------------------------
// 🟢 FUNCIONES DE EDICIÓN Y CANCELACIÓN CORREGIDAS Y SIMPLIFICADAS
// ------------------------------------------------------------------

function editAppointment(appointmentId, newDate, newTime, newMotivo) {
    const updatedData = {
        fecha_cita: newDate,
        hora_cita: newTime,
        motivo: newMotivo
    };

    fetch(`http://127.0.0.1:5000/api/cita/${appointmentId}`, { // 🟢 Usa la nueva ruta RESTful
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updatedData),
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            addMessage(`❌ Error al editar: ${data.error}`, 'bot');
        } else {
            addMessage(`✅ Tu cita ha sido actualizada para el ${data.newDate} a las ${data.newTime}.`, 'bot');
        }
    })
    .catch(error => {
        addMessage('❌ Error de conexión al actualizar la cita.', 'bot');
        console.error('Error:', error);
    });
}

// Función para cancelar una cita, conectándose al backend (ejemplo)
function cancelAppointment(appointmentId) {
    fetch(`http://127.0.0.1:5000/api/cita/${appointmentId}`, { // 🟢 Usa la nueva ruta RESTful
        method: 'DELETE',
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            addMessage(`❌ Error al cancelar: ${data.error}`, 'bot');
        } else {
            addMessage('✅ Tu cita ha sido cancelada exitosamente.', 'bot');
        }
    })
    .catch(error => {
        addMessage('❌ Error de conexión al cancelar la cita.', 'bot');
        console.error('Error:', error);
    });
}

// Función para agregar mensajes al chat
/**function addMessage(message, sender) {
    const chatBox = document.getElementById('chat-box');
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', sender);

    // Crear la burbuja de mensaje
    const bubbleDiv = document.createElement('div');
    bubbleDiv.classList.add('bubble');
    bubbleDiv.textContent = message;

    // Crear la imagen del avatar
    const avatarDiv = document.createElement('img');
    avatarDiv.classList.add('avatar');
    avatarDiv.src = sender === 'user' ? 'imagenes/icono usuario.jpg' : 'imagenes/icono chatbot.jpeg'; // Asegúrate de tener estas imágenes

    // Añadir la imagen y la burbuja al mensaje
    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(bubbleDiv);
    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight; // Desplazar hacia abajo
}*/
// Función para mostrar la respuesta del bot




// EN SCRIPT.JS - REEMPLAZA TU BLOQUE DOMContentLoaded CON ESTE

document.addEventListener("DOMContentLoaded", () => {
    // 1. Lógica que ya tenías:
    showCurrentDate();
    document.getElementById("send-button").addEventListener("click", sendMessage);
    document.getElementById("user-input").addEventListener("keypress", function (e) {
        if (e.key === "Enter") {
            sendMessage();
        }
    });

    // 2. Lógica que movimos desde el HTML:
    //    Esto se encarga de iniciar el chat si vienes desde la página principal.
    const urlParams = new URLSearchParams(window.location.search);
    const pregunta = urlParams.get('pregunta');
    
    if (pregunta) {
        const preguntaDecodificada = decodeURIComponent(pregunta);
        const userInput = document.getElementById('user-input');
        
        userInput.value = preguntaDecodificada; // Ponemos la pregunta en el input
        sendMessage(); // Enviamos el mensaje para iniciar la conversación
    }
});

function showCurrentDate() {
    const chatBox = document.getElementById('chat-box');
    const dateDiv = document.createElement('div');
    dateDiv.classList.add('date');

    const now = new Date();
    const options = { 
        year: 'numeric', 
        month: '2-digit', 
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    };

    dateDiv.textContent = "Chat iniciado el " + now.toLocaleDateString('es-ES', options);
    chatBox.appendChild(dateDiv);
}


function getTimeAgo(time) {
    const now = new Date();
    const seconds = Math.floor((now - time) / 1000);

    if (seconds < 60) {
        return `hace ${seconds} segundo${seconds !== 1 ? 's' : ''}`;
    }

    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) {
        return `hace ${minutes} minuto${minutes !== 1 ? 's' : ''}`;
    }

    const hours = Math.floor(minutes / 60);
    if (hours < 24) {
        return `hace ${hours} hora${hours !== 1 ? 's' : ''}`;
    }

    const days = Math.floor(hours / 24);
    return `hace ${days} día${days !== 1 ? 's' : ''}`;
}


let lastBotMessageTime = null;

function addMessage(message, sender) {
    const chatBox = document.getElementById('chat-box');
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', sender);

    // Crear la imagen del avatar
    const avatarDiv = document.createElement('img');
    avatarDiv.classList.add('avatar');
    avatarDiv.src = sender === 'user' ? USER_AVATAR : BOT_AVATAR;

    // Contenedor para la burbuja y el timestamp
    const contentDiv = document.createElement('div');
    contentDiv.classList.add('bubble-container');

    // Crear la burbuja de mensaje
    const bubbleDiv = document.createElement('div');
    bubbleDiv.classList.add('bubble');
    
    // ******************************************************
    // *** CÓDIGO MODIFICADO PARA RESTAURAR MARKDOWN ***
    // ******************************************************
    if (sender === 'bot') {
        // Usamos marked.parse() para convertir *negritas* y **listas** a HTML.
        // Y usamos .innerHTML para que el navegador lo muestre como HTML.
        try {
            // marked.js también maneja saltos de línea y listas, lo que da estructura
            bubbleDiv.innerHTML = marked.parse(message); 
        } catch (e) {
             // En caso de fallo de marked, al menos muestra el texto plano
            bubbleDiv.textContent = message;
            console.error("Error al parsear Markdown con marked.js:", e);
        }
    } else {
        // Los mensajes del usuario se muestran como texto plano.
        bubbleDiv.textContent = message;
    }
    // ******************************************************

    contentDiv.appendChild(bubbleDiv);

    // Agregar tiempo debajo de la burbuja si es del bot
    if (sender === 'bot') {
        const timeAgoSpan = document.createElement('span');
        timeAgoSpan.classList.add('time-ago');
        const timestamp = new Date();
        timeAgoSpan.setAttribute('data-timestamp', timestamp.getTime());
        timeAgoSpan.textContent = getTimeAgo(timestamp);
        contentDiv.appendChild(timeAgoSpan);

        // Actualizar el tiempo cada 10 segundos
        setInterval(() => {
            timeAgoSpan.textContent = getTimeAgo(new Date(parseInt(timeAgoSpan.getAttribute('data-timestamp'))));
        }, 10000);
    }

    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(contentDiv);
    chatBox.appendChild(messageDiv);

    // Desplazar hacia abajo después de agregar el mensaje
    setTimeout(() => {
        chatBox.scrollTop = chatBox.scrollHeight;
    }, 0);
}