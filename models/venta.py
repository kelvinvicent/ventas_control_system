"""
Modelo de Venta

RESPONSABILIDADES:
1. Registrar ventas (cabecera + detalles)
2. Consultar historial de ventas
3. Generar reportes
4. Auditoría (quién vendió qué y cuándo)
"""

from typing import List, Dict, Optional
from datetime import datetime
from database.database_manager import DatabaseManager

class Venta:
    """
    Representa una venta completa (cabecera + líneas de detalle)
    
    Estructura de una venta:
        - Cabecera: ID, usuario, fecha, total
        - Detalles: Lista de productos vendidos con cantidades
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db = db_manager
    
    def obtener_por_id(self, id_venta: int) -> Optional[Dict]:
        """
        Obtiene los datos de una venta específica
        
        Args:
            id_venta (int): ID de la venta
            
        Returns:
            Dict con datos de la venta o None si no existe
        """
        sql = """
            SELECT v.id_venta, v.fecha_venta, v.total_venta, v.estado,
                   u.nombre_completo AS vendedor, u.usuario
            FROM ventas v
            INNER JOIN usuarios u ON v.id_usuario = u.id_usuario
            WHERE v.id_venta = ?
        """
        
        resultado = self.db.ejecutar_consulta(sql, (id_venta,))
        
        if resultado:
            return dict(resultado[0])
        
        return None
    
    def obtener_detalle(self, id_venta: int) -> List[Dict]:
        """
        Obtiene el detalle completo de una venta (productos vendidos)
        
        Args:
            id_venta (int): ID de la venta
            
        Returns:
            Lista de productos con cantidades y precios
            
        Ejemplo de resultado:
            [
                {
                    'producto': 'Arroz Diana 1kg',
                    'cantidad': 5,
                    'precio_unitario': 2.50,
                    'subtotal': 12.50
                },
                ...
            ]
        """
        sql = """
            SELECT dv.id_detalle, dv.cantidad, dv.precio_unitario, dv.subtotal,
                   p.codigo_producto, p.nombre_producto
            FROM detalle_ventas dv
            INNER JOIN productos p ON dv.id_producto = p.id_producto
            WHERE dv.id_venta = ?
            ORDER BY dv.id_detalle
        """
        
        resultados = self.db.ejecutar_consulta(sql, (id_venta,))
        
        return [dict(row) for row in resultados]
    
    def listar_por_fecha(self, fecha_inicio: str, fecha_fin: str) -> List[Dict]:
        """
        Lista todas las ventas en un rango de fechas
        
        Args:
            fecha_inicio (str): Fecha inicial en formato 'YYYY-MM-DD'
            fecha_fin (str): Fecha final en formato 'YYYY-MM-DD'
            
        Returns:
            Lista de ventas en el período
            
        Ejemplo de uso:
            ventas = modelo_venta.listar_por_fecha('2025-01-01', '2025-01-31')
            total_mes = sum(v['total_venta'] for v in ventas)
        """
        sql = """
            SELECT v.id_venta, v.fecha_venta, v.total_venta, v.estado,
                   u.nombre_completo AS vendedor
            FROM ventas v
            INNER JOIN usuarios u ON v.id_usuario = u.id_usuario
            WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
            ORDER BY v.fecha_venta DESC
        """
        
        resultados = self.db.ejecutar_consulta(sql, (fecha_inicio, fecha_fin))
        
        return [dict(row) for row in resultados]
    
    def listar_por_usuario(self, id_usuario: int, limite: int = 20) -> List[Dict]:
        """
        Lista las últimas ventas de un usuario específico
        
        Args:
            id_usuario (int): ID del vendedor
            limite (int): Cantidad máxima de resultados
            
        Returns:
            Lista de ventas del usuario
            
        Útil para:
            - Comisiones de vendedores
            - Auditoría de operaciones
            - Estadísticas individuales
        """
        sql = """
            SELECT id_venta, fecha_venta, total_venta, estado
            FROM ventas
            WHERE id_usuario = ?
            ORDER BY fecha_venta DESC
            LIMIT ?
        """
        
        resultados = self.db.ejecutar_consulta(sql, (id_usuario, limite))
        
        return [dict(row) for row in resultados]
    
    def obtener_total_del_dia(self, fecha: Optional[str] = None) -> float:
        """
        Calcula el total de ventas de un día específico
        
        Args:
            fecha (str): Fecha en formato 'YYYY-MM-DD' (si es None, usa hoy)
            
        Returns:
            float: Total vendido en el día
            
        Útil para:
            - Cierre de caja diario
            - Dashboard en tiempo real
            - Comparación con días anteriores
        """
        if fecha is None:
            fecha = datetime.now().strftime("%Y-%m-%d")
        
        sql = """
            SELECT COALESCE(SUM(total_venta), 0) AS total_dia
            FROM ventas
            WHERE DATE(fecha_venta) = ? AND estado = 'completada'
        """
        
        resultado = self.db.ejecutar_consulta(sql, (fecha,))
        
        if resultado:
            return float(resultado[0]['total_dia'])
        
        return 0.0
    
    def obtener_productos_mas_vendidos(self, limite: int = 10) -> List[Dict]:
        """
        Identifica los productos con mayor volumen de ventas
        
        Args:
            limite (int): Top N productos
            
        Returns:
            Lista de productos ordenados por cantidad vendida
            
        Ejemplo de resultado:
            [
                {'producto': 'Arroz Diana 1kg', 'unidades_vendidas': 150, 'ingresos': 375.00},
                ...
            ]
        """
        sql = """
            SELECT p.nombre_producto, 
                   SUM(dv.cantidad) AS unidades_vendidas,
                   SUM(dv.subtotal) AS ingresos_totales
            FROM detalle_ventas dv
            INNER JOIN productos p ON dv.id_producto = p.id_producto
            INNER JOIN ventas v ON dv.id_venta = v.id_venta
            WHERE v.estado = 'completada'
            GROUP BY p.id_producto, p.nombre_producto
            ORDER BY unidades_vendidas DESC
            LIMIT ?
        """
        
        resultados = self.db.ejecutar_consulta(sql, (limite,))
        
        return [dict(row) for row in resultados]
    
    def anular_venta(self, id_venta: int, motivo: str) -> bool:
        """
        Anula una venta (NO la elimina, solo cambia su estado)
        
        Args:
            id_venta (int): ID de la venta a anular
            motivo (str): Razón de la anulación
            
        Returns:
            bool: True si se anuló correctamente
            
        IMPORTANTE:
            - Anular NO devuelve stock automáticamente (requiere ajuste manual)
            - La venta permanece en la BD para auditoría
            - El estado cambia de 'completada' a 'anulada'
        """
        sql = """
            UPDATE ventas 
            SET estado = 'anulada', observaciones = ?
            WHERE id_venta = ?
        """
        
        return self.db.ejecutar_transaccion(sql, (motivo, id_venta))
    
    def generar_reporte_periodo(self, fecha_inicio: str, fecha_fin: str) -> Dict:
        """
        Genera un reporte completo de ventas en un período
        
        Args:
            fecha_inicio (str): Fecha inicial 'YYYY-MM-DD'
            fecha_fin (str): Fecha final 'YYYY-MM-DD'
            
        Returns:
            Dict con estadísticas del período
            
        Ejemplo de resultado:
            {
                'total_ventas': 50,
                'ingresos_totales': 5250.75,
                'ticket_promedio': 105.02,
                'ventas_por_usuario': [...],
                'productos_mas_vendidos': [...]
            }
        """
        # Total de ventas e ingresos
        sql_resumen = """
            SELECT COUNT(*) AS total_ventas,
                   SUM(total_venta) AS ingresos_totales,
                   AVG(total_venta) AS ticket_promedio
            FROM ventas
            WHERE DATE(fecha_venta) BETWEEN ? AND ?
            AND estado = 'completada'
        """
        
        resumen = self.db.ejecutar_consulta(sql_resumen, (fecha_inicio, fecha_fin))
        
        # Ventas por usuario
        sql_usuarios = """
            SELECT u.nombre_completo, COUNT(*) AS ventas, SUM(v.total_venta) AS total
            FROM ventas v
            INNER JOIN usuarios u ON v.id_usuario = u.id_usuario
            WHERE DATE(v.fecha_venta) BETWEEN ? AND ?
            AND v.estado = 'completada'
            GROUP BY u.id_usuario, u.nombre_completo
            ORDER BY total DESC
        """
        
        ventas_usuarios = self.db.ejecutar_consulta(sql_usuarios, (fecha_inicio, fecha_fin))
        
        reporte = {
            'periodo': f'{fecha_inicio} a {fecha_fin}',
            'total_ventas': resumen[0]['total_ventas'] if resumen else 0,
            'ingresos_totales': float(resumen[0]['ingresos_totales'] or 0) if resumen else 0.0,
            'ticket_promedio': float(resumen[0]['ticket_promedio'] or 0) if resumen else 0.0,
            'ventas_por_usuario': [dict(row) for row in ventas_usuarios]
        }
        
        return reporte