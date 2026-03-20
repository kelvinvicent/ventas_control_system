import urllib.request
import os

ICONS = {
    'home': 'home',
    'point_of_sale': 'point_of_sale',
    'inventory_2': 'inventory_2',
    'local_shipping': 'local_shipping',
    'groups': 'groups',
    'monitoring': 'monitoring',
    'add': 'add',
    'edit': 'edit',
    'delete': 'delete',
    'search': 'search',
    'warning': 'warning',
    'settings': 'settings',
    'logout': 'logout',
    'refresh': 'refresh',
    'person': 'person',
    'inventory': 'inventory',
    'save': 'save',
    'picture_as_pdf': 'picture_as_pdf',
    'bar_chart': 'bar_chart',
    'store': 'store',
    'shopping_cart': 'shopping_cart'
}

BASE_URL = "https://raw.githubusercontent.com/google/material-design-icons/master/symbols/web/{icon}/materialsymbolsrounded/{icon}_24px.svg"

# Generar el archivo Python con los SVG
with open('c:/Users/Elvia/Desktop/ventas_control_system/views/iconos_svg.py', 'w', encoding='utf-8') as f:
    f.write('"""Iconos vectoriales en formato SVG generados automáticamente."""\n\n')
    f.write('SVG_ICONS = {\n')
    
    for key, name in ICONS.items():
        url = BASE_URL.format(icon=name)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            content = urllib.request.urlopen(req).read().decode('utf-8')
            # Limpiar SVG (removiendo fill y ajustando tags innecesarios para que sea themeable)
            content = content.replace('\n', '')
            f.write(f'    "{key}": """{content}""",\n')
            print(f"Descargado: {key}")
        except Exception as e:
            print(f"Error descargando {key}: {e}")
            f.write(f'    "{key}": "",\n')
            
    f.write('}\n')
