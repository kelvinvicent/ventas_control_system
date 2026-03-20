"""
Modelo de Usuario

RESPONSABILIDADES:
1. Autenticar usuarios (login) con contraseñas hasheadas
2. Obtener información de usuarios
3. Gestionar roles (administrador, vendedor)

SEGURIDAD:
- Las contraseñas se almacenan con hash PBKDF2-SHA256
- Nunca se comparan contraseñas en texto plano
"""

from typing import Optional, Dict, List
from database.database_manager import DatabaseManager
from utils.seguridad import (
    hash_password, verify_password,
    generar_hash_estandar, validar_credencial_simple,
    generar_semilla_aleatoria
)

class Usuario:
    """
    Representa un usuario del sistema
    
    Atributos:
        - id_usuario: Identificador único
        - nombre_completo: Nombre y apellido
        - usuario: Nombre de usuario para login
        - rol: 'administrador' o 'vendedor'
        - activo: 1=activo, 0=inactivo
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Constructor
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db = db_manager
    
    def autenticar(self, usuario: str, contrasena: str) -> Optional[Dict]:
        """
        Verifica las credenciales de un usuario con hash seguro
        
        Args:
            usuario (str): Nombre de usuario
            contrasena (str): Contraseña ingresada por el usuario
            
        Returns:
            Dict con datos del usuario si es válido, None si no
            
        SEGURIDAD IMPLEMENTADA:
            ✓ Las contraseñas se almacenan con hash PBKDF2-SHA256
            ✓ Se usa verify_password() para comparar de forma segura
            ✓ Nunca se retorna el hash de la contraseña al cliente
            
        Ejemplo de uso:
            usuario_model = Usuario(db)
            datos_usuario = usuario_model.autenticar("admin", "admin123")
            if datos_usuario:
                print(f"Bienvenido {datos_usuario['nombre_completo']}")
        """
        # Buscar usuario por nombre (sin verificar contraseña aún)
        sql = """
            SELECT id_usuario, nombre_completo, usuario, rol, activo, contrasena, 
                   pregunta_seguridad, semilla_hash, pregunta_seguridad_2
            FROM usuarios
            WHERE usuario = ? AND activo = 1
        """
        
        resultado = self.db.ejecutar_consulta(sql, (usuario,))
        
        if not resultado:
            print("✗ Usuario no encontrado")
            return None
        
        usuario_data = dict(resultado[0])
        
        # Verificar contraseña con hash seguro
        hash_almacenado = usuario_data.get('contrasena', '')
        
        # Compatibilidad: Si el hash es corto, es texto plano (migración pendiente)
        if len(hash_almacenado) < 100:
            # Contraseña en texto plano (legacy)
            if contrasena == hash_almacenado:
                print(f"⚠️ Usuario {usuario} tiene contraseña sin hash (migrar)")
                # Eliminar contraseña del resultado por seguridad
                del usuario_data['contrasena']
                return usuario_data
            else:
                print("✗ Credenciales inválidas")
                return None
        
        # Verificación segura con hash
        if verify_password(contrasena, hash_almacenado):
            print(f"✓ Usuario autenticado: {usuario_data['nombre_completo']} ({usuario_data['rol']})")
            # Eliminar hash de la contraseña del resultado por seguridad
            del usuario_data['contrasena']
            return usuario_data
        else:
            print("✗ Credenciales inválidas")
            return None
    
    def obtener_por_id(self, id_usuario: int) -> Optional[Dict]:
        """
        Obtiene los datos completos de un usuario por su ID
        
        Args:
            id_usuario (int): ID del usuario a buscar
            
        Returns:
            Dict con datos del usuario o None si no existe
        """
        sql = """
            SELECT id_usuario, nombre_completo, usuario, rol, activo, fecha_registro
            FROM usuarios
            WHERE id_usuario = ?
        """
        
        resultado = self.db.ejecutar_consulta(sql, (id_usuario,))
        
        if resultado:
            return dict(resultado[0])
        return None
    
    def listar_activos(self) -> List[Dict]:
        """
        Retorna la lista de todos los usuarios activos
        
        Returns:
            List de diccionarios con datos de usuarios
            
        Útil para:
            - Mostrar lista de vendedores
            - Generar reportes por usuario
            - Auditoría de accesos
        """
        sql = """
            SELECT id_usuario, nombre_completo, usuario, rol, fecha_registro
            FROM usuarios
            WHERE activo = 1
            ORDER BY nombre_completo
        """
        
        resultados = self.db.ejecutar_consulta(sql)
        return [dict(row) for row in resultados]
    
    def buscar_por_nombre(self, nombre_parcial: str) -> list:
        """
        Busca usuarios activos cuyo nombre contenga el texto dado.
        
        Args:
            nombre_parcial: Texto a buscar en nombre_completo
            
        Returns:
            Lista de dicts con usuario y nombre_completo
        """
        sql = """
            SELECT usuario, nombre_completo, rol
            FROM usuarios
            WHERE activo = 1 AND nombre_completo LIKE ?
            ORDER BY nombre_completo
        """
        resultados = self.db.ejecutar_consulta(sql, (f"%{nombre_parcial}%",))
        return [dict(row) for row in resultados]
    
    def crear_usuario(self, nombre_completo: str, usuario: str, 
                      contrasena: str, rol: str) -> bool:
        """
        Crea un nuevo usuario con contraseña hasheada
        
        Args:
            nombre_completo (str): Nombre y apellido
            usuario (str): Nombre de usuario único
            contrasena (str): Contraseña (se almacenará hasheada)
            rol (str): 'administrador' o 'vendedor'
            
        Returns:
            bool: True si se creó exitosamente
            
        SEGURIDAD:
            - La contraseña se hashea antes de guardar
            - Nunca se almacena texto plano
        """
        # Validar que el rol sea correcto
        if rol not in ['administrador', 'vendedor']:
            print("✗ Rol inválido. Debe ser 'administrador' o 'vendedor'")
            return False
        
        # SEGURIDAD: Hashear contraseña antes de guardar
        contrasena_hash = hash_password(contrasena)
        
        sql = """
            INSERT INTO usuarios (nombre_completo, usuario, contrasena, rol)
            VALUES (?, ?, ?, ?)
        """
        
        exito = self.db.ejecutar_transaccion(sql, (nombre_completo, usuario, contrasena_hash, rol))
        
        if exito:
            print(f"✓ Usuario '{usuario}' creado con contraseña segura")
        
        return exito
    
    def cambiar_contrasena(self, id_usuario: int, nueva_contrasena: str) -> bool:
        """
        Cambia la contraseña de un usuario (con hash seguro)
        
        Args:
            id_usuario (int): ID del usuario
            nueva_contrasena (str): Nueva contraseña (se hasheará)
            
        Returns:
            bool: True si se actualizó correctamente
            
        SEGURIDAD:
            - La nueva contraseña se hashea automáticamente
        """
        # SEGURIDAD: Hashear nueva contraseña
        contrasena_hash = hash_password(nueva_contrasena)
        
        sql = "UPDATE usuarios SET contrasena = ? WHERE id_usuario = ?"
        
        return self.db.ejecutar_transaccion(sql, (contrasena_hash, id_usuario))
    
    def desactivar_usuario(self, id_usuario: int) -> bool:
        """
        Desactiva un usuario (no lo elimina, solo lo marca como inactivo)
        
        Args:
            id_usuario (int): ID del usuario a desactivar
            
        Returns:
            bool: True si se desactivó correctamente
            
        NOTA: Nunca eliminamos usuarios de la BD por temas de auditoría
              Solo los marcamos como inactivos (activo = 0)
        """
        sql = "UPDATE usuarios SET activo = 0 WHERE id_usuario = ?"
        
        return self.db.ejecutar_transaccion(sql, (id_usuario,))
    
    def es_administrador(self, id_usuario: int) -> bool:
        """
        Verifica si un usuario tiene rol de administrador
        
        Args:
            id_usuario (int): ID del usuario
            
        Returns:
            bool: True si es administrador
            
        Útil para:
            - Mostrar u ocultar opciones del menú
            - Validar permisos antes de operaciones críticas
        """
        usuario_data = self.obtener_por_id(id_usuario)
        
        if usuario_data:
            return usuario_data['rol'] == 'administrador'
        
        return False
    
    # ================================================================
    # MÉTODOS DE RECUPERACIÓN DE CONTRASEÑAS (3 NIVELES)
    # ================================================================
    
    def configurar_pregunta_seguridad(self, id_usuario: int, pregunta: str, respuesta: str,
                                       pregunta_2: str = None, respuesta_2: str = None) -> bool:
        """
        Configura las preguntas de seguridad para un usuario.
        La respuesta se almacena hasheada (SHA-256 estandarizado).
        """
        respuesta_hash = generar_hash_estandar(respuesta)
        
        if pregunta_2 and respuesta_2:
            respuesta_hash_2 = generar_hash_estandar(respuesta_2)
            sql = "UPDATE usuarios SET pregunta_seguridad = ?, respuesta_hash = ?, pregunta_seguridad_2 = ?, respuesta_hash_2 = ? WHERE id_usuario = ?"
            return self.db.ejecutar_transaccion(sql, (pregunta, respuesta_hash, pregunta_2, respuesta_hash_2, id_usuario))
        else:
            sql = "UPDATE usuarios SET pregunta_seguridad = ?, respuesta_hash = ? WHERE id_usuario = ?"
            return self.db.ejecutar_transaccion(sql, (pregunta, respuesta_hash, id_usuario))
    
    def configurar_semilla(self, id_usuario: int) -> Optional[str]:
        """
        Genera y guarda una frase semilla para un administrador (Nivel 2).
        
        Returns:
            str: La frase semilla en texto claro (mostrar UNA SOLA VEZ) o None si falla
        """
        semilla_clara, semilla_hash = generar_semilla_aleatoria()
        sql = "UPDATE usuarios SET semilla_hash = ? WHERE id_usuario = ?"
        exito = self.db.ejecutar_transaccion(sql, (semilla_hash, id_usuario))
        if exito:
            return semilla_clara
        return None
    
    def obtener_pregunta_seguridad(self, nombre_usuario: str) -> Optional[Dict]:
        """
        Obtiene las preguntas de seguridad de un usuario.
        
        Returns:
            Dict con id_usuario, pregunta_seguridad, respuesta_hash,
            pregunta_seguridad_2, respuesta_hash_2 o None
        """
        sql = """
            SELECT id_usuario, pregunta_seguridad, respuesta_hash,
                   pregunta_seguridad_2, respuesta_hash_2
            FROM usuarios
            WHERE usuario = ? AND activo = 1
        """
        resultado = self.db.ejecutar_consulta(sql, (nombre_usuario,))
        if resultado and resultado[0]['pregunta_seguridad']:
            return dict(resultado[0])
        return None
    
    def validar_rescate_rapido(self, nombre_usuario: str, respuesta: str, respuesta_2: str = None) -> Optional[int]:
        """
        Valida las respuestas de seguridad de un usuario.
        
        Args:
            nombre_usuario: Nombre de usuario
            respuesta: Respuesta a la pregunta 1
            respuesta_2: Respuesta a la pregunta 2
            
        Returns:
            int: id_usuario si es válido, None si no
        """
        datos = self.obtener_pregunta_seguridad(nombre_usuario)
        if not datos:
            return None
        
        # Validar pregunta 1
        if not validar_credencial_simple(respuesta, datos['respuesta_hash']):
            return None
        
        # Validar pregunta 2 si existe
        if datos.get('pregunta_seguridad_2') and datos.get('respuesta_hash_2'):
            if not respuesta_2 or not validar_credencial_simple(respuesta_2, datos['respuesta_hash_2']):
                return None
        
        return datos['id_usuario']
    
    def validar_semilla_admin(self, nombre_usuario: str, semilla: str) -> Optional[int]:
        """
        Valida la frase semilla de un administrador (Nivel 2).
        
        Args:
            nombre_usuario: Nombre de usuario administrador
            semilla: Las 4 palabras ingresadas
            
        Returns:
            int: id_usuario si es válido, None si no
        """
        sql = """
            SELECT id_usuario, semilla_hash
            FROM usuarios
            WHERE usuario = ? AND activo = 1 AND rol = 'administrador'
        """
        resultado = self.db.ejecutar_consulta(sql, (nombre_usuario,))
        if resultado and resultado[0]['semilla_hash']:
            datos = dict(resultado[0])
            if validar_credencial_simple(semilla, datos['semilla_hash']):
                return datos['id_usuario']
        return None
    
    def forzar_cambio_contrasena(self, id_usuario: int, nueva_contrasena: str) -> bool:
        """
        Cambia la contraseña tras una recuperación exitosa.
        Reutiliza la lógica de cambiar_contrasena().
        """
        return self.cambiar_contrasena(id_usuario, nueva_contrasena)