
import sqlite3
import os

DB_NAME = "ventas_control.db"

def aplicar_migraciones():
    if not os.path.exists(DB_NAME):
        print(f"No se encuentra la base de datos: {DB_NAME}")
        return

    print(f"Conectando a {DB_NAME}...")
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Crear tabla clientes
    print("Verificando tabla clientes...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
        razon_social TEXT NOT NULL,
        documento_id TEXT NOT NULL UNIQUE,
        tipo_documento TEXT DEFAULT 'RIF',
        direccion TEXT,
        telefono TEXT,
        email TEXT,
        activo INTEGER DEFAULT 1,
        fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Índices clientes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_clientes_documento ON clientes(documento_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_clientes_razon_social ON clientes(razon_social);")
    print("   Tabla clientes lista")

    # 1b. Crear tabla proveedores
    print("Verificando tabla proveedores...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS proveedores (
        id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
        razon_social TEXT NOT NULL,
        documento_id TEXT NOT NULL UNIQUE,
        tipo_documento TEXT DEFAULT 'RIF',
        direccion TEXT,
        telefono TEXT,
        email TEXT,
        contacto TEXT,
        activo INTEGER DEFAULT 1,
        fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proveedores_documento ON proveedores(documento_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proveedores_razon_social ON proveedores(razon_social);")
    print("   Tabla proveedores lista")

    # 2. Modificaciones a ventas (ALTER TABLE)
    columnas_nuevas = [
        ("id_cliente", "INTEGER REFERENCES clientes(id_cliente)"),
        ("rif_ci", "TEXT"),
        ("razon_social", "TEXT"),
        ("direccion_fiscal", "TEXT"),
        ("nro_factura", "TEXT"),
        ("tipo_pago", "TEXT DEFAULT 'Efectivo'"),
        ("tasa_dolar", "REAL"),
        ("subtotal", "REAL"),
        ("monto_iva", "REAL DEFAULT 0"),
        ("exento", "REAL DEFAULT 0")
    ]

    print("Verificando columnas en tabla ventas...")
    for nombre_columna, definicion in columnas_nuevas:
        try:
            cursor.execute(f"ALTER TABLE ventas ADD COLUMN {nombre_columna} {definicion}")
            print(f"   Agregada columna: {nombre_columna}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"   Columna ya existe: {nombre_columna}")
            else:
                print(f"   Error agregando {nombre_columna}: {e}")

    # Índice facturas
    cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_ventas_nro_factura ON ventas(nro_factura);")

    # 3. Recuperación de contraseñas (3 Niveles de seguridad)
    print("Verificando columnas de recuperación en tabla usuarios...")
    columnas_recuperacion = [
        ("pregunta_seguridad", "TEXT"),
        ("respuesta_hash", "TEXT"),
        ("semilla_hash", "TEXT"),
        ("pregunta_seguridad_2", "TEXT"),
        ("respuesta_hash_2", "TEXT"),
    ]

    for nombre_columna, definicion in columnas_recuperacion:
        try:
            cursor.execute(f"ALTER TABLE usuarios ADD COLUMN {nombre_columna} {definicion}")
            print(f"   Agregada columna: {nombre_columna}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"   Columna ya existe: {nombre_columna}")
            else:
                print(f"   Error agregando {nombre_columna}: {e}")

    # 3. Configuraciones
    print("Insertando configuraciones iniciales...")
    configuraciones = [
        ('ultimo_nro_factura', '0', 'Último número de factura emitido'),
        ('iva_porcentaje', '16', 'Porcentaje de IVA vigente en Venezuela'),
        ('prefijo_factura', '00', 'Prefijo para números de factura'),
        ('rif_empresa', 'J-12345678-9', 'RIF de la empresa para facturas'),
        ('direccion_empresa', 'Maracaibo, Estado Zulia', 'Dirección fiscal de la empresa'),
        ('telefono_empresa', '+58 424 XXX XXXX', 'Teléfono de contacto para facturas')
    ]

    for clave, valor, descripcion in configuraciones:
        cursor.execute("""
            INSERT OR IGNORE INTO configuracion (clave, valor, descripcion) 
            VALUES (?, ?, ?)
        """, (clave, valor, descripcion))
        
    conn.commit()
    conn.close()
    print("\nMigraciones completadas exitosamente.")

if __name__ == "__main__":
    aplicar_migraciones()
