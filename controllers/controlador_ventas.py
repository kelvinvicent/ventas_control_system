"""
Controlador de Ventas

RESPONSABILIDADES:
1. Coordinar el proceso completo de venta
2. Validar stock ANTES de procesar
3. Registrar venta (cabecera + detalles)
4. Manejar transacciones complejas
5. Aplicar reglas de negocio
6. Cálculo de IVA y facturación fiscal (Venezuela)

Este controlador es el "cerebro" del módulo de ventas
"""

from typing import List, Dict, Tuple, Optional
from datetime import datetime
import tkinter.messagebox as messagebox

from database.database_manager import DatabaseManager
from models.producto import Producto
from models.venta import Venta
from models.configuracion import Configuracion
from models.cliente import Cliente

class ControladorVentas:
    """
    Controlador que orquesta las operaciones de venta
    
    Patrón de diseño: Controlador (del patrón MVC)
    - NO tiene interfaz gráfica (eso es la Vista)
    - NO accede directamente a la BD (usa Modelos)
    - SÍ contiene la lógica de negocio
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Gestor de base de datos
        """
        self.db = db_manager
        self.producto_model = Producto(db_manager)
        self.venta_model = Venta(db_manager)
        self.config_model = Configuracion(db_manager)
        self.cliente_model = Cliente(db_manager)
    
    def validar_stock_completo(self, items_carrito: List[Dict]) -> Tuple[bool, str]:
        """
        🚨 VALIDACIÓN CRÍTICA 🚨
        
        Verifica que TODOS los productos del carrito tengan stock suficiente
        
        Args:
            items_carrito (list): Lista de diccionarios con productos
                Cada item debe tener: {'id_producto': int, 'cantidad': int, 'nombre_producto': str}
        
        Returns:
            Tuple (es_valido: bool, mensaje: str)
            
        LÓGICA:
            1. Recorre cada producto del carrito
            2. Verifica stock disponible uno por uno
            3. Si ALGUNO falla, retorna False inmediatamente
            4. Si TODOS pasan, retorna True
            
        POR QUÉ ES IMPORTANTE:
            - Evita ventas sin inventario
            - Previene errores de datos
            - Mantiene integridad del sistema
            
        Ejemplo de uso:
            carrito = [
                {'id_producto': 1, 'cantidad': 5, 'nombre_producto': 'Arroz'},
                {'id_producto': 2, 'cantidad': 3, 'nombre_producto': 'Aceite'}
            ]
            
            valido, mensaje = controlador.validar_stock_completo(carrito)
            if not valido:
                print(f"Error: {mensaje}")
                return
        """
        # Validación de entrada
        if not items_carrito:
            return False, "❌ El carrito está vacío"
        
        # Iterar sobre cada producto
        for item in items_carrito:
            id_producto = item['id_producto']
            cantidad_solicitada = item['cantidad']
            nombre_producto = item['nombre_producto']
            
            # Verificar stock del producto actual
            if not self.producto_model.validar_stock(id_producto, cantidad_solicitada):
                # Si ALGUNO falla, retornar inmediatamente
                return False, f"❌ Stock insuficiente para '{nombre_producto}'"
        
        # Si llegamos aquí, TODOS los productos pasaron la validación
        return True, "✓ Stock validado correctamente"
    
    def calcular_total_carrito(self, items_carrito: List[Dict]) -> float:
        """
        Calcula el total de la venta sumando todos los subtotales
        
        Args:
            items_carrito (list): Lista de productos con subtotales
            
        Returns:
            float: Total de la venta
            
        Fórmula:
            Total = Suma de (precio_unitario * cantidad) de cada producto
        """
        total = sum(item['subtotal'] for item in items_carrito)
        return round(total, 2)  # Redondear a 2 decimales
    
    def procesar_venta(self, items_carrito: List[Dict], id_usuario: int) -> Tuple[bool, str]:
        """
        🔥 FUNCIÓN PRINCIPAL DEL CONTROLADOR 🔥
        
        Procesa una venta completa con TRANSACCIÓN ATÓMICA (todo o nada)
        
        Args:
            items_carrito (list): Productos a vender
            id_usuario (int): ID del vendedor
            
        Returns:
            Tuple (exito: bool, mensaje: str)
            
        FLUJO COMPLETO (paso a paso):
            1. Validar que el carrito no esté vacío
            2. Validar stock de TODOS los productos
            3. Calcular total de la venta
            4. INICIAR TRANSACCIÓN
            5. Insertar cabecera de venta (SIN commit)
            6. Insertar detalles de venta (SIN commit)
            7. COMMIT solo si TODO fue exitoso
            8. ROLLBACK si CUALQUIER paso falla
            
        MANEJO DE ERRORES (MEJORADO):
            - NINGUNA operación hace commit individual
            - Todo se ejecuta en UNA SOLA transacción
            - Principio de "todo o nada" (transacción atómica)
            - Si falla la inserción de UN detalle, se deshace TODO
        """
        # PASO 1: Validar carrito vacío
        if not items_carrito:
            return False, "❌ El carrito está vacío"
        
        # PASO 2: Validar stock completo
        es_valido, mensaje_validacion = self.validar_stock_completo(items_carrito)
        if not es_valido:
            return False, mensaje_validacion
        
        # PASO 3: Calcular total
        total_venta = self.calcular_total_carrito(items_carrito)
        
        # PASO 4: Fecha actual
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # ============================================
        # TRANSACCIÓN ATÓMICA: TODO O NADA
        # ============================================
        try:
            # PASO 5: Insertar cabecera de venta (SIN commit)
            sql_venta = """
                INSERT INTO ventas (id_usuario, total_venta, fecha_venta, estado)
                VALUES (?, ?, ?, 'completada')
            """
            self.db.cursor.execute(sql_venta, (id_usuario, total_venta, fecha_actual))
            
            # Obtener ID de la venta recién insertada
            id_venta = self.db.cursor.lastrowid
            
            if not id_venta:
                raise Exception("No se pudo obtener el ID de la venta")
            
            # PASO 6: Insertar TODOS los detalles (SIN commit)
            sql_detalle = """
                INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """
            
            for item in items_carrito:
                datos_detalle = (
                    id_venta,
                    item['id_producto'],
                    item['cantidad'],
                    item['precio_unitario'],
                    item['subtotal']
                )
                
                # Cada insert puede disparar el trigger de stock
                self.db.cursor.execute(sql_detalle, datos_detalle)
            
            # ============================================
            # PASO 7: COMMIT - Confirmar TODO de una vez
            # ============================================
            # Solo llegamos aquí si TODAS las operaciones fueron exitosas
            self.db.conexion.commit()
            
            # Éxito total
            mensaje_exito = f"✅ Venta #{id_venta} registrada correctamente\n"
            mensaje_exito += f"Total: ${total_venta:.2f}\n"
            mensaje_exito += f"Productos: {len(items_carrito)}"
            
            return True, mensaje_exito
        
        except Exception as error:
            # ============================================
            # ROLLBACK - Deshacer TODO si hay error
            # ============================================
            # Esto deshace la cabecera Y todos los detalles insertados
            self.db.conexion.rollback()
            
            print(f"⚠️ Error en transacción de venta: {error}")
            return False, f"❌ Error al procesar venta: {str(error)}"
    
    def obtener_resumen_venta(self, id_venta: int) -> Dict:
        """
        Genera un resumen completo de una venta para mostrar al usuario
        
        Args:
            id_venta (int): ID de la venta
            
        Returns:
            Dict con todos los datos de la venta
            
        Incluye:
            - Datos de la cabecera (fecha, total, vendedor)
            - Lista de productos vendidos
            - Subtotales y totales
        """
        venta_data = self.venta_model.obtener_por_id(id_venta)
        
        if not venta_data:
            return {}
        
        detalles = self.venta_model.obtener_detalle(id_venta)
        
        resumen = {
            'id_venta': venta_data['id_venta'],
            'fecha': venta_data['fecha_venta'],
            'vendedor': venta_data['vendedor'],
            'total': venta_data['total_venta'],
            'estado': venta_data['estado'],
            'productos': detalles,
            'cantidad_items': len(detalles)
        }
        
        return resumen
    
    def aplicar_descuento(self, items_carrito: List[Dict], porcentaje_descuento: float) -> List[Dict]:
        """
        Aplica un descuento porcentual a todos los productos del carrito
        
        Args:
            items_carrito (list): Productos originales
            porcentaje_descuento (float): Descuento a aplicar (ej: 10 para 10%)
            
        Returns:
            list: Carrito con precios ajustados
            
        Ejemplo:
            carrito_original = [{'precio_unitario': 10.00, 'cantidad': 2, 'subtotal': 20.00}]
            carrito_con_descuento = controlador.aplicar_descuento(carrito_original, 15)
            # Nuevo precio: 8.50, nuevo subtotal: 17.00
        """
        if porcentaje_descuento < 0 or porcentaje_descuento > 100:
            print("⚠️  Descuento inválido (debe estar entre 0 y 100)")
            return items_carrito
        
        factor_descuento = 1 - (porcentaje_descuento / 100)
        
        carrito_con_descuento = []
        
        for item in items_carrito:
            item_con_descuento = item.copy()
            
            # Aplicar descuento al precio unitario
            precio_original = item['precio_unitario']
            precio_con_descuento = round(precio_original * factor_descuento, 2)
            
            # Recalcular subtotal
            nuevo_subtotal = round(precio_con_descuento * item['cantidad'], 2)
            
            item_con_descuento['precio_unitario'] = precio_con_descuento
            item_con_descuento['subtotal'] = nuevo_subtotal
            item_con_descuento['descuento_aplicado'] = porcentaje_descuento
            
            carrito_con_descuento.append(item_con_descuento)
        
        return carrito_con_descuento
    
    # =========================================
    # MÉTODOS DE FACTURACIÓN FISCAL (VENEZUELA)
    # =========================================
    
    def calcular_iva(self, subtotal: float) -> Tuple[float, float]:
        """
        Calcula el IVA sobre un subtotal
        
        Args:
            subtotal (float): Base imponible
            
        Returns:
            Tuple (monto_iva, total_con_iva)
        """
        return self.config_model.calcular_iva(subtotal)
    
    def obtener_datos_cliente(self, id_cliente: int) -> Optional[Dict]:
        """
        Obtiene los datos de un cliente para facturación
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            Dict con datos del cliente o None
        """
        return self.cliente_model.obtener_datos_facturacion(id_cliente)
    
    def buscar_cliente_por_documento(self, documento: str) -> Optional[Dict]:
        """
        Busca un cliente por su RIF o Cédula
        
        Args:
            documento (str): RIF o Cédula
            
        Returns:
            Dict con datos del cliente o None
        """
        return self.cliente_model.buscar_por_documento(documento)
    
    def procesar_venta_fiscal(self, items_carrito: List[Dict], id_usuario: int,
                               datos_cliente: Dict = None, tipo_pago: str = 'Efectivo',
                               generar_factura: bool = True) -> Tuple[bool, str, Optional[int]]:
        """
        🔥 FUNCIÓN DE FACTURACIÓN FISCAL 🔥
        
        Procesa una venta con todos los datos fiscales requeridos en Venezuela
        
        Args:
            items_carrito (list): Productos a vender
            id_usuario (int): ID del vendedor
            datos_cliente (dict): Datos del cliente {id_cliente, rif_ci, razon_social, direccion_fiscal}
            tipo_pago (str): Método de pago (Efectivo, Pago Móvil, Divisas, Punto)
            generar_factura (bool): Si True, genera número de factura
            
        Returns:
            Tuple (exito: bool, mensaje: str, id_venta: Optional[int])
        """
        # PASO 1: Validar carrito vacío
        if not items_carrito:
            return False, "❌ El carrito está vacío", None
        
        # PASO 2: Validar stock completo
        es_valido, mensaje_validacion = self.validar_stock_completo(items_carrito)
        if not es_valido:
            return False, mensaje_validacion, None
        
        # PASO 3: Calcular subtotal (base imponible)
        subtotal = self.calcular_total_carrito(items_carrito)
        
        # PASO 4: Calcular IVA
        monto_iva, total_venta = self.calcular_iva(subtotal)
        
        # PASO 5: Obtener tasa del dólar actual
        tasa_dolar = self.config_model.obtener_tasa_dolar()
        
        # PASO 6: Generar número de factura si aplica
        nro_factura = None
        if generar_factura:
            nro_factura = self.config_model.incrementar_nro_factura()
        
        # PASO 7: Preparar datos del cliente
        id_cliente = None
        rif_ci = None
        razon_social = None
        direccion_fiscal = None
        
        if datos_cliente:
            id_cliente = datos_cliente.get('id_cliente')
            rif_ci = datos_cliente.get('rif_ci')
            razon_social = datos_cliente.get('razon_social')
            direccion_fiscal = datos_cliente.get('direccion_fiscal')
        
        # PASO 8: Fecha actual
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # ============================================
        # TRANSACCIÓN ATÓMICA: TODO O NADA
        # ============================================
        try:
            # Insertar cabecera de venta con datos fiscales
            sql_venta = """
                INSERT INTO ventas (
                    id_usuario, total_venta, fecha_venta, estado,
                    id_cliente, rif_ci, razon_social, direccion_fiscal,
                    nro_factura, tipo_pago, tasa_dolar, subtotal, monto_iva
                )
                VALUES (?, ?, ?, 'completada', ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            self.db.cursor.execute(sql_venta, (
                id_usuario, total_venta, fecha_actual,
                id_cliente, rif_ci, razon_social, direccion_fiscal,
                nro_factura, tipo_pago, tasa_dolar, subtotal, monto_iva
            ))
            
            # Obtener ID de la venta recién insertada
            id_venta = self.db.cursor.lastrowid
            
            if not id_venta:
                raise Exception("No se pudo obtener el ID de la venta")
            
            # Insertar TODOS los detalles
            sql_detalle = """
                INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """
            
            for item in items_carrito:
                datos_detalle = (
                    id_venta,
                    item['id_producto'],
                    item['cantidad'],
                    item['precio_unitario'],
                    item['subtotal']
                )
                self.db.cursor.execute(sql_detalle, datos_detalle)
            
            # COMMIT - Confirmar TODO
            self.db.conexion.commit()
            
            # Mensaje de éxito
            total_bs = round(total_venta * tasa_dolar, 2) if tasa_dolar > 0 else 0
            mensaje_exito = f"✅ Venta #{id_venta} registrada correctamente\n"
            if nro_factura:
                mensaje_exito += f"📄 Factura: {nro_factura}\n"
            mensaje_exito += f"Subtotal: ${subtotal:.2f}\n"
            mensaje_exito += f"IVA (16%): ${monto_iva:.2f}\n"
            mensaje_exito += f"Total: ${total_venta:.2f} (Bs. {total_bs:.2f})\n"
            mensaje_exito += f"Productos: {len(items_carrito)}"
            
            return True, mensaje_exito, id_venta
        
        except Exception as error:
            # ROLLBACK - Deshacer TODO si hay error
            self.db.conexion.rollback()
            print(f"⚠️ Error en transacción de venta fiscal: {error}")
            return False, f"❌ Error al procesar venta: {str(error)}", None
    
    def generar_factura_pdf(self, id_venta: int) -> Optional[str]:
        """
        Genera un PDF de factura para una venta existente
        
        Args:
            id_venta (int): ID de la venta
            
        Returns:
            str: Ruta del archivo PDF generado, o None
        """
        try:
            from utils.facturacion import GeneradorFactura
        except ImportError:
            print("⚠️ No se pudo importar GeneradorFactura")
            return None
        
        # Obtener datos de la venta
        venta = self.venta_model.obtener_por_id(id_venta)
        if not venta:
            print(f"❌ Venta {id_venta} no encontrada")
            return None
        
        # Obtener detalle de productos
        items = self.venta_model.obtener_detalle(id_venta)
        
        # Obtener datos fiscales de la venta
        sql_fiscal = """
            SELECT rif_ci, razon_social, direccion_fiscal, nro_factura,
                   subtotal, monto_iva, tipo_pago, tasa_dolar
            FROM ventas WHERE id_venta = ?
        """
        resultado = self.db.ejecutar_consulta(sql_fiscal, (id_venta,))
        
        if not resultado:
            return None
        
        datos_fiscales = dict(resultado[0])
        
        # Preparar datos para el generador
        datos_venta = {
            'id_venta': id_venta,
            'nro_factura': datos_fiscales.get('nro_factura') or f"V-{id_venta}",
            'fecha': venta.get('fecha_venta'),
            'subtotal': datos_fiscales.get('subtotal') or venta.get('total_venta'),
            'monto_iva': datos_fiscales.get('monto_iva') or 0,
            'total': venta.get('total_venta'),
            'tasa_dolar': datos_fiscales.get('tasa_dolar') or self.config_model.obtener_tasa_dolar(),
            'tipo_pago': datos_fiscales.get('tipo_pago') or 'No especificado'
        }
        
        datos_cliente = {
            'razon_social': datos_fiscales.get('razon_social') or 'CONSUMIDOR FINAL',
            'rif_ci': datos_fiscales.get('rif_ci') or 'N/A',
            'direccion_fiscal': datos_fiscales.get('direccion_fiscal') or ''
        }
        
        # Obtener datos de la empresa
        datos_empresa = self.config_model.obtener_datos_empresa()
        
        # Generar PDF
        generador = GeneradorFactura(datos_empresa)
        return generador.generar_factura_carta(datos_venta, items, datos_cliente)
    
    def obtener_metodos_pago(self) -> List[str]:
        """
        Retorna los métodos de pago disponibles en Venezuela
        
        Returns:
            Lista de métodos de pago
        """
        return [
            'Efectivo',
            'Pago Móvil',
            'Divisas',
            'Punto de Venta',
            'Transferencia',
            'Zelle'
        ]