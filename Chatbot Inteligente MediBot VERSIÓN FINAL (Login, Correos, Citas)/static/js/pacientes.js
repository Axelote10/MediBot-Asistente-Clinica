document.addEventListener("DOMContentLoaded", () => {
  const tabla = document.getElementById("tabla-pacientes");
  const buscador = document.getElementById("buscar");
  let pacientesData = [];

  function mostrarPacientes(lista) {
    tabla.innerHTML = "";

    lista.forEach((paciente, index) => {
      const fila = document.createElement("tr");
      const ultimaCita = `${paciente.fecha_cita} ${paciente.hora_cita}`;

      fila.innerHTML = `
        <td>${paciente.nombre}</td>
        <td>${paciente.correo}</td>
        <td>${ultimaCita}</td>
        <td>${paciente.motivo}</td>
        <td>${paciente.estado || 'Sin estado'}</td>
        <td>
          <button class="editar" data-index="${index}" data-id="${paciente.id_cita}">✏️</button>
          <button class="eliminar" data-id="${paciente.id_cita}">❌</button>
        </td>
      `;
      tabla.appendChild(fila);
    });

    document.querySelectorAll(".editar").forEach(boton => {
      boton.addEventListener("click", (e) => {
        const index = e.target.dataset.index;
        const paciente = pacientesData[index];

        const nuevoNombre = prompt("Editar nombre:", paciente.nombre);
        const nuevoCorreo = prompt("Editar correo:", paciente.correo);
        const nuevaFecha = prompt("Editar fecha (YYYY-MM-DD):", paciente.fecha_cita);
        const nuevaHora = prompt("Editar hora (HH:MM):", paciente.hora_cita);
        const nuevoMotivo = prompt("Editar motivo:", paciente.motivo);
        const nuevoEstado = prompt("Editar estado:", paciente.estado);

        if (!nuevoNombre || !nuevoCorreo || !nuevaFecha || !nuevaHora) {
          alert("Todos los campos son obligatorios.");
          return;
        }

        fetch(`/api/cita/${paciente.id_cita}`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            nombre: nuevoNombre,
            correo: nuevoCorreo,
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

  function filtrarPacientes() {
    const texto = buscador.value.toLowerCase();
    const filtrados = pacientesData.filter(p =>
      p.nombre.toLowerCase().includes(texto)
    );
    mostrarPacientes(filtrados);
  }

  fetch("/api/pacientes")
    .then(response => response.json())
    .then(data => {
      pacientesData = data;
      mostrarPacientes(pacientesData);
    })
    .catch(error => {
      console.error("❌ Error cargando pacientes:", error);
      tabla.innerHTML = `<tr><td colspan="6">❌ No se pudieron cargar los datos.</td></tr>`;
    });

  buscador.addEventListener("input", filtrarPacientes);
});
