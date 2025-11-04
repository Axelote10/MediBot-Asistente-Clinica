// EN altapacientes.js - CÓDIGO CORREGIDO Y COMPLETO
document.addEventListener("DOMContentLoaded", () => {
    const tabla = document.getElementById("tabla-usuarios");
    const buscador = document.getElementById("buscar");
    let usuariosData = [];

    function mostrarUsuarios(lista) {
        tabla.innerHTML = ""; 

        lista.forEach((usuarios, index) => {
            const fila = document.createElement("tr");
            
            const idAccion = usuarios.id_usuario; 
            

            fila.innerHTML = `
                <td>${usuarios.id_usuario}</td>
                <td>${usuarios.nombre || ''}</td>
                <td>${usuarios.correo || 'N/A'}</td>
                <td>${usuarios.telefono || 'N/A'}</td>
                <td>${usuarios.rol || 'N/A'}</td>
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
                const usuarios = usuariosData[index];


                const nuevoNombre = prompt("Editar Nombre:", usuarios.nombre || '');
                const nuevoCorreo = prompt("Editar Correo asociado al Usuario:", usuarios.correo);
                const nuevoTelefono = prompt("Editar Teléfono:", usuarios.telefono || '');
                
                if (!nuevoNombre || !nuevoCorreo) { 
                    alert("El Nombre y Correo son obligatorios.");
                    return;
                }

                fetch(`/api/usuario/${id}`, { 
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        nombre: nuevoNombre,
                        correo: nuevoCorreo,
                        telefono: nuevoTelefono,
                        rol: nuevoRol

                    })
                })
                .then(res => {
                    if (!res.ok) throw new Error('Error al actualizar usuario: ' + res.statusText);
                    return res.json();
                })
                .then(() => {
                    alert("✅ Usuario editado correctamente");
                    location.reload();
                })
                .catch(err => alert("❌ Error al editar usuario: " + err));
            });
        });

        // ===================================
        // LÓGICA DE ELIMINACIÓN (DELETE)
        // ===================================
        document.querySelectorAll(".eliminar").forEach(boton => {
            boton.addEventListener("click", (e) => {
                const id = e.target.dataset.id;
                const confirmar = confirm("¿Estás seguro de ELIMINAR a este usuario? Se eliminarán TODAS sus citas y registros asociados.");
                if (!confirmar) return;

                fetch(`/api/usuario/${id}`, { method: 'DELETE' }) 
                    .then(res => {
                        if (!res.ok) throw new Error('Error de servidor al eliminar');
                        return res.json();
                    })
                    .then(() => {
                        alert("✅ Usuario y citas asociadas eliminadas correctamente");
                        location.reload();
                    })
                    .catch(err => alert("❌ Error al eliminar usuario: " + err.message));
            });
        });
    }

    function filtrarUsuarios() {
        const texto = buscador.value.toLowerCase();
        const filtrados = usuariosData.filter(p => {
            // Combinamos nombre y apellido para una búsqueda más robusta
            const nombreCompleto = `${p.nombre || ''} ${p.apellido || ''}`.toLowerCase();
            
            // 🟢 Filtra si el texto ingresado está contenido en el nombre completo
            // Si quieres que solo filtre por el inicio, cambia '.includes(texto)' por '.startsWith(texto)'
            return nombreCompleto.includes(texto); 
        });
        mostrarUsuarios(filtrados);
    }

    // ===================================
    // LÓGICA DE CARGA INICIAL
    // ===================================
    fetch("/api/usuarios") 
        .then(response => {
            if (!response.ok) throw new Error('Error de red o servidor');
            return response.json();
        })
        .then(data => {
            usuariosData = data;
            mostrarUsuarios(usuariosData);
        })
        .catch(error => {
            console.error("❌ Error cargando usuarios:", error);
            tabla.innerHTML = `<tr><td colspan="5">❌ No se pudieron cargar los datos de usuarios. Verifique la conexión al backend.</td></tr>`;
        });

    buscador.addEventListener("input", filtrarUsuarios);
});