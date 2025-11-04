# Archivo empleados_oop.py

class Empleado:
    """Está será nuestra clase base para todos los empleados de la clínica."""
    def __init__(self, id_empleado: int, nombre: str, salario_base: float):
        if not isinstance(id_empleado, int) or id_empleado <= 0:
            raise ValueError("ID de empleado debe ser un entero positivo.")
        if not nombre or not isinstance(nombre, str):
            raise ValueError("Nombre no puede estar vacío y debe ser texto.")
        if not isinstance(salario_base, (int, float)) or salario_base < 0:
            raise ValueError("Salario base debe ser un número no negativo.")
            
        self._id_empleado = id_empleado
        self._nombre = nombre
        self._salario_base = salario_base
        # Se podrían añadir más variables adicionales comunes aquí si se necesitan

    # Getters (opcionales, no cuentan como métodos requeridos)
    def get_id_empleado(self) -> int:
        return self._id_empleado

    def get_nombre(self) -> str:
        return self._nombre

    def get_salario_base(self) -> float:
        return self._salario_base

    def __str__(self) -> str:
        # Representación básica en texto
        return f"ID: {self._id_empleado}, Nombre: {self._nombre}, Salario Base: ${self._salario_base:,.2f}"

# --- Subclase 1: Medico ---
class Medico(Empleado):
    """Esta clase representa a un empleado con rol de Médico."""
    def __init__(self, id_empleado: int, nombre: str, salario_base: float, especialidad: str):
        super().__init__(id_empleado, nombre, salario_base)
        if not especialidad or not isinstance(especialidad, str):
            raise ValueError("Especialidad no puede estar vacía.")
            
        self._especialidad = especialidad
        self._pacientes_asignados = [] # Variable de instancia específica

    # Método específico 1
    def calcular_pago_guardia(self, horas_guardia: float, tarifa_hora_guardia: float = 150.0) -> float:
        """
        Calcula el pago adicional por horas de guardia realizadas.
        Entrada: horas_guardia (float), tarifa_hora_guardia (float, opcional, default=150.0)
        Salida: pago_guardia (float)

        """
        if not isinstance(horas_guardia, (int, float)) or horas_guardia < 0:
            raise ValueError("Las horas de guardia deben ser un número no negativo.")
        if not isinstance(tarifa_hora_guardia, (int, float)) or tarifa_hora_guardia <= 0:
            raise ValueError("La tarifa por hora de guardia debe ser un número positivo.")
            
        pago_guardia = horas_guardia * tarifa_hora_guardia
        return pago_guardia

    # Método específico 2
    def asignar_paciente(self, id_paciente: int) -> str:
        """
        Registra un paciente asignado al médico.
        Entrada: id_paciente (int)
        Salida: mensaje_confirmacion (str)

        """
        if not isinstance(id_paciente, int) or id_paciente <= 0:
             raise ValueError("ID de paciente debe ser un entero positivo.")
             
        if id_paciente in self._pacientes_asignados:
            return f"Paciente {id_paciente} ya está asignado al Dr./Dra. {self._nombre}"
            
        self._pacientes_asignados.append(id_paciente)
        return f"Paciente {id_paciente} asignado exitosamente al Dr./Dra. {self._nombre}"

    def get_especialidad(self) -> str: # Getter opcional
        return self._especialidad
        
    def get_pacientes_asignados(self) -> list: # Getter opcional
         return self._pacientes_asignados[:] # Devuelve una copia

    def __str__(self) -> str:
        # Representación más detallada
        base_info = super().__str__()
        return f"{base_info}, Especialidad: {self._especialidad}, Pacientes: {len(self._pacientes_asignados)}"


# --- Subclase 2: Recepcionista ---
class Recepcionista(Empleado):
    """Esta clase representa a un empleado con rol de Recepcionista."""
    def __init__(self, id_empleado: int, nombre: str, salario_base: float, turno: str):
        super().__init__(id_empleado, nombre, salario_base)
        if turno.lower() not in ['matutino', 'vespertino', 'nocturno']:
             raise ValueError("Turno inválido. Debe ser 'Matutino', 'Vespertino' o 'Nocturno'.")
             
        self._turno = turno
        self._citas_agendadas_hoy = 0 # Variable de instancia específica

    # Método específico 1
    def calcular_pago_horas_extra(self, horas_trabajadas: float, horas_base_semana: int = 40, porcentaje_extra: float = 0.5) -> float:
        """
        Calcula el pago por horas extra trabajadas en la semana.
        Entrada: horas_trabajadas (float), horas_base_semana (int, opcional, default=40), porcentaje_extra (float, opcional, default=0.5 para 50% extra)
        Salida: pago_extra (float)

        """
        if not isinstance(horas_trabajadas, (int, float)) or horas_trabajadas < 0:
             raise ValueError("Horas trabajadas deben ser un número no negativo.")
        if horas_base_semana <= 0:
             raise ValueError("Horas base deben ser positivas.")
        if porcentaje_extra < 0:
             raise ValueError("Porcentaje extra no puede ser negativo.")

        horas_extra = max(0, horas_trabajadas - horas_base_semana)
        if horas_extra == 0:
            return 0.0
            
        salario_por_hora = self._salario_base  / (52 * horas_base_semana) # Estimación anual a semanal a hora
        tarifa_hora_extra = salario_por_hora * (1 + porcentaje_extra)
        pago_extra = horas_extra * tarifa_hora_extra
        return pago_extra

    # Método específico 2
    def registrar_cita_agendada(self) -> str:
        """
        Incrementa el contador de citas agendadas en el día por este recepcionista.
        Entrada: Ninguna
        Salida: mensaje_confirmacion (str)

        """
        self._citas_agendadas_hoy += 1
        return f"Cita registrada. Total agendadas hoy por {self._nombre}: {self._citas_agendadas_hoy}"

    def get_turno(self) -> str: # Getter opcional
        return self._turno
        
    def get_citas_agendadas_hoy(self) -> int: # Getter opcional
        return self._citas_agendadas_hoy

    def __str__(self) -> str:
        base_info = super().__str__()
        return f"{base_info}, Turno: {self._turno}, Citas Hoy: {self._citas_agendadas_hoy}"


# --- Subclase 3: AdministradorClinico ---
class AdministradorClinico(Empleado):
    """Esta clase representa a un empleado con rol Administrativo en la clínica."""
    def __init__(self, id_empleado: int, nombre: str, salario_base: float, departamento: str):
        super().__init__(id_empleado, nombre, salario_base)
        if not departamento or not isinstance(departamento, str):
            raise ValueError("Departamento no puede estar vacío.")
            
        self._departamento = departamento
        self._permisos_especiales = ['aprobar_gastos', 'gestionar_personal'] # Variable de instancia

    # Método específico 1
    def calcular_bono_desempeno(self, porcentaje_bono: float) -> float:
        """
        Calcula un bono sobre el salario base según un porcentaje de desempeño.
        Entrada: porcentaje_bono (float, ej: 0.1 para 10%)
        Salida: monto_bono (float)

        """
        if not isinstance(porcentaje_bono, (int, float)) or not (0 <= porcentaje_bono <= 1):
             raise ValueError("Porcentaje de bono debe ser un número entre 0 y 1.")
             
        monto_bono = self._salario_base * porcentaje_bono
        return monto_bono

    # Método específico 2
    def agregar_permiso_especial(self, permiso: str) -> str:
        """
        Añade un nuevo permiso a la lista de permisos especiales del administrador.
        Entrada: permiso (str)
        Salida: mensaje_confirmacion (str)

        """
        if not permiso or not isinstance(permiso, str):
            raise ValueError("El permiso no puede estar vacío.")
        
        permiso_lower = permiso.lower().replace(" ", "_") # Normalizar
        if permiso_lower in self._permisos_especiales:
             return f"El permiso '{permiso}' ya existe para {self._nombre}."
             
        self._permisos_especiales.append(permiso_lower)
        return f"Permiso '{permiso}' agregado exitosamente a {self._nombre}."

    def get_departamento(self) -> str: # Getter opcional
        return self._departamento
        
    def get_permisos_especiales(self) -> list: # Getter opcional
        return self._permisos_especiales[:] # Devuelve copia

    def __str__(self) -> str:
        base_info = super().__str__()
        return f"{base_info}, Depto: {self._departamento}, Permisos: {len(self._permisos_especiales)}"