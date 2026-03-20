"""
Controlador de Proveedores

RESPONSABILIDADES:
1. Coordinar operaciones CRUD de proveedores
2. Búsqueda rápida para autocompletado
3. Validación de datos antes de crear/actualizar
"""

from typing import List, Dict, Tuple, Optional
from database.database_manager import DatabaseManager
from models.proveedor import Proveedor


class ControladorProveedores:
    """Controlador para gestión de proveedores"""

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.proveedor_model = Proveedor(db_manager)

    def buscar_proveedor_rapido(self, criterio: str) -> List[Dict]:
        """Búsqueda rápida de proveedores para autocompletado"""
        if not criterio or len(criterio) < 2:
            return []
        return self.proveedor_model.buscar_rapido(criterio)

    def validar_y_crear_proveedor(self, datos: Dict) -> Tuple[bool, str]:
        """Valida los datos y crea un nuevo proveedor"""
        if not datos.get('razon_social', '').strip():
            return False, "❌ La razón social es requerida"

        if not datos.get('documento_id', '').strip():
            return False, "❌ El documento (RIF/CI) es requerido"

        tipo_documento = datos.get('tipo_documento', 'RIF')

        exito, resultado = self.proveedor_model.crear(
            razon_social=datos['razon_social'],
            documento_id=datos['documento_id'],
            tipo_documento=tipo_documento,
            direccion=datos.get('direccion'),
            telefono=datos.get('telefono'),
            email=datos.get('email'),
            contacto=datos.get('contacto')
        )

        if exito:
            return True, f"✓ Proveedor creado exitosamente (ID: {resultado})"

        return False, resultado

    def listar_proveedores(self, solo_activos: bool = True) -> List[Dict]:
        """Lista todos los proveedores"""
        return self.proveedor_model.listar_todos(solo_activos)

    def actualizar_proveedor(self, id_proveedor: int, datos: Dict) -> Tuple[bool, str]:
        """Actualiza un proveedor existente"""
        if not id_proveedor:
            return False, "❌ ID de proveedor no válido"

        exito = self.proveedor_model.actualizar(
            id_proveedor=id_proveedor,
            razon_social=datos.get('razon_social'),
            direccion=datos.get('direccion'),
            telefono=datos.get('telefono'),
            email=datos.get('email'),
            contacto=datos.get('contacto')
        )

        if exito:
            return True, "✓ Proveedor actualizado correctamente"

        return False, "❌ Error al actualizar proveedor"

    def eliminar_proveedor(self, id_proveedor: int) -> Tuple[bool, str]:
        """Desactiva un proveedor (borrado lógico)"""
        if self.proveedor_model.desactivar(id_proveedor):
            return True, "✓ Proveedor eliminado correctamente"

        return False, "❌ Error al eliminar proveedor"

    def obtener_estadisticas(self) -> Dict:
        """Obtiene estadísticas de proveedores"""
        return {
            'total_proveedores': self.proveedor_model.contar_proveedores()
        }
