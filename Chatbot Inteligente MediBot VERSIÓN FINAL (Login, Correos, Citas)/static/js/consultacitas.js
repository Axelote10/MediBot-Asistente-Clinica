document.addEventListener("DOMContentLoaded", () => {
  const tabla = document.getElementById("tabla-pacientes");
  const buscador = document.getElementById("buscar");
  let pacientesData = [];

  function mostrarCitas(lista) {
    tabla.innerHTML = "";

    lista.forEach((cita, index) => {
      const fila = document.createElement("tr");
      const nombreCompleto = `${cita.nombre || ''} ${cita.apellido || ''}`.trim();
      const fechaHora = `${cita.fecha_cita} ${cita.hora_cita}`;

      fila.innerHTML = `
        <td>${nombreCompleto}</td>
        <td>${cita.id_medico}</td> <td>${fechaHora}</td>
        <td>${cita.motivo}</td>
        <td>${cita.estado || 'Sin estado'}</td>
        <td>
          <button class="editar" data-index="${index}" data-id="${cita.id_cita}">✏️</button>
          <button class="eliminar" data-id="${cita.id_cita}">❌</button>
        </td>
      `;
      tabla.appendChild(fila);
    });

    document.querySelectorAll(".editar").forEach(boton => {
      boton.addEventListener("click", (e) => {
        const index = e.target.dataset.index;
        const cita = pacientesData[index];

        const nuevoIdMedico = prompt("Editar ID de Médico:", cita.id_medico);
        const nuevaFecha = prompt("Editar fecha (YYYY-MM-DD):", cita.fecha_cita);
        const nuevaHora = prompt("Editar hora (HH:MM):", cita.hora_cita);
        const nuevoMotivo = prompt("Editar motivo:", cita.motivo);
        const nuevoEstado = prompt("Editar estado:", cita.estado);

        if (!nuevoIdMedico || !nuevaFecha || !nuevaHora) {
          alert("El ID de Médico, la fecha y la hora son obligatorios.");
          return;
        }

        fetch(`/api/gestion/cita/${cita.id_cita}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            id_medico: nuevoIdMedico,
            fecha_cita: nuevaFecha,
            hora_cita: nuevaHora,
            motivo: nuevoMotivo,
            estado: nuevoEstado
          })
        })
        .then(res => res.json())
        .then(() => {
          alert("✅ Cita editada correctamente");
          location.reload();
        })
        .catch(err => alert("❌ Error al editar cita"));
      });
    });

    document.querySelectorAll(".eliminar").forEach(boton => {
      boton.addEventListener("click", (e) => {
        const id = e.target.dataset.id;
        const confirmar = confirm("¿Eliminar esta cita?");
        if (!confirmar) return;

        fetch(`/api/cita/${id}`, { method: 'DELETE' })
          .then(res => res.json())
          .then(() => {
            alert("✅ Cita eliminada correctamente");
            location.reload();
          })
          .catch(err => alert("❌ Error al eliminar"));
      });
    });
  }

  // EN pacientes.js - REEMPLAZAR FUNCIÓN filtrarCitas
  function filtrarCitas() {
      const texto = buscador.value.toLowerCase();
      const filtrados = pacientesData.filter(p => {
          // Combinamos nombre y apellido para una búsqueda más robusta
          const nombreCompleto = `${p.nombre || ''} ${p.apellido || ''}`.toLowerCase();
          
          // 🟢 Filtra si el texto ingresado está contenido en el nombre completo
          // Si quieres que solo filtre por el inicio, cambia '.includes(texto)' por '.startsWith(texto)'
          return nombreCompleto.includes(texto); 
      });
      mostrarCitas(filtrados);
  }

  fetch("/api/citas")
    .then(response => response.json())
    .then(data => {
      pacientesData = data;
      mostrarCitas(pacientesData);
    })
    .catch(error => {
      console.error("❌ Error cargando pacientes:", error);
      tabla.innerHTML = `<tr><td colspan="6">❌ No se pudieron cargar los datos.</td></tr>`;
    });

  buscador.addEventListener("input", filtrarCitas);
});
