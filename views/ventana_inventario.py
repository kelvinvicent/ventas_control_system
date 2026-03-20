"""
Ventana de Productos - Diseño Dark Mode

RESPONSABILIDADES:
1. Mostrar lista completa de productos
2. Resaltar productos con stock bajo
3. Buscar productos
4. Ver detalles de un producto
5. CRUD completo de productos

Soporta ejecución embebida (dentro de un Frame) o como Toplevel.
"""

import tkinter as tk
from tkinter import ttk
from views.placeholder import add_placeholder
from database.database_manager import DatabaseManager
from controllers.controlador_productos import ControladorProductos
from views.styles import COLORS, FONTS, ICONS, FONT_FAMILY, configure_styles, create_styled_button, add_focus_ring
from views.dialogos_dark import DarkMessageBox, DarkInputDialog
from views.tooltip import add_tooltip


class VentanaInventario:
    """
    Interfaz para gestionar el inventario de productos
    """
    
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
        self.controlador = ControladorProductos(db_manager)
        from models.venta import Venta
        self.venta_model = Venta(db_manager)
        
        from models.configuracion import Configuracion
        self.config_model = Configuracion(db_manager)
        
        # Solo configurar estilos en la ventana raíz si no es embebido
        if not self._es_embebido:
            configure_styles(self.root)
        self.configurar_ventana()
        self.crear_interfaz()
        self.cargar_productos()
        add_focus_ring(self.entry_busqueda)
        add_placeholder(self.entry_busqueda, "Buscar producto...")
        if not self._es_embebido:
            self.root.bind('<Escape>', lambda e: self.root.destroy())
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        if not self._es_embebido:
            self.root.title("Módulo de Productos - Comercializadora Añez F.P.")
            self.root.geometry("1150x700")
            self.root.minsize(1000, 600)
        self.root.configure(bg=COLORS['bg_dark'])
    
    def crear_interfaz(self):
        """Construye la interfaz del inventario"""
        
        # ===== HEADER =====
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'])
        frame_header.pack(fill=tk.X)
        
        inner = tk.Frame(frame_header, bg=COLORS['bg_header'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        # Título
        tk.Label(
            inner,
            text=f"{ICONS['box']} Productos",
            font=FONTS['title_lg'],
            bg=COLORS['bg_header'],
            fg=COLORS['accent']
        ).pack(side=tk.LEFT)
        
        # Búsqueda
        tk.Label(
            inner,
            text=ICONS['search'],
            font=(FONT_FAMILY, 14),
            bg=COLORS['bg_header'],
            fg=COLORS['text_primary']
        ).pack(side=tk.LEFT, padx=(40, 5))
        
        self.entry_busqueda = tk.Entry(
            inner,
            font=FONTS['body'],
            width=30,
            bg=COLORS['bg_input'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'],
            relief='flat',
            bd=0
        )
        self.entry_busqueda.pack(side=tk.LEFT, padx=5, ipady=6)
        self.entry_busqueda.bind("<Return>", lambda e: self.buscar_producto())
        
        btn_buscar = create_styled_button(
            inner, text="Buscar", command=self.buscar_producto,
            style_type='primary', width=10, height=1
        )
        btn_buscar.pack(side=tk.LEFT, padx=5)
        
        btn_todos = create_styled_button(
            inner, text="Mostrar Todos", command=self.cargar_productos,
            style_type='secondary', width=12, height=1
        )
        btn_todos.pack(side=tk.LEFT, padx=5)
        
        # Contenedor para botones de acción (Alineado a la derecha)
        frame_acciones = tk.Frame(inner, bg=COLORS['bg_header'])
        frame_acciones.pack(side=tk.RIGHT, fill=tk.Y)
        
        # CRUD buttons - Visibles para siempre a administradores, alineados a la derecha
        if self.es_admin:
            btn_nuevo = create_styled_button(
                frame_acciones, text=f"{ICONS['add']} Registrar nuevo producto", command=self.crear_producto,
                style_type='success', width=24, height=1
            )
            btn_nuevo.pack(side=tk.TOP, pady=2, fill=tk.X)
            
            btn_editar = create_styled_button(
                frame_acciones, text=f"{ICONS['edit']} Editar producto", command=self.editar_producto,
                style_type='primary', width=24, height=1
            )
            btn_editar.pack(side=tk.TOP, pady=2, fill=tk.X)
            
            btn_eliminar = create_styled_button(
                frame_acciones, text=f"{ICONS['delete']} Eliminar producto", command=self.eliminar_producto,
                style_type='danger', width=24, height=1
            )
            btn_eliminar.pack(side=tk.TOP, pady=2, fill=tk.X)
        
        # ===== ESTADÍSTICAS (dentro del header, debajo del buscador) =====
        self.label_stats = tk.Label(
            frame_header,
            text="Cargando estadísticas...",
            font=FONTS['body'],
            bg=COLORS['bg_header'],
            fg=COLORS['text_secondary'],
            pady=4
        )
        self.label_stats.pack(fill=tk.X)
        
        # ===== CONTENEDOR DE TABLAS =====
        frame_tablas_contenedor = tk.Frame(self.root, bg=COLORS['bg_dark'])
        frame_tablas_contenedor.pack(fill=tk.BOTH, expand=True, padx=15, pady=(10, 15))
        
        # --- Más Vendidos (Abajo, se crea PRIMERO para que tkinter le reserve espacio) ---
        frame_top = tk.Frame(frame_tablas_contenedor, bg=COLORS['bg_card'], height=180)
        frame_top.pack(side=tk.BOTTOM, fill=tk.X, pady=(8, 0))
        frame_top.pack_propagate(False)
        
        tk.Label(
            frame_top,
            text=f"{ICONS['trophy']} Productos Más Vendidos",
            font=FONTS['title_md'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(10, 5))
        
        frame_tree_top = tk.Frame(frame_top, bg=COLORS['bg_card'])
        frame_tree_top.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.tree_top = ttk.Treeview(
            frame_tree_top,
            columns=("Producto", "Uds", "Ingresos"),
            show="headings",
            style='Modern.Treeview'
        )
        self.tree_top.heading("Producto", text="Producto")
        self.tree_top.heading("Uds", text="Uds Vendidas")
        self.tree_top.heading("Ingresos", text="Ingresos Totales")
        
        self.tree_top.column("Producto", width=400, anchor=tk.W)
        self.tree_top.column("Uds", width=100, anchor=tk.CENTER)
        self.tree_top.column("Ingresos", width=200, anchor=tk.CENTER)
        
        scroll_top = ttk.Scrollbar(frame_tree_top, orient=tk.VERTICAL, command=self.tree_top.yview)
        self.tree_top.configure(yscrollcommand=scroll_top.set)
        
        self.tree_top.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_top.pack(side=tk.RIGHT, fill=tk.Y)
        
        # --- Catálogo (Arriba, se expande para llenar el resto) ---
        frame_tabla = tk.Frame(frame_tablas_contenedor, bg=COLORS['bg_card'])
        frame_tabla.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 8))
        
        # Header de tabla
        tk.Label(
            frame_tabla,
            text=f"{ICONS['box']} Catálogo de Productos",
            font=FONTS['title_md'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(10, 5))
        
        frame_tree = tk.Frame(frame_tabla, bg=COLORS['bg_card'])
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        columnas = ("Código", "Producto", "Existencia", "Stock Mínimo", "Estado")
        self.tree_productos = ttk.Treeview(
            frame_tree,
            columns=columnas,
            show="headings",
            style='Modern.Treeview'
        )
        
        self.tree_productos.heading("Código", text="Código")
        self.tree_productos.heading("Producto", text="Producto")
        self.tree_productos.heading("Existencia", text="Existencia")
        self.tree_productos.heading("Stock Mínimo", text="Stock Mínimo")
        self.tree_productos.heading("Estado", text="Estado")
        
        self.tree_productos.column("Código", width=120, anchor=tk.CENTER)
        self.tree_productos.column("Producto", width=400, anchor=tk.W)
        self.tree_productos.column("Existencia", width=100, anchor=tk.CENTER)
        self.tree_productos.column("Stock Mínimo", width=100, anchor=tk.CENTER)
        self.tree_productos.column("Estado", width=180, anchor=tk.CENTER)
        
        scroll = ttk.Scrollbar(frame_tree, orient=tk.VERTICAL, command=self.tree_productos.yview)
        self.tree_productos.configure(yscrollcommand=scroll.set)
        
        self.tree_productos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ===== FOOTER CON BOTONES =====
        frame_footer = tk.Frame(self.root, bg=COLORS['bg_footer'], height=80)
        frame_footer.pack(fill=tk.X)
        frame_footer.pack_propagate(False)
        
        inner_footer = tk.Frame(frame_footer, bg=COLORS['bg_footer'])
        inner_footer.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Botones de acción
        btn_detalles = create_styled_button(
            inner_footer, text=f"{ICONS['chart']} Detalles", command=self.ver_detalles_producto,
            style_type='info', width=12, height=2
        )
        btn_detalles.pack(side=tk.LEFT, padx=5)
        
        btn_refresh = create_styled_button(
            inner_footer, text=f"{ICONS['refresh']} Actualizar", command=self.cargar_productos,
            style_type='secondary', width=12, height=2
        )
        btn_refresh.pack(side=tk.LEFT, padx=5)
        
        # Separador
        tk.Frame(inner_footer, bg=COLORS['bg_footer'], width=30).pack(side=tk.LEFT)
        
        if self.es_admin:
            btn_stock = create_styled_button(
                inner_footer, text=f"{ICONS['box']} Ajustar Stock", command=self.ajustar_stock,
                style_type='info', width=12, height=2
            )
            btn_stock.pack(side=tk.LEFT, padx=5)
        else:
            # Indicador de modo solo lectura para cajeros
            lbl_solo_lectura = tk.Label(
                inner_footer,
                text="🔒 Modo solo lectura — Contacte al administrador para modificar productos",
                font=FONTS['body'],
                bg=COLORS['bg_footer'],
                fg=COLORS['text_secondary']
            )
            lbl_solo_lectura.pack(side=tk.LEFT, padx=15)
    
    def cargar_productos(self):
        """Carga todos los productos en la tabla"""
        self.tree_productos.delete(*self.tree_productos.get_children())
        productos = self.controlador.obtener_productos_para_tabla()
        
        for prod in productos:
            codigo, nombre, precio_raw, stock_actual, stock_minimo = prod
            precio_texto = self.config_model.formatear_precio_dual(precio_raw)
            
            tags = ()
            estado = "Normal"
            if stock_actual <= stock_minimo:
                tags = ("stock_bajo",)
                estado = "⚠ Quedan pocos (Bajo)"
            if stock_actual == 0:
                tags = ("sin_stock",)
                estado = "❌ Sin existencia"
            
            self.tree_productos.insert("", tk.END, values=(
                codigo, nombre, stock_actual, stock_minimo, estado
            ), tags=tags)
        
        self.tree_productos.tag_configure("stock_bajo", background=COLORS.get('stock_low', '#ffcc80'))
        self.tree_productos.tag_configure("sin_stock", background=COLORS.get('danger', '#e74c3c'), foreground='white')
        self.actualizar_estadisticas()
        self.cargar_top_productos()
    
    def cargar_top_productos(self):
        """Carga los productos más vendidos en su respectiva tabla"""
        self.tree_top.delete(*self.tree_top.get_children())
        try:
            productos_top = self.venta_model.obtener_productos_mas_vendidos(20)
            for prod in productos_top:
                self.tree_top.insert("", tk.END, values=(
                    prod['nombre_producto'],
                    prod['unidades_vendidas'],
                    f"${prod['ingresos_totales']:.2f}"
                ))
        except Exception as e:
            print(f"Error cargando top productos: {e}")
    
    def actualizar_estadisticas(self):
        """Actualiza el panel de estadísticas"""
        reporte = self.controlador.generar_reporte_inventario()
        texto_stats = (
            f"📊 Total de productos: {reporte['total_productos']} | "
            f"⚠️ Stock bajo: {reporte['productos_stock_bajo']} | "
            f"💰 Valor inventario: Bs. {reporte['valor_total_inventario']:,.2f}"
        )
        self.label_stats.config(text=texto_stats)
    
    def buscar_producto(self):
        """Busca productos según el criterio ingresado"""
        criterio = self.entry_busqueda.get().strip()
        
        if not criterio:
            self.cargar_productos()
            return
        
        self.tree_productos.delete(*self.tree_productos.get_children())
        productos_encontrados = self.controlador.buscar_producto_inteligente(criterio)
        
        if not productos_encontrados:
            DarkMessageBox.show_info(self.root, "Sin Resultados", f"No se encontraron productos con '{criterio}'")
            return
        
        for prod in productos_encontrados:
            tags = ()
            estado = "Normal"
            stock_actual = prod['stock_actual']
            stock_minimo = prod['stock_minimo']
            
            if stock_actual <= stock_minimo:
                tags = ("stock_bajo",)
                estado = "⚠ Quedan pocos (Bajo)"
            if stock_actual == 0:
                tags = ("sin_stock",)
                estado = "❌ Sin existencia"
            
            self.tree_productos.insert("", tk.END, values=(
                prod['codigo_producto'],
                prod['nombre_producto'],
                stock_actual,
                stock_minimo,
                estado
            ), tags=tags)
        
        self.tree_productos.tag_configure("stock_bajo", background=COLORS.get('stock_low', '#ffcc80'))
        self.tree_productos.tag_configure("sin_stock", background=COLORS.get('danger', '#e74c3c'), foreground='white')
    
    def mostrar_alertas_stock(self):
        """Muestra solo los productos con stock bajo"""
        alertas = self.controlador.verificar_alertas_stock()
        
        if not alertas:
            DarkMessageBox.show_info(self.root, "✓ Todo en Orden", "No hay productos con stock bajo.")
            return
        
        self.tree_productos.delete(*self.tree_productos.get_children())
        
        for prod in alertas:
            estado = "❌ Sin existencia" if prod['stock_actual'] == 0 else "⚠ Quedan pocos (Bajo)"
            tag = "sin_stock" if prod['stock_actual'] == 0 else "stock_bajo"
            
            self.tree_productos.insert("", tk.END, values=(
                prod['codigo_producto'],
                prod['nombre_producto'],
                prod['stock_actual'],
                prod['stock_minimo'],
                estado
            ), tags=(tag,))
        
        self.tree_productos.tag_configure("stock_bajo", background=COLORS.get('stock_low', '#ffcc80'))
        self.tree_productos.tag_configure("sin_stock", background=COLORS.get('danger', '#e74c3c'), foreground='white')
        
        DarkMessageBox.show_warning(self.root, "⚠️ Alertas", f"{len(alertas)} productos con problema de stock")
    
    def ver_detalles_producto(self):
        """Muestra información detallada de un producto seleccionado"""
        seleccion = self.tree_productos.selection()
        
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Debe seleccionar un producto")
            return
        
        item = self.tree_productos.item(seleccion[0])
        valores = item['values']
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Detalles del Producto")
        dialog.geometry("450x350")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.transient(self.root)
        
        frame = tk.Frame(dialog, bg=COLORS['bg_card'], padx=30, pady=30)
        frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        detalles = [
            ("Código:", valores[0]),
            ("Nombre:", valores[1]),
            ("Precio:", valores[2]),
            ("Stock Actual:", valores[3]),
            ("Stock Mínimo:", valores[4])
        ]
        
        for i, (etiqueta, valor) in enumerate(detalles):
            tk.Label(
                frame, text=etiqueta, font=FONTS['body_bold'],
                bg=COLORS['bg_card'], fg=COLORS['text_secondary']
            ).grid(row=i, column=0, sticky=tk.W, pady=8)
            
            tk.Label(
                frame, text=valor, font=FONTS['body'],
                bg=COLORS['bg_card'], fg=COLORS['text_primary']
            ).grid(row=i, column=1, sticky=tk.W, padx=20, pady=8)
        
        btn_cerrar = create_styled_button(
            frame, text="Cerrar", command=dialog.destroy,
            style_type='secondary', width=15, height=1
        )
        btn_cerrar.grid(row=len(detalles), column=0, columnspan=2, pady=25)
    
    # ===== MÉTODOS CRUD =====
    
    def crear_producto(self):
        """Abre diálogo para crear un nuevo producto"""
        from models.producto import Producto
        producto_model = Producto(self.db)
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"{ICONS['add']} Nuevo Producto")
        dialog.geometry("500x450")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        frame = tk.Frame(dialog, bg=COLORS['bg_card'], padx=40, pady=30)
        frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        tk.Label(
            frame, text=f"{ICONS['add']} Crear Nuevo Producto",
            font=FONTS['title_md'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).grid(row=0, column=0, columnspan=2, pady=(0, 25))
        
        campos = [
            ("Código:", "codigo"),
            ("Nombre:", "nombre"),
            ("Precio ($):", "precio"),
            ("Stock Inicial:", "stock"),
            ("Stock Mínimo:", "stock_minimo")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(campos):
            tk.Label(
                frame, text=label, font=FONTS['body'],
                bg=COLORS['bg_card'], fg=COLORS['text_primary']
            ).grid(row=i+1, column=0, sticky=tk.W, pady=10)
            
            entry = tk.Entry(
                frame, font=FONTS['body'], width=25,
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                insertbackground=COLORS['text_primary'], relief='flat'
            )
            entry.grid(row=i+1, column=1, pady=10, padx=15, ipady=5)
            entries[key] = entry
        
        def guardar():
            try:
                codigo = entries["codigo"].get().strip()
                nombre = entries["nombre"].get().strip()
                precio = float(entries["precio"].get().strip())
                stock = int(entries["stock"].get().strip())
                stock_minimo = int(entries["stock_minimo"].get().strip())
                
                if not codigo or not nombre:
                    DarkMessageBox.show_error(dialog, "Error", "Código y nombre son obligatorios")
                    return
                
                if precio <= 0:
                    DarkMessageBox.show_error(dialog, "Error", "El precio debe ser mayor a 0")
                    return
                
                exito = producto_model.crear_producto(codigo, nombre, "", precio, stock, stock_minimo)
                
                if exito:
                    DarkMessageBox.show_info(dialog, "Éxito", f"Producto '{nombre}' creado")
                    dialog.destroy()
                    self.cargar_productos()
                else:
                    DarkMessageBox.show_error(dialog, "Error", "No se pudo crear el producto")
            except ValueError:
                DarkMessageBox.show_error(dialog, "Error", "Verifique los valores numéricos")
        
        btn_guardar = create_styled_button(
            frame, text=f"{ICONS['save']} Guardar Producto", command=guardar,
            style_type='success', height=2
        )
        btn_guardar.grid(row=len(campos)+1, column=0, columnspan=2, pady=25, sticky='ew')
    
    def editar_producto(self):
        """Abre diálogo para editar el producto seleccionado"""
        seleccion = self.tree_productos.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione un producto")
            return
        
        from models.producto import Producto
        producto_model = Producto(self.db)
        
        item = self.tree_productos.item(seleccion[0])
        valores = item['values']
        codigo_actual = valores[0]
        
        producto = producto_model.buscar_por_codigo(codigo_actual)
        if not producto:
            DarkMessageBox.show_error(self.root, "Error", "No se encontró el producto")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"{ICONS['edit']} Editar Producto")
        dialog.geometry("500x400")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        frame = tk.Frame(dialog, bg=COLORS['bg_card'], padx=40, pady=30)
        frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        tk.Label(
            frame, text=f"{ICONS['edit']} Editar: {producto['nombre_producto'][:30]}",
            font=FONTS['title_md'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).grid(row=0, column=0, columnspan=2, pady=(0, 25))
        
        campos = [
            ("Nombre:", "nombre", producto['nombre_producto']),
            ("Precio ($):", "precio", str(producto['precio_unitario'])),
            ("Existencia:", "stock", str(producto['stock_actual'])),
            ("Stock Mínimo:", "stock_minimo", str(producto['stock_minimo']))
        ]
        
        entries = {}
        for i, (label, key, valor) in enumerate(campos):
            tk.Label(
                frame, text=label, font=FONTS['body'],
                bg=COLORS['bg_card'], fg=COLORS['text_primary']
            ).grid(row=i+1, column=0, sticky=tk.W, pady=10)
            
            entry = tk.Entry(
                frame, font=FONTS['body'], width=25,
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                insertbackground=COLORS['text_primary'], relief='flat'
            )
            entry.insert(0, valor)
            entry.grid(row=i+1, column=1, pady=10, padx=15, ipady=5)
            entries[key] = entry
        
        def guardar():
            try:
                nombre = entries["nombre"].get().strip()
                precio = float(entries["precio"].get().strip())
                stock = int(entries["stock"].get().strip())
                stock_minimo = int(entries["stock_minimo"].get().strip())
                
                if not nombre:
                    DarkMessageBox.show_error(dialog, "Error", "El nombre es obligatorio")
                    return
                
                producto_model.actualizar_precio(producto['id_producto'], precio)
                
                sql = """
                    UPDATE productos SET nombre_producto = ?, stock_actual = ?, stock_minimo = ?
                    WHERE id_producto = ?
                """
                self.db.ejecutar_transaccion(sql, (nombre, stock, stock_minimo, producto['id_producto']))
                
                DarkMessageBox.show_info(dialog, "Éxito", "Producto actualizado")
                dialog.destroy()
                self.cargar_productos()
            except ValueError:
                DarkMessageBox.show_error(dialog, "Error", "Verifique los valores numéricos")
        
        btn_guardar = create_styled_button(
            frame, text=f"{ICONS['save']} Guardar Cambios", command=guardar,
            style_type='primary', height=2
        )
        btn_guardar.grid(row=len(campos)+1, column=0, columnspan=2, pady=25, sticky='ew')
    
    def ajustar_stock(self):
        """Ajusta el stock del producto seleccionado"""
        seleccion = self.tree_productos.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione un producto")
            return
        
        item = self.tree_productos.item(seleccion[0])
        valores = item['values']
        codigo = valores[0]
        nombre = valores[1]
        stock_actual = valores[3]
        
        nuevo_stock = DarkInputDialog.ask_integer(
            self.root,
            "Ajustar Stock",
            f"Producto: {nombre}\nStock actual: {stock_actual}\n\nNuevo stock:",
            minvalue=0
        )
        
        if nuevo_stock is not None:
            from models.producto import Producto
            producto_model = Producto(self.db)
            producto = producto_model.buscar_por_codigo(codigo)
            
            if producto:
                diferencia = nuevo_stock - producto['stock_actual']
                razon = "Ajuste manual de inventario"
                
                if self.controlador.ajustar_stock_con_razon(
                    producto['id_producto'], diferencia, razon
                ):
                    DarkMessageBox.show_info(self.root, "Éxito", f"Stock ajustado a {nuevo_stock}")
                    self.cargar_productos()
                else:
                    DarkMessageBox.show_error(self.root, "Error", "No se pudo ajustar el stock")
    
    def eliminar_producto(self):
        """Elimina (desactiva) el producto seleccionado"""
        seleccion = self.tree_productos.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione un producto")
            return
        
        item = self.tree_productos.item(seleccion[0])
        valores = item['values']
        codigo = valores[0]
        nombre = valores[1]
        
        if not DarkMessageBox.ask_yes_no(
            self.root, "Confirmar Eliminación",
            f"¿Eliminar el producto?\n\nCódigo: {codigo}\nNombre: {nombre}"
        ):
            return
        
        from models.producto import Producto
        producto_model = Producto(self.db)
        producto = producto_model.buscar_por_codigo(codigo)
        
        if producto:
            sql = "UPDATE productos SET activo = 0 WHERE id_producto = ?"
            if self.db.ejecutar_transaccion(sql, (producto['id_producto'],)):
                DarkMessageBox.show_info(self.root, "Éxito", f"Producto '{nombre}' eliminado")
                self.cargar_productos()
            else:
                DarkMessageBox.show_error(self.root, "Error", "No se pudo eliminar el producto")