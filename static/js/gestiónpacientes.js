// EN altapacientes.js - CÓDIGO CORREGIDO Y COMPLETO
document.addEventListener("DOMContentLoaded", () => {
    const tabla = document.getElementById("tabla-pacientes");
    const buscador = document.getElementById("buscar");
    let pacientesData = [];

    function mostrarPacientes(lista) {
        tabla.innerHTML = ""; 

        lista.forEach((paciente, index) => {
            const fila = document.createElement("tr");
            
            const idAccion = paciente.id_usuario; 
            
            // 🟢 La fecha que viene del backend ya está en formato AAAA-MM-DD
            const fechaNacimientoMostrada = paciente.fecha_nacimiento || 'N/A';
            
            fila.innerHTML = `
                <td>${paciente.id_paciente}</td>
                <td>${paciente.nombre || ''} ${paciente.apellido || ''}</td>
                <td>${fechaNacimientoMostrada}</td>
                <td>${paciente.direccion || 'N/A'}</td>
                <td>${paciente.telefono || 'N/A'}</td>
                <td>
                    <button class="editar" data-index="${index}" data-id="${idAccion}">✏️</button>
                    <button class="eliminar" data-id="${idAccion}">❌</button>
                </td>
            `;
            tabla.appendChild(fila);
        });

        // ===================================
        // LÓGICA DE EDICIÓN (PUT)
        // ===================================
        document.querySelectorAll(".editar").forEach(boton => {
            boton.addEventListener("click", (e) => {
                const index = e.target.dataset.index;
                const id = e.target.dataset.id;
                const paciente = pacientesData[index];

                // 🟢 CORRECCIÓN: Usar la fecha original del backend para el prompt
                const fechaNacimientoDB = paciente.fecha_nacimiento || ''; 

                const nuevoNombre = prompt("Editar Nombre:", paciente.nombre || '');
                const nuevoApellido = prompt("Editar Apellido:", paciente.apellido || '');
                // 🟢 Usamos la variable correcta para el valor por defecto del prompt
                const nuevaFechaNacimiento = prompt("Editar Fecha de Nacimiento (YYYY-MM-DD):", fechaNacimientoDB);
                const nuevaDireccion = prompt("Editar Dirección:", paciente.direccion || '');
                const nuevoTelefono = prompt("Editar Teléfono:", paciente.telefono || '');
                
                if (!nuevoNombre || !nuevoApellido) { 
                    alert("El Nombre y Apellido son obligatorios.");
                    return;
                }

                fetch(`/api/paciente/${id}`, { 
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        nombre: nuevoNombre,
                        apellido: nuevoApellido,
                        fecha_nacimiento: nuevaFechaNacimiento,
                        direccion: nuevaDireccion,
                        telefono: nuevoTelefono
                    })
                })
                .then(res => {
                    if (!res.ok) throw new Error('Error al actualizar paciente: ' + res.statusText);
                    return res.json();
                })
                .then(() => {
                    alert("✅ Paciente editado correctamente");
                    location.reload();
                })
                .catch(err => alert("❌ Error al editar paciente: " + err));
            });
        });

        // ===================================
        // LÓGICA DE ELIMINACIÓN (DELETE)
        // ===================================
        document.querySelectorAll(".eliminar").forEach(boton => {
            boton.addEventListener("click", (e) => {
                const id = e.target.dataset.id;
                const confirmar = confirm("¿Estás seguro de ELIMINAR a este paciente? Se eliminarán TODAS sus citas y registros asociados.");
                if (!confirmar) return;

                fetch(`/api/paciente/${id}`, { method: 'DELETE' }) 
                    .then(res => {
                        if (!res.ok) throw new Error('Error de servidor al eliminar');
                        return res.json();
                    })
                    .then(() => {
                        alert("✅ Paciente y citas asociadas eliminadas correctamente");
                        location.reload();
                    })
                    .catch(err => alert("❌ Error al eliminar paciente: " + err.message));
            });
        });
    }

    function filtrarPacientes() {
        const texto = buscador.value.toLowerCase();
        const filtrados = pacientesData.filter(p => {
            // Combinamos nombre y apellido para una búsqueda más robusta
            const nombreCompleto = `${p.nombre || ''} ${p.apellido || ''}`.toLowerCase();
            
            // 🟢 Filtra si el texto ingresado está contenido en el nombre completo
            // Si quieres que solo filtre por el inicio, cambia '.includes(texto)' por '.startsWith(texto)'
            return nombreCompleto.includes(texto); 
        });
        mostrarPacientes(filtrados);
    }

    // ===================================
    // LÓGICA DE CARGA INICIAL
    // ===================================
    fetch("/api/pacientes") 
        .then(response => {
            if (!response.ok) throw new Error('Error de red o servidor');
            return response.json();
        })
        .then(data => {
            pacientesData = data;
            mostrarPacientes(pacientesData);
        })
        .catch(error => {
            console.error("❌ Error cargando pacientes:", error);
            tabla.innerHTML = `<tr><td colspan="5">❌ No se pudieron cargar los datos de pacientes. Verifique la conexión al backend.</td></tr>`;
        });

    buscador.addEventListener("input", filtrarPacientes);
});