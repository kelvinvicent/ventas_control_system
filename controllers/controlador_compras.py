"""
Controlador de Compras

Maneja la lógica de negocio para registrar y gestionar compras.
"""

from typing import Dict, List, Tuple
from database.database_manager import DatabaseManager
from models.compra import Compra
from models.producto import Producto

class ControladorCompras:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.compra_model = Compra(db_manager)
        self.producto_model = Producto(db_manager)

    def registrar_compra(self, proveedor: str, tipo_compra: str, estado: str, 
                         id_usuario: int, detalles: List[Dict]) -> Tuple[bool, str]:
        """
        Registra una compra y, si el estado es 'completada', actualiza el stock automáticamente.
        """
        if not detalles:
            return False, "La compra no tiene productos"
            
        total = sum(d['subtotal'] for d in detalles)
        
        id_compra = self.compra_model.registrar_compra(
            proveedor, total, tipo_compra, estado, id_usuario, detalles
        )
        
        if not id_compra:
            return False, "Error en base de datos al registrar la compra"
            
        # Si la compra se marca como completada inmediatamente, sumar stock
        if estado == 'completada':
            for d in detalles:
                producto = self.producto_model.buscar_por_codigo(d['codigo'])
                if producto:
                    nuevo_stock = producto['stock_actual'] + d['cantidad']
                    self.producto_model.ajustar_stock_manual(
                        producto['id_producto'], nuevo_stock, f"Compra #{id_compra} - {tipo_compra}"
                    )
                    
        return True, f"Compra #{id_compra} registrada correctamente"

    def cambiar_estado_compra(self, id_compra: int, estado_actual: str, nuevo_estado: str) -> Tuple[bool, str]:
        """
        Cambia el estado de una compra. Si pasa a completada, suma el stock.
        """
        if estado_actual == nuevo_estado:
            return False, "El estado es el mismo"
            
        exito = self.compra_model.actualizar_estado(id_compra, nuevo_estado)
        
        if exito and nuevo_estado == 'completada' and estado_actual != 'completada':
            # Sumar stock porque pasó a completada
            detalles = self.compra_model.obtener_detalles(id_compra)
            for d in detalles:
                # buscar el producto para saber el stock actual
                p_db = self.producto_model.buscar_por_codigo(d['codigo_producto'])
                if p_db:
                    nuevo_stock = p_db['stock_actual'] + d['cantidad']
                    self.producto_model.ajustar_stock_manual(
                        p_db['id_producto'], nuevo_stock, f"Compra #{id_compra} completada"
                    )
            return True, "Estado actualizado y stock incrementado"
            
        return exito, "Estado actualizado"

    def obtener_compras(self, filtro_tipo: str = "todas") -> List[Dict]:
        """Obtiene las compras, opcionalmente filtradas por tipo"""
        compras = self.compra_model.obtener_todas()
        if filtro_tipo != "todas":
            compras = [c for c in compras if c['tipo_compra'] == filtro_tipo]
        return compras
