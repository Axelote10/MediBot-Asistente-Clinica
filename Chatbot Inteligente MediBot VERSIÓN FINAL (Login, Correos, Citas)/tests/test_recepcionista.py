# tests/test_recepcionista.py
import pytest
from empleados_oop import Recepcionista

# --- Pruebas para Recepcionista ---

# --- Pruebas para calcular_pago_horas_extra ---

# Caso Válido: Con horas extra
def test_pago_horas_extra_con_extras():
    # Salario base 41600 anual -> 800 semanal -> 20 por hora
    recep = Recepcionista(201, "Laura Solis", 41600, "Matutino")
    # 48 horas -> 8 horas extra. Tarifa extra = 20 * (1 + 0.5) = 30. Pago = 8 * 30 = 240
    assert recep.calcular_pago_horas_extra(48) == pytest.approx(240.0) 

# Caso Inválido: Horas trabajadas negativas
def test_pago_horas_extra_horas_negativas_lanza_error():
    recep = Recepcionista(201, "Laura Solis", 41600, "Matutino")
    with pytest.raises(ValueError, match="número no negativo"):
        recep.calcular_pago_horas_extra(-10)

# --- Pruebas para registrar_cita_agendada ---

# Caso Válido 1: Primera cita
def test_registrar_cita_primera_vez():
    recep = Recepcionista(201, "Laura Solis", 41600, "Matutino")
    mensaje = recep.registrar_cita_agendada()
    assert mensaje == "Cita registrada. Total agendadas hoy por Laura Solis: 1"
    assert recep.get_citas_agendadas_hoy() == 1

# Caso Válido 2: Múltiples citas
def test_registrar_cita_multiples_veces():
    recep = Recepcionista(201, "Laura Solis", 41600, "Matutino")
    recep.registrar_cita_agendada()
    recep.registrar_cita_agendada()
    mensaje = recep.registrar_cita_agendada() # Tercera llamada
    assert mensaje == "Cita registrada. Total agendadas hoy por Laura Solis: 3"
    assert recep.get_citas_agendadas_hoy() == 3