# tests/test_administrador.py
import pytest
from empleados_oop import AdministradorClinico

# --- Pruebas para AdministradorClinico ---

# --- Pruebas para calcular_bono_desempeno ---

# Caso Válido: Porcentaje válido
def test_calcular_bono_porcentaje_valido():
    admin = AdministradorClinico(301, "Pedro Luna", 70000, "Finanzas")
    assert admin.calcular_bono_desempeno(0.15) == 70000 * 0.15

# Caso Inválido: Porcentaje negativo
def test_calcular_bono_porcentaje_negativo_lanza_error():
    admin = AdministradorClinico(301, "Pedro Luna", 70000, "Finanzas")
    with pytest.raises(ValueError, match="entre 0 y 1"):
        admin.calcular_bono_desempeno(-0.1)

# --- Pruebas para agregar_permiso_especial ---

# Caso Válido: Agregar permiso nuevo
def test_agregar_permiso_nuevo_exitoso():
    admin = AdministradorClinico(301, "Pedro Luna", 70000, "Finanzas")
    mensaje = admin.agregar_permiso_especial("gestionar_reportes")
    assert mensaje == "Permiso 'gestionar_reportes' agregado exitosamente a Pedro Luna."
    assert "gestionar_reportes" in admin.get_permisos_especiales()

# Caso Inválido: Permiso vacío
def test_agregar_permiso_vacio_lanza_error():
    admin = AdministradorClinico(301, "Pedro Luna", 70000, "Finanzas")
    with pytest.raises(ValueError, match="no puede estar vacío"):
        admin.agregar_permiso_especial("")
