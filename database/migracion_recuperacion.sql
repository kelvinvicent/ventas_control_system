-- ================================================================
-- MIGRACIÓN: Sistema de Recuperación de Contraseñas (3 Niveles)
-- Fecha: 2026-02-26
-- ================================================================
-- Agrega columnas de seguridad a la tabla 'usuarios':
--   pregunta_seguridad: Texto de la pregunta (Nivel 1 - Cajeros)
--   respuesta_hash:     Hash SHA-256 de la respuesta (Nivel 1)
--   semilla_hash:       Hash SHA-256 de la frase semilla (Nivel 2 - Admin)
-- ================================================================

-- Nivel 1: Pregunta de seguridad para cajeros
ALTER TABLE usuarios ADD COLUMN pregunta_seguridad TEXT;

-- Nivel 1: Respuesta hasheada (SHA-256 estandarizado)
ALTER TABLE usuarios ADD COLUMN respuesta_hash TEXT;

-- Nivel 2: Hash de la frase semilla para administradores
ALTER TABLE usuarios ADD COLUMN semilla_hash TEXT;
