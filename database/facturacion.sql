-- ============================================
-- SISTEMA DE FACTURACIÓN VENEZUELA
-- Tablas y configuraciones para facturación
-- ============================================

-- ===== TABLA DE CLIENTES =====
CREATE TABLE IF NOT EXISTS clientes (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    razon_social TEXT NOT NULL,           -- Nombre / Razón Social
    documento_id TEXT NOT NULL UNIQUE,    -- RIF o Cédula (formato validado)
    tipo_documento TEXT DEFAULT 'RIF',    -- RIF, CI, PASAPORTE
    direccion TEXT,                       -- Dirección fiscal
    telefono TEXT,
    email TEXT,
    activo INTEGER DEFAULT 1,
    fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Índice para búsqueda rápida por documento
CREATE INDEX IF NOT EXISTS idx_clientes_documento ON clientes(documento_id);

-- Índice para búsqueda por razón social
CREATE INDEX IF NOT EXISTS idx_clientes_razon_social ON clientes(razon_social);

-- ===== MODIFICACIONES A TABLA VENTAS =====
-- Agregar columnas fiscales a la tabla ventas

-- ID del cliente (FK opcional)
ALTER TABLE ventas ADD COLUMN id_cliente INTEGER REFERENCES clientes(id_cliente);

-- Snapshot del documento del cliente
ALTER TABLE ventas ADD COLUMN rif_ci TEXT;

-- Snapshot de la razón social
ALTER TABLE ventas ADD COLUMN razon_social TEXT;

-- Dirección fiscal al momento de la venta
ALTER TABLE ventas ADD COLUMN direccion_fiscal TEXT;

-- Número correlativo de factura (único, puede ser NULL si no es factura)
ALTER TABLE ventas ADD COLUMN nro_factura TEXT UNIQUE;

-- Método de pago
ALTER TABLE ventas ADD COLUMN tipo_pago TEXT DEFAULT 'Efectivo';

-- Tasa del dólar al momento de la venta
ALTER TABLE ventas ADD COLUMN tasa_dolar REAL;

-- Base imponible (antes de IVA)
ALTER TABLE ventas ADD COLUMN subtotal REAL;

-- Monto del IVA
ALTER TABLE ventas ADD COLUMN monto_iva REAL DEFAULT 0;

-- Monto exento de IVA
ALTER TABLE ventas ADD COLUMN exento REAL DEFAULT 0;

-- Índice para búsqueda por número de factura
CREATE INDEX IF NOT EXISTS idx_ventas_nro_factura ON ventas(nro_factura);

-- ===== CONFIGURACIONES ADICIONALES =====
-- Último número de factura emitido
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('ultimo_nro_factura', '0', 'Último número de factura emitido');

-- Porcentaje de IVA vigente
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('iva_porcentaje', '16', 'Porcentaje de IVA vigente en Venezuela');

-- Prefijo para números de factura
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('prefijo_factura', '00', 'Prefijo para números de factura');

-- RIF de la empresa
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('rif_empresa', 'J-12345678-9', 'RIF de la empresa para facturas');

-- Dirección de la empresa
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('direccion_empresa', 'Maracaibo, Estado Zulia', 'Dirección fiscal de la empresa');

-- Teléfono de la empresa
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
VALUES ('telefono_empresa', '+58 424 XXX XXXX', 'Teléfono de contacto para facturas');
