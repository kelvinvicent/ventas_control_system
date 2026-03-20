"""
HERRAMIENTA EXTERNA: Generador de PIN de Soporte Técnico
Comercializadora Añez F.P. — POS Offline

USO:
    python herramientas/generador_pin.py AÑEZ-

ADVERTENCIA:
    Este script es EXCLUSIVO para el desarrollador / soporte técnico.
    NUNCA debe incluirse en el empaquetado PyInstaller del cliente.
    La SALT_SECRETA debe coincidir exactamente con la del POS.
"""

import hashlib
import sys

# ================================================================
# DEBE SER EXACTAMENTE LA MISMA SAL QUE ESTÁ EN utils/seguridad.py
# ================================================================
SALT_SECRETA = "ComercializadoraAnez_2026_POS_SecureKey_!@#"


def generar_pin_soporte(desafio_cliente: str) -> str:
    """
    Genera el PIN de 6 dígitos que desbloqueará el equipo del cliente.
    
    Args:
        desafio_cliente: Código dictado por el cliente (ej: AÑEZ-8X9F)
        
    Returns:
        str: PIN de 6 dígitos
    """
    data = f"{desafio_cliente}-{SALT_SECRETA}"
    hash_pin = hashlib.sha256(data.encode('utf-8')).hexdigest()
    
    numeros = ''.join(filter(str.isdigit, hash_pin))
    return numeros[:6].ljust(6, '0')


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("=" * 45)
        print("  GENERADOR DE PIN MAESTRO — AÑEZ POS")
        print("=" * 45)
        print()
        print("  Uso: python generador_pin.py <CODIGO>")
        print("  Ejemplo: python generador_pin.py AÑEZ-8X9F")
        print()
        print("=" * 45)
        sys.exit(1)
    
    desafio = sys.argv[1].strip().upper()
    pin = generar_pin_soporte(desafio)
    
    print()
    print("=" * 45)
    print("  GENERADOR DE PIN MAESTRO — AÑEZ POS")
    print("=" * 45)
    print(f"  Código del cliente:  {desafio}")
    print(f"  PIN DE DESBLOQUEO:   {pin}")
    print("=" * 45)
    print()
