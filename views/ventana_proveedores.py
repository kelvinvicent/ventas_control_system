"""
Ventana de Gestión de Proveedores - Diseño Dark Mode

RESPONSABILIDADES:
1. Mostrar listado de proveedores
2. Agregar nuevos proveedores con validación de RIF/CI
3. Editar proveedores existentes
4. Eliminar (desactivar) proveedores
5. Buscar proveedores por RIF o nombre
"""

import tkinter as tk
from tkinter import ttk
from database.database_manager import DatabaseManager
from controllers.controlador_proveedores import ControladorProveedores
from models.proveedor import Proveedor
from views.styles import COLORS, FONTS, ICONS, configure_styles, create_styled_button, add_focus_ring
from views.dialogos_dark import DarkMessageBox
from views.placeholder import add_placeholder


class VentanaProveedores:
    """Interfaz para gestión de proveedores"""

    def __init__(self, root, db_manager: DatabaseManager, datos_usuario=None):
        self.root = root
        self.db = db_manager
        self._es_embebido = not isinstance(root, (tk.Tk, tk.Toplevel))
        self.controlador = ControladorProveedores(db_manager)
        self.proveedor_model = Proveedor(db_manager)
        self.id_proveedor_seleccionado = None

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
        self.cargar_proveedores()
        self._aplicar_focus_rings()
        add_placeholder(self.entry_busqueda, "Buscar por nombre o RIF...")
        if not self._es_embebido:
            self.root.bind('<Escape>', lambda e: self.root.destroy())

    def _aplicar_focus_rings(self):
        for entry in [self.entry_documento, self.entry_razon, self.entry_direccion,
                      self.entry_telefono, self.entry_email, self.entry_contacto,
                      self.entry_busqueda]:
            add_focus_ring(entry)

    def configurar_ventana(self):
        if not self._es_embebido:
            self.root.title("Gestión de Proveedores - Comercializadora Añez F.P.")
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
            inner, text=f"{ICONS['box']} Gestión de Proveedores",
            font=FONTS['title_lg'], bg=COLORS['bg_header'], fg=COLORS['accent']
        ).pack(side=tk.LEFT)

        self.label_stats = tk.Label(
            inner, text="Total: 0 proveedores",
            font=FONTS['body'], bg=COLORS['bg_header'], fg=COLORS['text_secondary']
        )
        self.label_stats.pack(side=tk.RIGHT)

        # ===== FORMULARIO =====
        frame_form = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_form.pack(fill=tk.X, padx=15, pady=(15, 0))

        tk.Label(
            frame_form, text=f"{ICONS['edit']} Datos del Proveedor",
            font=FONTS['title_sm'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(12, 8))

        # Fila 1: Tipo, Documento, Validación, Razón Social
        fila1 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        fila1.pack(fill=tk.X, padx=15, pady=5)

        tk.Label(fila1, text="Tipo:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        self.combo_tipo = ttk.Combobox(fila1, values=['RIF', 'CI'], state='readonly', width=5)
        self.combo_tipo.set('RIF')
        self.combo_tipo.pack(side=tk.LEFT, padx=5)

        tk.Label(fila1, text="Documento:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 5))
        self.entry_documento = tk.Entry(
            fila1, font=FONTS['body'], width=20,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_documento.pack(side=tk.LEFT, ipady=4)
        self.entry_documento.bind('<FocusOut>', lambda e: self.validar_documento())

        self.label_validacion = tk.Label(
            fila1, text="", font=FONTS['small'],
            bg=COLORS['bg_card'], fg=COLORS['success']
        )
        self.label_validacion.pack(side=tk.LEFT, padx=5)

        tk.Label(fila1, text="Razón Social:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 5))
        self.entry_razon = tk.Entry(
            fila1, font=FONTS['body'], width=30,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_razon.pack(side=tk.LEFT, ipady=4)

        # Fila 2: Dirección, Teléfono, Email, Contacto
        fila2 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        fila2.pack(fill=tk.X, padx=15, pady=5)

        tk.Label(fila2, text="Dirección:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        self.entry_direccion = tk.Entry(
            fila2, font=FONTS['body'], width=25,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_direccion.pack(side=tk.LEFT, padx=5, ipady=4)

        tk.Label(fila2, text="Teléfono:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 5))
        self.entry_telefono = tk.Entry(
            fila2, font=FONTS['body'], width=15,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_telefono.pack(side=tk.LEFT, ipady=4)

        tk.Label(fila2, text="Email:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT, padx=(15, 5))
        self.entry_email = tk.Entry(
            fila2, font=FONTS['body'], width=20,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_email.pack(side=tk.LEFT, ipady=4)

        # Fila 2b: Contacto (nombre de persona de contacto)
        fila2b = tk.Frame(frame_form, bg=COLORS['bg_card'])
        fila2b.pack(fill=tk.X, padx=15, pady=5)

        tk.Label(fila2b, text="Persona de Contacto:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(side=tk.LEFT)
        self.entry_contacto = tk.Entry(
            fila2b, font=FONTS['body'], width=30,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_contacto.pack(side=tk.LEFT, padx=5, ipady=4)

        # Botones
        frame_btn = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_btn.pack(fill=tk.X, padx=15, pady=(15, 15))

        btn_guardar = create_styled_button(
            frame_btn, text=f"{ICONS['save']} Registrar proveedor", command=self.guardar_proveedor,
            style_type='success', width=20, height=1
        )
        btn_guardar.pack(side=tk.LEFT, padx=3)

        if self.es_admin:
            btn_actualizar = create_styled_button(
                frame_btn, text=f"{ICONS['edit']} Editar proveedor", command=self.actualizar_proveedor,
                style_type='primary', width=18, height=1
            )
            btn_actualizar.pack(side=tk.LEFT, padx=3)

        btn_limpiar = create_styled_button(
            frame_btn, text="Limpiar", command=self.limpiar_formulario,
            style_type='secondary', width=10, height=1
        )
        btn_limpiar.pack(side=tk.LEFT, padx=3)

        if self.es_admin:
            btn_eliminar = create_styled_button(
                frame_btn, text=f"{ICONS['delete']} Eliminar proveedor", command=self.eliminar_proveedor,
                style_type='danger', width=18, height=1
            )
            btn_eliminar.pack(side=tk.LEFT, padx=3)

        # ===== BÚSQUEDA =====
        frame_busqueda = tk.Frame(self.root, bg=COLORS['bg_dark'])
        frame_busqueda.pack(fill=tk.X, padx=15, pady=10)

        tk.Label(
            frame_busqueda, text=f"{ICONS['search']} Buscar:",
            font=FONTS['body_bold'], bg=COLORS['bg_dark'], fg=COLORS['text_primary']
        ).pack(side=tk.LEFT)

        self.entry_busqueda = tk.Entry(
            frame_busqueda, font=FONTS['body'], width=30,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_busqueda.pack(side=tk.LEFT, padx=10, ipady=4)
        self.entry_busqueda.bind('<Return>', lambda e: self.buscar_proveedor())

        btn_buscar = create_styled_button(
            frame_busqueda, text="Buscar", command=self.buscar_proveedor,
            style_type='primary', width=10, height=1
        )
        btn_buscar.pack(side=tk.LEFT, padx=5)

        btn_todos = create_styled_button(
            frame_busqueda, text="Mostrar Todos", command=self.cargar_proveedores,
            style_type='secondary', width=14, height=1
        )
        btn_todos.pack(side=tk.LEFT, padx=5)

        # ===== TABLA =====
        frame_tabla = tk.Frame(self.root, bg=COLORS['bg_card'])
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        tk.Label(
            frame_tabla, text=f"{ICONS['users']} Proveedores Registrados",
            font=FONTS['title_sm'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(anchor='w', padx=15, pady=(12, 8))

        frame_tree = tk.Frame(frame_tabla, bg=COLORS['bg_card'])
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        columnas = ("ID", "RIF/CI", "Razón Social", "Dirección", "Teléfono", "Email", "Contacto")
        self.tree_proveedores = ttk.Treeview(
            frame_tree, columns=columnas, show="headings",
            style='Modern.Treeview'
        )

        self.tree_proveedores.heading("ID", text="ID")
        self.tree_proveedores.heading("RIF/CI", text="RIF/CI")
        self.tree_proveedores.heading("Razón Social", text="Razón Social")
        self.tree_proveedores.heading("Dirección", text="Dirección")
        self.tree_proveedores.heading("Teléfono", text="Teléfono")
        self.tree_proveedores.heading("Email", text="Email")
        self.tree_proveedores.heading("Contacto", text="Contacto")

        self.tree_proveedores.column("ID", width=50, anchor=tk.CENTER)
        self.tree_proveedores.column("RIF/CI", width=130, anchor=tk.CENTER)
        self.tree_proveedores.column("Razón Social", width=200)
        self.tree_proveedores.column("Dirección", width=180)
        self.tree_proveedores.column("Teléfono", width=120)
        self.tree_proveedores.column("Email", width=150)
        self.tree_proveedores.column("Contacto", width=150)

        scroll = ttk.Scrollbar(frame_tree, orient=tk.VERTICAL, command=self.tree_proveedores.yview)
        self.tree_proveedores.configure(yscrollcommand=scroll.set)

        self.tree_proveedores.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree_proveedores.bind('<<TreeviewSelect>>', self.seleccionar_proveedor)

    # ===== FUNCIONES =====

    def validar_documento(self):
        """Valida el formato del documento al perder el foco"""
        documento = self.entry_documento.get().strip().upper()
        tipo = self.combo_tipo.get()

        if not documento:
            self.label_validacion.config(text="")
            return

        self.entry_documento.delete(0, tk.END)
        self.entry_documento.insert(0, documento)

        es_valido, mensaje = self.proveedor_model.validar_documento(documento, tipo)

        if es_valido:
            self.label_validacion.config(text="✓ Válido", fg=COLORS['success'])
        else:
            self.label_validacion.config(text="✗ Inválido", fg=COLORS['danger'])

    def cargar_proveedores(self):
        """Carga todos los proveedores en la tabla"""
        self.tree_proveedores.delete(*self.tree_proveedores.get_children())
        proveedores = self.controlador.listar_proveedores()

        for prov in proveedores:
            self.tree_proveedores.insert("", tk.END, values=(
                prov['id_proveedor'],
                prov['documento_id'],
                prov['razon_social'],
                prov.get('direccion', '') or '',
                prov.get('telefono', '') or '',
                prov.get('email', '') or '',
                prov.get('contacto', '') or ''
            ))

        self.label_stats.config(text=f"Total: {len(proveedores)} proveedores")

    def buscar_proveedor(self):
        """Busca proveedores por documento o nombre"""
        criterio = self.entry_busqueda.get().strip()

        if not criterio:
            self.cargar_proveedores()
            return

        self.tree_proveedores.delete(*self.tree_proveedores.get_children())
        proveedores = self.proveedor_model.buscar_rapido(criterio)

        if not proveedores:
            DarkMessageBox.show_info(self.root, "Sin resultados", f"No se encontraron proveedores con '{criterio}'")
            self.cargar_proveedores()
            return

        for prov in proveedores:
            self.tree_proveedores.insert("", tk.END, values=(
                prov['id_proveedor'],
                prov['documento_id'],
                prov['razon_social'],
                prov.get('direccion', '') or '',
                prov.get('telefono', '') or '',
                prov.get('email', '') or '',
                prov.get('contacto', '') or ''
            ))

        self.label_stats.config(text=f"Encontrados: {len(proveedores)} proveedores")

    def seleccionar_proveedor(self, event=None):
        """Carga los datos del proveedor seleccionado en el formulario"""
        seleccion = self.tree_proveedores.selection()
        if not seleccion:
            return

        item = self.tree_proveedores.item(seleccion[0])
        valores = item['values']

        proveedor = self.proveedor_model.obtener_por_id(valores[0])
        if not proveedor:
            return

        self.limpiar_formulario()
        self.id_proveedor_seleccionado = valores[0]
        self.combo_tipo.set(proveedor.get('tipo_documento', 'RIF'))
        self.entry_documento.insert(0, proveedor['documento_id'])
        self.entry_razon.insert(0, proveedor['razon_social'])
        self.entry_direccion.insert(0, proveedor.get('direccion', '') or '')
        self.entry_telefono.insert(0, proveedor.get('telefono', '') or '')
        self.entry_email.insert(0, proveedor.get('email', '') or '')
        self.entry_contacto.insert(0, proveedor.get('contacto', '') or '')
        self.validar_documento()

    def guardar_proveedor(self):
        """Guarda un nuevo proveedor"""
        datos = self._obtener_datos_formulario()
        if not datos:
            return

        es_valido, mensaje = self.proveedor_model.validar_documento(
            datos['documento_id'], datos['tipo_documento']
        )

        if not es_valido:
            DarkMessageBox.show_error(self.root, "Documento Inválido", mensaje)
            return

        exito, resultado = self.controlador.validar_y_crear_proveedor(datos)

        if exito:
            DarkMessageBox.show_info(self.root, "Éxito", resultado)
            self.limpiar_formulario()
            self.cargar_proveedores()
        else:
            DarkMessageBox.show_error(self.root, "Error", resultado)

    def actualizar_proveedor(self):
        """Actualiza el proveedor seleccionado"""
        if not self.es_admin:
            DarkMessageBox.show_warning(self.root, "Acceso Restringido", "Solo el administrador puede editar proveedores.")
            return

        if not self.id_proveedor_seleccionado:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Debe seleccionar un proveedor primero")
            return

        datos = self._obtener_datos_formulario()
        if not datos:
            return

        exito, mensaje = self.controlador.actualizar_proveedor(
            self.id_proveedor_seleccionado, datos
        )

        if exito:
            DarkMessageBox.show_info(self.root, "Éxito", mensaje)
            self.limpiar_formulario()
            self.cargar_proveedores()
        else:
            DarkMessageBox.show_error(self.root, "Error", mensaje)

    def eliminar_proveedor(self):
        """Elimina (desactiva) el proveedor seleccionado"""
        if not self.es_admin:
            DarkMessageBox.show_warning(self.root, "Acceso Restringido", "Solo el administrador puede eliminar proveedores.")
            return

        if not self.id_proveedor_seleccionado:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Debe seleccionar un proveedor primero")
            return

        respuesta = DarkMessageBox.ask_yes_no(
            self.root, "Confirmar Eliminación",
            "¿Eliminar este proveedor?\n(Será desactivado, no eliminado)"
        )

        if not respuesta:
            return

        exito, mensaje = self.controlador.eliminar_proveedor(self.id_proveedor_seleccionado)

        if exito:
            DarkMessageBox.show_info(self.root, "Éxito", mensaje)
            self.limpiar_formulario()
            self.cargar_proveedores()
        else:
            DarkMessageBox.show_error(self.root, "Error", mensaje)

    def limpiar_formulario(self):
        """Limpia todos los campos del formulario"""
        self.id_proveedor_seleccionado = None
        self.combo_tipo.set("RIF")
        self.entry_documento.delete(0, tk.END)
        self.entry_razon.delete(0, tk.END)
        self.entry_direccion.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.entry_email.delete(0, tk.END)
        self.entry_contacto.delete(0, tk.END)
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
            'email': self.entry_email.get().strip(),
            'contacto': self.entry_contacto.get().strip()
        }
