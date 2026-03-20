
import os
import sys
from datetime import datetime

# Agregar directorio actual al path
sys.path.append(os.getcwd())

from database.database_manager import DatabaseManager
from models.cliente import Cliente
from controllers.controlador_ventas import ControladorVentas
from models.producto import Producto
from models.configuracion import Configuracion

DB_NAME = "ventas_control.db"

def run_test():
    print("INICIANDO TEST DE VERIFICACION FISCAL")
    print("="*40)
    
    db = DatabaseManager(DB_NAME)
    if not db.conectar():
        print("Error al conectar con la BD")
        return
    
    # 1. Crear Cliente
    print("\n[1] Creando Cliente de Prueba...")
    cliente_model = Cliente(db)
    import random
    nro = random.randint(10000000, 99999999)
    rif = f"V-{nro}-0" # RIF valido
    
    exito, res = cliente_model.crear(
        razon_social="Cliente Prueba Automatizada",
        documento_id=rif,
        tipo_documento="RIF", 
        direccion="Av. Prueba 123",
        telefono="0414-1234567"
    )
    
    if not exito:
        print(f"Error creando cliente: {str(res).encode('ascii', 'replace').decode('ascii')}")
        return
        
    id_cliente = res
    print(f"Cliente creado: ID {id_cliente}, RIF {rif}")
    
    # Obtener datos del cliente
    datos_cliente = cliente_model.obtener_datos_facturacion(id_cliente)
    
    # 2. Asegurar Producto y Configuración
    print("\n[2] Preparando entorno de venta...")
    prod_model = Producto(db)
    # Buscar o crear producto
    productos = prod_model.buscar_por_nombre("TEST")
    if not productos:
        prod_model.crear_producto("TEST", "Producto Test", "Descripcion Test", 100.0, 50, 10)
        productos = prod_model.buscar_por_nombre("TEST")
    
    producto = productos[0]
    print(f"   Producto: {producto['nombre_producto']} - Stock: {producto['stock_actual']}")
    
    # Configurar Tasa
    config = Configuracion(db)
    config.establecer('tasa_dolar', '40.00', 'Tasa test')
    print("   Tasa USD: 40.00")
    
    # 3. Procesar Venta Fiscal
    print("\n[3] Procesando Venta Fiscal...")
    controlador = ControladorVentas(db)
    
    item = {
        'id_producto': producto['id_producto'],
        'codigo_producto': producto['codigo_producto'],
        'nombre_producto': producto['nombre_producto'],
        'cantidad': 1,
        'precio_unitario': producto['precio_unitario'],
        'subtotal': producto['precio_unitario'],
        'descuento_aplicado': 0
    }
    
    exito, mensaje, id_venta = controlador.procesar_venta_fiscal(
        items_carrito=[item],
        id_usuario=1, # Usuario Admin por defecto
        datos_cliente=datos_cliente,
        tipo_pago="Efectivo",
        generar_factura=True
    )
    
    if not exito:
        print(f"Error en venta: {str(mensaje).encode('ascii', 'replace').decode('ascii')}")
        return
        
    print(f"Venta procesada correctamente. ID: {id_venta}")
    
    # 4. Generar PDF
    print("\n[4] Generando Factura PDF...")
    ruta_pdf = controlador.generar_factura_pdf(id_venta)
    
    if ruta_pdf and os.path.exists(ruta_pdf):
        print(f"PDF generado correctamente:")
        print(f"   {ruta_pdf}")
    else:
        print("Error: No se genero el archivo PDF")

    print("\nTEST COMPLETADO EXITOSAMENTE")

if __name__ == "__main__":
    run_test()
