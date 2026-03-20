"""
Ventana de Reportes - Diseño Dark Mode

RESPONSABILIDADES:
1. Mostrar estadísticas de ventas por período
2. Top productos más vendidos
3. Ventas por vendedor
4. Exportar datos a archivo TXT
"""

import tkinter as tk
from tkinter import ttk, filedialog
from datetime import datetime, timedelta
from database.database_manager import DatabaseManager
from models.venta import Venta
from models.configuracion import Configuracion
from views.styles import COLORS, FONTS, ICONS, configure_styles, create_styled_button
from views.dialogos_dark import DarkMessageBox


class VentanaReportes:
    """Interfaz de reportes y estadísticas de ventas"""
    
    def __init__(self, root, db_manager: DatabaseManager, datos_usuario):
        """Constructor
        
        Args:
            root: tk.Toplevel, tk.Tk, o tk.Frame (para modo embebido)
            datos_usuario: dict con datos del usuario O int (id_usuario) para compatibilidad
        """
        self.root = root
        self.db = db_manager
        self._es_embebido = not isinstance(root, (tk.Tk, tk.Toplevel))
        
        # Compatibilidad: acepta dict o int
        if isinstance(datos_usuario, dict):
            self.id_usuario = datos_usuario.get('id_usuario', 0)
            self.rol = datos_usuario.get('rol', 'vendedor')
        else:
            self.id_usuario = datos_usuario
            self.rol = 'vendedor'
        
        self.es_admin = self.rol == 'administrador'
        
        self.venta_model = Venta(db_manager)
        self.config_model = Configuracion(db_manager)
        
        if not self._es_embebido:
            configure_styles(self.root)
        self.configurar_ventana()
        self.crear_interfaz()
        self.generar_reporte_hoy()
        if not self._es_embebido:
            self.root.bind('<Escape>', lambda e: self.root.destroy())
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        if not self._es_embebido:
            self.root.title(f"{ICONS['chart']} Reportes de Ventas - Comercializadora Añez F.P.")
            self.root.geometry("1050x750")
            self.root.minsize(950, 650)
        self.root.configure(bg=COLORS['bg_dark'])
    
    def crear_interfaz(self):
        """Construye la interfaz completa"""
        
        # ===== HEADER =====
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'], height=60)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        tk.Label(
            frame_header, text=f"{ICONS['chart']} REPORTES DE VENTAS",
            font=FONTS['title_lg'], bg=COLORS['bg_header'], fg=COLORS['danger']
        ).pack(side=tk.LEFT, padx=20, pady=15)
        
        # ===== FILTROS =====
        frame_filtros = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_filtros.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        inner_filtros = tk.Frame(frame_filtros, bg=COLORS['bg_card'])
        inner_filtros.pack(fill=tk.X, padx=15, pady=12)
        
        tk.Label(
            inner_filtros, text="Filtro:", font=FONTS['body_bold'],
            bg=COLORS['bg_card'], fg=COLORS['text_primary']
        ).pack(side=tk.LEFT, padx=5)
        
        # Fechas personalizadas - solo admin
        if self.es_admin:
            tk.Label(inner_filtros, text="Desde:", font=FONTS['small'],
                     bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=3)
            
            self.entry_fecha_inicio = tk.Entry(
                inner_filtros, font=FONTS['body'], width=12,
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                insertbackground=COLORS['text_primary'], relief='flat'
            )
            self.entry_fecha_inicio.pack(side=tk.LEFT, padx=3, ipady=3)
            self.entry_fecha_inicio.insert(0, datetime.now().strftime("%d/%m/%Y"))
            
            tk.Label(inner_filtros, text="Hasta:", font=FONTS['small'],
                     bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(side=tk.LEFT, padx=3)
            
            self.entry_fecha_fin = tk.Entry(
                inner_filtros, font=FONTS['body'], width=12,
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                insertbackground=COLORS['text_primary'], relief='flat'
            )
            self.entry_fecha_fin.pack(side=tk.LEFT, padx=3, ipady=3)
            self.entry_fecha_fin.insert(0, datetime.now().strftime("%d/%m/%Y"))
            
            btn_generar = create_styled_button(
                inner_filtros, text="Generar", command=self.generar_reporte_personalizado,
                style_type='success', width=10, height=1
            )
            btn_generar.pack(side=tk.LEFT, padx=10)
            
            btn_exportar_top = create_styled_button(
                inner_filtros, text=f"{ICONS['pdf']} Exportar PDF", command=self.exportar_pdf,
                style_type='primary', width=12, height=1
            )
            btn_exportar_top.pack(side=tk.LEFT, padx=5)
        else:
            # Indicador para cajeros
            tk.Label(
                inner_filtros,
                text="  🔒 Funciones limitadas al día de hoy.",
                font=FONTS['small'],
                bg=COLORS['bg_card'],
                fg=COLORS['text_secondary']
            ).pack(side=tk.LEFT, padx=10)
        
        # ===== TARJETAS RESUMEN =====
        frame_resumen = tk.Frame(self.root, bg=COLORS['bg_dark'])
        frame_resumen.pack(fill=tk.X, padx=15, pady=10)
        
        # Dejar solo Transacciones como lo solicitó el cliente
        self.card_transacciones = self._crear_card(frame_resumen, f"{ICONS['cart']} Transacciones", "0", COLORS['info'])
        
        # ===== TABLAS =====
        frame_tablas = tk.Frame(self.root, bg=COLORS['bg_dark'])
        frame_tablas.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Tabla: Ventas por vendedor
        frame_vendedores = tk.Frame(frame_tablas, bg=COLORS['bg_card'])
        frame_vendedores.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(
            frame_vendedores, text=f"{ICONS['users']} Ventas por Vendedor",
            font=FONTS['title_sm'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(12, 8))
        
        frame_tree_vend = tk.Frame(frame_vendedores, bg=COLORS['bg_card'])
        frame_tree_vend.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.tree_vendedores = ttk.Treeview(
            frame_tree_vend,
            columns=("Vendedor", "Ventas", "Total"),
            show="headings",
            style='Modern.Treeview'
        )
        self.tree_vendedores.heading("Vendedor", text="Vendedor")
        self.tree_vendedores.heading("Ventas", text="Ventas")
        self.tree_vendedores.heading("Total", text="Total")
        self.tree_vendedores.column("Vendedor", width=180)
        self.tree_vendedores.column("Ventas", width=60, anchor=tk.CENTER)
        self.tree_vendedores.column("Total", width=100, anchor=tk.CENTER)
        self.tree_vendedores.pack(fill=tk.BOTH, expand=True)
        
        # Ocultar tabla de vendedores para cajeros
        if not self.es_admin:
            frame_vendedores.pack_forget()
        
        # ===== FOOTER =====
        frame_footer = tk.Frame(self.root, bg=COLORS['bg_footer'], height=60)
        frame_footer.pack(fill=tk.X)
        frame_footer.pack_propagate(False)
        
        inner_footer = tk.Frame(frame_footer, bg=COLORS['bg_footer'])
        inner_footer.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        # Exportar solo para administradores
        if self.es_admin:
            btn_exportar = create_styled_button(
                inner_footer, text=f"{ICONS['pdf']} Exportar PDF", command=self.exportar_pdf,
                style_type='primary', width=14, height=1
            )
            btn_exportar.pack(side=tk.LEFT)
        
        self.label_periodo = tk.Label(
            inner_footer, text="Período: Hoy",
            font=FONTS['body'], bg=COLORS['bg_footer'], fg=COLORS['text_secondary']
        )
        self.label_periodo.pack(side=tk.RIGHT)
    
    def _crear_card(self, parent, titulo, valor, color):
        """Crea una tarjeta de resumen"""
        frame = tk.Frame(parent, bg=color, padx=20, pady=15)
        frame.pack(side=tk.LEFT, padx=8, pady=5)
        
        tk.Label(frame, text=titulo, font=FONTS['small'],
                 bg=color, fg='white').pack()
        
        label_valor = tk.Label(frame, text=valor, font=FONTS['price'],
                               bg=color, fg='white')
        label_valor.pack()
        
        return label_valor
    
    def generar_reporte_hoy(self):
        """Genera reporte del día actual"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        self._generar_reporte(hoy, hoy, "Hoy")
    
    def generar_reporte_semana(self):
        """Genera reporte de la semana actual"""
        hoy = datetime.now()
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        self._generar_reporte(inicio_semana.strftime("%Y-%m-%d"),
                              hoy.strftime("%Y-%m-%d"), "Esta Semana")
    
    def generar_reporte_mes(self):
        """Genera reporte del mes actual"""
        hoy = datetime.now()
        inicio_mes = hoy.replace(day=1)
        self._generar_reporte(inicio_mes.strftime("%Y-%m-%d"),
                              hoy.strftime("%Y-%m-%d"), "Este Mes")
    
    def generar_reporte_personalizado(self):
        """Genera reporte con fechas personalizadas"""
        fecha_inicio_str = self.entry_fecha_inicio.get().strip()
        fecha_fin_str = self.entry_fecha_fin.get().strip()
        
        try:
            inicio_dt = datetime.strptime(fecha_inicio_str, "%d/%m/%Y")
            fin_dt = datetime.strptime(fecha_fin_str, "%d/%m/%Y")
        except ValueError:
            DarkMessageBox.show_error(self.root, "Error", "Las fechas deben tener el formato DD/MM/AAAA\nEjemplo: 31/12/2023")
            return
            
        if inicio_dt > fin_dt:
            DarkMessageBox.show_error(self.root, "Error", "La fecha de inicio no puede ser mayor a la fecha de fin")
            return
            
        fecha_inicio = inicio_dt.strftime("%Y-%m-%d")
        fecha_fin = fin_dt.strftime("%Y-%m-%d")
        
        self._generar_reporte(fecha_inicio, fecha_fin, f"{fecha_inicio_str} a {fecha_fin_str}")
    
    def _generar_reporte(self, fecha_inicio: str, fecha_fin: str, periodo_texto: str):
        """Genera el reporte para el período especificado"""
        self.label_periodo.config(text=f"Período: {periodo_texto}")
        
        reporte = self.venta_model.generar_reporte_periodo(fecha_inicio, fecha_fin)
        self.ultimo_reporte = {
            'periodo': periodo_texto,
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin,
            'datos': reporte
        }
        
        total_usd = reporte.get('ingresos_totales', 0)
        tasa = self.config_model.obtener_tasa_dolar()
        total_bs = round(total_usd * tasa, 2) if tasa > 0 else 0
        ticket_promedio = reporte.get('ticket_promedio', 0)
        
        
        self.card_transacciones.config(text=str(reporte.get('total_ventas', 0)))
        

        
        self.tree_vendedores.delete(*self.tree_vendedores.get_children())
        for vendedor in reporte.get('ventas_por_usuario', []):
            self.tree_vendedores.insert("", tk.END, values=(
                vendedor['nombre_completo'],
                vendedor['ventas'],
                f"${vendedor['total']:.2f}"
            ))
    
    def exportar_pdf(self):
        """Exporta el reporte a un archivo PDF"""
        import os
        from tkinter import filedialog
        
        if not hasattr(self, 'ultimo_reporte'):
            DarkMessageBox.show_warning(self.root, "Advertencia", "Genere un reporte primero")
            return
        
        archivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
            initialfile=f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not archivo:
            return
        
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            
            doc = SimpleDocTemplate(archivo, pagesize=letter,
                                  rightMargin=40, leftMargin=40,
                                  topMargin=40, bottomMargin=40)
            
            elements = []
            styles = getSampleStyleSheet()
            
            # Header Custom Styles
            style_title = ParagraphStyle(name='TitleStyle', parent=styles['Heading1'], alignment=1, fontSize=16)
            style_subtitle = ParagraphStyle(name='SubTitleStyle', parent=styles['Normal'], alignment=1, fontSize=12)
            
            # Logo if exists
            logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'logo.jpg')
            if os.path.exists(logo_path):
                img = RLImage(logo_path, width=80, height=80)
                elements.append(img)
                elements.append(Spacer(1, 10))
            
            # Header Texts
            elements.append(Paragraph("COMERCIALIZADORA AÑEZ F.P.", style_title))
            elements.append(Paragraph("RIF: J-164673053", style_subtitle))
            elements.append(Spacer(1, 15))
            
            elements.append(Paragraph("<b>REPORTE DE VENTAS</b>", style_title))
            elements.append(Spacer(1, 15))
            
            # Info Periodo
            tasa = self.config_model.obtener_tasa_dolar()
            info_style = ParagraphStyle(name='Info', parent=styles['Normal'], fontSize=11)
            elements.append(Paragraph(f"<b>Período:</b> {self.ultimo_reporte['periodo']}", info_style))
            elements.append(Paragraph(f"<b>Generado:</b> {datetime.now().strftime('%d/%m/%Y %I:%M %p')}", info_style))
            elements.append(Paragraph(f"<b>Tasa USD:</b> Bs. {tasa:.2f}", info_style))
            elements.append(Spacer(1, 20))
            
            # Resumen
            datos = self.ultimo_reporte['datos']
            total_usd = datos.get('ingresos_totales', 0)
            total_bs = total_usd * tasa
            
            resumen_data = [
                ["Total Ventas (USD):", f"${total_usd:,.2f}"],
                ["Total Ventas (Bs):", f"Bs. {total_bs:,.2f}"],
                ["Transacciones:", str(datos.get('total_ventas', 0))],
                ["Ticket Promedio:", f"${datos.get('ticket_promedio', 0):,.2f}"]
            ]
            
            t_resumen = Table(resumen_data, colWidths=[150, 150])
            t_resumen.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f5f5f5')),
                ('TEXTCOLOR', (0,0), (-1,-1), colors.black),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                ('TOPPADDING', (0,0), (-1,-1), 8),
            ]))
            elements.append(t_resumen)
            elements.append(Spacer(1, 20))
            

            
            # Ventas por vendedor
            elements.append(Paragraph("<b>VENTAS POR VENDEDOR</b>", styles['Heading2']))
            elements.append(Spacer(1, 10))
            
            vend_data = [["Vendedor", "Transacciones", "Total (USD)"]]
            for v in datos.get('ventas_por_usuario', []):
                vend_data.append([
                    v['nombre_completo'],
                    str(v['ventas']),
                    f"${v['total']:.2f}"
                ])
                
            if len(vend_data) > 1:
                t_vend = Table(vend_data, colWidths=[250, 100, 150])
                t_vend.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                    ('ALIGN', (0,0), (-1,0), 'CENTER'),
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                    ('TOPPADDING', (0,0), (-1,0), 6),
                    ('BOTTOMPADDING', (0,0), (-1,0), 6),
                    ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f9f9f9')),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                    ('ALIGN', (1,1), (-1,-1), 'CENTER'),
                ]))
                elements.append(t_vend)
            
            doc.build(elements)
            
            DarkMessageBox.show_info(self.root, "Éxito", f"Reporte exportado:\n{archivo}")
            
            try:
                os.startfile(archivo)
            except:
                pass
                
        except Exception as e:
            DarkMessageBox.show_error(self.root, "Error", f"No se pudo exportar a PDF: {e}")
