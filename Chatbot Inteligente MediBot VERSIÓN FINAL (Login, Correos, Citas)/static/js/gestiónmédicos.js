// ARCHIVO ENCARGADO DE LA PANTALLA DE GESTIÓN DE MÉDICOS (EN LAS PANTALLAS DE ADMINISTRACIÓN)
document.addEventListener("DOMContentLoaded", () => {
    const tabla = document.getElementById("tabla-medicos");
    const buscador = document.getElementById("buscar");
    let medicosData = [];

    function mostrarMedicos(lista) {
        tabla.innerHTML = ""; 

        lista.forEach((medico, index) => {
            const fila = document.createElement("tr");
            
            const idAccion = medico.id_usuario; 
            
            fila.innerHTML = `
                <td>${medico.id_medico}</td>
                <td>${medico.nombre || ''} ${medico.apellido || ''}</td>
                <td>${medico.especialidad || 'N/A'}</td>
                <td>${medico.horario_disponible || 'N/A'}</td>
                <td>${medico.telefono || 'N/A'}</td>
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
                const medico = medicosData[index];
                //Campos a editar para la pantalla de gestión de médicos
                const nuevoNombre = prompt("Editar Nombre:", medico.nombre || '');
                const nuevoApellido = prompt("Editar Apellido:", medico.apellido || '');
                const nuevaEspecialidad = prompt("Editar Especialidad:", medico.especialidad || '');
                const nuevoHorario = prompt("Editar Horario Disponible:", medico.horario_disponible || '');
                const nuevoTelefono = prompt("Editar Teléfono:", medico.telefono || '');
                
                if (!nuevoNombre || !nuevoApellido) { 
                    alert("El Nombre y Apellido son obligatorios.");
                    return;
                }

                fetch(`/api/medico/${id}`, { 
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        nombre: nuevoNombre,
                        apellido: nuevoApellido,
                        especialidad: nuevaEspecialidad,
                        horario_disponible: nuevoHorario,
                        telefono: nuevoTelefono
                    })
                })
                .then(res => {
                    if (!res.ok) throw new Error('Error al actualizar médico: ' + res.statusText);
                    return res.json();
                })
                .then(() => {
                    alert("✅ Médico editado correctamente");
                    location.reload();
                })
                .catch(err => alert("❌ Error al editar médico: " + err));
            });
        });

        // ===================================
        // LÓGICA DE ELIMINACIÓN (DELETE)
        // ===================================
        document.querySelectorAll(".eliminar").forEach(boton => {
            boton.addEventListener("click", (e) => {
                const id = e.target.dataset.id;
                const confirmar = confirm("¿Estás seguro de ELIMINAR a este médico? Se eliminarán TODAS sus citas y registros asociados.");
                if (!confirmar) return;

                fetch(`/api/medico/${id}`, { method: 'DELETE' }) 
                    .then(res => {
                        if (!res.ok) throw new Error('Error de servidor al eliminar');
                        return res.json();
                    })
                    .then(() => {
                        alert("✅ Médico y citas asociadas eliminadas correctamente");
                        location.reload();
                    })
                    .catch(err => alert("❌ Error al eliminar médico: " + err.message));
            });
        });
    }

    function filtrarMedicos() {
        const texto = buscador.value.toLowerCase();
        const filtrados = medicosData.filter(p => {
            // Combinamos nombre y apellido para una búsqueda más robusta
            const nombreCompleto = `${p.nombre || ''} ${p.apellido || ''}`.toLowerCase();
            
            // 🟢 Filtra si el texto ingresado está contenido en el nombre completo
            // Si quieres que solo filtre por el inicio, cambia '.includes(texto)' por '.startsWith(texto)'
            return nombreCompleto.includes(texto); 
        });
        mostrarMedicos(filtrados);
    }

    // ===================================
    // LÓGICA DE CARGA INICIAL
    // ===================================
    fetch("/api/medicos") 
        .then(response => {
            if (!response.ok) throw new Error('Error de red o servidor');
            return response.json();
        })
        .then(data => {
            medicosData = data;
            mostrarMedicos(medicosData);
        })
        .catch(error => {
            console.error("❌ Error cargando médicos:", error);
            tabla.innerHTML = `<tr><td colspan="5">❌ No se pudieron cargar los datos de médicos. Verifique la conexión al backend.</td></tr>`;
        });

    buscador.addEventListener("input", filtrarMedicos);
});