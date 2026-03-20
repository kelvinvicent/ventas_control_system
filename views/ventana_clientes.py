"""
Ventana de Gestión de Clientes - Diseño Dark Mode

RESPONSABILIDADES:
1. Mostrar listado de clientes
2. Agregar nuevos clientes con validación de RIF/CI
3. Editar clientes existentes
4. Buscar clientes por RIF o nombre
"""

import tkinter as tk
from tkinter import ttk
from database.database_manager import DatabaseManager
from controllers.controlador_clientes import ControladorClientes
from models.cliente import Cliente
from views.styles import COLORS, FONTS, ICONS, configure_styles, create_styled_button, add_focus_ring
from views.dialogos_dark import DarkMessageBox
from views.placeholder import add_placeholder


class VentanaClientes:
    """Interfaz para gestión de clientes"""
    
    def __init__(self, root, db_manager: DatabaseManager, datos_usuario=None):
        """Constructor
        
        Args:
            root: tk.Toplevel, tk.Tk, o tk.Frame (para modo embebido)
            datos_usuario: dict con datos del usuario (opcional para compatibilidad)
        """
        self.root = root
        self.db = db_manager
        self._es_embebido = not isinstance(root, (tk.Tk, tk.Toplevel))
        self.controlador = ControladorClientes(db_manager)
        self.cliente_model = Cliente(db_manager)
        self.id_cliente_seleccionado = None
        
        # Determinar rol del usuario
        if isinstance(datos_usuario, dict):
            self.rol = datos_usuario.get('rol', 'vendedor')
        else:
            self.rol = 'vendedor'
        self.es_admin = self.rol == 'administrador'
        
        if not self._es_embebido:
            configure_styles(self.root)
        self.configurar_ventana()
        self.crear_interfaz()
        self.cargar_clientes()
        self._aplicar_focus_rings()
        add_placeholder(self.entry_busqueda, "Buscar por nombre o cédula...")
        if not self._es_embebido:
            self.root.bind('<Escape>', lambda e: self.root.destroy())
    
    def _aplicar_focus_rings(self):
        """Aplica focus rings visibles a los campos de entrada"""
        for entry in [self.entry_documento, self.entry_razon, self.entry_direccion,
                      self.entry_telefono, self.entry_email, self.entry_busqueda]:
            add_focus_ring(entry)
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        if not self._es_embebido:
            self.root.title("Gestión de Clientes - Comercializadora Añez F.P.")
            self.root.geometry("1150x750")
            self.root.minsize(1000, 650)
        self.root.configure(bg=COLORS['bg_dark'])
    
    def crear_interfaz(self):
        """Construye la interfaz completa"""
        
        # ===== HEADER =====
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'], height=60)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        inner = tk.Frame(frame_header, bg=COLORS['bg_header'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        tk.Label(
            inner, text=f"{ICONS['users']} Gestión de Clientes",
            font=FONTS['title_lg'], bg=COLORS['bg_header'], fg=COLORS['accent']
        ).pack(side=tk.LEFT)
        
        self.label_stats = tk.Label(
            inner, text="Total: 0 clientes",
            font=FONTS['body'], bg=COLORS['bg_header'], fg=COLORS['text_secondary']
        )
        self.label_stats.pack(side=tk.RIGHT)
        
        # ===== FORMULARIO =====
        frame_form = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_form.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        tk.Label(
            frame_form, text=f"{ICONS['edit']} Datos del Cliente",
            font=FONTS['title_sm'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(12, 10))
        
        # Fila 1: Tipo, Documento, Razón Social
        frame_f1 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_f1.pack(fill=tk.X, padx=15, pady=5)
        
        tk.Label(frame_f1, text="Tipo:", font=FONTS['small_bold'], 
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        
        self.combo_tipo = ttk.Combobox(
            frame_f1, values=["RIF", "CI"], state="readonly", width=8,
            font=FONTS['body']
        )
        self.combo_tipo.set("RIF")
        self.combo_tipo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_f1, text="Documento:", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 0))
        
        self.entry_documento = tk.Entry(
            frame_f1, font=FONTS['body'], width=18,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_documento.pack(side=tk.LEFT, padx=5, ipady=4)
        self.entry_documento.bind("<FocusOut>", lambda e: self.validar_documento())
        
        self.label_validacion = tk.Label(
            frame_f1, text="", font=FONTS['small'],
            bg=COLORS['bg_card'], fg=COLORS['text_muted']
        )
        self.label_validacion.pack(side=tk.LEFT, padx=5)
        
        tk.Label(frame_f1, text="Razón Social:", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 0))
        
        self.entry_razon = tk.Entry(
            frame_f1, font=FONTS['body'], width=30,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_razon.pack(side=tk.LEFT, padx=5, ipady=4)
        
        # Fila 2: Dirección
        frame_f2 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_f2.pack(fill=tk.X, padx=15, pady=5)
        
        tk.Label(frame_f2, text="Dirección Fiscal:", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        
        self.entry_direccion = tk.Entry(
            frame_f2, font=FONTS['body'], width=80,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_direccion.pack(side=tk.LEFT, padx=5, ipady=4, fill=tk.X, expand=True)
        
        # Fila 3: Teléfono y Email
        frame_f3 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_f3.pack(fill=tk.X, padx=15, pady=5)
        
        tk.Label(frame_f3, text="Teléfono:", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        
        self.entry_telefono = tk.Entry(
            frame_f3, font=FONTS['body'], width=18,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_telefono.pack(side=tk.LEFT, padx=5, ipady=4)
        
        tk.Label(frame_f3, text="Email:", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 0))
        
        self.entry_email = tk.Entry(
            frame_f3, font=FONTS['body'], width=30,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_email.pack(side=tk.LEFT, padx=5, ipady=4)
        
        # Fila 4: Botones
        frame_btn = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_btn.pack(fill=tk.X, padx=15, pady=(15, 15))
        
        btn_guardar = create_styled_button(
            frame_btn, text=f"{ICONS['save']} Registrar cliente", command=self.guardar_cliente,
            style_type='success', width=18, height=1
        )
        btn_guardar.pack(side=tk.LEFT, padx=3)
        
        # Actualizar y Eliminar solo para administradores
        if self.es_admin:
            btn_actualizar = create_styled_button(
                frame_btn, text=f"{ICONS['edit']} Editar cliente", command=self.actualizar_cliente,
                style_type='primary', width=16, height=1
            )
            btn_actualizar.pack(side=tk.LEFT, padx=3)
        
        btn_limpiar = create_styled_button(
            frame_btn, text=f"{ICONS['clean']} Limpiar", command=self.limpiar_formulario,
            style_type='secondary', width=12, height=1
        )
        btn_limpiar.pack(side=tk.LEFT, padx=3)
        
        if self.es_admin:
            btn_eliminar = create_styled_button(
                frame_btn, text=f"{ICONS['delete']} Eliminar cliente", command=self.eliminar_cliente,
                style_type='danger', width=16, height=1
            )
            btn_eliminar.pack(side=tk.LEFT, padx=3)
        
        # Indicador de restricciones para cajeros
        if not self.es_admin:
            tk.Label(
                frame_btn,
                text="🔒 Solo puede crear clientes nuevos",
                font=FONTS['small'],
                bg=COLORS['bg_card'],
                fg=COLORS['text_secondary']
            ).pack(side=tk.LEFT, padx=10)
        
        # ===== BÚSQUEDA =====
        frame_busq = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_busq.pack(fill=tk.X, padx=15, pady=5)
        
        inner_busq = tk.Frame(frame_busq, bg=COLORS['bg_card'])
        inner_busq.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(inner_busq, text=f"{ICONS['search']} Buscar:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        
        self.entry_busqueda = tk.Entry(
            inner_busq, font=FONTS['body'], width=35,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_busqueda.pack(side=tk.LEFT, padx=10, ipady=4)
        self.entry_busqueda.bind("<Return>", lambda e: self.buscar_cliente())
        
        btn_buscar = create_styled_button(
            inner_busq, text="Buscar", command=self.buscar_cliente,
            style_type='primary', width=10, height=1
        )
        btn_buscar.pack(side=tk.LEFT, padx=3)
        
        btn_todos = create_styled_button(
            inner_busq, text="Mostrar Todos", command=self.cargar_clientes,
            style_type='secondary', width=12, height=1
        )
        btn_todos.pack(side=tk.LEFT, padx=3)
        
        btn_exportar = create_styled_button(
            inner_busq, text=f"{ICONS['pdf']} Exportar PDF", command=self.exportar_clientes_pdf,
            style_type='info', width=14, height=1
        )
        btn_exportar.pack(side=tk.RIGHT, padx=3)
        
        # ===== TABLA =====
        frame_tabla = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 15))
        
        tk.Label(
            frame_tabla, text=f"{ICONS['users']} Clientes Registrados",
            font=FONTS['title_sm'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(12, 8))
        
        frame_tree = tk.Frame(frame_tabla, bg=COLORS['bg_card'])
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        columnas = ("ID", "Documento", "Razón Social", "Dirección", "Teléfono", "Email")
        self.tree_clientes = ttk.Treeview(
            frame_tree, columns=columnas, show="headings", style='Modern.Treeview'
        )
        
        self.tree_clientes.heading("ID", text="ID")
        self.tree_clientes.heading("Documento", text="RIF/CI")
        self.tree_clientes.heading("Razón Social", text="Razón Social")
        self.tree_clientes.heading("Dirección", text="Dirección Fiscal")
        self.tree_clientes.heading("Teléfono", text="Teléfono")
        self.tree_clientes.heading("Email", text="Email")
        
        self.tree_clientes.column("ID", width=50, anchor=tk.CENTER)
        self.tree_clientes.column("Documento", width=130, anchor=tk.CENTER)
        self.tree_clientes.column("Razón Social", width=250, anchor=tk.W)
        self.tree_clientes.column("Dirección", width=300, anchor=tk.W)
        self.tree_clientes.column("Teléfono", width=120, anchor=tk.CENTER)
        self.tree_clientes.column("Email", width=180, anchor=tk.W)
        
        scroll = ttk.Scrollbar(frame_tree, orient=tk.VERTICAL, command=self.tree_clientes.yview)
        self.tree_clientes.configure(yscrollcommand=scroll.set)
        
        self.tree_clientes.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree_clientes.bind('<<TreeviewSelect>>', self.seleccionar_cliente)
        self.tree_clientes.bind('<Double-1>', self.seleccionar_cliente)
    
    def validar_documento(self):
        """Valida el formato del documento en tiempo real"""
        documento = self.entry_documento.get().strip().upper()
        tipo = self.combo_tipo.get()
        
        if not documento:
            self.label_validacion.config(text="", fg=COLORS['text_muted'])
            return
        
        self.entry_documento.delete(0, tk.END)
        self.entry_documento.insert(0, documento)
        
        es_valido, mensaje = self.cliente_model.validar_documento(documento, tipo)
        
        if es_valido:
            self.label_validacion.config(text="✓ Válido", fg=COLORS['success'])
        else:
            self.label_validacion.config(text="✗ Inválido", fg=COLORS['danger'])
    
    def cargar_clientes(self):
        """Carga todos los clientes en la tabla"""
        self.tree_clientes.delete(*self.tree_clientes.get_children())
        clientes = self.controlador.listar_clientes()
        
        for cliente in clientes:
            self.tree_clientes.insert("", tk.END, values=(
                cliente['id_cliente'],
                cliente['documento_id'],
                cliente['razon_social'],
                cliente.get('direccion', '') or '',
                cliente.get('telefono', '') or '',
                cliente.get('email', '') or ''
            ))
        
        self.label_stats.config(text=f"Total: {len(clientes)} clientes")
    
    def buscar_cliente(self):
        """Busca clientes por documento o nombre"""
        criterio = self.entry_busqueda.get().strip()
        
        if not criterio:
            self.cargar_clientes()
            return
        
        self.tree_clientes.delete(*self.tree_clientes.get_children())
        clientes = self.cliente_model.buscar_rapido(criterio)
        
        if not clientes:
            DarkMessageBox.show_info(self.root, "Sin resultados", f"No se encontraron clientes con '{criterio}'")
            self.cargar_clientes()
            return
        
        for cliente in clientes:
            self.tree_clientes.insert("", tk.END, values=(
                cliente['id_cliente'],
                cliente['documento_id'],
                cliente['razon_social'],
                cliente.get('direccion', '') or '',
                cliente.get('telefono', '') or '',
                cliente.get('email', '') or ''
            ))
        
        self.label_stats.config(text=f"Encontrados: {len(clientes)} clientes")
    
    def seleccionar_cliente(self, event=None):
        """Carga los datos del cliente seleccionado en el formulario"""
        seleccion = self.tree_clientes.selection()
        if not seleccion:
            return
        
        item = self.tree_clientes.item(seleccion[0])
        valores = item['values']
        self.id_cliente_seleccionado = valores[0]
        
        cliente = self.cliente_model.obtener_por_id(self.id_cliente_seleccionado)
        if not cliente:
            return
        
        self.limpiar_formulario()
        self.id_cliente_seleccionado = valores[0]
        self.combo_tipo.set(cliente.get('tipo_documento', 'RIF'))
        self.entry_documento.insert(0, cliente['documento_id'])
        self.entry_razon.insert(0, cliente['razon_social'])
        self.entry_direccion.insert(0, cliente.get('direccion', '') or '')
        self.entry_telefono.insert(0, cliente.get('telefono', '') or '')
        self.entry_email.insert(0, cliente.get('email', '') or '')
        self.validar_documento()
    
    def guardar_cliente(self):
        """Guarda un nuevo cliente"""
        datos = self._obtener_datos_formulario()
        if not datos:
            return
        
        es_valido, mensaje = self.cliente_model.validar_documento(
            datos['documento_id'], datos['tipo_documento']
        )
        
        if not es_valido:
            DarkMessageBox.show_error(self.root, "Documento Inválido", mensaje)
            return
        
        exito, resultado = self.controlador.validar_y_crear_cliente(datos)
        
        if exito:
            DarkMessageBox.show_info(self.root, "Éxito", resultado)
            self.limpiar_formulario()
            self.cargar_clientes()
        else:
            DarkMessageBox.show_error(self.root, "Error", resultado)
    
    def actualizar_cliente(self):
        """Actualiza el cliente seleccionado"""
        if not self.es_admin:
            DarkMessageBox.show_warning(self.root, "Acceso Restringido", "Solo el administrador puede editar clientes.")
            return
        
        if not self.id_cliente_seleccionado:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Debe seleccionar un cliente primero")
            return
        
        datos = self._obtener_datos_formulario()
        if not datos:
            return
        
        exito, mensaje = self.controlador.actualizar_cliente(
            self.id_cliente_seleccionado, datos
        )
        
        if exito:
            DarkMessageBox.show_info(self.root, "Éxito", mensaje)
            self.limpiar_formulario()
            self.cargar_clientes()
        else:
            DarkMessageBox.show_error(self.root, "Error", mensaje)
    
    def eliminar_cliente(self):
        """Elimina (desactiva) el cliente seleccionado"""
        if not self.es_admin:
            DarkMessageBox.show_warning(self.root, "Acceso Restringido", "Solo el administrador puede eliminar clientes.")
            return
        
        if not self.id_cliente_seleccionado:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Debe seleccionar un cliente primero")
            return
        
        respuesta = DarkMessageBox.ask_yes_no(
            self.root, "Confirmar Eliminación",
            "¿Eliminar este cliente?\n(Será desactivado, no eliminado)"
        )
        
        if not respuesta:
            return
        
        exito, mensaje = self.controlador.eliminar_cliente(self.id_cliente_seleccionado)
        
        if exito:
            DarkMessageBox.show_info(self.root, "Éxito", mensaje)
            self.limpiar_formulario()
            self.cargar_clientes()
        else:
            DarkMessageBox.show_error(self.root, "Error", mensaje)
    
    def limpiar_formulario(self):
        """Limpia todos los campos del formulario"""
        self.id_cliente_seleccionado = None
        self.combo_tipo.set("RIF")
        self.entry_documento.delete(0, tk.END)
        self.entry_razon.delete(0, tk.END)
        self.entry_direccion.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.label_validacion.config(text="")
    
    def _obtener_datos_formulario(self) -> dict:
        """Obtiene los datos del formulario y los valida"""
        documento = self.entry_documento.get().strip().upper()
        razon = self.entry_razon.get().strip()
        
        if not documento:
            DarkMessageBox.show_warning(self.root, "Campos Requeridos", "El documento (RIF/CI) es requerido")
            return None
        
        if not razon:
            DarkMessageBox.show_warning(self.root, "Campos Requeridos", "La razón social es requerida")
            return None
        
        return {
            'tipo_documento': self.combo_tipo.get(),
            'documento_id': documento,
            'razon_social': razon,
            'direccion': self.entry_direccion.get().strip(),
            'telefono': self.entry_telefono.get().strip(),
            'email': self.entry_email.get().strip()
        }
    
    def exportar_clientes_pdf(self):
        """Genera un archivo PDF con el listado de clientes ordenado"""
        import os
        from tkinter import filedialog
        from datetime import datetime
        
        # Obtener datos de la tabla
        clientes_data = []
        for child in self.tree_clientes.get_children():
            valores = self.tree_clientes.item(child)["values"]
            clientes_data.append([
                str(valores[1]),  # Documento
                str(valores[2]),  # Razón Social
                str(valores[3])[:40] + ("..." if len(str(valores[3])) > 40 else ""),
                str(valores[4]),  # Teléfono
                str(valores[5])   # Email
            ])
            
        if not clientes_data:
            DarkMessageBox.show_warning(self.root, "Vacío", "No hay clientes para exportar.")
            return
            
        # Ordenar alfabéticamente por Razón Social
        clientes_data.sort(key=lambda x: x[1].lower())
        
        archivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
            initialfile=f"listado_clientes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not archivo:
            return
            
        try:
            from reportlab.lib.pagesizes import letter, landscape
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            
            doc = SimpleDocTemplate(archivo, pagesize=landscape(letter),
                                  rightMargin=30, leftMargin=30,
                                  topMargin=30, bottomMargin=30)
                                  
            elements = []
            styles = getSampleStyleSheet()
            
            style_title = ParagraphStyle(name='TitleStyle', parent=styles['Heading1'], alignment=1, fontSize=16)
            style_subtitle = ParagraphStyle(name='SubTitleStyle', parent=styles['Normal'], alignment=1, fontSize=12)
            
            logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'logo.jpg')
            if os.path.exists(logo_path):
                img = RLImage(logo_path, width=80, height=80)
                elements.append(img)
                elements.append(Spacer(1, 10))
                
            elements.append(Paragraph("COMERCIALIZADORA AÑEZ F.P.", style_title))
            elements.append(Paragraph("RIF: J-164673053", style_subtitle))
            elements.append(Spacer(1, 15))
            
            elements.append(Paragraph("<b>LISTADO DE CLIENTES</b>", style_title))
            elements.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %I:%M %p')}", style_subtitle))
            elements.append(Spacer(1, 20))
            
            table_data = [["Documento", "Razón Social", "Dirección", "Teléfono", "Email"]] + clientes_data
            
            t = Table(table_data, colWidths=[80, 200, 220, 100, 150])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,0), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('TOPPADDING', (0,0), (-1,0), 6),
                ('BOTTOMPADDING', (0,0), (-1,0), 6),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f9f9f9')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ]))
            
            elements.append(t)
            doc.build(elements)
            
            DarkMessageBox.show_info(self.root, "Éxito", f"Listado exportado:\n{archivo}")
            
            try:
                os.startfile(archivo)
            except:
                pass
                
        except Exception as e:
            DarkMessageBox.show_error(self.root, "Error", f"No se pudo exportar a PDF: {e}")
