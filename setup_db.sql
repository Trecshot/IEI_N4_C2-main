-- ============================================================================
-- Script SQL: Creación de base de datos, usuario y permisos (MySQL / MariaDB)
-- Proyecto: IEI_N4_C2 — Biblioteca Digital (Django + DRF)
-- NOTA: Cambie 'reemplazar_por_password_seguro' por una contraseña segura
--       y configure el mismo valor en DB_PASSWORD dentro de su archivo .env.
-- ============================================================================

DROP DATABASE IF EXISTS biblioteca_db;

CREATE DATABASE biblioteca_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'biblioteca_user'@'localhost'
    IDENTIFIED BY 'reemplazar_por_password_seguro';

GRANT ALL PRIVILEGES ON biblioteca_db.* TO 'biblioteca_user'@'localhost';

FLUSH PRIVILEGES;
