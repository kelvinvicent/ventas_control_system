"""
Modelo de Cliente

RESPONSABILIDADES:
1. CRUD de clientes
2. Validación de formato de RIF y Cédula venezolana
3. Búsqueda rápida por documento o nombre
"""

import re
from typing import List, Dict, Optional
from database.database_manager import DatabaseManager


class Cliente:
    """
    Gestiona los datos de clientes para facturación
    
    Formatos válidos:
        RIF: J-12345678-9, V-12345678-9, G-12345678-9, E-12345678-9
        Cédula: V-12345678, E-12345678
    """
    
    # Patrones regex para validación
    PATRON_RIF = r'^[JVGEP]-\d{8}-\d$'
    PATRON_CEDULA = r'^[VE]-\d{6,8}$'
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db = db_manager
    
    # ===== VALIDACIONES =====
    
    def validar_formato_rif(self, rif: str) -> bool:
        """
        Valida el formato de un RIF venezolano
        
        Formatos válidos:
            J-12345678-9 (Jurídico)
            V-12345678-9 (Venezolano)
            G-12345678-9 (Gobierno)
            E-12345678-9 (Extranjero)
            P-12345678-9 (Pasaporte)
        
        Args:
            rif (str): RIF a validar
            
        Returns:
            bool: True si el formato es válido
        """
        if not rif:
            return False
        
        rif = rif.upper().strip()
        return bool(re.match(self.PATRON_RIF, rif))
    
    def validar_formato_cedula(self, cedula: str) -> bool:
        """
        Valida el formato de una cédula venezolana
        
        Formatos válidos:
            V-12345678 (Venezolano)
            E-12345678 (Extranjero)
        
        Args:
            cedula (str): Cédula a validar
            
        Returns:
            bool: True si el formato es válido
        """
        if not cedula:
            return False
        
        cedula = cedula.upper().strip()
        return bool(re.match(self.PATRON_CEDULA, cedula))
    
    def validar_documento(self, documento: str, tipo: str = 'RIF') -> tuple:
        """
        Valida un documento según su tipo
        
        Args:
            documento (str): Documento a validar
            tipo (str): Tipo de documento (RIF, CI)
            
        Returns:
            tuple: (es_valido: bool, mensaje: str)
        """
        documento = documento.upper().strip()
        
        if tipo == 'RIF':
            if self.validar_formato_rif(documento):
                return True, "✓ RIF válido"
            return False, "❌ Formato de RIF inválido. Use: J-12345678-9"
        
        elif tipo == 'CI':
            if self.validar_formato_cedula(documento):
                return True, "✓ Cédula válida"
            return False, "❌ Formato de cédula inválido. Use: V-12345678"
        
        return False, "❌ Tipo de documento no reconocido"
    
    def formatear_documento(self, documento: str) -> str:
        """
        Formatea un documento a mayúsculas y sin espacios extra
        
        Args:
            documento (str): Documento a formatear
            
        Returns:
            str: Documento formateado
        """
        return documento.upper().strip()
    
    # ===== CRUD =====
    
    def crear(self, razon_social: str, documento_id: str, tipo_documento: str = 'RIF',
              direccion: str = None, telefono: str = None, email: str = None) -> tuple:
        """
        Crea un nuevo cliente
        
        Args:
            razon_social (str): Nombre o razón social
            documento_id (str): RIF o Cédula
            tipo_documento (str): Tipo (RIF, CI)
            direccion (str): Dirección fiscal
            telefono (str): Teléfono de contacto
            email (str): Correo electrónico
            
        Returns:
            tuple: (exito: bool, mensaje_o_id: str|int)
        """
        # Validar documento
        documento_id = self.formatear_documento(documento_id)
        es_valido, mensaje = self.validar_documento(documento_id, tipo_documento)
        
        if not es_valido:
            return False, mensaje
        
        # Verificar que no exista
        if self.buscar_por_documento(documento_id):
            return False, f"❌ Ya existe un cliente con documento {documento_id}"
        
        # Insertar
        sql = """
            INSERT INTO clientes (razon_social, documento_id, tipo_documento, 
                                  direccion, telefono, email)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        
        exito = self.db.ejecutar_transaccion(sql, (
            razon_social.strip(),
            documento_id,
            tipo_documento,
            direccion,
            telefono,
            email
        ))
        
        if exito:
            id_cliente = self.db.obtener_ultimo_id()
            return True, id_cliente
        
        return False, "❌ Error al crear cliente"
    
    def obtener_por_id(self, id_cliente: int) -> Optional[Dict]:
        """
        Obtiene un cliente por su ID
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            Dict con datos del cliente o None
        """
        sql = """
            SELECT id_cliente, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, activo, fecha_creacion
            FROM clientes
            WHERE id_cliente = ?
        """
        
        resultado = self.db.ejecutar_consulta(sql, (id_cliente,))
        
        if resultado:
            return dict(resultado[0])
        
        return None
    
    def buscar_por_documento(self, documento_id: str) -> Optional[Dict]:
        """
        Busca un cliente por su RIF o Cédula
        
        Args:
            documento_id (str): Documento a buscar
            
        Returns:
            Dict con datos del cliente o None
        """
        documento_id = self.formatear_documento(documento_id)
        
        sql = """
            SELECT id_cliente, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, activo
            FROM clientes
            WHERE documento_id = ? AND activo = 1
        """
        
        resultado = self.db.ejecutar_consulta(sql, (documento_id,))
        
        if resultado:
            return dict(resultado[0])
        
        return None
    
    def buscar_por_nombre(self, criterio: str) -> List[Dict]:
        """
        Busca clientes por razón social (búsqueda parcial)
        
        Args:
            criterio (str): Texto a buscar
            
        Returns:
            Lista de clientes que coinciden
        """
        sql = """
            SELECT id_cliente, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email
            FROM clientes
            WHERE razon_social LIKE ? AND activo = 1
            ORDER BY razon_social
            LIMIT 20
        """
        
        resultados = self.db.ejecutar_consulta(sql, (f"%{criterio}%",))
        
        return [dict(row) for row in resultados]
    
    def buscar_rapido(self, criterio: str) -> List[Dict]:
        """
        Búsqueda rápida por documento O nombre
        
        Útil para autocompletado en la interfaz
        
        Args:
            criterio (str): Texto a buscar
            
        Returns:
            Lista de clientes que coinciden
        """
        sql = """
            SELECT id_cliente, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email
            FROM clientes
            WHERE (documento_id LIKE ? OR razon_social LIKE ?) AND activo = 1
            ORDER BY razon_social
            LIMIT 10
        """
        
        criterio_like = f"%{criterio}%"
        resultados = self.db.ejecutar_consulta(sql, (criterio_like, criterio_like))
        
        return [dict(row) for row in resultados]
    
    def listar_todos(self, solo_activos: bool = True) -> List[Dict]:
        """
        Lista todos los clientes
        
        Args:
            solo_activos (bool): Si True, solo muestra clientes activos
            
        Returns:
            Lista de todos los clientes
        """
        condicion = "WHERE activo = 1" if solo_activos else ""
        
        sql = f"""
            SELECT id_cliente, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, activo
            FROM clientes
            {condicion}
            ORDER BY razon_social
        """
        
        resultados = self.db.ejecutar_consulta(sql)
        
        return [dict(row) for row in resultados]
    
    def actualizar(self, id_cliente: int, razon_social: str = None, 
                   direccion: str = None, telefono: str = None, 
                   email: str = None) -> bool:
        """
        Actualiza datos de un cliente
        
        NOTA: No se permite cambiar el documento_id
        
        Args:
            id_cliente (int): ID del cliente
            razon_social (str): Nueva razón social
            direccion (str): Nueva dirección
            telefono (str): Nuevo teléfono
            email (str): Nuevo email
            
        Returns:
            bool: True si se actualizó correctamente
        """
        # Construir query dinámicamente
        campos = []
        valores = []
        
        if razon_social:
            campos.append("razon_social = ?")
            valores.append(razon_social.strip())
        
        if direccion is not None:
            campos.append("direccion = ?")
            valores.append(direccion)
        
        if telefono is not None:
            campos.append("telefono = ?")
            valores.append(telefono)
        
        if email is not None:
            campos.append("email = ?")
            valores.append(email)
        
        if not campos:
            return False
        
        valores.append(id_cliente)
        
        sql = f"""
            UPDATE clientes
            SET {', '.join(campos)}
            WHERE id_cliente = ?
        """
        
        return self.db.ejecutar_transaccion(sql, tuple(valores))
    
    def desactivar(self, id_cliente: int) -> bool:
        """
        Desactiva un cliente (borrado lógico)
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            bool: True si se desactivó correctamente
        """
        sql = "UPDATE clientes SET activo = 0 WHERE id_cliente = ?"
        return self.db.ejecutar_transaccion(sql, (id_cliente,))
    
    def reactivar(self, id_cliente: int) -> bool:
        """
        Reactiva un cliente desactivado
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            bool: True si se reactivó correctamente
        """
        sql = "UPDATE clientes SET activo = 1 WHERE id_cliente = ?"
        return self.db.ejecutar_transaccion(sql, (id_cliente,))
    
    def obtener_datos_facturacion(self, id_cliente: int) -> Optional[Dict]:
        """
        Obtiene los datos necesarios para una factura
        
        Args:
            id_cliente (int): ID del cliente
            
        Returns:
            Dict con datos para factura o None
        """
        cliente = self.obtener_por_id(id_cliente)
        
        if not cliente:
            return None
        
        return {
            'id_cliente': cliente['id_cliente'],
            'rif_ci': cliente['documento_id'],
            'razon_social': cliente['razon_social'],
            'direccion_fiscal': cliente['direccion'] or 'No especificada',
            'telefono': cliente['telefono'] or '',
            'email': cliente['email'] or ''
        }
    
    def contar_clientes(self) -> int:
        """
        Cuenta el total de clientes activos
        
        Returns:
            int: Número de clientes activos
        """
        sql = "SELECT COUNT(*) as total FROM clientes WHERE activo = 1"
        resultado = self.db.ejecutar_consulta(sql)
        
        if resultado:
            return resultado[0]['total']
        
        return 0
