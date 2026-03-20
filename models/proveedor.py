"""
Modelo de Proveedor

RESPONSABILIDADES:
1. CRUD de proveedores
2. Validación de formato de RIF
3. Búsqueda rápida por documento o nombre
"""

import re
from typing import List, Dict, Optional
from database.database_manager import DatabaseManager


class Proveedor:
    """
    Gestiona los datos de proveedores para el módulo de compras

    Formatos válidos:
        RIF: J-12345678-9, V-12345678-9, G-12345678-9, E-12345678-9
        Cédula: V-12345678, E-12345678
    """

    PATRON_RIF = r'^[JVGEP]-\d{8}-\d$'
    PATRON_CEDULA = r'^[VE]-\d{6,8}$'

    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    # ===== VALIDACIONES =====

    def validar_documento(self, documento: str, tipo: str = 'RIF') -> tuple:
        """Valida un documento según su tipo"""
        documento = documento.upper().strip()

        if tipo == 'RIF':
            if re.match(self.PATRON_RIF, documento):
                return True, "✓ RIF válido"
            return False, "❌ Formato de RIF inválido. Use: J-12345678-9"

        elif tipo == 'CI':
            if re.match(self.PATRON_CEDULA, documento):
                return True, "✓ Cédula válida"
            return False, "❌ Formato de cédula inválido. Use: V-12345678"

        return False, "❌ Tipo de documento no reconocido"

    # ===== CRUD =====

    def crear(self, razon_social: str, documento_id: str, tipo_documento: str = 'RIF',
              direccion: str = None, telefono: str = None, email: str = None,
              contacto: str = None) -> tuple:
        """
        Crea un nuevo proveedor

        Returns:
            tuple: (exito: bool, mensaje_o_id: str|int)
        """
        documento_id = documento_id.upper().strip()
        es_valido, mensaje = self.validar_documento(documento_id, tipo_documento)

        if not es_valido:
            return False, mensaje

        # Verificar que no exista
        if self.buscar_por_documento(documento_id):
            return False, f"❌ Ya existe un proveedor con documento {documento_id}"

        sql = """
            INSERT INTO proveedores (razon_social, documento_id, tipo_documento,
                                     direccion, telefono, email, contacto)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        exito = self.db.ejecutar_transaccion(sql, (
            razon_social.strip(),
            documento_id,
            tipo_documento,
            direccion,
            telefono,
            email,
            contacto
        ))

        if exito:
            id_proveedor = self.db.obtener_ultimo_id()
            return True, id_proveedor

        return False, "❌ Error al crear proveedor"

    def obtener_por_id(self, id_proveedor: int) -> Optional[Dict]:
        """Obtiene un proveedor por su ID"""
        sql = """
            SELECT id_proveedor, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, contacto, activo, fecha_creacion
            FROM proveedores
            WHERE id_proveedor = ?
        """
        resultado = self.db.ejecutar_consulta(sql, (id_proveedor,))
        if resultado:
            return dict(resultado[0])
        return None

    def buscar_por_documento(self, documento_id: str) -> Optional[Dict]:
        """Busca un proveedor por su RIF o Cédula"""
        documento_id = documento_id.upper().strip()
        sql = """
            SELECT id_proveedor, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, contacto, activo
            FROM proveedores
            WHERE documento_id = ? AND activo = 1
        """
        resultado = self.db.ejecutar_consulta(sql, (documento_id,))
        if resultado:
            return dict(resultado[0])
        return None

    def buscar_rapido(self, criterio: str) -> List[Dict]:
        """Búsqueda rápida por documento O nombre (para autocompletado)"""
        sql = """
            SELECT id_proveedor, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, contacto
            FROM proveedores
            WHERE (documento_id LIKE ? OR razon_social LIKE ?) AND activo = 1
            ORDER BY razon_social
            LIMIT 10
        """
        criterio_like = f"%{criterio}%"
        resultados = self.db.ejecutar_consulta(sql, (criterio_like, criterio_like))
        return [dict(row) for row in resultados]

    def listar_todos(self, solo_activos: bool = True) -> List[Dict]:
        """Lista todos los proveedores"""
        condicion = "WHERE activo = 1" if solo_activos else ""
        sql = f"""
            SELECT id_proveedor, razon_social, documento_id, tipo_documento,
                   direccion, telefono, email, contacto, activo
            FROM proveedores
            {condicion}
            ORDER BY razon_social
        """
        resultados = self.db.ejecutar_consulta(sql)
        return [dict(row) for row in resultados]

    def actualizar(self, id_proveedor: int, razon_social: str = None,
                   direccion: str = None, telefono: str = None,
                   email: str = None, contacto: str = None) -> bool:
        """Actualiza datos de un proveedor (no permite cambiar documento_id)"""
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

        if contacto is not None:
            campos.append("contacto = ?")
            valores.append(contacto)

        if not campos:
            return False

        valores.append(id_proveedor)

        sql = f"""
            UPDATE proveedores
            SET {', '.join(campos)}
            WHERE id_proveedor = ?
        """

        return self.db.ejecutar_transaccion(sql, tuple(valores))

    def desactivar(self, id_proveedor: int) -> bool:
        """Desactiva un proveedor (borrado lógico)"""
        sql = "UPDATE proveedores SET activo = 0 WHERE id_proveedor = ?"
        return self.db.ejecutar_transaccion(sql, (id_proveedor,))

    def contar_proveedores(self) -> int:
        """Cuenta el total de proveedores activos"""
        sql = "SELECT COUNT(*) as total FROM proveedores WHERE activo = 1"
        resultado = self.db.ejecutar_consulta(sql)
        if resultado:
            return resultado[0]['total']
        return 0
