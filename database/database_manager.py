"""
DatabaseManager - Clase para gestionar conexión y operaciones con SQLite

RESPONSABILIDADES:
1. Conectar y desconectar de la base de datos
2. Ejecutar consultas SELECT (lectura)
3. Ejecutar transacciones INSERT/UPDATE/DELETE (escritura)
4. Manejar errores de base de datos
"""

import sqlite3
from typing import List, Optional, Tuple

class DatabaseManager:
    """
    Gestor centralizado de la base de datos SQLite
    Implementa el patrón Singleton implícito (una sola conexión)
    """
    
    def __init__(self, db_path: str = "ventas_control.db"):
        """
        Constructor de la clase
        
        Args:
            db_path (str): Ruta al archivo de base de datos SQLite
        """
        self.db_path = db_path
        self.conexion: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None
    
    def conectar(self) -> bool:
        """
        Establece la conexión con la base de datos
        
        Returns:
            bool: True si la conexión fue exitosa, False en caso contrario
            
        Explicación:
            - row_factory permite acceder a columnas por nombre (row['nombre'])
            - En lugar de solo por índice (row[0])
        """
        try:
            self.conexion = sqlite3.connect(self.db_path)
            # CONFIGURACIÓN IMPORTANTE: Permite acceso por nombre de columna
            self.conexion.row_factory = sqlite3.Row
            self.cursor = self.conexion.cursor()
            print(f"Conexión exitosa a '{self.db_path}'")
            return True
        except sqlite3.Error as error:
            print(f"Error al conectar con la base de datos: {error}")
            return False
    
    def desconectar(self) -> None:
        """
        Cierra la conexión con la base de datos de forma segura
        
        Explicación:
            Siempre se debe cerrar la conexión para liberar recursos
        """
        if self.conexion:
            self.conexion.close()
            self.conexion = None
            self.cursor = None
            print("Conexión cerrada correctamente")
    
    def ejecutar_consulta(self, sql: str, parametros: Tuple = ()) -> List[sqlite3.Row]:
        """
        Ejecuta una consulta SELECT y retorna los resultados
        
        Args:
            sql (str): Consulta SQL a ejecutar (solo SELECT)
            parametros (tuple): Valores a insertar en la consulta (previene SQL Injection)
            
        Returns:
            List[sqlite3.Row]: Lista de filas encontradas
            
        Ejemplo de uso:
            resultados = db.ejecutar_consulta(
                "SELECT * FROM productos WHERE codigo_producto = ?", 
                ("PROD-001",)
            )
            
        ¿Por qué usar parametros?
            Para evitar SQL Injection (ataque de seguridad)
            INCORRECTO: f"SELECT * FROM usuarios WHERE usuario = '{usuario_input}'"
            CORRECTO:   "SELECT * FROM usuarios WHERE usuario = ?", (usuario_input,)
        """
        if not self.conexion:
            print("No hay conexión activa con la base de datos")
            return []
        
        try:
            self.cursor.execute(sql, parametros)
            resultados = self.cursor.fetchall()
            return resultados
        except sqlite3.Error as error:
            print(f"Error al ejecutar consulta: {error}")
            print(f"   SQL: {sql}")
            print(f"   Parámetros: {parametros}")
            return []
    
    def ejecutar_transaccion(self, sql: str, parametros: Tuple = ()) -> bool:
        """
        Ejecuta una operación INSERT, UPDATE o DELETE con commit automático
        
        Args:
            sql (str): Sentencia SQL a ejecutar
            parametros (tuple): Valores de los campos
            
        Returns:
            bool: True si la transacción fue exitosa, False en caso contrario
            
        Explicación del commit:
            - commit() confirma los cambios en la base de datos
            - rollback() deshace los cambios si algo sale mal
            - Es como "Guardar" vs "Cancelar" en un documento
        """
        if not self.conexion:
            print("No hay conexión activa con la base de datos")
            return False
        
        try:
            self.cursor.execute(sql, parametros)
            self.conexion.commit()  # IMPORTANTE: Confirmar cambios
            print(f"Transacción exitosa (Filas afectadas: {self.cursor.rowcount})")
            return True
        except sqlite3.Error as error:
            self.conexion.rollback()  # Deshacer cambios en caso de error
            print(f"Error en transacción: {error}")
            print(f"   SQL: {sql}")
            print(f"   Parámetros: {parametros}")
            return False
    
    def ejecutar_transaccion_multiple(self, sql: str, lista_parametros: List[Tuple]) -> bool:
        """
        Ejecuta múltiples inserts/updates en una sola transacción (más eficiente)
        
        Args:
            sql (str): Sentencia SQL con placeholders (?)
            lista_parametros (list): Lista de tuplas con valores
            
        Returns:
            bool: True si todas las operaciones fueron exitosas
            
        Ejemplo de uso:
            datos = [
                ('PROD-001', 'Arroz', 2.50),
                ('PROD-002', 'Aceite', 4.75),
            ]
            db.ejecutar_transaccion_multiple(
                "INSERT INTO productos (codigo, nombre, precio) VALUES (?, ?, ?)",
                datos
            )
        """
        if not self.conexion:
            print("No hay conexión activa con la base de datos")
            return False
        
        try:
            self.cursor.executemany(sql, lista_parametros)
            self.conexion.commit()
            print(f"Transacción múltiple exitosa ({len(lista_parametros)} registros)")
            return True
        except sqlite3.Error as error:
            self.conexion.rollback()
            print(f"Error en transacción múltiple: {error}")
            return False
    
    def obtener_ultimo_id(self) -> Optional[int]:
        """
        Retorna el ID del último registro insertado (útil para ventas)
        
        Returns:
            int: ID del último INSERT, o None si no hay cursor activo
            
        Ejemplo de uso:
            db.ejecutar_transaccion("INSERT INTO ventas (...) VALUES (...)")
            id_venta = db.obtener_ultimo_id()  # Para usarlo en detalle_ventas
        """
        if self.cursor:
            return self.cursor.lastrowid
        return None
    
    # Lista blanca de tablas permitidas (seguridad contra SQL Injection)
    TABLAS_PERMITIDAS = {'productos', 'ventas', 'detalle_ventas', 'usuarios'}
    
    def contar_registros(self, tabla: str, condicion: str = "", parametros: Tuple = ()) -> int:
        """
        Cuenta cuántos registros hay en una tabla de forma SEGURA
        
        Args:
            tabla (str): Nombre de la tabla (debe estar en TABLAS_PERMITIDAS)
            condicion (str): Condición WHERE con placeholders (?) - NO usar valores directos
            parametros (tuple): Valores para los placeholders de la condición
            
        Returns:
            int: Número de registros
            
        Ejemplo de uso SEGURO:
            # Correcto:
            db.contar_registros('productos', 'stock_actual < ?', (10,))
            
            # INCORRECTO (vulnerable):
            db.contar_registros('productos', f'stock_actual < {valor}')
            
        Seguridad:
            - Solo permite tablas de la lista blanca
            - Requiere parámetros separados para evitar SQL Injection
        """
        # Validar tabla contra lista blanca
        if tabla not in self.TABLAS_PERMITIDAS:
            print(f"✗ SEGURIDAD: Tabla '{tabla}' no permitida")
            return 0
        
        sql = f"SELECT COUNT(*) FROM {tabla}"
        if condicion:
            sql += f" WHERE {condicion}"
        
        resultado = self.ejecutar_consulta(sql, parametros)
        if resultado:
            return resultado[0][0]
        return 0
    
    def tabla_existe(self, nombre_tabla: str) -> bool:
        """
        Verifica si una tabla existe en la base de datos
        
        Args:
            nombre_tabla (str): Nombre de la tabla a verificar
            
        Returns:
            bool: True si la tabla existe
        """
        sql = """
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name=?
        """
        resultado = self.ejecutar_consulta(sql, (nombre_tabla,))
        return len(resultado) > 0