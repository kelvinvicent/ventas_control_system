"""
Gestor de Rutas Inteligente para PyInstaller
Comercializadora Añez F.P. — POS Offline

Resuelve el problema fundamental de PyInstaller:
    - Cuando ejecutas 'python main.py', el directorio de trabajo es la carpeta del proyecto.
    - Cuando ejecutas el .exe, PyInstaller extrae los archivos INTERNOS en una carpeta temporal
      (_MEIxxxx) y _MEIPASS apunta ahí. Pero los archivos EXTERNOS (como la base de datos)
      deben vivir al lado del .exe, no dentro de la carpeta temporal.

Este módulo proporciona dos funciones:
    - ruta_recurso():  Para archivos INTERNOS empaquetados dentro del .exe (logo, íconos, etc.)
    - ruta_externa():  Para archivos EXTERNOS que viven al lado del .exe (base de datos, exports, etc.)
"""

import sys
import os


def esta_empaquetado() -> bool:
    """Retorna True si la app está corriendo como .exe (PyInstaller)"""
    return getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')


def ruta_recurso(ruta_relativa: str) -> str:
    """
    Obtiene la ruta absoluta de un archivo INTERNO empaquetado dentro del .exe.
    
    Funciona tanto en modo desarrollo (python main.py) como en modo .exe.
    
    Uso:
        logo = ruta_recurso("assets/logo.jpg")
        icono = ruta_recurso("assets/icono.ico")
    
    Explicación:
        - En desarrollo: retorna la ruta relativa al directorio del proyecto.
        - En .exe: retorna la ruta dentro de la carpeta temporal _MEIPASS de PyInstaller.
    """
    if esta_empaquetado():
        # PyInstaller: los archivos están en la carpeta temporal _MEIPASS
        base_path = sys._MEIPASS
    else:
        # Desarrollo: los archivos están en la carpeta del proyecto
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, ruta_relativa)


def ruta_externa(nombre_archivo: str) -> str:
    """
    Obtiene la ruta absoluta de un archivo EXTERNO que vive al lado del .exe.
    
    Uso:
        db = ruta_externa("ventas_control.db")
        export = ruta_externa("exports/reporte.csv")
    
    Explicación:
        - En desarrollo: retorna la ruta relativa al directorio de trabajo actual.
        - En .exe: retorna la ruta en el MISMO DIRECTORIO donde está el ejecutable.
          Esto garantiza que la base de datos SIEMPRE esté al lado del .exe,
          sin importar desde dónde se ejecute (acceso directo, CMD, etc.)
    """
    if esta_empaquetado():
        # .exe: el directorio donde está el ejecutable
        base_path = os.path.dirname(sys.executable)
    else:
        # Desarrollo: directorio de trabajo actual
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, nombre_archivo)


# ============================================================
# Auto-test cuando se ejecuta directamente
# ============================================================
if __name__ == "__main__":
    print("=== Test de Rutas ===")
    print(f"Empaquetado: {esta_empaquetado()}")
    print(f"Logo (interno):     {ruta_recurso('assets/logo.jpg')}")
    print(f"DB (externa):       {ruta_externa('ventas_control.db')}")
    print(f"Exports (externo):  {ruta_externa('exports/reporte.csv')}")
