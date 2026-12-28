-- Base de datos de ReservaAula (MySQL / MariaDB).
-- La aplicación ejecuta este archivo al iniciar. También puedes importarlo en phpMyAdmin o Workbench.
CREATE DATABASE IF NOT EXISTS reservaaula CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE reservaaula;

CREATE TABLE IF NOT EXISTS usuarios (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  nombre      VARCHAR(80)  NOT NULL,
  correo      VARCHAR(120) NOT NULL UNIQUE,
  clave_hash  VARCHAR(120) NOT NULL,
  rol         ENUM('admin', 'estudiante') NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS espacios (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  nombre      VARCHAR(80)  NOT NULL UNIQUE,
  tipo        ENUM('Sala', 'Laboratorio', 'Auditorio') NOT NULL,
  capacidad   INT          NOT NULL,
  ubicacion   VARCHAR(120) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS reservas (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  espacio_id  INT          NOT NULL,
  usuario_id  INT          NOT NULL,
  motivo      VARCHAR(150) NOT NULL,
  fecha       DATE         NOT NULL,
  hora_inicio TIME         NOT NULL,
  hora_fin    TIME         NOT NULL,
  asistentes  INT          NOT NULL,
  INDEX idx_espacio_fecha (espacio_id, fecha),
  FOREIGN KEY (espacio_id) REFERENCES espacios (id) ON DELETE RESTRICT,
  FOREIGN KEY (usuario_id) REFERENCES usuarios (id) ON DELETE CASCADE
) ENGINE=InnoDB;
