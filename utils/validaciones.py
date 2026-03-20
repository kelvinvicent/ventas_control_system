"""
Funciones de validación y formateo

Utilidades reutilizables para toda la aplicación
"""

import re
from datetime import datetime
from typing import Optional

def validar_numero(texto: str) -> bool:
    """
    Verifica si un texto es un número válido
    
    Args:
        texto (str): Texto a validar
        
    Returns:
        bool: True si es un número válido
        
    Ejemplo:
        validar_numero("123")    → True
        validar_numero("12.5")   → True
        validar_numero("abc")    → False
    """
    try:
        float(texto)
        return True
    except ValueError:
        return False

def validar_entero_positivo(texto: str) -> bool:
    """
    Verifica si un texto es un número entero positivo
    
    Args:
        texto (str): Texto a validar
        
    Returns:
        bool: True si es un entero positivo
    """
    try:
        numero = int(texto)
        return numero > 0
    except ValueError:
        return False

def formatear_moneda(valor: float, simbolo: str = "Bs.") -> str:
    """
    Formatea un número como moneda
    
    Args:
        valor (float): Cantidad a formatear
        simbolo (str): Símbolo de moneda
        
    Returns:
        str: Valor formateado
        
    Ejemplo:
        formatear_moneda(1234.56)  → "Bs. 1,234.56"
    """
    return f"{simbolo} {valor:,.2f}"

def validar_fecha(fecha_str: str, formato: str = "%Y-%m-%d") -> bool:
    """
    Valida si una cadena tiene formato de fecha válido
    
    Args:
        fecha_str (str): Fecha en formato texto
        formato (str): Formato esperado
        
    Returns:
        bool: True si la fecha es válida
        
    Ejemplo:
        validar_fecha("2025-01-15")  → True
        validar_fecha("15/01/2025")  → False (formato incorrecto)
    """
    try:
        datetime.strptime(fecha_str, formato)
        return True
    except ValueError:
        return False

def limpiar_texto(texto: str) -> str:
    """
    Limpia un texto eliminando espacios extras
    
    Args:
        texto (str): Texto a limpiar
        
    Returns:
        str: Texto limpio
    """
    return texto.strip()

def validar_codigo_producto(codigo: str) -> bool:
    """
    Valida el formato de un código de producto
    
    Args:
        codigo (str): Código a validar
        
    Returns:
        bool: True si el formato es válido
        
    Formato esperado: PROD-XXX donde XXX son números
    Ejemplo: PROD-001, PROD-123
    """
    patron = r'^PROD-\d{3}$'
    return bool(re.match(patron, codigo))

def validar_usuario(usuario: str) -> tuple[bool, str]:
    """
    Valida el formato de un nombre de usuario
    
    Args:
        usuario (str): Usuario a validar
        
    Returns:
        Tuple (es_valido: bool, mensaje: str)
        
    Reglas:
        - Mínimo 4 caracteres
        - Máximo 20 caracteres
        - Solo letras, números y guión bajo
    """
    if len(usuario) < 4:
        return False, "El usuario debe tener al menos 4 caracteres"
    
    if len(usuario) > 20:
        return False, "El usuario no puede tener más de 20 caracteres"
    
    if not re.match(r'^[a-zA-Z0-9_]+$', usuario):
        return False, "El usuario solo puede contener letras, números y guión bajo"
    
    return True, "Usuario válido"

def validar_contrasena(contrasena: str) -> tuple[bool, str]:
    """
    Valida la fortaleza de una contraseña
    
    Args:
        contrasena (str): Contraseña a validar
        
    Returns:
        Tuple (es_valida: bool, mensaje: str)
        
    Reglas (versión básica):
        - Mínimo 6 caracteres
        - Máximo 50 caracteres
    """
    if len(contrasena) < 6:
        return False, "La contraseña debe tener al menos 6 caracteres"
    
    if len(contrasena) > 50:
        return False, "La contraseña es demasiado larga"
    
    return True, "Contraseña válida"

def truncar_texto(texto: str, longitud_maxima: int = 50) -> str:
    """
    Trunca un texto si excede una longitud máxima
    
    Args:
        texto (str): Texto a truncar
        longitud_maxima (int): Longitud máxima permitida
        
    Returns:
        str: Texto truncado con "..." si es necesario
        
    Ejemplo:
        truncar_texto("Este es un texto muy largo", 15)
        → "Este es un te..."
    """
    if len(texto) <= longitud_maxima:
        return texto
    
    return texto[:longitud_maxima - 3] + "..."