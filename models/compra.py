"""
Modelo de Compra

Gestiona las operaciones de base de datos para compras de inventario.
"""

from typing import Dict, List, Optional
from database.database_manager import DatabaseManager

class Compra:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def registrar_compra(self, proveedor: str, total: float, tipo_compra: str, 
                         estado: str, id_usuario: int, detalles: List[Dict]) -> Optional[int]:
        """
        Registra una nueva compra y sus detalles en una sola transacción.
        
        Args:
            proveedor: Nombre del proveedor
            total: Monto total
            tipo_compra: 'nueva' o 'reposicion'
            estado: 'completada', 'pendiente', 'cancelada'
            id_usuario: ID del usuario que registra
            detalles: Lista de dicts con id_producto, cantidad, precio_unitario, subtotal
            
        Returns:
            int: ID de la compra registrada, o None si falló
        """
        if not self.db.conexion:
            return None
            
        try:
            # Iniciamos control manual de transacción
            cursor = self.db.conexion.cursor()
            
            # 1. Insertar en compras
            sql_compra = """
                INSERT INTO compras (proveedor, total_compra, tipo_compra, estado_compra, id_usuario)
                VALUES (?, ?, ?, ?, ?)
            """
            cursor.execute(sql_compra, (proveedor, total, tipo_compra, estado, id_usuario))
            id_compra = cursor.lastrowid
            
            # 2. Insertar detalles
            sql_detalle = """
                INSERT INTO detalle_compras (id_compra, id_producto, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """
            for d in detalles:
                cursor.execute(sql_detalle, (
                    id_compra, d['id_producto'], d['cantidad'], d['precio_unitario'], d['subtotal']
                ))
            
            self.db.conexion.commit()
            return id_compra
            
        except Exception as e:
            self.db.conexion.rollback()
            print(f"Error al registrar compra: {e}")
            return None

    def obtener_todas(self) -> List[Dict]:
        """Retorna todas las compras ordenadas por id descendente"""
        sql = """
            SELECT c.id_compra, c.fecha_compra, c.proveedor, c.total_compra, 
                   c.tipo_compra, c.estado_compra, u.nombre_completo as usuario
            FROM compras c
            LEFT JOIN usuarios u ON c.id_usuario = u.id_usuario
            ORDER BY c.id_compra DESC
        """
        resultados = self.db.ejecutar_consulta(sql)
        return [dict(row) for row in resultados]

    def obtener_detalles(self, id_compra: int) -> List[Dict]:
        """Retorna los detalles de una compra específica"""
        sql = """
            SELECT dc.id_detalle, dc.cantidad, dc.precio_unitario, dc.subtotal, 
                   p.codigo_producto, p.nombre_producto
            FROM detalle_compras dc
            JOIN productos p ON dc.id_producto = p.id_producto
            WHERE dc.id_compra = ?
        """
        resultados = self.db.ejecutar_consulta(sql, (id_compra,))
        return [dict(row) for row in resultados]

    def actualizar_estado(self, id_compra: int, nuevo_estado: str) -> bool:
        """Actualiza el estado de una compra"""
        sql = "UPDATE compras SET estado_compra = ? WHERE id_compra = ?"
        return self.db.ejecutar_transaccion(sql, (nuevo_estado, id_compra))
