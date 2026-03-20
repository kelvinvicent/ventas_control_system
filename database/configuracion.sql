-- ============================================
-- TABLA DE CONFIGURACIÓN
-- Sistema de Control de Ventas
-- ============================================

-- Tabla para almacenar configuraciones del sistema
CREATE TABLE IF NOT EXISTS configuracion (
    clave TEXT PRIMARY KEY,           -- Nombre de la configuración
    valor TEXT NOT NULL,              -- Valor (texto, se convierte según uso)
    descripcion TEXT,                 -- Descripción legible
    fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Insertar configuración inicial de la tasa del dólar
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('tasa_dolar', '37.00', 'Tasa de cambio del dólar (1 USD = X Bs)');

-- Otras configuraciones útiles
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('nombre_empresa', 'Comercializadora Añez F.P.', 'Nombre de la empresa');

INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('moneda_principal', 'Bs', 'Símbolo de moneda principal');
