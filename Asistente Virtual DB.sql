DROP DATABASE IF EXISTS asistentevirtual;
CREATE DATABASE asistentevirtual;
USE asistentevirtual;

-- 1. TABLA DE ROLES (Normalización)
CREATE TABLE roles (
    id_rol INT AUTO_INCREMENT PRIMARY KEY,
    nombre_rol VARCHAR(50) UNIQUE NOT NULL
);

-- 2. TABLA DE PERMISOS (Normalización)
CREATE TABLE permisos (
    id_permiso INT AUTO_INCREMENT PRIMARY KEY,
    nombre_permiso VARCHAR(100) UNIQUE NOT NULL,
    descripcion TEXT NULL
);

-- 3. TABLA DE UNIÓN ROL_PERMISO (Muchos a Muchos)
CREATE TABLE rol_permiso (
    id_rol INT NOT NULL,
    id_permiso INT NOT NULL,
    PRIMARY KEY (id_rol, id_permiso),
    FOREIGN KEY (id_rol) REFERENCES roles(id_rol) ON DELETE CASCADE,
    FOREIGN KEY (id_permiso) REFERENCES permisos(id_permiso) ON DELETE CASCADE
);

-- 4. TABLA USUARIOS (Actualizada con id_rol)
CREATE TABLE usuarios(
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(150) UNIQUE NOT NULL,
    contraseña VARCHAR(255) NOT NULL,
    telefono VARCHAR(15) NULL,
    id_rol INT NULL, 
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (id_rol) REFERENCES roles(id_rol) ON DELETE SET NULL
);

-- 5. TABLA PACIENTES
CREATE TABLE pacientes(
    id_paciente INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    fecha_nacimiento DATE NOT NULL,
    direccion TEXT NULL,
    telefono VARCHAR(15) NULL,

    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- 6. TABLA MEDICOS
CREATE TABLE medicos(
    id_medico INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    especialidad VARCHAR(100) NOT NULL,
    horario_disponible TEXT NOT NULL,
    telefono VARCHAR(15) NULL,

    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- 7. TABLA CITAS
CREATE TABLE citas(
    id_cita INT AUTO_INCREMENT PRIMARY KEY,
    id_paciente INT NOT NULL,
    id_medico INT NOT NULL,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    estado ENUM('Pendiente', 'Confirmada', 'Cancelada', 'Completada') NOT NULL DEFAULT 'Pendiente',
    motivo TEXT NULL,

    FOREIGN KEY (id_paciente) REFERENCES pacientes(id_paciente) ON DELETE CASCADE,
    FOREIGN KEY (id_medico) REFERENCES medicos(id_medico) ON DELETE CASCADE
);

-- 8. TABLA MENSAJES CHATBOT
CREATE TABLE mensajeschatbot(
    id_mensaje INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NULL,
    mensaje_usuario TEXT NOT NULL,
    respuesta_chatbot TEXT NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE SET NULL
);

-- 9. TABLA NOTIFICACIONES
CREATE TABLE notificaciones(
    id_notificacion INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    tipo ENUM('Cita', 'Recordatorio', 'Aviso Médico', 'General') NOT NULL,
    mensaje TEXT NOT NULL,
    estado ENUM('No Leído', 'Leído') NOT NULL DEFAULT 'No Leído',
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- ==========================================
-- DATOS INICIALES (SEMILLA)
-- ==========================================

-- Insertar Roles
INSERT INTO roles (nombre_rol) VALUES ('Paciente'), ('Médico'), ('Administrador');

-- Insertar Permisos
INSERT INTO permisos (nombre_permiso, descripcion) VALUES 
('ACCESO_PANEL_ADMIN', 'Permite iniciar sesión en las pantallas de administración'),
('GESTIONAR_CITAS', 'Permite ver, editar y eliminar TODAS las citas'),
('GESTIONAR_PACIENTES', 'Permite ver, editar y eliminar pacientes'),
('GESTIONAR_MEDICOS', 'Permite ver, editar y eliminar médicos'),
('GESTIONAR_USUARIOS', 'Permite crear, editar y eliminar usuarios (incluye Admins)');

-- Asignar Permisos a Roles
-- Médico (ID 2): Acceso y Citas
INSERT INTO rol_permiso (id_rol, id_permiso) VALUES
(2, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'ACCESO_PANEL_ADMIN')),
(2, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'GESTIONAR_CITAS'));

-- Administrador (ID 3): TODO
INSERT INTO rol_permiso (id_rol, id_permiso) VALUES
(3, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'ACCESO_PANEL_ADMIN')),
(3, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'GESTIONAR_CITAS')),
(3, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'GESTIONAR_PACIENTES')),
(3, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'GESTIONAR_MEDICOS')),
(3, (SELECT id_permiso FROM permisos WHERE nombre_permiso = 'GESTIONAR_USUARIOS'));

-- Insertar Usuario ADMINISTRADOR Inicial
INSERT INTO usuarios (nombre, correo, contraseña, telefono, id_rol) 
VALUES ('Admin Principal', 'admin@test.com', 'admin123', '0000000000', 3);