"""
Controlador de Clientes

RESPONSABILIDADES:
1. Coordinar operaciones CRUD de clientes
2. Búsqueda rápida para autocompletado
3. Validación de datos antes de crear/actualizar
"""

from typing import List, Dict, Tuple, Optional
from database.database_manager import DatabaseManager
from models.cliente import Cliente


class ControladorClientes:
    """
    Controlador para gestión de clientes
    
    Actúa como intermediario entre la Vista y el Modelo
    Implementa lógica de negocio adicional
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Gestor de base de datos
        """
        self.db = db_manager
        self.cliente_model = Cliente(db_manager)
    
    def buscar_cliente_rapido(self, criterio: str) -> List[Dict]:
        """
        Búsqueda rápida de clientes para autocompletado
        
        Busca por RIF/CI o por nombre
        
        Args:
            criterio (str): Texto a buscar
            
        Returns:
            Lista de clientes que coinciden (máximo 10)
        """
        if not criterio or len(criterio) < 2:
            return []
        
        return self.cliente_model.buscar_rapido(criterio)
    
    def validar_y_crear_cliente(self, datos: Dict) -> Tuple[bool, str]:
        """
        Valida los datos y crea un nuevo cliente
        
        Args:
            datos (dict): Diccionario con datos del cliente
                - razon_social (requerido)
                - documento_id (requerido)
                - tipo_documento (default: RIF)
                - direccion
                - telefono
                - email
        
        Returns:
            Tuple (exito: bool, mensaje: str)
        """
        # Validar campos requeridos
        if not datos.get('razon_social', '').strip():
            return False, "❌ La razón social es requerida"
        
        if not datos.get('documento_id', '').strip():
            return False, "❌ El documento (RIF/CI) es requerido"
        
        # Tipo de documento por defecto
        tipo_documento = datos.get('tipo_documento', 'RIF')
        
        # Crear cliente
        exito, resultado = self.cliente_model.crear(
            razon_social=datos['razon_social'],
            documento_id=datos['documento_id'],
            tipo_documento=tipo_documento,
            direccion=datos.get('direccion'),
            telefono=datos.get('telefono'),
            email=datos.get('email')
        )
        
        if exito:
            return True, f"✓ Cliente creado exitosamente (ID: {resultado})"
        
        return False, resultado
    
    def obtener_datos_facturacion(self, id_cliente: int) -> Optional[Dict]:
        """
        Obtiene los datos de un cliente para facturación
        
        Retorna un snapshot de los datos que se guardarán en la venta
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            Dict con datos para factura o None
        """
        return self.cliente_model.obtener_datos_facturacion(id_cliente)
    
    def buscar_por_documento(self, documento: str) -> Optional[Dict]:
        """
        Busca un cliente por su documento
        
        Args:
            documento (str): RIF o Cédula
            
        Returns:
            Dict con datos del cliente o None
        """
        return self.cliente_model.buscar_por_documento(documento)
    
    def listar_clientes(self, solo_activos: bool = True) -> List[Dict]:
        """
        Lista todos los clientes
        
        Args:
            solo_activos (bool): Si True, solo muestra activos
            
        Returns:
            Lista de clientes
        """
        return self.cliente_model.listar_todos(solo_activos)
    
    def actualizar_cliente(self, id_cliente: int, datos: Dict) -> Tuple[bool, str]:
        """
        Actualiza un cliente existente
        
        Args:
            id_cliente (int): ID del cliente
            datos (dict): Datos a actualizar
            
        Returns:
            Tuple (exito: bool, mensaje: str)
        """
        if not id_cliente:
            return False, "❌ ID de cliente no válido"
        
        exito = self.cliente_model.actualizar(
            id_cliente=id_cliente,
            razon_social=datos.get('razon_social'),
            direccion=datos.get('direccion'),
            telefono=datos.get('telefono'),
            email=datos.get('email')
        )
        
        if exito:
            return True, "✓ Cliente actualizado correctamente"
        
        return False, "❌ Error al actualizar cliente"
    
    def eliminar_cliente(self, id_cliente: int) -> Tuple[bool, str]:
        """
        Desactiva un cliente (borrado lógico)
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            Tuple (exito: bool, mensaje: str)
        """
        if self.cliente_model.desactivar(id_cliente):
            return True, "✓ Cliente eliminado correctamente"
        
        return False, "❌ Error al eliminar cliente"
    
    def validar_formato_documento(self, documento: str, tipo: str = 'RIF') -> Tuple[bool, str]:
        """
        Valida el formato de un documento
        
        Args:
            documento (str): Documento a validar
            tipo (str): Tipo (RIF o CI)
            
        Returns:
            Tuple (es_valido: bool, mensaje: str)
        """
        return self.cliente_model.validar_documento(documento, tipo)
    
    def obtener_estadisticas(self) -> Dict:
        """
        Obtiene estadísticas de clientes
        
        Returns:
            Dict con estadísticas
        """
        return {
            'total_clientes': self.cliente_model.contar_clientes()
        }
