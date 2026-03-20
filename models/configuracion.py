"""
Modelo de Configuración

RESPONSABILIDADES:
1. Leer y escribir configuraciones del sistema
2. Manejar la tasa del dólar
3. Proporcionar valores por defecto
"""

from typing import Optional, Dict
from database.database_manager import DatabaseManager


class Configuracion:
    """
    Gestiona las configuraciones del sistema
    
    La tabla 'configuracion' almacena pares clave-valor
    """
    
    # Valores por defecto si no existen en BD
    DEFAULTS = {
        'tasa_dolar': '37.00',
        'nombre_empresa': 'Comercializadora Añez F.P.',
        'moneda_principal': 'Bs',
        'tema': 'dark'
    }
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db = db_manager
        self._cache = {}  # Caché de configuraciones
    
    def obtener(self, clave: str) -> Optional[str]:
        """
        Obtiene el valor de una configuración
        
        Args:
            clave (str): Nombre de la configuración
            
        Returns:
            str: Valor de la configuración o None
            
        Ejemplo:
            tasa = config.obtener('tasa_dolar')  # "37.00"
        """
        # Revisar caché primero
        if clave in self._cache:
            return self._cache[clave]
        
        sql = "SELECT valor FROM configuracion WHERE clave = ?"
        resultado = self.db.ejecutar_consulta(sql, (clave,))
        
        if resultado:
            valor = resultado[0]['valor']
            self._cache[clave] = valor
            return valor
        
        # Retornar valor por defecto si existe
        return self.DEFAULTS.get(clave)
    
    def establecer(self, clave: str, valor: str, descripcion: str = None) -> bool:
        """
        Establece o actualiza una configuración
        
        Args:
            clave (str): Nombre de la configuración
            valor (str): Nuevo valor
            descripcion (str): Descripción opcional
            
        Returns:
            bool: True si se guardó correctamente
        """
        sql = """
            INSERT INTO configuracion (clave, valor, descripcion, fecha_actualizacion)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(clave) DO UPDATE SET 
                valor = excluded.valor,
                fecha_actualizacion = CURRENT_TIMESTAMP
        """
        
        exito = self.db.ejecutar_transaccion(sql, (clave, valor, descripcion))
        
        if exito:
            # Actualizar caché
            self._cache[clave] = valor
            print(f"Configuración '{clave}' actualizada a '{valor}'")
        
        return exito
    
    def obtener_tasa_dolar(self) -> float:
        """
        Obtiene la tasa del dólar actual
        
        Returns:
            float: Tasa de cambio (1 USD = X Bs)
        """
        valor = self.obtener('tasa_dolar')
        try:
            return float(valor)
        except (ValueError, TypeError):
            return 37.00  # Valor por defecto
    
    def establecer_tasa_dolar(self, nueva_tasa: float) -> bool:
        """
        Actualiza la tasa del dólar
        
        Args:
            nueva_tasa (float): Nueva tasa (ej: 38.50)
            
        Returns:
            bool: True si se actualizó correctamente
        """
        if nueva_tasa <= 0:
            print("✗ La tasa del dólar debe ser mayor a 0")
            return False
        
        return self.establecer(
            'tasa_dolar', 
            f"{nueva_tasa:.2f}",
            'Tasa de cambio del dólar (1 USD = X Bs)'
        )
    
    def convertir_a_dolares(self, monto_bs: float) -> float:
        """
        Convierte un monto de Bolívares a Dólares
        
        Args:
            monto_bs (float): Monto en Bolívares
            
        Returns:
            float: Monto en Dólares (redondeado a 2 decimales)
        """
        tasa = self.obtener_tasa_dolar()
        return round(monto_bs / tasa, 2)
    
    def convertir_a_bolivares(self, monto_usd: float) -> float:
        """
        Convierte un monto de Dólares a Bolívares
        
        Args:
            monto_usd (float): Monto en Dólares
            
        Returns:
            float: Monto en Bolívares (redondeado a 2 decimales)
            
        Ejemplo:
            precio_usd = 5.00
            precio_bs = config.convertir_a_bolivares(5.00)  # 262.45
        """
        tasa = self.obtener_tasa_dolar()
        return round(monto_usd * tasa, 2)
    
    def formatear_precio_dual(self, monto_usd: float) -> str:
        """
        Formatea un precio mostrando USD y Bs
        
        Args:
            monto_usd (float): Precio en Dólares (precio base)
            
        Returns:
            str: Precio formateado "$X.XX (Bs. Y.YY)"
            
        Ejemplo:
            texto = config.formatear_precio_dual(5.00)
            # "$5.00 (Bs. 262.45)"
        """
        monto_bs = self.convertir_a_bolivares(monto_usd)
        return f"${monto_usd:.2f} (Bs. {monto_bs:.2f})"
    
    def obtener_todas(self) -> Dict[str, str]:
        """
        Obtiene todas las configuraciones
        
        Returns:
            Dict con todas las configuraciones
        """
        sql = "SELECT clave, valor FROM configuracion"
        resultados = self.db.ejecutar_consulta(sql)
        
        return {row['clave']: row['valor'] for row in resultados}
    
    def limpiar_cache(self):
        """Limpia la caché de configuraciones"""
        self._cache = {}
    
    # ===== MÉTODOS PARA FACTURACIÓN =====
    
    def obtener_iva_porcentaje(self) -> float:
        """
        Obtiene el porcentaje de IVA vigente
        
        Returns:
            float: Porcentaje de IVA (ej: 16.0)
        """
        valor = self.obtener('iva_porcentaje')
        try:
            return float(valor)
        except (ValueError, TypeError):
            return 16.0  # Valor por defecto en Venezuela
    
    def establecer_iva_porcentaje(self, porcentaje: float) -> bool:
        """
        Establece el porcentaje de IVA
        
        Args:
            porcentaje (float): Nuevo porcentaje (ej: 16.0)
            
        Returns:
            bool: True si se actualizó correctamente
        """
        if porcentaje < 0 or porcentaje > 100:
            print("✗ El porcentaje de IVA debe estar entre 0 y 100")
            return False
        
        return self.establecer(
            'iva_porcentaje',
            f"{porcentaje:.2f}",
            'Porcentaje de IVA vigente en Venezuela'
        )
    
    def obtener_siguiente_nro_factura(self) -> str:
        """
        Obtiene el siguiente número de factura formateado
        
        Returns:
            str: Número de factura formateado (ej: "00-00000001")
        """
        ultimo = self.obtener('ultimo_nro_factura')
        prefijo = self.obtener('prefijo_factura') or '00'
        
        try:
            siguiente = int(ultimo) + 1
        except (ValueError, TypeError):
            siguiente = 1
        
        return f"{prefijo}-{siguiente:08d}"
    
    def incrementar_nro_factura(self) -> str:
        """
        Incrementa el contador de factura y retorna el nuevo número
        
        IMPORTANTE: Usar solo cuando se confirma una factura
        
        Returns:
            str: El nuevo número de factura asignado
        """
        ultimo = self.obtener('ultimo_nro_factura')
        prefijo = self.obtener('prefijo_factura') or '00'
        
        try:
            nuevo = int(ultimo) + 1
        except (ValueError, TypeError):
            nuevo = 1
        
        # Actualizar en BD
        self.establecer('ultimo_nro_factura', str(nuevo), 'Último número de factura emitido')
        
        return f"{prefijo}-{nuevo:08d}"
    
    def obtener_datos_empresa(self) -> dict:
        """
        Obtiene los datos de la empresa para facturas
        
        Returns:
            dict: Datos de la empresa
        """
        return {
            'nombre': self.obtener('nombre_empresa') or 'Comercializadora Añez F.P.',
            'rif': self.obtener('rif_empresa') or 'J-12345678-9',
            'direccion': self.obtener('direccion_empresa') or 'Maracaibo, Estado Zulia',
            'telefono': self.obtener('telefono_empresa') or ''
        }
    
    def calcular_iva(self, base_imponible: float) -> tuple:
        """
        Calcula el IVA sobre una base imponible
        
        Args:
            base_imponible (float): Monto antes de IVA
            
        Returns:
            tuple: (monto_iva, total_con_iva)
        """
        porcentaje = self.obtener_iva_porcentaje()
        monto_iva = round(base_imponible * (porcentaje / 100), 2)
        total = round(base_imponible + monto_iva, 2)
        return monto_iva, total
    
    # ===== MÉTODOS PARA TASA BCV =====
    
    def actualizar_tasa_desde_bcv(self) -> dict:
        """
        Consulta la tasa del dólar desde el BCV y la guarda.
        
        Returns:
            dict con:
                - exito (bool): True si se actualizó
                - tasa (float|None): Tasa obtenida
                - mensaje (str): Descripción del resultado
                - fecha_consulta (str): Fecha/hora de la consulta
        """
        from utils.bcv_scraper import obtener_tasa_bcv
        
        resultado = obtener_tasa_bcv()
        
        if resultado['exito'] and resultado['tasa']:
            # Guardar la tasa en la BD
            guardado = self.establecer_tasa_dolar(resultado['tasa'])
            
            if guardado:
                # Guardar fecha de última consulta BCV
                self.establecer(
                    'ultima_consulta_bcv',
                    resultado['fecha_consulta'],
                    'Fecha de última consulta automática al BCV'
                )
                resultado['mensaje'] = (
                    f"✓ Tasa BCV actualizada a Bs. {resultado['tasa']:.4f} por 1 USD"
                )
            else:
                resultado['exito'] = False
                resultado['mensaje'] = 'Se obtuvo la tasa pero no se pudo guardar en la BD'
        
        return resultado
    
    def obtener_ultima_consulta_bcv(self) -> str:
        """
        Obtiene la fecha/hora de la última consulta BCV exitosa.
        
        Returns:
            str: Fecha/hora o 'Nunca' si no se ha consultado
        """
        valor = self.obtener('ultima_consulta_bcv')
        return valor if valor else 'Nunca'

