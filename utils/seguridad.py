"""
Módulo de Seguridad - Hash de Contraseñas y Recuperación Offline

RESPONSABILIDADES:
1. Generar hash seguro de contraseñas (PBKDF2-SHA256)
2. Verificar contraseñas contra su hash
3. Migrar contraseñas en texto plano a hash
4. Nivel 1: Hash SHA-256 para preguntas de seguridad (cajeros)
5. Nivel 2: Generación y validación de frase semilla (admin)
6. Nivel 3: Protocolo Desafío-Respuesta MAC+Fecha (soporte)

POR QUÉ PBKDF2:
- Es parte de la librería estándar de Python (hashlib)
- No requiere instalar dependencias externas como bcrypt
- 100,000 iteraciones lo hacen resistente a ataques de fuerza bruta
- Cada hash tiene un salt único (32 bytes aleatorios)
"""

import hashlib
import os
import secrets
import uuid
from datetime import datetime
from typing import Tuple


# ================================================================
# CONSTANTES DE SEGURIDAD PARA RECUPERACIÓN OFFLINE
# ================================================================
# IMPORTANTE: Esta sal es el secreto del Nivel 3.
# Debe ser idéntica en este archivo y en herramientas/generador_pin.py
# NUNCA publicar este valor en repositorios públicos.
SALT_SECRETA = "ComercializadoraAnez_2026_POS_SecureKey_!@#"

# Diccionario para frase semilla (Nivel 2)
# En producción puedes expandirla a 2048 palabras para mayor entropía.
WORDLIST = [
    "TIGRE", "LUNA", "CABLE", "VENTAS", "FUEGO", "AGUA", "SOL", "ROCA",
    "MESA", "SILLA", "CAJA", "ZAPATO", "VERDE", "PLATA", "NOCHE", "DIA",
    "CARRO", "BARCO", "TECHO", "PERRO", "GATO", "FLOR", "CIELO", "MANGO",
    "PUERTA", "LLAVE", "PALMA", "ARENA", "HIELO", "RAYO", "VELAS", "PIANO",
]


def hash_password(password: str) -> str:
    """
    Genera un hash seguro de la contraseña
    
    Args:
        password (str): Contraseña en texto plano
        
    Returns:
        str: Hash de 128 caracteres hexadecimales (salt + key)
        
    Algoritmo:
        1. Genera 32 bytes aleatorios como "salt" (sal)
        2. Combina salt + password
        3. Aplica PBKDF2-SHA256 con 100,000 iteraciones
        4. Retorna salt + hash como string hexadecimal
        
    Ejemplo:
        hash = hash_password("admin123")
        # Resultado: "a1b2c3d4e5...64chars...f6g7h8i9...64chars"
        #            [----salt----]           [----key----]
    """
    # Generar salt aleatorio (32 bytes = 64 caracteres hex)
    salt = os.urandom(32)
    
    # Generar hash con PBKDF2
    # - 'sha256': Algoritmo de hash
    # - password.encode(): Convertir string a bytes
    # - salt: Salt único para esta contraseña
    # - 100000: Número de iteraciones (más = más seguro pero más lento)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000  # 100,000 iteraciones
    )
    
    # Combinar salt + key en un solo string hexadecimal
    # Esto nos permite almacenar todo en una sola columna de la BD
    return salt.hex() + key.hex()


def verify_password(password: str, stored_hash: str) -> bool:
    """
    Verifica si una contraseña coincide con su hash almacenado
    
    Args:
        password (str): Contraseña ingresada por el usuario
        stored_hash (str): Hash almacenado en la base de datos
        
    Returns:
        bool: True si la contraseña es correcta, False si no
        
    Algoritmo:
        1. Extraer el salt de los primeros 64 caracteres del hash
        2. Regenerar el hash con la contraseña proporcionada
        3. Comparar con el hash almacenado
        
    Ejemplo:
        stored = "a1b2c3...128chars..."  # Hash de la BD
        if verify_password("admin123", stored):
            print("Contraseña correcta")
    """
    try:
        # Extraer salt (primeros 64 caracteres = 32 bytes)
        salt = bytes.fromhex(stored_hash[:64])
        
        # Extraer key almacenado (caracteres 64 en adelante)
        stored_key = stored_hash[64:]
        
        # Regenerar hash con la contraseña proporcionada
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            100000
        )
        
        # Comparar hashes
        return key.hex() == stored_key
        
    except (ValueError, AttributeError):
        # Si el hash está mal formado, retornar False
        print("⚠️ Hash de contraseña inválido o corrupto")
        return False


def migrar_password_plano(password_plano: str) -> str:
    """
    Función auxiliar para migrar contraseñas en texto plano a hash
    
    Uso en script de migración:
        for usuario in usuarios:
            nuevo_hash = migrar_password_plano(usuario['contrasena'])
            db.ejecutar("UPDATE usuarios SET contrasena = ? WHERE id = ?", 
                       (nuevo_hash, usuario['id']))
    """
    return hash_password(password_plano)


# ================================================================
# NIVEL 1: HASH ESTANDARIZADO PARA PREGUNTAS DE SEGURIDAD
# ================================================================
def generar_hash_estandar(texto: str) -> str:
    """
    Genera un hash SHA-256 estandarizado (strip + lowercase).
    
    Se usa para las respuestas de seguridad del Nivel 1 y la frase
    semilla del Nivel 2, donde necesitamos tolerancia a variaciones
    de mayúsculas/espacios sin perder seguridad.
    
    Args:
        texto (str): Texto a hashear (pregunta, respuesta o semilla)
        
    Returns:
        str: Hash SHA-256 hexadecimal de 64 caracteres
    """
    texto_limpio = str(texto).strip().lower()
    return hashlib.sha256(texto_limpio.encode('utf-8')).hexdigest()


def validar_credencial_simple(texto_ingresado: str, hash_guardado: str) -> bool:
    """
    Verifica si un texto (respuesta o semilla) coincide con su hash.
    
    Args:
        texto_ingresado (str): Texto escrito por el usuario
        hash_guardado (str): Hash SHA-256 almacenado en la base de datos
        
    Returns:
        bool: True si coinciden
    """
    return generar_hash_estandar(texto_ingresado) == hash_guardado


# ================================================================
# NIVEL 2: FRASE SEMILLA ALEATORIA (ADMINISTRADORES)
# ================================================================
def generar_semilla_aleatoria() -> tuple:
    """
    Genera una frase semilla de 4 palabras aleatorias criptográficamente seguras.
    
    Se usa al crear un usuario administrador. La frase en texto claro
    se muestra UNA SOLA VEZ y luego solo se almacena su hash.
    
    Returns:
        tuple: (semilla_texto_claro, semilla_hash)
               Ejemplo: ("TIGRE LUNA CABLE VENTAS", "a1b2c3d4...")
    """
    palabras = [secrets.choice(WORDLIST) for _ in range(4)]
    semilla_clara = " ".join(palabras)
    return semilla_clara, generar_hash_estandar(semilla_clara)


# ================================================================
# NIVEL 3: PROTOCOLO DESAFÍO-RESPUESTA (SOPORTE TÉCNICO)
# ================================================================
def obtener_mac() -> str:
    """
    Lee la Dirección MAC de la tarjeta de red del equipo.
    
    Se usa como componente del Desafío para que el código
    sea único por máquina (anti-replay).
    
    Returns:
        str: MAC en formato AA:BB:CC:DD:EE:FF
    """
    mac_int = uuid.getnode()
    mac_hex = f"{mac_int:012X}"
    return ":".join(mac_hex[i:i+2] for i in range(0, 12, 2))


def generar_desafio() -> str:
    """
    Genera un Código de Desafío visible en pantalla para el cliente.
    
    El código depende de la MAC del equipo y la fecha de hoy,
    por lo que caduca a medianoche y es único por máquina.
    
    Returns:
        str: Código tipo "AÑEZ-8X9F"
    """
    mac = obtener_mac()
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    
    raw = f"AÑEZ-{mac}-{fecha_hoy}"
    hash_corto = hashlib.sha256(raw.encode('utf-8')).hexdigest()[:4].upper()
    return f"AÑEZ-{hash_corto}"


def calcular_pin_interno(desafio: str) -> str:
    """
    Genera el PIN de 6 dígitos esperado a partir del Desafío.
    
    Esta función existe tanto aquí (para validar) como en el
    script externo herramientas/generador_pin.py (para generar).
    Ambos deben usar la misma SALT_SECRETA.
    
    Args:
        desafio (str): Código de desafío (ej: "AÑEZ-8X9F")
        
    Returns:
        str: PIN de 6 dígitos (ej: "459012")
    """
    data = f"{desafio}-{SALT_SECRETA}"
    hash_pin = hashlib.sha256(data.encode('utf-8')).hexdigest()
    
    # Extraer solo dígitos del hash para un PIN amigable
    numeros = ''.join(filter(str.isdigit, hash_pin))
    return numeros[:6].ljust(6, '0')


# ===============================================
# SCRIPT DE PRUEBA (ejecutar directamente)
# ===============================================
if __name__ == "__main__":
    print("=" * 50)
    print("TEST DE MÓDULO DE SEGURIDAD")
    print("=" * 50)
    
    # Test 1: Generar hash
    password_prueba = "admin123"
    hash_generado = hash_password(password_prueba)
    print(f"\n[1] Password: '{password_prueba}'")
    print(f"    Hash: {hash_generado[:32]}...{hash_generado[-16:]}")
    print(f"    Longitud: {len(hash_generado)} caracteres")
    
    # Test 2: Verificar password correcto
    es_valido = verify_password("admin123", hash_generado)
    print(f"\n[2] Verificar 'admin123': {'✓ Correcto' if es_valido else '✗ Incorrecto'}")
    
    # Test 3: Verificar password incorrecto
    es_valido = verify_password("password_malo", hash_generado)
    print(f"[3] Verificar 'password_malo': {'✓ Correcto' if es_valido else '✗ Incorrecto'}")
    
    # Test 4: Mismo password genera hashes diferentes (por salt)
    hash1 = hash_password("test123")
    hash2 = hash_password("test123")
    print(f"\n[4] Mismo password genera hashes diferentes:")
    print(f"    Hash 1: {hash1[:20]}...")
    print(f"    Hash 2: {hash2[:20]}...")
    print(f"    ¿Son diferentes?: {'✓ Sí' if hash1 != hash2 else '✗ No'}")
    
    # Test 5: Recuperación — Semilla aleatoria
    print(f"\n[5] Semilla aleatoria de recuperación:")
    semilla, hash_semilla = generar_semilla_aleatoria()
    print(f"    Frase: {semilla}")
    print(f"    Hash:  {hash_semilla[:32]}...")
    print(f"    Validar OK: {validar_credencial_simple(semilla, hash_semilla)}")
    print(f"    Validar MAL: {validar_credencial_simple('NADA QUE VER', hash_semilla)}")
    
    # Test 6: Recuperación — Desafío-Respuesta
    print(f"\n[6] Protocolo Desafío-Respuesta:")
    print(f"    MAC: {obtener_mac()}")
    desafio = generar_desafio()
    print(f"    Desafío: {desafio}")
    pin = calcular_pin_interno(desafio)
    print(f"    PIN:     {pin}")
    
    print("\n" + "=" * 50)
    print("✓ Todos los tests completados")
    print("=" * 50)

