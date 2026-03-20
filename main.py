"""
SISTEMA DE CONTROL DE VENTAS
Comercializadora Añez F.P. — POS Offline
Compatible con ejecución directa (python main.py) y empaquetado (.exe)
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

# Gestor de rutas inteligente (compatible con .exe y desarrollo)
from utils.rutas import ruta_externa, ruta_recurso, esta_empaquetado


def error_fatal(titulo: str, mensaje: str):
    """Muestra un error fatal y cierra. Funciona con o sin consola."""
    try:
        print(f"❌ {titulo}: {mensaje}")
    except Exception:
        pass
    try:
        # Crear una ventana raíz temporal si no existe
        _root = tk.Tk()
        _root.withdraw()
        messagebox.showerror(titulo, mensaje)
        _root.destroy()
    except Exception:
        pass
    sys.exit(1)


def log(msg: str):
    """Imprime al log solo si hay consola disponible"""
    try:
        print(msg)
    except Exception:
        pass


# ================================================================
# INICIO DEL SISTEMA
# ================================================================
log("=" * 70)
log("INICIANDO SISTEMA DE VENTAS...")
log("=" * 70)

# Ruta de la base de datos (siempre al lado del .exe o del main.py)
DB_PATH = ruta_externa("ventas_control.db")

# PASO 1: Verificar que existe la base de datos
log("\n[1/4] Verificando base de datos...")
if not os.path.exists(DB_PATH):
    error_fatal(
        "Base de Datos No Encontrada",
        f"No se encuentra 'ventas_control.db'.\n\n"
        f"Buscando en:\n{DB_PATH}\n\n"
        f"Asegúrese de que el archivo de base de datos\n"
        f"esté en la misma carpeta que el ejecutable."
    )
log("✓ Base de datos encontrada")

# PASO 2: Verificar estructura de carpetas (solo en modo desarrollo)
if not esta_empaquetado():
    log("\n[2/4] Verificando estructura de carpetas...")
    carpetas_requeridas = ['database', 'models', 'controllers', 'views', 'utils']
    for carpeta in carpetas_requeridas:
        if not os.path.exists(carpeta):
            error_fatal("Carpeta Faltante", f"No se encuentra la carpeta '{carpeta}'")
        log(f"   ✓ {carpeta}/")
else:
    log("\n[2/4] Modo ejecutable — carpetas empaquetadas ✓")

# PASO 3: Intentar importar módulos
log("\n[3/4] Verificando módulos Python...")
try:
    from database.database_manager import DatabaseManager
    log("   ✓ database.database_manager")
except ImportError as e:
    error_fatal("Error de Importación", f"No se pudo cargar el módulo de base de datos:\n{e}")

try:
    from models.usuario import Usuario
    log("   ✓ models.usuario")
except ImportError as e:
    error_fatal("Error de Importación", f"No se pudo cargar el módulo de usuario:\n{e}")

try:
    from views.ventana_login import VentanaLogin
    log("   ✓ views.ventana_login")
except ImportError as e:
    error_fatal("Error de Importación", f"No se pudo cargar la ventana de login:\n{e}")

# PASO 4: Conectar con la base de datos
log("\n[4/4] Conectando con la base de datos...")
try:
    db = DatabaseManager(DB_PATH)
    if db.conectar():
        log("✓ Conexión exitosa")
    else:
        error_fatal("Error de Conexión", "No se pudo conectar con la base de datos.")
except Exception as e:
    error_fatal("Error de Conexión", f"Error al conectar con la base de datos:\n{e}")

# Cargar tema guardado
try:
    from models.configuracion import Configuracion
    from views.styles import ThemeManager
    config = Configuracion(db)
    tema_guardado = config.obtener('tema') or 'dark'
    ThemeManager.load(tema_guardado)
    log(f"✓ Tema: {tema_guardado}")
except Exception as e:
    log(f"⚠ Tema por defecto: dark ({e})")

# ================================================================
# VENTANA DE LOGIN
# ================================================================
log("\nAbriendo ventana de login...")

def login_exitoso(datos_usuario):
    """Callback cuando el login es exitoso"""
    log(f"\n✓ Login exitoso: {datos_usuario['nombre_completo']}")
    
    # Cerrar ventana de login
    root.destroy()
    
    # Abrir ventana principal
    from views.ventana_principal import VentanaPrincipal
    
    root_principal = tk.Tk()
    VentanaPrincipal(root_principal, db, datos_usuario)
    root_principal.mainloop()

def cerrar_sistema():
    """Cerrar el sistema"""
    respuesta = messagebox.askyesno(
        "Salir",
        "¿Deseas cerrar el sistema?"
    )
    if respuesta:
        if db:
            db.desconectar()
        root.destroy()
        log("\n✓ Sistema cerrado correctamente")
        sys.exit(0)

# Crear ventana de login
root = tk.Tk()
VentanaLogin(root, db, login_exitoso)
root.protocol("WM_DELETE_WINDOW", cerrar_sistema)

log("=" * 70)
log("SISTEMA INICIADO - Esperando inicio de sesión...")
log("=" * 70)

# Iniciar loop de eventos
root.mainloop()