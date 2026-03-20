"""
Ventana de Ventas - Rediseño Moderno v2.1

RESPONSABILIDADES:
1. Mostrar catálogo de productos disponibles
2. Permitir búsqueda de productos
3. Agregar productos al carrito
4. Validar stock antes de agregar
5. Calcular totales automáticamente
6. Procesar venta completa
7. Facturación fiscal con IVA (Venezuela)

MEJORAS v2.1:
- Footer creado PRIMERO para garantizar visibilidad
- Auto-registro de clientes nuevos
- Sin notificaciones flotantes al agregar productos
"""

import tkinter as tk
from tkinter import ttk
from database.database_manager import DatabaseManager
from controllers.controlador_ventas import ControladorVentas
from models.producto import Producto
from models.cliente import Cliente
from views.styles import (
    COLORS, FONTS, DIMENSIONS, ICONS, FONT_FAMILY,
    configure_styles, create_styled_button, add_focus_ring, disable_button_during
)
from views.dialogos_dark import DarkMessageBox, DarkInputDialog
from views.placeholder import add_placeholder
from views.tooltip import add_tooltip
from views.autocomplete_entry import AutocompleteEntry

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


class VentanaVentas:
    """
    Interfaz completa para el proceso de venta
    
    ESTA ES LA VENTANA MÁS IMPORTANTE DEL SISTEMA
    """
    
    def __init__(self, root, db_manager: DatabaseManager, id_usuario: int):
        """
        Constructor
        
        Args:
            root: tk.Toplevel, tk.Tk, o tk.Frame (para modo embebido)
            db_manager: Gestor de base de datos
            id_usuario: ID del usuario que registra la venta
        """
        self.root = root
        self.db = db_manager
        self.id_usuario = id_usuario
        self._es_embebido = not isinstance(root, (tk.Tk, tk.Toplevel))
        
        # Controlador y modelos
        self.controlador = ControladorVentas(db_manager)
        self.producto_model = Producto(db_manager)
        self.cliente_model = Cliente(db_manager)
        
        # Modelo de configuración para tasa del dólar
        from models.configuracion import Configuracion
        self.config_model = Configuracion(db_manager)
        
        # Carrito de compra (lista de diccionarios)
        self.carrito = []
        
        # Datos de facturación
        self.cliente_seleccionado = None
        self.metodo_pago = tk.StringVar(value="Efectivo")
        self.generar_factura = tk.BooleanVar(value=True)
        
        # Configurar estilos
        if not self._es_embebido:
            configure_styles(self.root)
        
        self.configurar_ventana()
        self.crear_interfaz()
        self.configurar_atajos_teclado()
        self._aplicar_focus_rings()
    
    def configurar_atajos_teclado(self):
        """Configura atajos de teclado para operaciones rápidas"""
        self.root.bind('<F2>', lambda e: self._enfocar_busqueda())
        self.root.bind('<F4>', lambda e: self.confirmar_venta())
        self.root.bind('<Delete>', lambda e: self.eliminar_de_carrito())
        self.root.bind('<Escape>', lambda e: self.vaciar_carrito())
        self.root.bind('<plus>', lambda e: self._ajustar_cantidad_carrito(1))
        self.root.bind('<minus>', lambda e: self._ajustar_cantidad_carrito(-1))
    
    def _enfocar_busqueda(self):
        """Enfoca el campo de búsqueda y selecciona todo el texto"""
        self.entry_rapida.focus_set()
        self.entry_rapida.select_range(0, 'end')
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        if not self._es_embebido:
            self.root.title("Módulo de Ventas - Comercializadora Añez F.P.")
            self.root.geometry("1280x800")
            self.root.minsize(1024, 700)
        self.root.configure(bg=COLORS['bg_dark'])
    
    def crear_interfaz(self):
        """
        Construye la interfaz completa con layout moderno
        
        IMPORTANTE: El footer se crea PRIMERO con side=BOTTOM
        para que siempre permanezca visible
        """
        
        # ===== 1. FOOTER FIJO (se crea PRIMERO, va al fondo) =====
        self.crear_footer()
        
        # ===== 2. HEADER - BÚSQUEDA (altura fija, va arriba) =====
        self.crear_header()
        
        # ===== 3. CONTENIDO PRINCIPAL (expande para llenar) =====
        self.crear_contenido_principal()
    
    def crear_footer(self):
        """Crea el footer fijo con totales y botón confirmar"""
        # Frame principal del footer - SE CREA PRIMERO CON side=BOTTOM
        frame_footer = tk.Frame(
            self.root,
            bg=COLORS['bg_footer'],
            height=100
        )
        frame_footer.pack(side=tk.BOTTOM, fill=tk.X)
        frame_footer.pack_propagate(False)
        
        # Contenedor interno
        inner = tk.Frame(frame_footer, bg=COLORS['bg_footer'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # ===== LADO IZQUIERDO: DESGLOSE =====
        frame_desglose = tk.Frame(inner, bg=COLORS['bg_footer'])
        frame_desglose.pack(side=tk.LEFT)
        
        self.label_subtotal = tk.Label(
            frame_desglose,
            text="Subtotal: $0.00",
            font=FONTS['small'],
            bg=COLORS['bg_footer'],
            fg=COLORS['text_secondary']
        )
        self.label_subtotal.pack(anchor='w')
        
        self.label_iva = tk.Label(
            frame_desglose,
            text="IVA (16%): $0.00",
            font=FONTS['small'],
            bg=COLORS['bg_footer'],
            fg=COLORS['text_secondary']
        )
        self.label_iva.pack(anchor='w')
        
        self.label_total_usd = tk.Label(
            frame_desglose,
            text="Bs: Bs.0.00",
            font=FONTS['small_bold'],
            bg=COLORS['bg_footer'],
            fg=COLORS['usd_price']
        )
        self.label_total_usd.pack(anchor='w')
        
        # ===== CENTRO: TOTAL GRANDE =====
        frame_total = tk.Frame(inner, bg=COLORS['bg_footer'])
        frame_total.pack(side=tk.LEFT, expand=True, padx=40)
        
        self.label_total = tk.Label(
            frame_total,
            text="TOTAL: $0.00",
            font=FONTS['price_large'],
            bg=COLORS['bg_footer'],
            fg=COLORS['total_price']
        )
        self.label_total.pack()
        
        # ===== LADO DERECHO: BOTONES =====
        frame_botones = tk.Frame(inner, bg=COLORS['bg_footer'])
        frame_botones.pack(side=tk.RIGHT)
        

        
        # Botón Vaciar
        btn_vaciar = create_styled_button(
            frame_botones,
            text=f"{ICONS['clean']} Vaciar",
            command=self.vaciar_carrito,
            style_type='secondary',
            width=10,
            height=2
        )
        btn_vaciar.pack(side=tk.LEFT, padx=5)
        
        # Botón CONFIRMAR (el más grande y visible)
        self.btn_confirmar = create_styled_button(
            frame_botones,
            text=f"{ICONS['confirm']}  CONFIRMAR VENTA (F4)",
            command=self.confirmar_venta,
            style_type='success',
            width=22,
            height=2
        )
        self.btn_confirmar.pack(side=tk.LEFT, padx=5)
    
    def crear_header(self):
        """Crea la barra superior con entrada rápida de productos"""
        self.frame_header = tk.Frame(
            self.root,
            bg=COLORS['bg_header'],
            height=DIMENSIONS['header_height']
        )
        self.frame_header.pack(side=tk.TOP, fill=tk.X)
        self.frame_header.pack_propagate(False)
        
        inner = tk.Frame(self.frame_header, bg=COLORS['bg_header'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Label(
            inner,
            text=f"{ICONS['search']} Venta Rápida:",
            font=FONTS['body_bold'],
            bg=COLORS['bg_header'],
            fg=COLORS['text_primary']
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # ===== BARRA RÁPIDA CON AUTOCOMPLETADO =====
        self.entry_rapida = AutocompleteEntry(
            inner,
            fetch_suggestions=self._obtener_sugerencias,
            on_submit=self.agregar_rapido,
            bg=COLORS['bg_header'],
            width=45
        )
        self.entry_rapida.pack(side=tk.LEFT, padx=10)
        
        # Label de feedback rápido
        self.label_feedback = tk.Label(
            inner,
            text="",
            font=FONTS['small_bold'],
            bg=COLORS['bg_header'],
            fg=COLORS['success']
        )
        self.label_feedback.pack(side=tk.LEFT, padx=10)
        
        # Foco automático en la barra rápida
        self.root.after(100, self.entry_rapida.focus_set)
    
    def crear_contenido_principal(self):
        """Crea el área principal — solo carrito (búsqueda rápida reemplaza panel de productos)"""
        frame_contenido = tk.Frame(self.root, bg=COLORS['bg_dark'])
        frame_contenido.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        self.crear_panel_carrito(frame_contenido)
    

    
    def crear_panel_carrito(self, parent):
        """Crea el panel con carrito y facturación (ancho completo)"""
        frame_derecho = tk.Frame(parent, bg=COLORS['bg_dark'])
        frame_derecho.pack(fill=tk.BOTH, expand=True)
        
        frame_derecho.grid_rowconfigure(0, weight=3)
        frame_derecho.grid_rowconfigure(1, weight=0)
        frame_derecho.grid_columnconfigure(0, weight=1)
        
        # ===== CARRITO =====
        frame_carrito = tk.Frame(frame_derecho, bg=COLORS['bg_card'])
        frame_carrito.grid(row=0, column=0, sticky='nsew', pady=(0, 8))
        
        header_carrito = tk.Frame(frame_carrito, bg=COLORS['bg_card'])
        header_carrito.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        tk.Label(
            header_carrito,
            text=f"{ICONS['cart']} Carrito de Venta",
            font=FONTS['title_md'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent']
        ).pack(side=tk.LEFT)
        
        # Label de items count
        self.label_items_count = tk.Label(
            header_carrito,
            text="(0 items)",
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_muted']
        )
        self.label_items_count.pack(side=tk.LEFT, padx=10)
        
        btn_eliminar = create_styled_button(
            header_carrito,
            text=f"{ICONS['delete']} Eliminar",
            command=self.eliminar_de_carrito,
            style_type='danger',
            width=9,
            height=1
        )
        btn_eliminar.pack(side=tk.RIGHT, padx=5)
        
        frame_tree_carrito = tk.Frame(frame_carrito, bg=COLORS['bg_card'])
        frame_tree_carrito.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        columnas_carrito = ("Producto", "Cant.", "P.Unit.", "Subtotal")
        self.tree_carrito = ttk.Treeview(
            frame_tree_carrito,
            columns=columnas_carrito,
            show="headings",
            style='Modern.Treeview'
        )
        
        for col in columnas_carrito:
            self.tree_carrito.heading(col, text=col)
        
        self.tree_carrito.column("Producto", width=150, anchor=tk.W)
        self.tree_carrito.column("Cant.", width=50, anchor=tk.CENTER)
        self.tree_carrito.column("P.Unit.", width=80, anchor=tk.CENTER)
        self.tree_carrito.column("Subtotal", width=90, anchor=tk.CENTER)
        
        scroll_carrito = ttk.Scrollbar(
            frame_tree_carrito,
            orient=tk.VERTICAL,
            command=self.tree_carrito.yview,
            style='Modern.Vertical.TScrollbar'
        )
        self.tree_carrito.configure(yscrollcommand=scroll_carrito.set)
        
        self.tree_carrito.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_carrito.pack(side=tk.RIGHT, fill=tk.Y)
        
        frame_facturacion = tk.Frame(frame_derecho, bg=COLORS['bg_card'])
        frame_facturacion.grid(row=1, column=0, sticky='sew')
        
        header_fact = tk.Frame(frame_facturacion, bg=COLORS['bg_card'])
        header_fact.pack(fill=tk.X, padx=15, pady=(8, 4))
        
        tk.Label(
            header_fact,
            text=f"{ICONS['pdf']} Datos de Facturación",
            font=FONTS['body_bold'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent']
        ).pack(side=tk.LEFT)
        
        # Atajos de teclado movidos aquí
        atajos_frame = tk.Frame(header_fact, bg=COLORS['bg_card'])
        atajos_frame.pack(side=tk.RIGHT)
        
        tk.Label(
            atajos_frame,
            text="[→] Completar  |  [Enter] Agregar  |  [F4] Confirmar  |  [+ / -] Cantidad",
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_muted'],
            justify=tk.RIGHT
        ).pack(side=tk.RIGHT)
        
        frame_cliente = tk.Frame(frame_facturacion, bg=COLORS['bg_card'])
        frame_cliente.pack(fill=tk.X, padx=15, pady=2)
        
        tk.Label(
            frame_cliente,
            text="RIF/CI:",
            font=FONTS['small_bold'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_secondary']
        ).pack(side=tk.LEFT)
        
        self.entry_rif = tk.Entry(
            frame_cliente,
            font=FONTS['body'],
            width=15,
            bg=COLORS['bg_input'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'],
            relief='flat'
        )
        self.entry_rif.pack(side=tk.LEFT, padx=5, ipady=4)
        self.entry_rif.bind("<Return>", lambda e: self.buscar_o_crear_cliente())
        add_placeholder(self.entry_rif, "V-12345678")
        
        tk.Label(
            frame_cliente,
            text="Nombre:",
            font=FONTS['small_bold'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_secondary']
        ).pack(side=tk.LEFT, padx=(10, 0))
        
        self.entry_nombre_cliente = tk.Entry(
            frame_cliente,
            font=FONTS['body'],
            width=20,
            bg=COLORS['bg_input'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'],
            relief='flat'
        )
        self.entry_nombre_cliente.pack(side=tk.LEFT, padx=5, ipady=4)
        
        btn_buscar_cliente = create_styled_button(
            frame_cliente,
            text=ICONS['search'],
            command=self.buscar_o_crear_cliente,
            style_type='secondary',
            width=3,
            height=1
        )
        btn_buscar_cliente.pack(side=tk.LEFT, padx=2)
        
        btn_limpiar_cliente = create_styled_button(
            frame_cliente,
            text="✗",
            command=self.limpiar_cliente,
            style_type='secondary',
            width=3,
            height=1
        )
        btn_limpiar_cliente.pack(side=tk.LEFT, padx=2)
        
        self.label_cliente = tk.Label(
            frame_facturacion,
            text=f"{ICONS['tip']} Ingrese RIF y nombre para registrar cliente automáticamente",
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_muted'],
            anchor='w'
        )
        self.label_cliente.pack(fill=tk.X, padx=15, pady=0)
        
        frame_pago = tk.Frame(frame_facturacion, bg=COLORS['bg_card'])
        frame_pago.pack(fill=tk.X, padx=15, pady=2)
        
        tk.Label(
            frame_pago,
            text="Pago:",
            font=FONTS['small_bold'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_secondary']
        ).pack(side=tk.LEFT)
        
        metodos = ["Efectivo", "Pago Móvil", "Divisas", "Punto", "Transferencia", "Zelle"]
        for metodo in metodos:
            rb = tk.Radiobutton(
                frame_pago,
                text=metodo,
                variable=self.metodo_pago,
                value=metodo,
                bg=COLORS['bg_card'],
                fg=COLORS['text_primary'],
                selectcolor=COLORS['bg_input'],
                activebackground=COLORS['bg_card'],
                activeforeground=COLORS['accent'],
                font=FONTS['small']
            )
            rb.pack(side=tk.LEFT, padx=2)
        
        self.chk_factura = tk.Checkbutton(
            frame_pago,
            text="Generar Factura",
            variable=self.generar_factura,
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            selectcolor=COLORS['bg_input'],
            activebackground=COLORS['bg_card'],
            font=FONTS['small']
        )
        self.chk_factura.pack(side=tk.LEFT, padx=(15, 0))
    
    # ===== MÉTODOS DE FUNCIONALIDAD =====
    
    def _obtener_sugerencias(self, texto):
        """
        Busca productos que coincidan con el texto (para el autocompletado).
        Busca por código exacto primero, luego por nombre parcial.
        """
        resultados = []
        
        # Buscar por código exacto
        producto = self.producto_model.buscar_por_codigo(texto)
        if producto:
            resultados.append(producto)
            return resultados
        
        # Buscar por nombre parcial
        productos = self.producto_model.buscar_por_nombre(texto)
        if productos:
            resultados.extend(productos)
        
        return resultados
    
    def agregar_rapido(self, producto, cantidad):
        """
        Agrega un producto al carrito de forma rápida (sin popup).
        Llamado desde el AutocompleteEntry al presionar Enter.
        
        Args:
            producto: dict con datos del producto
            cantidad: int cantidad a agregar
        """
        if not producto:
            return
        
        # Validar stock
        if not self.producto_model.validar_stock(producto['id_producto'], cantidad):
            self._flash_feedback(
                f"✗ Stock insuficiente: solo {producto['stock_actual']} disponibles",
                error=True
            )
            return
        
        subtotal = producto['precio_unitario'] * cantidad
        
        item_carrito = {
            'id_producto': producto['id_producto'],
            'codigo_producto': producto['codigo_producto'],
            'nombre_producto': producto['nombre_producto'],
            'cantidad': cantidad,
            'precio_unitario': producto['precio_unitario'],
            'subtotal': subtotal
        }
        
        self.carrito.append(item_carrito)
        
        nombre_corto = producto['nombre_producto'][:22] + "..." if len(producto['nombre_producto']) > 22 else producto['nombre_producto']
        
        self.tree_carrito.insert("", tk.END, values=(
            nombre_corto,
            cantidad,
            f"${producto['precio_unitario']:.2f}",
            f"${subtotal:.2f}"
        ))
        
        # Seleccionar el último item agregado
        items = self.tree_carrito.get_children()
        if items:
            self.tree_carrito.selection_set(items[-1])
            self.tree_carrito.see(items[-1])
        
        self.actualizar_total()
        
        # Feedback visual y auditivo
        self._flash_feedback(
            f"✓ {nombre_corto} x{cantidad} agregado",
            error=False
        )
        
        # Beep de confirmación
        if HAS_WINSOUND:
            try:
                winsound.Beep(1000, 80)
            except Exception:
                pass
    
    def _flash_feedback(self, mensaje, error=False):
        """
        Muestra un mensaje de feedback temporal en el header.
        Flash verde para éxito, rojo para error.
        """
        color = COLORS['danger'] if error else COLORS['success']
        self.label_feedback.config(text=mensaje, fg=color)
        
        # Flash en el header
        flash_color = '#450a0a' if error else '#064e3b' # Tonos semánticos superoscuros
        original_bg = COLORS['bg_header']
        self.frame_header.config(bg=flash_color)
        self.frame_header.after(200, lambda: self.frame_header.config(bg=original_bg))
        
        # Limpiar mensaje después de 3 segundos
        self.label_feedback.after(3000, lambda: self.label_feedback.config(text=""))
        
        # Beep de error
        if error and HAS_WINSOUND:
            try:
                winsound.Beep(400, 200)
            except Exception:
                pass
    
    def _ajustar_cantidad_carrito(self, delta):
        """
        Ajusta la cantidad del item seleccionado en el carrito.
        
        Args:
            delta: +1 o -1
        """
        seleccion = self.tree_carrito.selection()
        if not seleccion:
            return
        
        indice = self.tree_carrito.index(seleccion[0])
        item = self.carrito[indice]
        nueva_cantidad = item['cantidad'] + delta
        
        if nueva_cantidad <= 0:
            # Eliminar del carrito
            self.carrito.pop(indice)
            self.tree_carrito.delete(seleccion[0])
            self.actualizar_total()
            return
        
        # Validar stock si estamos incrementando
        if delta > 0:
            if not self.producto_model.validar_stock(item['id_producto'], nueva_cantidad):
                self._flash_feedback("✗ Stock máximo alcanzado", error=True)
                return
        
        # Actualizar
        item['cantidad'] = nueva_cantidad
        item['subtotal'] = item['precio_unitario'] * nueva_cantidad
        
        nombre_corto = item['nombre_producto'][:22] + "..." if len(item['nombre_producto']) > 22 else item['nombre_producto']
        
        self.tree_carrito.item(seleccion[0], values=(
            nombre_corto,
            nueva_cantidad,
            f"${item['precio_unitario']:.2f}",
            f"${item['subtotal']:.2f}"
        ))
        
        self.actualizar_total()
    
    def eliminar_de_carrito(self):
        """Elimina el producto seleccionado del carrito"""
        seleccion = self.tree_carrito.selection()
        
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Debe seleccionar un item del carrito")
            return
        
        indice = self.tree_carrito.index(seleccion[0])
        self.carrito.pop(indice)
        self.tree_carrito.delete(seleccion[0])
        self.actualizar_total()
    
    def vaciar_carrito(self):
        """Vacía completamente el carrito"""
        if not self.carrito:
            return  # No mostrar mensaje si ya está vacío
        
        respuesta = DarkMessageBox.ask_yes_no(
            self.root, "Confirmar",
            "¿Está seguro que desea vaciar el carrito?"
        )
        
        if respuesta:
            self.carrito = []
            self.tree_carrito.delete(*self.tree_carrito.get_children())
            self.actualizar_total()
    
    def actualizar_total(self):
        """Recalcula y actualiza el total de la venta con desglose de IVA"""
        subtotal = sum(item['subtotal'] for item in self.carrito)
        monto_iva, total_con_iva = self.config_model.calcular_iva(subtotal)
        
        tasa = self.config_model.obtener_tasa_dolar()
        total_bs = round(total_con_iva * tasa, 2) if tasa > 0 else 0
        
        self.label_subtotal.config(text=f"Subtotal: ${subtotal:.2f}")
        self.label_iva.config(text=f"IVA (16%): ${monto_iva:.2f}")
        self.label_total_usd.config(text=f"Bs: Bs.{total_bs:.2f} (Tasa: {tasa:.2f})")
        self.label_total.config(text=f"TOTAL: ${total_con_iva:.2f}")
        
        # Actualizar contador de items
        num_items = len(self.carrito)
        self.label_items_count.config(text=f"({num_items} items)")
    
    def buscar_o_crear_cliente(self):
        """
        Busca un cliente por RIF/CI.
        Si no existe y hay nombre, lo crea automáticamente.
        """
        documento = self.entry_rif.get().strip().upper()
        nombre = self.entry_nombre_cliente.get().strip()
        
        if not documento:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Ingrese un RIF o Cédula")
            return
        
        # Buscar cliente existente
        cliente = self.cliente_model.buscar_por_documento(documento)
        
        if cliente:
            # Cliente encontrado
            self.cliente_seleccionado = {
                'id_cliente': cliente['id_cliente'],
                'rif_ci': cliente['documento_id'],
                'razon_social': cliente['razon_social'],
                'direccion_fiscal': cliente.get('direccion', '') or ''
            }
            self.label_cliente.config(
                text=f"✓ {cliente['razon_social']} ({cliente['documento_id']})",
                fg=COLORS['accent']
            )
            # Llenar el campo de nombre
            self.entry_nombre_cliente.delete(0, tk.END)
            self.entry_nombre_cliente.insert(0, cliente['razon_social'])
        else:
            # Cliente no existe - crear automáticamente si hay nombre
            if nombre:
                # Determinar tipo de documento
                tipo_doc = 'RIF' if '-' in documento and len(documento) > 10 else 'CI'
                
                exito, resultado = self.cliente_model.crear(
                    razon_social=nombre,
                    documento_id=documento,
                    tipo_documento=tipo_doc
                )
                
                if exito:
                    # Obtener el cliente recién creado
                    cliente = self.cliente_model.buscar_por_documento(documento)
                    if cliente:
                        self.cliente_seleccionado = {
                            'id_cliente': cliente['id_cliente'],
                            'rif_ci': cliente['documento_id'],
                            'razon_social': cliente['razon_social'],
                            'direccion_fiscal': ''
                        }
                        self.label_cliente.config(
                            text=f"✓ NUEVO: {nombre} ({documento})",
                            fg=COLORS['success']
                        )
                else:
                    self.label_cliente.config(
                        text=f"{ICONS['warning']} Error: {resultado}",
                        fg=COLORS['danger']
                    )
            else:
                self.label_cliente.config(
                    text=f"{ICONS['warning']} Cliente no encontrado. Ingrese nombre para registrar.",
                    fg=COLORS['warning']
                )
    
    def limpiar_cliente(self):
        """Limpia la selección de cliente"""
        self.cliente_seleccionado = None
        self.entry_rif.delete(0, tk.END)
        self.entry_nombre_cliente.delete(0, tk.END)
        self.label_cliente.config(
            text=f"{ICONS['tip']} Ingrese RIF y nombre para registrar cliente automáticamente",
            fg=COLORS['text_muted']
        )
    
    def _aplicar_focus_rings(self):
        """Aplica focus rings visibles a los widgets interactivos"""
        add_focus_ring(self.entry_rapida)
        add_focus_ring(self.entry_rif)
        add_focus_ring(self.entry_nombre_cliente)
    
    def confirmar_venta(self):
        """Procesa la venta completa con IVA y datos fiscales"""
        if not self.carrito:
            DarkMessageBox.show_warning(self.root, "Carrito Vacío", "Debe agregar productos al carrito")
            return
        
        subtotal = sum(item['subtotal'] for item in self.carrito)
        monto_iva, total_con_iva = self.config_model.calcular_iva(subtotal)
        tasa = self.config_model.obtener_tasa_dolar()
        total_usd = round(total_con_iva / tasa, 2) if tasa > 0 else 0
        
        cliente_texto = "Consumidor Final"
        if self.cliente_seleccionado:
            cliente_texto = f"{self.cliente_seleccionado['razon_social']} ({self.cliente_seleccionado['rif_ci']})"
        
        mensaje_confirmacion = (
            f"RESUMEN DE VENTA\n\n"
            f"Cliente: {cliente_texto}\n"
            f"Método de Pago: {self.metodo_pago.get()}\n"
            f"{'Generar Factura: Sí' if self.generar_factura.get() else 'Sin factura'}\n\n"
            f"Subtotal: Bs. {subtotal:.2f}\n"
            f"IVA (16%): Bs. {monto_iva:.2f}\n"
            f"━━━━━━━━━━━━━━━━━━━\n"
            f"TOTAL: Bs. {total_con_iva:.2f} (${total_usd:.2f})\n\n"
            f"¿Confirmar venta?"
        )
        
        respuesta = DarkMessageBox.ask_yes_no(self.root, "Confirmar Venta Fiscal", mensaje_confirmacion)
        
        if not respuesta:
            return
        
        # Deshabilitar botón durante la operación para prevenir doble-click
        def _procesar():
            nonlocal exito, mensaje, id_venta
            exito, mensaje, id_venta = self.controlador.procesar_venta_fiscal(
                items_carrito=self.carrito,
                id_usuario=self.id_usuario,
                datos_cliente=self.cliente_seleccionado,
                tipo_pago=self.metodo_pago.get(),
                generar_factura=self.generar_factura.get()
            )
        
        exito, mensaje, id_venta = None, None, None
        disable_button_during(self.btn_confirmar, _procesar)
        
        if exito:
            self.ultima_venta_id = id_venta
            DarkMessageBox.show_info(self.root, "Venta Exitosa", mensaje)
            

            
            # Limpiar todo
            self.carrito = []
            self.tree_carrito.delete(*self.tree_carrito.get_children())
            self.limpiar_cliente()
            self.actualizar_total()
            self.cargar_productos()
            self.entry_rapida.limpiar()
            self.entry_rapida.focus_set()
        else:
            DarkMessageBox.show_error(self.root, "Error en Venta", mensaje)
    