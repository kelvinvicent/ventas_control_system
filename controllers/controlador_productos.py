"""
Controlador de Productos

RESPONSABILIDADES:
1. Coordinar búsquedas avanzadas de productos
2. Gestionar alertas de stock bajo
3. Validar datos antes de crear/modificar productos
4. Generar reportes de inventario
"""

from typing import List, Dict, Optional
from database.database_manager import DatabaseManager
from models.producto import Producto

class ControladorProductos:
    """
    Controlador que gestiona todas las operaciones de productos
    
    Actúa como intermediario entre las vistas y el modelo de Producto
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Gestor de base de datos
        """
        self.db = db_manager
        self.producto_model = Producto(db_manager)
    
    def buscar_producto_inteligente(self, criterio: str) -> List[Dict]:
        """
        Búsqueda inteligente que prueba código primero, luego nombre
        
        Args:
            criterio (str): Texto de búsqueda
            
        Returns:
            Lista de productos encontrados
            
        LÓGICA:
            1. Si el criterio parece un código (ej: "PROD-001"), buscar por código
            2. Si no encuentra nada, buscar por nombre
            3. Esto mejora la experiencia del usuario
            
        Ejemplo de uso:
            # Usuario escribe "PROD-001" → busca por código
            # Usuario escribe "arroz" → busca por nombre
        """
        if not criterio or not criterio.strip():
            return []
        
        criterio = criterio.strip()
        
        # Intentar búsqueda por código primero
        producto = self.producto_model.buscar_por_codigo(criterio)
        
        if producto:
            # Si encuentra por código, retornar en lista
            return [producto]
        
        # Si no encuentra, buscar por nombre
        return self.producto_model.buscar_por_nombre(criterio)
    
    def obtener_productos_para_tabla(self) -> List[tuple]:
        """
        Obtiene productos formateados para mostrar en una tabla (Treeview)
        
        Returns:
            Lista de tuplas listas para insertar en la vista
            
        Formato de salida:
            [
                ('PROD-001', 'Arroz Diana 1kg', 'Bs. 2.50', 150, 20),
                ('PROD-002', 'Aceite Goya 1L', 'Bs. 4.75', 80, 15),
                ...
            ]
        """
        productos = self.producto_model.obtener_todos()
        
        productos_formateados = []
        
        for prod in productos:
            fila = (
                prod['codigo_producto'],
                prod['nombre_producto'],
                prod['precio_unitario'],  # Precio raw (float) para que la vista lo formatee
                prod['stock_actual'],
                prod['stock_minimo']
            )
            productos_formateados.append(fila)
        
        return productos_formateados
    
    def verificar_alertas_stock(self) -> List[Dict]:
        """
        Identifica productos que necesitan reabastecimiento
        
        Returns:
            Lista de productos con stock bajo
            
        Útil para:
            - Mostrar notificaciones en el dashboard
            - Generar órdenes de compra automáticas
            - Alertas por email (futuro)
        """
        productos_bajo_stock = self.producto_model.obtener_stock_bajo()
        
        if productos_bajo_stock:
            print(f"⚠️  ALERTA: {len(productos_bajo_stock)} productos con stock bajo")
            for prod in productos_bajo_stock:
                print(f"   - {prod['nombre_producto']}: {prod['stock_actual']} unidades")
        
        return productos_bajo_stock
    
    def validar_datos_producto(self, codigo: str, nombre: str, precio: float, 
                                stock: int, stock_minimo: int) -> tuple[bool, str]:
        """
        Valida los datos ANTES de crear o modificar un producto
        
        Args:
            codigo (str): Código del producto
            nombre (str): Nombre del producto
            precio (float): Precio unitario
            stock (int): Stock actual
            stock_minimo (int): Stock mínimo
            
        Returns:
            Tuple (es_valido: bool, mensaje_error: str)
            
        VALIDACIONES:
            - Código no vacío y único
            - Nombre no vacío
            - Precio mayor a 0
            - Stock no negativo
            - Stock mínimo no negativo
        """
        # Validar código
        if not codigo or not codigo.strip():
            return False, "El código del producto no puede estar vacío"
        
        # Validar nombre
        if not nombre or not nombre.strip():
            return False, "El nombre del producto no puede estar vacío"
        
        # Validar precio
        if precio <= 0:
            return False, "El precio debe ser mayor a 0"
        
        # Validar stock
        if stock < 0:
            return False, "El stock no puede ser negativo"
        
        # Validar stock mínimo
        if stock_minimo < 0:
            return False, "El stock mínimo no puede ser negativo"
        
        # Si todo está bien
        return True, "Validación exitosa"
    
    def crear_producto_con_validacion(self, codigo: str, nombre: str, descripcion: str,
                                       precio: float, stock_inicial: int, 
                                       stock_minimo: int) -> tuple[bool, str]:
        """
        Crea un producto con validación previa de datos
        
        Args:
            codigo (str): Código único del producto
            nombre (str): Nombre del producto
            descripcion (str): Descripción detallada
            precio (float): Precio de venta
            stock_inicial (int): Cantidad inicial
            stock_minimo (int): Límite para alertas
            
        Returns:
            Tuple (exito: bool, mensaje: str)
        """
        # Validar datos primero
        es_valido, mensaje = self.validar_datos_producto(
            codigo, nombre, precio, stock_inicial, stock_minimo
        )
        
        if not es_valido:
            return False, f"❌ Validación fallida: {mensaje}"
        
        # Verificar que el código no exista
        producto_existente = self.producto_model.buscar_por_codigo(codigo)
        if producto_existente:
            return False, f"❌ El código '{codigo}' ya existe"
        
        # Intentar crear el producto
        exito = self.producto_model.crear_producto(
            codigo, nombre, descripcion, precio, stock_inicial, stock_minimo
        )
        
        if exito:
            return True, f"✅ Producto '{nombre}' creado exitosamente"
        else:
            return False, "❌ Error al crear el producto"
    
    def generar_reporte_inventario(self) -> Dict:
        """
        Genera un reporte completo del inventario
        
        Returns:
            Dict con estadísticas del inventario
            
        Incluye:
            - Total de productos
            - Valor total del inventario
            - Productos con stock bajo
            - Productos más caros/baratos
        """
        productos = self.producto_model.obtener_todos()
        productos_bajo_stock = self.producto_model.obtener_stock_bajo()
        
        # Calcular valor total del inventario
        valor_total = sum(p['precio_unitario'] * p['stock_actual'] for p in productos)
        
        # Producto más caro
        producto_mas_caro = max(productos, key=lambda p: p['precio_unitario']) if productos else None
        
        # Producto más barato
        producto_mas_barato = min(productos, key=lambda p: p['precio_unitario']) if productos else None
        
        reporte = {
            'total_productos': len(productos),
            'productos_activos': len(productos),
            'productos_stock_bajo': len(productos_bajo_stock),
            'valor_total_inventario': round(valor_total, 2),
            'producto_mas_caro': producto_mas_caro,
            'producto_mas_barato': producto_mas_barato,
            'alertas': productos_bajo_stock
        }
        
        return reporte
    
    def ajustar_stock_con_motivo(self, id_producto: int, nueva_cantidad: int, 
                                  motivo: str, id_usuario: int) -> tuple[bool, str]:
        """
        Ajusta stock con registro de auditoría
        
        Args:
            id_producto (int): ID del producto
            nueva_cantidad (int): Nueva cantidad en inventario
            motivo (str): Razón del ajuste
            id_usuario (int): Usuario que realiza el ajuste
            
        Returns:
            Tuple (exito: bool, mensaje: str)
            
        NOTA: En una versión más completa, esto registraría el ajuste
              en una tabla de auditoría separada
        """
        # Validar cantidad
        if nueva_cantidad < 0:
            return False, "❌ La cantidad no puede ser negativa"
        
        # Realizar ajuste
        exito = self.producto_model.ajustar_stock_manual(id_producto, nueva_cantidad, motivo)
        
        if exito:
            # En producción, aquí registraríamos en tabla de auditoría
            mensaje = f"✅ Stock ajustado correctamente\n"
            mensaje += f"Motivo: {motivo}\n"
            mensaje += f"Nueva cantidad: {nueva_cantidad}"
            
            print(f"📝 AUDITORÍA: Usuario {id_usuario} ajustó stock del producto {id_producto}")
            
            return True, mensaje
        else:
            return False, "❌ Error al ajustar el stock"