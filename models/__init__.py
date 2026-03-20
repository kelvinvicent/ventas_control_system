"""Módulo de modelos de datos"""
from .usuario import Usuario
from .producto import Producto
from .venta import Venta
from .alertas import AlertasInteligentes
from .cliente import Cliente
from .configuracion import Configuracion
__all__ = ['Usuario', 'Producto', 'Venta', 'AlertasInteligentes', 'Cliente', 'Configuracion']