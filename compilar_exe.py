"""
Script de Compilación — Sistema de Control de Ventas
Comercializadora Añez F.P.

Genera el ejecutable portable (.exe) usando PyInstaller.

USO:
    python compilar_exe.py

REQUISITOS:
    pip install pyinstaller

RESULTADO:
    Carpeta 'dist/Punto_de_Venta_Anez/' con:
        - Punto_de_Venta_Anez.exe  (el ejecutable)
        
    Copiar manualmente al lado del .exe:
        - ventas_control.db        (la base de datos)
"""

import subprocess
import sys
import os
import shutil


def verificar_pyinstaller():
    """Verifica que PyInstaller esté instalado"""
    try:
        import PyInstaller
        print(f"✓ PyInstaller {PyInstaller.__version__} encontrado")
        return True
    except ImportError:
        print("✗ PyInstaller no está instalado")
        print("  Instalando... (pip install pyinstaller)")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller instalado correctamente")
        return True


def limpiar_compilaciones_anteriores():
    """Elimina carpetas build/ y dist/ de compilaciones anteriores"""
    for carpeta in ['build', 'dist']:
        if os.path.exists(carpeta):
            print(f"  Limpiando {carpeta}/...")
            shutil.rmtree(carpeta)
    
    # Eliminar archivos .spec anteriores
    for f in os.listdir('.'):
        if f.endswith('.spec'):
            os.remove(f)
            print(f"  Eliminado {f}")


def compilar():
    """Ejecuta PyInstaller con la configuración correcta"""
    
    print("=" * 60)
    print("  COMPILADOR — PUNTO DE VENTA AÑEZ F.P.")
    print("=" * 60)
    
    # 1. Verificar PyInstaller
    print("\n[1/4] Verificando PyInstaller...")
    verificar_pyinstaller()
    
    # 2. Limpiar
    print("\n[2/4] Limpiando compilaciones anteriores...")
    limpiar_compilaciones_anteriores()
    
    # 3. Compilar
    print("\n[3/4] Compilando ejecutable (esto puede tardar 1-3 minutos)...")
    print("       Por favor espere...\n")
    
    comando = [
        sys.executable, "-m", "PyInstaller",
        
        # --- Nombre del ejecutable ---
        "--name=Punto_de_Venta_Anez",
        
        # --- Sin ventana de consola negra ---
        "--windowed",
        
        # --- Carpeta (más estable que --onefile para apps con DB) ---
        "--onedir",
        
        # --- Assets internos (se empaquetan DENTRO del .exe) ---
        "--add-data=assets/logo.jpg;assets",
        
        # --- Incluir fuentes si existen ---
        "--add-data=assets/fonts;assets/fonts",
        
        # --- Hidden imports (módulos que PyInstaller no detecta) ---
        "--hidden-import=PIL",
        "--hidden-import=PIL._tkinter_finder",
        "--hidden-import=reportlab",
        "--hidden-import=reportlab.lib.pagesizes",
        "--hidden-import=reportlab.pdfgen.canvas",
        "--hidden-import=reportlab.platypus",
        "--hidden-import=reportlab.lib.units",
        "--hidden-import=reportlab.lib.styles",
        "--hidden-import=tksvg",
        
        # --- Dinámicamente añadir tksvg ---
        f"--add-data={os.path.dirname(__import__('tksvg').__file__)};tksvg",
        
        # --- Excluir módulos innecesarios (reduce tamaño) ---
        "--exclude-module=matplotlib",
        "--exclude-module=numpy",
        "--exclude-module=pandas",
        "--exclude-module=scipy",
        "--exclude-module=pytest",
        "--exclude-module=unittest",
        
        # --- No pedir confirmación ---
        "--noconfirm",
        
        # --- Archivo de entrada ---
        "main.py"
    ]
    
    resultado = subprocess.run(comando, capture_output=False)
    
    if resultado.returncode != 0:
        print("\n✗ ERROR durante la compilación")
        print("  Revisa los mensajes de arriba para ver qué falló.")
        input("Presiona Enter para salir...")
        sys.exit(1)
    
    # 4. Instrucciones post-compilación
    print("\n" + "=" * 60)
    print("  ✓ COMPILACIÓN EXITOSA")
    print("=" * 60)
    
    dist_dir = os.path.join("dist", "Punto_de_Venta_Anez")
    
    # Copiar la base de datos al directorio de distribución
    db_src = "ventas_control.db"
    if os.path.exists(db_src):
        db_dst = os.path.join(dist_dir, db_src)
        shutil.copy2(db_src, db_dst)
        print(f"\n✓ Base de datos copiada a: {db_dst}")
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║  INSTRUCCIONES DE DISTRIBUCIÓN                          ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  Tu sistema está listo en:                               ║
║  📁 dist/Punto_de_Venta_Anez/                           ║
║                                                          ║
║  Dentro encontrarás:                                     ║
║  ├── Punto_de_Venta_Anez.exe  ← Doble clic para abrir  ║
║  ├── ventas_control.db        ← Tu base de datos        ║
║  └── _internal/               ← NO TOCAR (librerías)   ║
║                                                          ║
║  PARA ENTREGAR AL CLIENTE:                               ║
║  1. Copia TODA la carpeta 'Punto_de_Venta_Anez'         ║
║     al Escritorio del equipo del cliente.                ║
║  2. Crea un acceso directo al .exe en el Escritorio.    ║
║  3. ¡Listo! No necesita instalar nada.                  ║
║                                                          ║
║  PARA RESPALDO:                                          ║
║  Solo copia 'ventas_control.db' a un pendrive.           ║
║                                                          ║
║  ⚠ NUNCA mover el .exe fuera de su carpeta.             ║
║  ⚠ NUNCA borrar la carpeta _internal.                   ║
╚══════════════════════════════════════════════════════════╝
""")
    
    input("Presiona Enter para cerrar...")


if __name__ == "__main__":
    compilar()
