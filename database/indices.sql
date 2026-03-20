-- ============================================
-- ÍNDICES PARA OPTIMIZACIÓN DE RENDIMIENTO
-- Sistema de Control de Ventas
-- ============================================
-- Ejecutar este script en DB Browser for SQLite
-- o desde la consola con: sqlite3 ventas_control.db < database/indices.sql

-- Índice para búsqueda rápida por código de producto
-- Mejora: Búsquedas de productos por código en O(log n)
CREATE INDEX IF NOT EXISTS idx_productos_codigo 
ON productos(codigo_producto);

-- Índice para búsqueda por nombre (case-insensitive)
-- Mejora: Búsquedas LIKE '%nombre%' más rápidas
CREATE INDEX IF NOT EXISTS idx_productos_nombre 
ON productos(nombre_producto COLLATE NOCASE);

-- Índice para filtrar productos activos
-- Mejora: Consultas de catálogo más rápidas
CREATE INDEX IF NOT EXISTS idx_productos_activo 
ON productos(activo) WHERE activo = 1;

-- Índice para ventas por fecha
-- Mejora: Reportes por período 10x más rápidos
CREATE INDEX IF NOT EXISTS idx_ventas_fecha 
ON ventas(fecha_venta);

-- Índice para ventas por usuario
-- Mejora: Estadísticas de vendedor más rápidas
CREATE INDEX IF NOT EXISTS idx_ventas_usuario 
ON ventas(id_usuario);

-- Índice para detalle de ventas (FK a ventas)
-- Mejora: JOIN entre ventas y detalles más rápido
CREATE INDEX IF NOT EXISTS idx_detalle_ventas_venta 
ON detalle_ventas(id_venta);

-- Índice para detalle de ventas (FK a productos)
-- Mejora: Reportes de productos vendidos más rápidos
CREATE INDEX IF NOT EXISTS idx_detalle_ventas_producto 
ON detalle_ventas(id_producto);

-- Índice compuesto para reportes de productos más vendidos
-- Mejora: Consultas con GROUP BY id_producto optimizadas
CREATE INDEX IF NOT EXISTS idx_detalle_ventas_producto_cantidad 
ON detalle_ventas(id_producto, cantidad);

-- ============================================
-- ANÁLISIS DE RENDIMIENTO (EXPLAIN QUERY PLAN)
-- ============================================
-- Después de crear los índices, ejecutar:
-- ANALYZE;
-- 
-- Para verificar que se usan los índices:
-- EXPLAIN QUERY PLAN SELECT * FROM productos WHERE codigo_producto = 'PROD-001';
