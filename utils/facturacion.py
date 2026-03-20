"""
Utilidades de Facturación

RESPONSABILIDADES:
1. Generar facturas en formato PDF
2. Calcular IVA y totales
3. Formatear números de factura
"""

import os
from datetime import datetime
from typing import Dict, List, Optional

# Importar reportlab para generación de PDF
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
    REPORTLAB_DISPONIBLE = True
except ImportError:
    REPORTLAB_DISPONIBLE = False
    print("reportlab no está instalado. Ejecute: pip install reportlab")


class CalculadoraFiscal:
    """
    Maneja cálculos fiscales (IVA, totales)
    """
    
    IVA_PORCENTAJE_DEFAULT = 16.0
    
    def __init__(self, iva_porcentaje: float = None):
        """
        Constructor
        
        Args:
            iva_porcentaje (float): Porcentaje de IVA (default: 16%)
        """
        self.iva_porcentaje = iva_porcentaje or self.IVA_PORCENTAJE_DEFAULT
    
    def calcular_iva(self, base_imponible: float) -> float:
        """
        Calcula el monto del IVA
        
        Args:
            base_imponible (float): Monto antes de IVA
            
        Returns:
            float: Monto del IVA
        """
        return round(base_imponible * (self.iva_porcentaje / 100), 2)
    
    def calcular_total_con_iva(self, base_imponible: float) -> tuple:
        """
        Calcula el total incluyendo IVA
        
        Args:
            base_imponible (float): Monto antes de IVA
            
        Returns:
            tuple: (monto_iva, total_con_iva)
        """
        monto_iva = self.calcular_iva(base_imponible)
        total = round(base_imponible + monto_iva, 2)
        return monto_iva, total
    
    def desglosar_total(self, total_con_iva: float) -> tuple:
        """
        Desglosa un total que incluye IVA
        
        Args:
            total_con_iva (float): Total ya con IVA incluido
            
        Returns:
            tuple: (base_imponible, monto_iva)
        """
        factor = 1 + (self.iva_porcentaje / 100)
        base_imponible = round(total_con_iva / factor, 2)
        monto_iva = round(total_con_iva - base_imponible, 2)
        return base_imponible, monto_iva


class GeneradorFactura:
    """
    Genera facturas en formato PDF
    
    Utiliza reportlab para la generación de documentos
    """
    
    def __init__(self, datos_empresa: Dict):
        """
        Constructor
        
        Args:
            datos_empresa (dict): Datos de la empresa
                - nombre: Nombre de la empresa
                - rif: RIF de la empresa
                - direccion: Dirección fiscal
                - telefono: Teléfono de contacto
        """
        self.empresa = datos_empresa
        self.directorio_facturas = os.path.join(os.getcwd(), "facturas")
        
        # Crear directorio si no existe
        if not os.path.exists(self.directorio_facturas):
            os.makedirs(self.directorio_facturas)
    
    def _verificar_reportlab(self) -> bool:
        """Verifica si reportlab está disponible"""
        if not REPORTLAB_DISPONIBLE:
            print("reportlab no está instalado")
            print("   Ejecute: pip install reportlab")
            return False
        return True
    
    def generar_factura_carta(self, datos_venta: Dict, items: List[Dict], 
                               datos_cliente: Dict) -> Optional[str]:
        """
        Genera una factura en formato carta (PDF)
        
        Args:
            datos_venta (dict): Datos de la venta
                - nro_factura: Número de factura
                - fecha: Fecha de la venta
                - subtotal: Base imponible
                - monto_iva: Monto del IVA
                - total: Total de la venta
                - tasa_dolar: Tasa de cambio
                - tipo_pago: Método de pago
                
            items (list): Lista de productos vendidos
                Cada item: {nombre, cantidad, precio_unitario, subtotal}
                
            datos_cliente (dict): Datos del cliente
                - razon_social: Nombre/Razón social
                - rif_ci: RIF o Cédula
                - direccion_fiscal: Dirección
        
        Returns:
            str: Ruta del archivo PDF generado, o None si falló
        """
        if not self._verificar_reportlab():
            return None
        
        # Nombre del archivo
        nro_factura = datos_venta.get('nro_factura', 'SIN-NUMERO')
        fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"factura_{nro_factura}_{fecha_str}.pdf"
        ruta_pdf = os.path.join(self.directorio_facturas, nombre_archivo)
        
        try:
            # Crear documento
            doc = SimpleDocTemplate(
                ruta_pdf,
                pagesize=letter,
                rightMargin=1*cm,
                leftMargin=1*cm,
                topMargin=1*cm,
                bottomMargin=1*cm
            )
            
            # Estilos
            estilos = getSampleStyleSheet()
            estilo_titulo = ParagraphStyle(
                'Titulo',
                parent=estilos['Heading1'],
                fontSize=18,
                alignment=TA_CENTER,
                spaceAfter=12
            )
            estilo_subtitulo = ParagraphStyle(
                'Subtitulo',
                parent=estilos['Normal'],
                fontSize=10,
                alignment=TA_CENTER,
                spaceAfter=6
            )
            estilo_normal = ParagraphStyle(
                'Normal',
                parent=estilos['Normal'],
                fontSize=10
            )
            estilo_derecha = ParagraphStyle(
                'Derecha',
                parent=estilos['Normal'],
                fontSize=10,
                alignment=TA_RIGHT
            )
            estilo_negrita = ParagraphStyle(
                'Negrita',
                parent=estilos['Normal'],
                fontSize=11,
                fontName='Helvetica-Bold'
            )
            
            # Elementos del documento
            elementos = []
            
            # ===== ENCABEZADO DE EMPRESA =====
            elementos.append(Paragraph(self.empresa.get('nombre', 'EMPRESA'), estilo_titulo))
            elementos.append(Paragraph(f"RIF: {self.empresa.get('rif', 'N/A')}", estilo_subtitulo))
            elementos.append(Paragraph(self.empresa.get('direccion', ''), estilo_subtitulo))
            elementos.append(Paragraph(f"Teléfono: {self.empresa.get('telefono', '')}", estilo_subtitulo))
            elementos.append(Spacer(1, 0.3*inch))
            
            # ===== TÍTULO FACTURA =====
            elementos.append(Paragraph(f"FACTURA N° {nro_factura}", estilo_titulo))
            elementos.append(Paragraph(
                f"Fecha: {datos_venta.get('fecha', datetime.now().strftime('%d/%m/%Y %H:%M'))}",
                estilo_subtitulo
            ))
            elementos.append(Spacer(1, 0.2*inch))
            
            # ===== DATOS DEL CLIENTE =====
            datos_cliente_tabla = [
                ['DATOS DEL CLIENTE', ''],
                ['Razón Social:', datos_cliente.get('razon_social', 'CONSUMIDOR FINAL')],
                ['RIF/CI:', datos_cliente.get('rif_ci', 'N/A')],
                ['Dirección:', datos_cliente.get('direccion_fiscal', 'N/A')]
            ]
            
            tabla_cliente = Table(datos_cliente_tabla, colWidths=[2.5*inch, 5*inch])
            tabla_cliente.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('SPAN', (0, 0), (-1, 0)),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            elementos.append(tabla_cliente)
            elementos.append(Spacer(1, 0.2*inch))
            
            # ===== DETALLE DE PRODUCTOS =====
            encabezados = ['#', 'Descripción', 'Cant.', 'P. Unit.', 'Subtotal']
            datos_productos = [encabezados]
            
            for i, item in enumerate(items, 1):
                datos_productos.append([
                    str(i),
                    item.get('nombre_producto', item.get('nombre', '')),
                    str(item.get('cantidad', 0)),
                    f"${item.get('precio_unitario', 0):.2f}",
                    f"${item.get('subtotal', 0):.2f}"
                ])
            
            tabla_productos = Table(
                datos_productos, 
                colWidths=[0.5*inch, 4*inch, 0.8*inch, 1.2*inch, 1.2*inch]
            )
            tabla_productos.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (2, 1), (2, -1), 'CENTER'),
                ('ALIGN', (3, 1), (4, -1), 'RIGHT'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
            ]))
            
            elementos.append(tabla_productos)
            elementos.append(Spacer(1, 0.2*inch))
            
            # ===== TOTALES =====
            subtotal = datos_venta.get('subtotal', 0)
            monto_iva = datos_venta.get('monto_iva', 0)
            total_usd = datos_venta.get('total', subtotal + monto_iva)
            tasa_dolar = datos_venta.get('tasa_dolar', 1)
            total_bs = round(total_usd * tasa_dolar, 2) if tasa_dolar > 0 else 0
            
            datos_totales = [
                ['', 'Subtotal:', f'${subtotal:.2f}'],
                ['', 'IVA (16%):', f'${monto_iva:.2f}'],
                ['', 'TOTAL USD:', f'${total_usd:.2f}'],
                ['', f'TOTAL Bs (Tasa: {tasa_dolar:.2f}):', f'Bs. {total_bs:.2f}'],
            ]
            
            tabla_totales = Table(datos_totales, colWidths=[4*inch, 2*inch, 1.7*inch])
            tabla_totales.setStyle(TableStyle([
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
                ('FONTNAME', (1, 2), (2, 2), 'Helvetica-Bold'),
                ('FONTNAME', (1, 3), (2, 3), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('FONTSIZE', (1, 2), (2, 3), 12),
                ('TEXTCOLOR', (2, 2), (2, 2), colors.HexColor('#27ae60')),
                ('TEXTCOLOR', (2, 3), (2, 3), colors.HexColor('#2980b9')),
                ('LINEABOVE', (1, 2), (2, 2), 1, colors.black),
            ]))
            
            elementos.append(tabla_totales)
            elementos.append(Spacer(1, 0.3*inch))
            
            # ===== PIE DE FACTURA =====
            tipo_pago = datos_venta.get('tipo_pago', 'No especificado')
            elementos.append(Paragraph(f"<b>Forma de Pago:</b> {tipo_pago}", estilo_normal))
            elementos.append(Spacer(1, 0.5*inch))
            
            # Línea de firma
            elementos.append(Paragraph("_" * 50, estilo_subtitulo))
            elementos.append(Paragraph("Firma Autorizada", estilo_subtitulo))
            elementos.append(Spacer(1, 0.3*inch))
            
            # Mensaje final
            elementos.append(Paragraph(
                "¡Gracias por su compra!",
                ParagraphStyle('Gracias', parent=estilos['Normal'], 
                              fontSize=12, alignment=TA_CENTER,
                              textColor=colors.HexColor('#7f8c8d'))
            ))
            
            # Generar PDF
            doc.build(elementos)
            
            print(f"Factura generada: {ruta_pdf}")
            return ruta_pdf
            
        except Exception as e:
            print(f"Error al generar factura PDF: {e}")
            return None
    
    def generar_ticket(self, datos_venta: Dict, items: List[Dict], 
                       datos_cliente: Dict = None) -> Optional[str]:
        """
        Genera un ticket de venta simplificado (formato angosto)
        
        Args:
            datos_venta (dict): Datos de la venta
            items (list): Lista de productos
            datos_cliente (dict): Datos del cliente (opcional)
            
        Returns:
            str: Ruta del archivo PDF o None
        """
        if not self._verificar_reportlab():
            return None
        
        # Para ticket usamos un ancho más reducido
        from reportlab.lib.pagesizes import A4
        
        # Nombre del archivo
        fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        nro = datos_venta.get('id_venta', 'N')
        nombre_archivo = f"ticket_{nro}_{fecha_str}.pdf"
        ruta_pdf = os.path.join(self.directorio_facturas, nombre_archivo)
        
        try:
            # Crear documento con tamaño de ticket (80mm de ancho aproximadamente)
            ancho_ticket = 3.15*inch  # ~80mm
            alto_ticket = 11*inch
            
            doc = SimpleDocTemplate(
                ruta_pdf,
                pagesize=(ancho_ticket, alto_ticket),
                rightMargin=0.2*inch,
                leftMargin=0.2*inch,
                topMargin=0.2*inch,
                bottomMargin=0.2*inch
            )
            
            estilos = getSampleStyleSheet()
            estilo_centro = ParagraphStyle(
                'Centro', parent=estilos['Normal'],
                fontSize=8, alignment=TA_CENTER
            )
            estilo_negrita = ParagraphStyle(
                'Negrita', parent=estilos['Normal'],
                fontSize=9, fontName='Helvetica-Bold', alignment=TA_CENTER
            )
            
            elementos = []
            
            # Encabezado
            elementos.append(Paragraph(self.empresa.get('nombre', 'EMPRESA'), estilo_negrita))
            elementos.append(Paragraph(f"RIF: {self.empresa.get('rif', '')}", estilo_centro))
            elementos.append(Paragraph("=" * 35, estilo_centro))
            elementos.append(Spacer(1, 0.1*inch))
            
            # Fecha
            elementos.append(Paragraph(
                f"Fecha: {datos_venta.get('fecha', datetime.now().strftime('%d/%m/%Y %H:%M'))}",
                estilo_centro
            ))
            
            # Cliente si existe
            if datos_cliente and datos_cliente.get('razon_social'):
                elementos.append(Paragraph(f"Cliente: {datos_cliente['razon_social']}", estilo_centro))
                elementos.append(Paragraph(f"RIF/CI: {datos_cliente.get('rif_ci', 'N/A')}", estilo_centro))
            
            elementos.append(Paragraph("-" * 35, estilo_centro))
            
            # Productos
            for item in items:
                nombre = item.get('nombre_producto', item.get('nombre', ''))[:20]
                cant = item.get('cantidad', 0)
                subtotal_item = item.get('subtotal', 0)
                elementos.append(Paragraph(
                    f"{nombre} x{cant} = ${subtotal_item:.2f}",
                    estilo_centro
                ))
            
            elementos.append(Paragraph("-" * 35, estilo_centro))
            
            # Totales
            subtotal = datos_venta.get('subtotal', 0)
            monto_iva = datos_venta.get('monto_iva', 0)
            total_usd = datos_venta.get('total', subtotal + monto_iva)
            
            elementos.append(Paragraph(f"Subtotal: ${subtotal:.2f}", estilo_centro))
            elementos.append(Paragraph(f"IVA 16%: ${monto_iva:.2f}", estilo_centro))
            elementos.append(Paragraph(f"TOTAL: ${total_usd:.2f}", estilo_negrita))
            
            tasa = datos_venta.get('tasa_dolar', 1)
            if tasa > 0:
                total_bs = total_usd * tasa
                elementos.append(Paragraph(f"(Bs.{total_bs:.2f} @ {tasa:.2f})", estilo_centro))
            
            elementos.append(Paragraph("=" * 35, estilo_centro))
            elementos.append(Paragraph("¡Gracias por su compra!", estilo_centro))
            
            doc.build(elementos)
            
            print(f"Ticket generado: {ruta_pdf}")
            return ruta_pdf
            
        except Exception as e:
            print(f"Error al generar ticket: {e}")
            return None


def formatear_numero_factura(numero: int, prefijo: str = "00") -> str:
    """
    Formatea un número de factura con ceros a la izquierda
    
    Args:
        numero (int): Número secuencial
        prefijo (str): Prefijo de la factura
        
    Returns:
        str: Número formateado (ej: "00-00001234")
    """
    return f"{prefijo}-{numero:08d}"
