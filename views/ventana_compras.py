"""
Ventana de Compras

Gestiona las compras a proveedores y reposición de inventario.
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from database.database_manager import DatabaseManager
from controllers.controlador_compras import ControladorCompras
from models.producto import Producto
from views.styles import (
    COLORS, FONTS, ICONS, FONT_FAMILY,
    configure_styles, create_styled_button
)
from views.dialogos_dark import DarkMessageBox, DarkInputDialog
from views.autocomplete_entry import AutocompleteEntry

class VentanaCompras:
    def __init__(self, root, db_manager: DatabaseManager, usuario: dict):
        self.root = root
        self.db = db_manager
        self.usuario = usuario
        self._es_embebido = not isinstance(root, (tk.Tk, tk.Toplevel))
        
        self.controlador = ControladorCompras(self.db)
        self.producto_model = Producto(self.db)
        
        self.filtro_actual = "todas"  # 'todas', 'nueva', 'reposicion'
        
        if not self._es_embebido:
            configure_styles(self.root)
            self.root.title("Módulo de Compras")
            self.root.geometry("1150x700")
            self.root.configure(bg=COLORS['bg_dark'])
            
        self.crear_interfaz()
        self.cargar_compras()
        
    def crear_interfaz(self):
        """Construye la interfaz principal"""
        
        # ===== HEADER =====
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'], height=70)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        inner = tk.Frame(frame_header, bg=COLORS['bg_header'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        tk.Label(
            inner, text=f"⊞ Gestión de Compras",
            font=FONTS['title_lg'], bg=COLORS['bg_header'], fg=COLORS['accent']
        ).pack(side=tk.LEFT)
        
        # Filtros (Pestañas)
        frame_filtros = tk.Frame(inner, bg=COLORS['bg_header'])
        frame_filtros.pack(side=tk.LEFT, padx=40)
        
        self.btn_todas = create_styled_button(
            frame_filtros, text="≡ Todas", command=lambda: self.aplicar_filtro("todas"),
            style_type='primary', width=12, height=1
        )
        self.btn_todas.pack(side=tk.LEFT, padx=5)
        
        self.btn_nuevas = create_styled_button(
            frame_filtros, text="⊞ Compras Nuevas", command=lambda: self.aplicar_filtro("nueva"),
            style_type='secondary', width=16, height=1
        )
        self.btn_nuevas.pack(side=tk.LEFT, padx=5)
        
        self.btn_repo = create_styled_button(
            frame_filtros, text="↻ Reposiciones", command=lambda: self.aplicar_filtro("reposicion"),
            style_type='secondary', width=16, height=1
        )
        self.btn_repo.pack(side=tk.LEFT, padx=5)
        
        # ===== TABLA DE COMPRAS =====
        frame_tabla = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        columnas = ("ID", "Fecha", "Proveedor", "Total", "Tipo", "Estado", "Usuario")
        self.tree_compras = ttk.Treeview(
            frame_tabla, columns=columnas, show="headings", style='Modern.Treeview'
        )
        
        self.tree_compras.heading("ID", text="# Compra")
        self.tree_compras.heading("Fecha", text="Fecha")
        self.tree_compras.heading("Proveedor", text="Proveedor")
        self.tree_compras.heading("Total", text="Monto Total")
        self.tree_compras.heading("Tipo", text="Tipo")
        self.tree_compras.heading("Estado", text="Estado")
        self.tree_compras.heading("Usuario", text="Registrado Por")
        
        self.tree_compras.column("ID", width=80, anchor=tk.CENTER)
        self.tree_compras.column("Fecha", width=150, anchor=tk.CENTER)
        self.tree_compras.column("Proveedor", width=200, anchor=tk.W)
        self.tree_compras.column("Total", width=120, anchor=tk.CENTER)
        self.tree_compras.column("Tipo", width=120, anchor=tk.CENTER)
        self.tree_compras.column("Estado", width=120, anchor=tk.CENTER)
        self.tree_compras.column("Usuario", width=150, anchor=tk.CENTER)
        
        scroll = ttk.Scrollbar(frame_tabla, orient=tk.VERTICAL, command=self.tree_compras.yview)
        self.tree_compras.configure(yscrollcommand=scroll.set)
        
        self.tree_compras.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10,0), pady=10)
        scroll.pack(side=tk.RIGHT, fill=tk.Y, pady=10, padx=(0,10))
        
        # ===== FOOTER ACCIONES =====
        frame_footer = tk.Frame(self.root, bg=COLORS['bg_footer'], height=80)
        frame_footer.pack(fill=tk.X)
        frame_footer.pack_propagate(False)
        
        inner_footer = tk.Frame(frame_footer, bg=COLORS['bg_footer'])
        inner_footer.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        btn_detalles = create_styled_button(
            inner_footer, text=f"{ICONS['chart']} Ver Detalles", command=self.ver_detalles_compra,
            style_type='info', width=15, height=2
        )
        btn_detalles.pack(side=tk.LEFT, padx=5)
        
        btn_estado = create_styled_button(
            inner_footer, text=f"↻ Editar Estado", command=self.editar_estado_compra,
            style_type='secondary', width=15, height=2
        )
        btn_estado.pack(side=tk.LEFT, padx=5)
        
        tk.Frame(inner_footer, bg=COLORS['bg_footer'], width=30).pack(side=tk.LEFT)
        
        btn_nueva = create_styled_button(
            inner_footer, text=f"{ICONS['add']} Nueva Compra", command=lambda: self.abrir_formulario_compra("nueva"),
            style_type='success', width=15, height=2
        )
        btn_nueva.pack(side=tk.LEFT, padx=5)
        
        btn_repo = create_styled_button(
            inner_footer, text=f"{ICONS['add']} Reposición", command=lambda: self.abrir_formulario_compra("reposicion"),
            style_type='primary', width=15, height=2
        )
        btn_repo.pack(side=tk.LEFT, padx=5)

    def aplicar_filtro(self, tipo: str):
        """Actualiza el filtro visual y recarga los datos"""
        self.filtro_actual = tipo
        
        # Actualizar botones visualmente
        self.btn_todas.configItem('style_type', 'primary' if tipo == 'todas' else 'secondary')
        self.btn_nuevas.configItem('style_type', 'primary' if tipo == 'nueva' else 'secondary')
        self.btn_repo.configItem('style_type', 'primary' if tipo == 'reposicion' else 'secondary')
        
        self.cargar_compras()

    def cargar_compras(self):
        self.tree_compras.delete(*self.tree_compras.get_children())
        compras = self.controlador.obtener_compras(self.filtro_actual)
        
        for c in compras:
            estado = c['estado_compra'].capitalize()
            tags = ()
            if c['estado_compra'] == 'pendiente':
                tags = ('pendiente',)
            elif c['estado_compra'] == 'cancelada':
                tags = ('cancelada',)
                
            self.tree_compras.insert("", tk.END, values=(
                c['id_compra'],
                c['fecha_compra'],
                c['proveedor'],
                f"${c['total_compra']:.2f}",
                c['tipo_compra'].capitalize(),
                estado,
                c['usuario']
            ), tags=tags)
            
        self.tree_compras.tag_configure("pendiente", background=COLORS.get('warning', '#f39c12'))
        self.tree_compras.tag_configure("cancelada", background=COLORS.get('danger', '#e74c3c'), foreground='white')

    def editar_estado_compra(self):
        seleccion = self.tree_compras.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione una compra")
            return
            
        item = self.tree_compras.item(seleccion[0])
        id_compra = item['values'][0]
        estado_actual = str(item['values'][5]).lower()
        
        if estado_actual == 'completada':
            DarkMessageBox.show_warning(self.root, "Aviso", "Esta compra ya está completada.\nNo se puede cambiar el estado.")
            return
        if estado_actual == 'cancelada':
            DarkMessageBox.show_warning(self.root, "Aviso", "Esta compra está cancelada.")
            return
            
        if DarkMessageBox.ask_yes_no(self.root, "Completar Compra", "¿Marcar esta compra como 'Completada'?\n\nEsto actualizará el stock de inventario automáticamente."):
            exito, mensaje = self.controlador.cambiar_estado_compra(id_compra, estado_actual, 'completada')
            if exito:
                DarkMessageBox.show_info(self.root, "Éxito", mensaje)
                self.cargar_compras()
            else:
                DarkMessageBox.show_error(self.root, "Error", mensaje)

    def ver_detalles_compra(self):
        seleccion = self.tree_compras.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione una compra para ver detalles")
            return
            
        id_compra = self.tree_compras.item(seleccion[0])['values'][0]
        detalles = self.controlador.compra_model.obtener_detalles(id_compra)
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Detalles Compra #{id_compra}")
        dialog.geometry("600x400")
        dialog.configure(bg=COLORS['bg_dark'])
        
        frame_tabla = tk.Frame(dialog, bg=COLORS['bg_card'])
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tree = ttk.Treeview(frame_tabla, columns=("Código", "Producto", "Cant", "PrecUni", "Subtotal"), show="headings", style='Modern.Treeview')
        tree.heading("Código", text="Código")
        tree.heading("Producto", text="Producto")
        tree.heading("Cant", text="Cantidad")
        tree.heading("PrecUni", text="Costo Unitario")
        tree.heading("Subtotal", text="Subtotal")
        
        tree.column("Código", width=100)
        tree.column("Producto", width=200)
        tree.column("Cant", width=70, anchor=tk.CENTER)
        tree.column("PrecUni", width=100, anchor=tk.CENTER)
        tree.column("Subtotal", width=100, anchor=tk.CENTER)
        tree.pack(fill=tk.BOTH, expand=True)
        
        for d in detalles:
            tree.insert("", tk.END, values=(
                d['codigo_producto'], d['nombre_producto'],
                d['cantidad'], f"${d['precio_unitario']:.2f}", f"${d['subtotal']:.2f}"
            ))

    # ==========================================
    # FORMULARIO NUEVA COMPRA / REPOSICION
    # ==========================================
    def abrir_formulario_compra(self, tipo_compra: str):
        """Abre el diálogo para registrar nueva compra o reposición"""
        self.dialog_compra = tk.Toplevel(self.root)
        titulo = "Nueva Compra a Proveedor" if tipo_compra == "nueva" else "Registrar Reposición de Inventario"
        self.dialog_compra.title(titulo)
        self.dialog_compra.geometry("900x650")
        self.dialog_compra.configure(bg=COLORS['bg_dark'])
        self.dialog_compra.transient(self.root)
        self.dialog_compra.grab_set()
        
        self.carrito_compra = [] # lista de dicts
        
        # Frame general
        main_frame = tk.Frame(self.dialog_compra, bg=COLORS['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Row 1: Proveedor y Estado
        frame_top = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        frame_top.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(frame_top, text="Proveedor:", font=FONTS['body_bold'], bg=COLORS['bg_dark'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        self.entry_proveedor = tk.Entry(frame_top, font=FONTS['body'], width=30)
        self.entry_proveedor.pack(side=tk.LEFT, padx=10)
        if tipo_compra == "reposicion":
            self.entry_proveedor.insert(0, "Reposición Interna")
        
        tk.Label(frame_top, text="Estado al Guardar:", font=FONTS['body_bold'], bg=COLORS['bg_dark'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(30, 10))
        self.var_estado = tk.StringVar(value="completada")
        cb_estado = ttk.Combobox(frame_top, textvariable=self.var_estado, values=["completada", "pendiente"], state="readonly", width=15)
        cb_estado.pack(side=tk.LEFT)
        
        # Row 2: Buscador de productos
        frame_buscador = tk.Frame(main_frame, bg=COLORS['bg_card'], padx=15, pady=15)
        frame_buscador.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(frame_buscador, text="Búsqueda de Producto:", font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary']).grid(row=0, column=0, sticky=tk.W)
        self.entry_buscart = AutocompleteEntry(
            frame_buscador,
            obtener_sugerencias=self._obtener_sugerencias_productos,
            on_select=self._producto_seleccionado,
            font=FONTS['body'], width=40
        )
        self.entry_buscart.grid(row=0, column=1, padx=10)
        
        tk.Label(frame_buscador, text="Costo Unit:", font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary']).grid(row=0, column=2)
        self.entry_costo = tk.Entry(frame_buscador, font=FONTS['body'], width=10)
        self.entry_costo.grid(row=0, column=3, padx=5)
        
        tk.Label(frame_buscador, text="Cantidad:", font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary']).grid(row=0, column=4)
        self.entry_cant = tk.Entry(frame_buscador, font=FONTS['body'], width=10)
        self.entry_cant.grid(row=0, column=5, padx=5)
        self.entry_cant.insert(0, "1")
        
        btn_add = create_styled_button(frame_buscador, text="Agregar", command=self._agregar_lista_compra, style_type='primary', width=10, height=1)
        btn_add.grid(row=0, column=6, padx=(15,0))
        
        # Row 3: Tabla (Carrito de Compra)
        frame_lista = tk.Frame(main_frame, bg=COLORS['bg_card'])
        frame_lista.pack(fill=tk.BOTH, expand=True)
        
        cols = ("Código", "Producto", "Cant", "Costo", "Subtotal")
        self.tree_lista = ttk.Treeview(frame_lista, columns=cols, show="headings", style='Modern.Treeview')
        for c in cols:
            self.tree_lista.heading(c, text=c)
        self.tree_lista.column("Código", width=100)
        self.tree_lista.column("Producto", width=300)
        self.tree_lista.column("Cant", width=80, anchor=tk.CENTER)
        self.tree_lista.column("Costo", width=100, anchor=tk.CENTER)
        self.tree_lista.column("Subtotal", width=120, anchor=tk.CENTER)
        self.tree_lista.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Row 4: Footer totales
        frame_foot = tk.Frame(main_frame, bg=COLORS['bg_dark'])
        frame_foot.pack(fill=tk.X, pady=(15, 0))
        
        self.lbl_total_add = tk.Label(frame_foot, text="TOTAL: $0.00", font=FONTS['price_large'], bg=COLORS['bg_dark'], fg=COLORS['total_price'])
        self.lbl_total_add.pack(side=tk.LEFT)
        
        btn_guardar = create_styled_button(frame_foot, text="Procesar Compra", command=lambda: self._procesar_compra_db(tipo_compra), style_type='success', width=20, height=2)
        btn_guardar.pack(side=tk.RIGHT)
        
        btn_cancel_prod = create_styled_button(frame_foot, text="Quitar Producto", command=self._quitar_seleccionado_compra, style_type='danger', width=15, height=2)
        btn_cancel_prod.pack(side=tk.RIGHT, padx=10)

        # Variables temporales para el producto seleccionado en autocomplete
        self._prod_temp = None

    def _obtener_sugerencias_productos(self, texto: str) -> list:
        if len(texto) < 2: return []
        prods = self.producto_model.buscar_por_nombre(texto)
        return [(f"{p['codigo_producto']} - {p['nombre_producto']}", p) for p in prods[:8]]
        
    def _producto_seleccionado(self, texto: str, datos_producto: dict):
        self._prod_temp = datos_producto
        # Pre-llenar costo asumiendo un costo default si se desea, por ahora vacío o basando en precio venta
        self.entry_costo.delete(0, tk.END)
        self.entry_cant.focus_set()
        
    def _agregar_lista_compra(self):
        if not self._prod_temp:
            DarkMessageBox.show_warning(self.dialog_compra, "Error", "Debe buscar y seleccionar un producto de la lista.")
            return
            
        try:
            cant = int(self.entry_cant.get())
            costo = float(self.entry_costo.get())
        except ValueError:
            DarkMessageBox.show_error(self.dialog_compra, "Error", "Cantidad y Costo deben ser números válidos.")
            return
            
        if cant <= 0 or costo < 0:
            DarkMessageBox.show_error(self.dialog_compra, "Error", "Valores no pueden ser negativos.")
            return
            
        subtotal = cant * costo
        
        item = {
            'id_producto': self._prod_temp['id_producto'],
            'codigo': self._prod_temp['codigo_producto'],
            'nombre': self._prod_temp['nombre_producto'],
            'cantidad': cant,
            'precio_unitario': costo,
            'subtotal': subtotal
        }
        
        self.carrito_compra.append(item)
        self._actualizar_tabla_compra()
        
        self.entry_buscart.clear()
        self.entry_cant.delete(0, tk.END)
        self.entry_cant.insert(0, "1")
        self.entry_costo.delete(0, tk.END)
        self._prod_temp = None
        self.entry_buscart.focus_set()
        
    def _quitar_seleccionado_compra(self):
        seleccion = self.tree_lista.selection()
        if not seleccion: return
        idx = self.tree_lista.index(seleccion[0])
        self.carrito_compra.pop(idx)
        self._actualizar_tabla_compra()
        
    def _actualizar_tabla_compra(self):
        self.tree_lista.delete(*self.tree_lista.get_children())
        total = 0.0
        for i, c in enumerate(self.carrito_compra):
            self.tree_lista.insert("", tk.END, values=(
                c['codigo'], c['nombre'], c['cantidad'], f"${c['precio_unitario']:.2f}", f"${c['subtotal']:.2f}"
            ))
            total += c['subtotal']
            
        self.lbl_total_add.config(text=f"TOTAL: ${total:.2f}")
        
    def _procesar_compra_db(self, tipo_compra: str):
        if not self.carrito_compra:
            DarkMessageBox.show_error(self.dialog_compra, "Error", "La lista está vacía.")
            return
            
        proveedor = self.entry_proveedor.get().strip() or "Desconocido"
        estado = self.var_estado.get()
        
        if DarkMessageBox.ask_yes_no(self.dialog_compra, "Confirmar Compra", f"¿Registrar compra por {len(self.carrito_compra)} producto(s) con proveedor '{proveedor}'?"):
            exito, mensaje = self.controlador.registrar_compra(
                proveedor,
                tipo_compra,
                estado,
                self.usuario['id_usuario'],
                self.carrito_compra
            )
            
            if exito:
                DarkMessageBox.show_info(self.dialog_compra, "Éxito", mensaje)
                self.dialog_compra.destroy()
                self.cargar_compras()
            else:
                DarkMessageBox.show_error(self.dialog_compra, "Error", mensaje)
