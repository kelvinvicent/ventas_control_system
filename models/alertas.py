"""
Modelo de Alertas Inteligentes

RESPONSABILIDADES:
1. Predecir cuándo se agotará el stock de productos
2. Detectar ventas inusuales (posible fraude o error)
3. Identificar productos que no rotan
4. Generar alertas proactivas para el negocio
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
from database.database_manager import DatabaseManager


class AlertasInteligentes:
    """
    Motor de alertas inteligentes del sistema
    
    Analiza datos históricos para generar predicciones y alertas
    que ayudan al usuario a tomar decisiones proactivas.
    
    Tipos de alertas:
        - CRITICO: Requiere acción inmediata (stock agotándose)
        - ADVERTENCIA: Situación a monitorear (sin rotación)
        - INFO: Información útil (rendimiento vs metas)
    """
    
    # Configuración de umbrales
    DIAS_ALERTA_STOCK = 7       # Alertar si el stock dura menos de 7 días
    DIAS_SIN_ROTACION = 30      # Producto sin ventas en 30 días
    DESVIACIONES_VENTA_INUSUAL = 3  # 3 desviaciones estándar = inusual
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db = db_manager
    
    def predecir_dias_stock(self, id_producto: int) -> Dict:
        """
        Calcula en cuántos días se agotará un producto
        basado en el promedio de ventas de los últimos 30 días.
        
        Args:
            id_producto (int): ID del producto a analizar
            
        Returns:
            Dict con:
                - dias_restantes: Días estimados hasta agotar
                - promedio_diario: Unidades vendidas por día
                - stock_actual: Stock disponible
                - es_critico: True si requiere acción urgente
                
        Ejemplo:
            prediccion = alertas.predecir_dias_stock(5)
            if prediccion['es_critico']:
                print(f"¡Urgente! Solo quedan {prediccion['dias_restantes']} días")
        """
        # Obtener promedio diario de ventas (últimos 30 días)
        sql_promedio = """
            SELECT COALESCE(SUM(dv.cantidad), 0) / 30.0 AS promedio_diario
            FROM detalle_ventas dv
            JOIN ventas v ON dv.id_venta = v.id_venta
            WHERE dv.id_producto = ?
            AND v.estado = 'completada'
            AND v.fecha_venta >= date('now', '-30 days')
        """
        
        resultado = self.db.ejecutar_consulta(sql_promedio, (id_producto,))
        promedio_diario = float(resultado[0]['promedio_diario']) if resultado else 0
        
        # Obtener stock actual y datos del producto
        sql_stock = """
            SELECT nombre_producto, stock_actual, stock_minimo
            FROM productos
            WHERE id_producto = ? AND activo = 1
        """
        
        producto = self.db.ejecutar_consulta(sql_stock, (id_producto,))
        
        if not producto:
            return {
                'dias_restantes': 999,
                'promedio_diario': 0,
                'stock_actual': 0,
                'es_critico': False,
                'mensaje': 'Producto no encontrado'
            }
        
        stock_actual = producto[0]['stock_actual']
        nombre = producto[0]['nombre_producto']
        
        # Calcular días restantes
        if promedio_diario > 0:
            dias_restantes = int(stock_actual / promedio_diario)
        else:
            dias_restantes = 999  # Sin ventas recientes
        
        es_critico = dias_restantes <= self.DIAS_ALERTA_STOCK and promedio_diario > 0
        
        return {
            'id_producto': id_producto,
            'nombre_producto': nombre,
            'dias_restantes': dias_restantes,
            'promedio_diario': round(promedio_diario, 2),
            'stock_actual': stock_actual,
            'es_critico': es_critico,
            'mensaje': f"{nombre}: ~{dias_restantes} días de stock" if dias_restantes < 999 
                       else f"{nombre}: Sin ventas recientes"
        }
    
    def detectar_venta_inusual(self, total_venta: float) -> Dict:
        """
        Detecta si una venta es inusualmente alta o baja.
        
        Utiliza el método de desviaciones estándar para identificar
        valores atípicos (outliers) comparando contra el historial.
        
        Args:
            total_venta (float): Monto de la venta a evaluar
            
        Returns:
            Dict con:
                - es_inusual: True si la venta es atípica
                - tipo: 'muy_alta', 'muy_baja', o 'normal'
                - promedio: Promedio histórico
                - desviacion: Desviación estándar
                - mensaje: Descripción de la situación
                
        Ejemplo:
            resultado = alertas.detectar_venta_inusual(5000)
            if resultado['es_inusual']:
                # Pedir confirmación adicional
        """
        # Calcular estadísticas de los últimos 30 días
        sql_stats = """
            SELECT 
                AVG(total_venta) AS promedio,
                AVG(total_venta * total_venta) - AVG(total_venta) * AVG(total_venta) AS varianza
            FROM ventas
            WHERE estado = 'completada'
            AND fecha_venta >= date('now', '-30 days')
        """
        
        resultado = self.db.ejecutar_consulta(sql_stats)
        
        if not resultado or resultado[0]['promedio'] is None:
            return {
                'es_inusual': False,
                'tipo': 'sin_datos',
                'mensaje': 'No hay datos suficientes para comparar'
            }
        
        promedio = float(resultado[0]['promedio'])
        varianza = float(resultado[0]['varianza'] or 0)
        desviacion = varianza ** 0.5 if varianza > 0 else 0
        
        # Calcular límites (promedio ± 3 desviaciones)
        limite_superior = promedio + (self.DESVIACIONES_VENTA_INUSUAL * desviacion)
        limite_inferior = max(0, promedio - (self.DESVIACIONES_VENTA_INUSUAL * desviacion))
        
        if total_venta > limite_superior:
            return {
                'es_inusual': True,
                'tipo': 'muy_alta',
                'promedio': round(promedio, 2),
                'desviacion': round(desviacion, 2),
                'limite_superior': round(limite_superior, 2),
                'mensaje': f'Venta inusualmente alta: Bs. {total_venta:.2f} (promedio: Bs. {promedio:.2f})'
            }
        elif total_venta < limite_inferior and limite_inferior > 0:
            return {
                'es_inusual': True,
                'tipo': 'muy_baja',
                'promedio': round(promedio, 2),
                'desviacion': round(desviacion, 2),
                'limite_inferior': round(limite_inferior, 2),
                'mensaje': f'Venta inusualmente baja: Bs. {total_venta:.2f} (promedio: Bs. {promedio:.2f})'
            }
        else:
            return {
                'es_inusual': False,
                'tipo': 'normal',
                'promedio': round(promedio, 2),
                'desviacion': round(desviacion, 2),
                'mensaje': 'Venta dentro del rango normal'
            }
    
    def obtener_productos_sin_rotacion(self, dias: int = 30) -> List[Dict]:
        """
        Identifica productos que no se han vendido en X días.
        
        Estos productos podrían estar:
        - Mal ubicados en el local
        - Con precio no competitivo
        - Próximos a vencer
        - Obsoletos
        
        Args:
            dias (int): Cantidad de días sin ventas para considerar estancado
            
        Returns:
            Lista de productos sin movimiento
            
        Ejemplo:
            estancados = alertas.obtener_productos_sin_rotacion(45)
            for p in estancados:
                print(f"Revisar: {p['nombre']} - Sin ventas hace {p['dias_sin_venta']} días")
        """
        # Consulta simplificada que no depende de fecha_creacion
        sql = """
            SELECT 
                p.id_producto,
                p.codigo_producto,
                p.nombre_producto,
                p.stock_actual,
                p.precio_unitario,
                (SELECT MAX(v.fecha_venta) 
                 FROM detalle_ventas dv 
                 JOIN ventas v ON dv.id_venta = v.id_venta
                 WHERE dv.id_producto = p.id_producto 
                 AND v.estado = 'completada') AS ultima_venta
            FROM productos p
            WHERE p.activo = 1
            AND p.stock_actual > 0
        """
        
        resultados = self.db.ejecutar_consulta(sql)
        
        productos = []
        from datetime import datetime
        
        for row in resultados:
            ultima_venta = row['ultima_venta']
            
            # Calcular días sin venta
            if ultima_venta:
                # Convertir fecha de la BD
                try:
                    fecha_ultima = datetime.strptime(ultima_venta[:10], '%Y-%m-%d')
                    dias_sin_venta = (datetime.now() - fecha_ultima).days
                except:
                    dias_sin_venta = 999  # Error parsing, asumir mucho tiempo
            else:
                # Nunca se ha vendido
                dias_sin_venta = 999
            
            # Solo incluir si supera el umbral
            if dias_sin_venta >= dias:
                valor_inventario = row['stock_actual'] * row['precio_unitario']
                productos.append({
                    'id_producto': row['id_producto'],
                    'codigo_producto': row['codigo_producto'],
                    'nombre_producto': row['nombre_producto'],
                    'stock_actual': row['stock_actual'],
                    'precio_unitario': row['precio_unitario'],
                    'valor_inventario': round(valor_inventario, 2),
                    'dias_sin_venta': dias_sin_venta,
                    'ultima_venta': ultima_venta or 'Nunca',
                    'mensaje': f"{row['nombre_producto']}: {dias_sin_venta} días sin venta" if dias_sin_venta < 999
                              else f"{row['nombre_producto']}: Sin ventas registradas",
                    'icono': '📦'
                })
        
        # Ordenar por días sin venta (más estancado primero)
        productos.sort(key=lambda x: x['dias_sin_venta'], reverse=True)
        
        return productos
    
    def obtener_alertas_stock_critico(self) -> List[Dict]:
        """
        Obtiene todos los productos con predicción de stock crítico.
        
        Analiza todos los productos activos y retorna aquellos que
        se agotarán en los próximos DIAS_ALERTA_STOCK días.
        
        Returns:
            Lista de productos con stock crítico ordenados por urgencia
        """
        # Obtener todos los productos activos con stock
        sql = """
            SELECT id_producto, nombre_producto, stock_actual
            FROM productos
            WHERE activo = 1 AND stock_actual > 0
        """
        
        productos = self.db.ejecutar_consulta(sql)
        alertas_criticas = []
        
        for prod in productos:
            prediccion = self.predecir_dias_stock(prod['id_producto'])
            
            if prediccion['es_critico']:
                alertas_criticas.append({
                    'tipo': 'stock_critico',
                    'nivel': 'CRITICO',
                    'id_producto': prod['id_producto'],
                    'nombre_producto': prod['nombre_producto'],
                    'stock_actual': prod['stock_actual'],
                    'dias_restantes': prediccion['dias_restantes'],
                    'promedio_diario': prediccion['promedio_diario'],
                    'mensaje': prediccion['mensaje'],
                    'icono': '🔴'
                })
        
        # Ordenar por días restantes (más urgente primero)
        alertas_criticas.sort(key=lambda x: x['dias_restantes'])
        
        return alertas_criticas
    
    def obtener_alertas_stock_bajo(self) -> List[Dict]:
        """
        Obtiene productos que ya están por debajo del stock mínimo.
        
        Diferente de stock_critico (predicción), esto es stock_bajo (actual).
        
        Returns:
            Lista de productos con stock <= stock_minimo
        """
        sql = """
            SELECT 
                id_producto, 
                codigo_producto, 
                nombre_producto, 
                stock_actual, 
                stock_minimo,
                (stock_minimo - stock_actual) AS faltante
            FROM productos
            WHERE stock_actual <= stock_minimo 
            AND activo = 1
            ORDER BY faltante DESC
        """
        
        resultados = self.db.ejecutar_consulta(sql)
        
        alertas = []
        for row in resultados:
            alertas.append({
                'tipo': 'stock_bajo',
                'nivel': 'ADVERTENCIA',
                'id_producto': row['id_producto'],
                'codigo_producto': row['codigo_producto'],
                'nombre_producto': row['nombre_producto'],
                'stock_actual': row['stock_actual'],
                'stock_minimo': row['stock_minimo'],
                'faltante': row['faltante'],
                'mensaje': f"{row['nombre_producto']}: {row['stock_actual']} uds (mín: {row['stock_minimo']})",
                'icono': '🟡'
            })
        
        return alertas
    
    def obtener_resumen_ventas_hoy(self) -> Dict:
        """
        Obtiene un resumen de las ventas del día actual.
        
        Returns:
            Dict con métricas del día comparadas con promedio
        """
        # Ventas de hoy
        sql_hoy = """
            SELECT 
                COUNT(*) AS transacciones,
                COALESCE(SUM(total_venta), 0) AS total_vendido
            FROM ventas
            WHERE DATE(fecha_venta) = DATE('now')
            AND estado = 'completada'
        """
        
        hoy = self.db.ejecutar_consulta(sql_hoy)[0]
        
        # Promedio de los últimos 30 días (excluyendo hoy)
        sql_promedio = """
            SELECT 
                COALESCE(AVG(total_dia), 0) AS promedio_diario
            FROM (
                SELECT DATE(fecha_venta) AS fecha, SUM(total_venta) AS total_dia
                FROM ventas
                WHERE DATE(fecha_venta) >= DATE('now', '-30 days')
                AND DATE(fecha_venta) < DATE('now')
                AND estado = 'completada'
                GROUP BY DATE(fecha_venta)
            )
        """
        
        promedio = self.db.ejecutar_consulta(sql_promedio)[0]
        promedio_diario = float(promedio['promedio_diario'] or 0)
        total_hoy = float(hoy['total_vendido'] or 0)
        
        # Calcular variación
        if promedio_diario > 0:
            variacion = ((total_hoy - promedio_diario) / promedio_diario) * 100
        else:
            variacion = 0
        
        return {
            'transacciones_hoy': hoy['transacciones'],
            'total_vendido_hoy': round(total_hoy, 2),
            'promedio_diario': round(promedio_diario, 2),
            'variacion_porcentaje': round(variacion, 1),
            'esta_por_encima': total_hoy >= promedio_diario,
            'mensaje': f"Ventas hoy: Bs. {total_hoy:.2f} ({'+' if variacion >= 0 else ''}{variacion:.1f}% vs promedio)"
        }
    
    def obtener_todas_alertas(self) -> Dict:
        """
        Obtiene un resumen completo de todas las alertas activas.
        
        Returns:
            Dict con todas las alertas categorizadas por tipo
            
        Esta es la función principal que se llama al iniciar el sistema.
        """
        alertas_criticas = self.obtener_alertas_stock_critico()
        alertas_stock_bajo = self.obtener_alertas_stock_bajo()
        productos_sin_rotacion = self.obtener_productos_sin_rotacion(self.DIAS_SIN_ROTACION)
        resumen_ventas = self.obtener_resumen_ventas_hoy()
        
        # Contar totales por nivel
        total_criticas = len(alertas_criticas)
        total_advertencias = len(alertas_stock_bajo) + len(productos_sin_rotacion)
        total_alertas = total_criticas + total_advertencias
        
        return {
            'total_alertas': total_alertas,
            'total_criticas': total_criticas,
            'total_advertencias': total_advertencias,
            'criticas': {
                'stock_critico': alertas_criticas
            },
            'advertencias': {
                'stock_bajo': alertas_stock_bajo,
                'sin_rotacion': productos_sin_rotacion if len(productos_sin_rotacion) <= 10 
                               else productos_sin_rotacion[:10]  # Limitar a 10
            },
            'info': {
                'resumen_ventas': resumen_ventas
            },
            'hay_alertas_criticas': total_criticas > 0,
            'hay_alertas': total_alertas > 0
        }
    
    def obtener_patron_ventas_semanal(self, id_producto: int = None) -> List[Dict]:
        """
        Identifica el patrón de ventas por día de la semana.
        
        Args:
            id_producto: Si se especifica, analiza solo ese producto.
                        Si es None, analiza ventas globales.
        
        Returns:
            Lista con ventas promedio por día de la semana
        """
        if id_producto:
            sql = """
                SELECT 
                    CASE CAST(strftime('%w', v.fecha_venta) AS INTEGER)
                        WHEN 0 THEN 'Domingo'
                        WHEN 1 THEN 'Lunes'
                        WHEN 2 THEN 'Martes'
                        WHEN 3 THEN 'Miércoles'
                        WHEN 4 THEN 'Jueves'
                        WHEN 5 THEN 'Viernes'
                        WHEN 6 THEN 'Sábado'
                    END AS dia_semana,
                    CAST(strftime('%w', v.fecha_venta) AS INTEGER) AS dia_numero,
                    SUM(dv.cantidad) AS total_unidades,
                    COUNT(DISTINCT v.id_venta) AS total_ventas
                FROM detalle_ventas dv
                JOIN ventas v ON dv.id_venta = v.id_venta
                WHERE dv.id_producto = ?
                AND v.estado = 'completada'
                AND v.fecha_venta >= date('now', '-90 days')
                GROUP BY dia_numero
                ORDER BY dia_numero
            """
            resultados = self.db.ejecutar_consulta(sql, (id_producto,))
        else:
            sql = """
                SELECT 
                    CASE CAST(strftime('%w', fecha_venta) AS INTEGER)
                        WHEN 0 THEN 'Domingo'
                        WHEN 1 THEN 'Lunes'
                        WHEN 2 THEN 'Martes'
                        WHEN 3 THEN 'Miércoles'
                        WHEN 4 THEN 'Jueves'
                        WHEN 5 THEN 'Viernes'
                        WHEN 6 THEN 'Sábado'
                    END AS dia_semana,
                    CAST(strftime('%w', fecha_venta) AS INTEGER) AS dia_numero,
                    SUM(total_venta) AS total_vendido,
                    COUNT(*) AS total_transacciones
                FROM ventas
                WHERE estado = 'completada'
                AND fecha_venta >= date('now', '-90 days')
                GROUP BY dia_numero
                ORDER BY dia_numero
            """
            resultados = self.db.ejecutar_consulta(sql)
        
        return [dict(row) for row in resultados]
