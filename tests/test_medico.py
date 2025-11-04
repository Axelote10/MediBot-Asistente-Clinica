# tests/test_medico.py
import pytest
# Ajusta esta importación si 'empleados_oop.py' no está en la raíz
from empleados_oop import Medico 

# --- Pruebas para Medico ---

# --- Pruebas para calcular_pago_guardia ---

# Caso Exitoso: Horas positivas, tarifa default
def test_pago_guardia_horas_positivas_default():
    medico = Medico(101, "Ana Gómez", 60000, "Cardiología")
    assert medico.calcular_pago_guardia(10) == 1500.0, "Cálculo incorrecto para 10h tarifa default"

# Caso Inválido: Horas negativas
def test_pago_guardia_horas_negativas_lanza_error():
    medico = Medico(101, "Ana Gómez", 60000, "Cardiología")
    with pytest.raises(ValueError, match="número no negativo"):
        medico.calcular_pago_guardia(-5)

# --- Pruebas para asignar_paciente ---

# Caso Exitoso: Asignar paciente nuevo
def test_asignar_paciente_nuevo_exitoso():
    medico = Medico(102, "Carlos Ruiz", 55000, "Pediatría")
    mensaje = medico.asignar_paciente(101)
    assert mensaje == "Paciente 101 asignado exitosamente al Dr./Dra. Carlos Ruiz"
    assert 101 in medico.get_pacientes_asignados(), "El paciente no se añadió a la lista"

# Caso Inválido: ID de paciente cero
def test_asignar_paciente_id_cero_lanza_error():
    medico = Medico(102, "Carlos Ruiz", 55000, "Pediatría")
    with pytest.raises(ValueError, match="entero positivo"):
        medico.asignar_paciente(0)
