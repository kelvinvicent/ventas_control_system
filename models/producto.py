"""
Modelo de Producto

RESPONSABILIDADES:
1. Buscar productos (por código, nombre)
2. Validar stock disponible (FUNCIÓN CRÍTICA)
3. Gestionar inventario
4. Identificar productos con stock bajo
"""

from typing import Optional, Dict, List
from database.database_manager import DatabaseManager

class Producto:
    """
    Representa un producto del inventario
    
    Atributos:
        - id_producto: Identificador único
        - codigo_producto: Código de barras o SKU
        - nombre_producto: Nombre descriptivo
        - precio_unitario: Precio de venta
        - stock_actual: Cantidad disponible
        - stock_minimo: Límite para alertas
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db = db_manager
    
    def buscar_por_codigo(self, codigo: str) -> Optional[Dict]:
        """
        Busca UN producto específico por su código único
        
        Args:
            codigo (str): Código del producto (ej: "PROD-001")
            
        Returns:
            Dict con datos del producto o None si no existe
            
        Ejemplo de uso:
            producto = modelo_producto.buscar_por_codigo("PROD-001")
            if producto:
                print(f"Encontrado: {producto['nombre_producto']}")
                print(f"Stock: {producto['stock_actual']}")
        """
        sql = """
            SELECT id_producto, codigo_producto, nombre_producto, 
                   descripcion, precio_unitario, stock_actual, stock_minimo
            FROM productos
            WHERE codigo_producto = ? AND activo = 1
        """
        
        resultado = self.db.ejecutar_consulta(sql, (codigo,))
        
        if resultado:
            return dict(resultado[0])
        
        print(f"Producto '{codigo}' no encontrado")
        return None
    
    def buscar_por_nombre(self, nombre: str) -> List[Dict]:
        """
        Busca productos por nombre (permite coincidencias parciales)
        
        Args:
            nombre (str): Parte del nombre a buscar
            
        Returns:
            Lista de productos que coinciden
            
        Ejemplo de uso:
            # Buscar todos los productos que contengan "arroz"
            productos = modelo_producto.buscar_por_nombre("arroz")
            for p in productos:
                print(p['nombre_producto'])
                
        EXPLICACIÓN DEL LIKE:
            WHERE nombre_producto LIKE '%arroz%'
            - El % es un comodín que significa "cualquier texto"
            - '%arroz%' encuentra: "Arroz Diana", "Arroz Superior", etc.
        """
        sql = """
            SELECT id_producto, codigo_producto, nombre_producto, 
                   precio_unitario, stock_actual, stock_minimo
            FROM productos
            WHERE nombre_producto LIKE ? AND activo = 1
            ORDER BY nombre_producto
        """
        
        # Agregar % antes y después para buscar coincidencias parciales
        patron_busqueda = f"%{nombre}%"
        
        resultados = self.db.ejecutar_consulta(sql, (patron_busqueda,))
        
        print(f"Se encontraron {len(resultados)} productos con '{nombre}'")
        
        return [dict(row) for row in resultados]
    
    def validar_stock(self, id_producto: int, cantidad_solicitada: int) -> bool:
        """
        🚨 FUNCIÓN CRÍTICA DEL SISTEMA 🚨
        
        Verifica si hay stock suficiente ANTES de procesar una venta
        
        Args:
            id_producto (int): ID del producto a validar
            cantidad_solicitada (int): Cuántas unidades se quieren vender
            
        Returns:
            bool: True si hay stock suficiente, False si no
            
        POR QUÉ ES CRÍTICA:
            Esta función EVITA que se vendan productos sin inventario
            Es la primera línea de defensa contra sobreventa
            
        Ejemplo de uso:
            if not producto.validar_stock(id_producto=5, cantidad_solicitada=10):
                messagebox.showerror("Error", "Stock insuficiente")
                return False  # No permitir la venta
        """
        sql = "SELECT stock_actual FROM productos WHERE id_producto = ?"
        
        resultado = self.db.ejecutar_consulta(sql, (id_producto,))
        
        if not resultado:
            print(f"Producto con ID {id_producto} no existe")
            return False
        
        stock_disponible = resultado[0]['stock_actual']
        
        # Comparar stock disponible con lo solicitado
        if stock_disponible >= cantidad_solicitada:
            print(f"Stock válido: Disponible={stock_disponible}, Solicitado={cantidad_solicitada}")
            return True
        else:
            print(f"Stock insuficiente: Disponible={stock_disponible}, Solicitado={cantidad_solicitada}")
            return False
    
    def obtener_todos(self) -> List[Dict]:
        """
        Retorna la lista COMPLETA de productos activos
        
        Returns:
            Lista de diccionarios con todos los productos
            
        Útil para:
            - Mostrar catálogo completo en la interfaz
            - Generar reportes de inventario
            - Exportar datos
        """
        sql = """
            SELECT id_producto, codigo_producto, nombre_producto, 
                   descripcion, precio_unitario, stock_actual, stock_minimo
            FROM productos
            WHERE activo = 1
            ORDER BY nombre_producto
        """
        
        resultados = self.db.ejecutar_consulta(sql)
        
        return [dict(row) for row in resultados]
    
    def obtener_stock_bajo(self) -> List[Dict]:
        """
        Identifica productos con stock MENOR al mínimo recomendado
        
        Returns:
            Lista de productos que necesitan reabastecimiento
            
        Útil para:
            - Alertas automáticas
            - Generar órdenes de compra
            - Dashboard de administrador
            
        Ejemplo de resultado:
            [
                {'nombre': 'Pasta La Italiana', 'stock_actual': 5, 'stock_minimo': 10},
                ...
            ]
        """
        sql = """
            SELECT id_producto, codigo_producto, nombre_producto, 
                   stock_actual, stock_minimo,
                   (stock_minimo - stock_actual) AS faltante
            FROM productos
            WHERE stock_actual <= stock_minimo AND activo = 1
            ORDER BY faltante DESC
        """
        
        resultados = self.db.ejecutar_consulta(sql)
        
        if resultados:
            print(f"{len(resultados)} productos con stock bajo")
        
        return [dict(row) for row in resultados]
    
    def actualizar_precio(self, id_producto: int, nuevo_precio: float) -> bool:
        """
        Actualiza el precio de un producto
        
        Args:
            id_producto (int): ID del producto
            nuevo_precio (float): Nuevo precio unitario
            
        Returns:
            bool: True si se actualizó correctamente
        """
        if nuevo_precio <= 0:
            print("El precio debe ser mayor a 0")
            return False
        
        sql = "UPDATE productos SET precio_unitario = ? WHERE id_producto = ?"
        
        return self.db.ejecutar_transaccion(sql, (nuevo_precio, id_producto))
    
    def ajustar_stock_manual(self, id_producto: int, nueva_cantidad: int, 
                             motivo: str = "Ajuste manual") -> bool:
        """
        Ajusta el stock de un producto manualmente (para correcciones de inventario)
        
        Args:
            id_producto (int): ID del producto
            nueva_cantidad (int): Nueva cantidad en inventario
            motivo (str): Razón del ajuste (para auditoría)
            
        Returns:
            bool: True si se ajustó correctamente
            
        CUÁNDO USAR:
            - Corrección de errores de conteo
            - Productos dañados o vencidos
            - Merma o robo
            - Recepción de mercancía
        """
        if nueva_cantidad < 0:
            print("La cantidad no puede ser negativa")
            return False
        
        sql = "UPDATE productos SET stock_actual = ? WHERE id_producto = ?"
        
        exito = self.db.ejecutar_transaccion(sql, (nueva_cantidad, id_producto))
        
        if exito:
            print(f"Stock ajustado. Motivo: {motivo}")
        
        return exito
    
    def crear_producto(self, codigo: str, nombre: str, descripcion: str,
                       precio: float, stock_inicial: int, stock_minimo: int) -> bool:
        """
        Crea un nuevo producto en el inventario
        
        Args:
            codigo (str): Código único del producto
            nombre (str): Nombre del producto
            descripcion (str): Descripción detallada
            precio (float): Precio de venta
            stock_inicial (int): Cantidad inicial en inventario
            stock_minimo (int): Límite para alertas
            
        Returns:
            bool: True si se creó exitosamente
        """
        sql = """
            INSERT INTO productos (codigo_producto, nombre_producto, descripcion,
                                   precio_unitario, stock_actual, stock_minimo)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        
        return self.db.ejecutar_transaccion(sql, (codigo, nombre, descripcion, 
                                                   precio, stock_inicial, stock_minimo))