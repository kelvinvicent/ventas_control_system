"""
Scraper de Tasa BCV (Banco Central de Venezuela)

RESPONSABILIDADES:
1. Consultar la tasa oficial del dólar desde bcv.org.ve
2. Extraer el valor numérico del HTML
3. Retornar la tasa como float o None en caso de error

DEPENDENCIAS:
- requests
- beautifulsoup4
"""

import re
from typing import Optional, Dict
from datetime import datetime


def obtener_tasa_bcv() -> Dict:
    """
    Consulta la tasa oficial del dólar en el Banco Central de Venezuela.
    
    Hace scraping de la página principal de bcv.org.ve buscando
    el elemento con id="dolar" que contiene la tasa de cambio.
    
    Returns:
        Dict con:
            - exito (bool): True si se obtuvo la tasa
            - tasa (float|None): Valor de la tasa o None
            - mensaje (str): Descripción del resultado
            - fecha_consulta (str): Fecha/hora de la consulta
            
    Ejemplo:
        resultado = obtener_tasa_bcv()
        if resultado['exito']:
            print(f"Tasa BCV: {resultado['tasa']}")
    """
    fecha_consulta = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        return {
            'exito': False,
            'tasa': None,
            'mensaje': 'Faltan dependencias: requests y beautifulsoup4. '
                       'Ejecute: pip install requests beautifulsoup4',
            'fecha_consulta': fecha_consulta
        }
    
    url = "https://www.bcv.org.ve/"
    
    try:
        # Suprimir advertencias de SSL (el BCV tiene problemas conocidos
        # con su certificado SSL, pero los datos son públicos)
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        # Hacer la solicitud con timeout de 15 segundos
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                          'AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/120.0.0.0 Safari/537.36'
        }
        
        # verify=False porque bcv.org.ve tiene certificado SSL problemático
        response = requests.get(url, headers=headers, timeout=15, verify=False)
        response.raise_for_status()
        
        # Parsear el HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Buscar el contenedor del dólar (id="dolar")
        dolar_div = soup.find('div', id='dolar')
        
        if not dolar_div:
            # Intento alternativo: buscar por texto "USD"
            dolar_div = _buscar_por_texto_usd(soup)
        
        if not dolar_div:
            return {
                'exito': False,
                'tasa': None,
                'mensaje': 'No se encontró el elemento de tasa del dólar en la página del BCV. '
                           'Es posible que la estructura de la página haya cambiado.',
                'fecha_consulta': fecha_consulta
            }
        
        # Extraer el valor numérico del strong
        strong = dolar_div.find('strong')
        
        if not strong:
            # Buscar en todo el div cualquier texto con formato de número
            texto_div = dolar_div.get_text()
            tasa = _extraer_numero(texto_div)
        else:
            tasa = _extraer_numero(strong.get_text())
        
        if tasa is None:
            return {
                'exito': False,
                'tasa': None,
                'mensaje': 'Se encontró el elemento del dólar pero no se pudo extraer '
                           'el valor numérico.',
                'fecha_consulta': fecha_consulta
            }
        
        # Validar que la tasa sea razonable (entre 1 y 1000)
        if tasa < 1 or tasa > 1000:
            return {
                'exito': False,
                'tasa': None,
                'mensaje': f'La tasa obtenida ({tasa}) parece fuera de rango. '
                           'Verifique manualmente en bcv.org.ve',
                'fecha_consulta': fecha_consulta
            }
        
        return {
            'exito': True,
            'tasa': round(tasa, 4),
            'mensaje': f'Tasa BCV obtenida: Bs. {tasa:.4f} por 1 USD',
            'fecha_consulta': fecha_consulta
        }
        
    except ImportError:
        return {
            'exito': False,
            'tasa': None,
            'mensaje': 'Faltan dependencias. Ejecute: pip install requests beautifulsoup4',
            'fecha_consulta': fecha_consulta
        }
    except requests.exceptions.Timeout:
        return {
            'exito': False,
            'tasa': None,
            'mensaje': 'Tiempo de espera agotado al conectar con bcv.org.ve. '
                       'Verifique su conexión a internet.',
            'fecha_consulta': fecha_consulta
        }
    except requests.exceptions.ConnectionError:
        return {
            'exito': False,
            'tasa': None,
            'mensaje': 'No se pudo conectar con bcv.org.ve. '
                       'Verifique su conexión a internet.',
            'fecha_consulta': fecha_consulta
        }
    except requests.exceptions.RequestException as e:
        return {
            'exito': False,
            'tasa': None,
            'mensaje': f'Error de conexión: {str(e)}',
            'fecha_consulta': fecha_consulta
        }
    except Exception as e:
        return {
            'exito': False,
            'tasa': None,
            'mensaje': f'Error inesperado: {str(e)}',
            'fecha_consulta': fecha_consulta
        }


def _buscar_por_texto_usd(soup) -> Optional[object]:
    """
    Método alternativo: busca la tasa del dólar por el texto 'USD'
    en caso de que el id='dolar' no exista.
    """
    # Buscar cualquier elemento que contenga "USD"
    spans = soup.find_all(['span', 'div', 'p'], string=re.compile(r'USD', re.IGNORECASE))
    
    for span in spans:
        # Subir al contenedor padre que probablemente tenga la tasa
        parent = span.find_parent(['div', 'section'])
        if parent:
            strong = parent.find('strong')
            if strong:
                return parent
    
    return None


def _extraer_numero(texto: str) -> Optional[float]:
    """
    Extrae un número decimal de un texto.
    
    El BCV usa formato con coma decimal: "52,4892"
    Esta función lo convierte a float: 52.4892
    
    Args:
        texto: Texto que contiene un número
        
    Returns:
        float o None si no se encuentra un número
    """
    if not texto:
        return None
    
    # Limpiar el texto
    texto = texto.strip()
    
    # Buscar patrón numérico con coma decimal (formato venezolano)
    # Ejemplo: "52,4892" o "52.4892" o "1.052,4892"
    patron = re.search(r'(\d{1,3}(?:\.\d{3})*),(\d+)', texto)
    
    if patron:
        # Formato: 1.052,4892 → quitar puntos de miles, reemplazar coma por punto
        parte_entera = patron.group(1).replace('.', '')
        parte_decimal = patron.group(2)
        return float(f"{parte_entera}.{parte_decimal}")
    
    # Intentar formato con punto decimal
    patron2 = re.search(r'(\d+)\.(\d+)', texto)
    if patron2:
        return float(f"{patron2.group(1)}.{patron2.group(2)}")
    
    # Intentar solo un número entero
    patron3 = re.search(r'(\d+)', texto)
    if patron3:
        return float(patron3.group(1))
    
    return None
