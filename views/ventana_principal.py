"""
Ventana Principal - Dashboard Moderno con Sidebar

RESPONSABILIDADES:
1. Layout tipo dashboard: Sidebar fija + Header + Área central dinámica
2. Navegación entre módulos sin abrir ventanas nuevas
3. Dashboard de inicio con tarjetas de resumen estadístico
4. Gestión de memoria al cambiar entre vistas
5. Filtrado de módulos según rol del usuario
"""

import tkinter as tk
from datetime import datetime
import os
from database.database_manager import DatabaseManager
from utils.rutas import ruta_recurso
from views.styles import COLORS, FONTS, ICONS, FONT_FAMILY, configure_styles, create_styled_button
from views.dialogos_dark import DarkMessageBox
from views.tooltip import add_tooltip


class VentanaPrincipal:
    """Hub central - Dashboard moderno con navegación por Sidebar"""

    LOGO_PATH = ruta_recurso("assets/logo.jpg")

    # Definición de módulos del sidebar
    # 'roles' indica qué roles pueden ver cada módulo
    MODULOS = [
        {"id": "inicio",    "icono": ICONS['pin'],     "texto": "Inicio",    "color": "#10B981", "roles": ["administrador", "vendedor"]},
        {"id": "ventas",    "icono": ICONS['money'],   "texto": "Ventas",    "color": "#3B82F6", "roles": ["administrador", "vendedor"]},
        {"id": "productos", "icono": ICONS['box'],     "texto": "Productos", "color": "#8B5CF6", "roles": ["administrador"]},
        {"id": "compras",      "icono": ICONS['cart'],    "texto": "Compras",      "color": "#F59E0B", "roles": ["administrador"]},
        {"id": "proveedores",  "icono": ICONS['users'],   "texto": "Proveedores",  "color": "#14B8A6", "roles": ["administrador"]},
        {"id": "clientes",     "icono": ICONS['users'],   "texto": "Clientes",     "color": "#EC4899", "roles": ["administrador", "vendedor"]},
        {"id": "reportes",     "icono": ICONS['chart'],   "texto": "Reportes",     "color": "#EF4444", "roles": ["administrador"]},
    ]

    SIDEBAR_WIDTH = 220

    def __init__(self, root: tk.Tk, db_manager: DatabaseManager, datos_usuario: dict):
        self.root = root
        self.db = db_manager
        self.usuario = datos_usuario

        self.modulo_activo = None
        self.vista_actual = None
        self.sidebar_items = {}
        self.sidebar_expandida = True

        configure_styles(self.root)
        self.configurar_ventana()
        self.crear_layout()
        self.navegar_a("inicio")
        self.actualizar_reloj()

    def configurar_ventana(self):
        self.root.title("Sistema de Ventas — Comercializadora Añez F.P.")
        ancho = self.root.winfo_screenwidth()
        alto = self.root.winfo_screenheight()
        self.root.geometry(f"{ancho}x{alto}+0+0")
        self.root.state('zoomed')
        self.root.configure(bg=COLORS['bg_dark'])

    # ================================================================
    # LAYOUT PRINCIPAL
    # ================================================================

    def crear_layout(self):
        """Construye el layout: Header arriba, Sidebar izquierda, Content centro"""

        # ===== HEADER =====
        self.crear_header()

        # ===== CONTENEDOR INFERIOR (Sidebar + Content) =====
        self.frame_body = tk.Frame(self.root, bg=COLORS['bg_dark'])
        self.frame_body.pack(fill=tk.BOTH, expand=True)

        # --- Sidebar ---
        self.crear_sidebar()

        # --- Content Area ---
        self.frame_content = tk.Frame(self.frame_body, bg=COLORS['bg_dark'])
        self.frame_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    # ================================================================
    # HEADER
    # ================================================================

    def crear_header(self):
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'], height=70)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)

        inner = tk.Frame(frame_header, bg=COLORS['bg_header'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)

        # ---- Izquierda: Logo + nombre ----
        frame_brand = tk.Frame(inner, bg=COLORS['bg_header'])
        frame_brand.pack(side=tk.LEFT)
        
        # Botón Hamburguesa
        self.btn_toggle_sidebar = tk.Label(
            frame_brand, text=" ≡ ", font=(FONT_FAMILY, 20),
            bg=COLORS['bg_header'], fg=COLORS['text_primary'], cursor='hand2'
        )
        self.btn_toggle_sidebar.pack(side=tk.LEFT, padx=(0, 15))
        self.btn_toggle_sidebar.bind("<Button-1>", lambda e: self.toggle_sidebar())
        
        self._cargar_logo(frame_brand)
        tk.Label(
            frame_brand, text="  COMERCIALIZADORA AÑEZ F.P.",
            font=FONTS['title_md'], bg=COLORS['bg_header'], fg=COLORS['accent']
        ).pack(side=tk.LEFT, padx=8)

        # ---- Derecha: Acciones ----
        frame_acciones = tk.Frame(inner, bg=COLORS['bg_header'])
        frame_acciones.pack(side=tk.RIGHT)

        # Botón cerrar sesión
        btn_logout = create_styled_button(
            frame_acciones, text=f"{ICONS['door']} Salir",
            command=self.cerrar_sesion, style_type='danger', width=8, height=1
        )
        btn_logout.pack(side=tk.RIGHT, padx=5)
        add_tooltip(btn_logout, "Cerrar sesión y volver al login")

        # Configuración (solo admin)
        if self.usuario['rol'] == 'administrador':
            btn_config = create_styled_button(
                frame_acciones, text=f"{ICONS['config']}",
                command=self.abrir_configuracion,
                style_type='secondary', width=4, height=1
            )
            btn_config.pack(side=tk.RIGHT, padx=5)
            add_tooltip(btn_config, "Configuración del sistema")

        # Info usuario con badge de rol
        frame_user = tk.Frame(frame_acciones, bg=COLORS['bg_header'])
        frame_user.pack(side=tk.RIGHT, padx=(0, 12))

        rol_texto = "Admin" if self.usuario['rol'] == 'administrador' else "Cajero"
        rol_color = "#f39c12" if self.usuario['rol'] == 'administrador' else "#1abc9c"

        tk.Label(
            frame_user, text=f" {rol_texto} ", font=FONTS['small_bold'],
            bg=rol_color, fg='white', padx=6, pady=1
        ).pack(side=tk.RIGHT, padx=(5, 0))

        tk.Label(
            frame_user, text=f"{ICONS['users']} {self.usuario['nombre_completo']}",
            font=FONTS['body_bold'], bg=COLORS['bg_header'], fg=COLORS['text_primary']
        ).pack(side=tk.RIGHT)

        # ---- Centro: Reloj ----
        frame_tiempo = tk.Frame(inner, bg=COLORS['bg_header'])
        frame_tiempo.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=20)

        self.label_hora = tk.Label(
            frame_tiempo, text="00:00:00", font=(FONT_FAMILY, 22, 'bold'),
            bg=COLORS['bg_header'], fg=COLORS['text_primary']
        )
        self.label_hora.pack()

        self.label_fecha = tk.Label(
            frame_tiempo, text="", font=FONTS['small'],
            bg=COLORS['bg_header'], fg=COLORS['text_secondary']
        )
        self.label_fecha.pack()

    # ================================================================
    # SIDEBAR (filtrado por rol)
    # ================================================================

    def crear_sidebar(self):
        self.frame_sidebar = tk.Frame(
            self.frame_body, bg=COLORS['bg_footer'],
            width=self.SIDEBAR_WIDTH
        )
        self.frame_sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.frame_sidebar.pack_propagate(False)

        # Espacio superior
        tk.Frame(self.frame_sidebar, bg=COLORS['bg_footer'], height=15).pack()

        rol_usuario = self.usuario.get('rol', 'vendedor')
        for mod in self.MODULOS:
            # Solo mostrar módulos permitidos para el rol actual
            if rol_usuario in mod.get('roles', ['administrador']):
                self._crear_item_sidebar(mod)

        # Espaciador flexible
        tk.Frame(self.frame_sidebar, bg=COLORS['bg_footer']).pack(expand=True, fill=tk.Y)

        # Versión al fondo
        tk.Label(
            self.frame_sidebar, text="v2.0", font=FONTS['small'],
            bg=COLORS['bg_footer'], fg=COLORS['text_muted']
        ).pack(side=tk.BOTTOM, pady=10)

    def _crear_item_sidebar(self, mod: dict):
        """Crea un elemento de navegación en el sidebar"""
        item_id = mod['id']
        color_modulo = mod['color']

        frame = tk.Frame(self.frame_sidebar, bg=COLORS['bg_footer'], cursor='hand2')
        frame.pack(fill=tk.X, pady=2)

        # Indicador de selección (barra lateral izquierda)
        indicator = tk.Frame(frame, bg=COLORS['bg_footer'], width=4)
        indicator.pack(side=tk.LEFT, fill=tk.Y)

        # Contenido del item
        inner = tk.Frame(frame, bg=COLORS['bg_footer'])
        inner.pack(fill=tk.X, padx=(8, 15), pady=10)

        lbl_icono = tk.Label(
            inner, text=mod['icono'], font=(FONT_FAMILY, 16),
            bg=COLORS['bg_footer'], fg=COLORS['text_muted']
        )
        lbl_icono.pack(side=tk.LEFT, padx=(5, 10))

        lbl_texto = tk.Label(
            inner, text=mod['texto'], font=FONTS['body'],
            bg=COLORS['bg_footer'], fg=COLORS['text_muted'], anchor='w'
        )
        lbl_texto.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Guardar referencia
        self.sidebar_items[item_id] = {
            'frame': frame, 'indicator': indicator,
            'lbl_icono': lbl_icono, 'lbl_texto': lbl_texto,
            'inner': inner, 'color': color_modulo
        }

        # Bind click
        for widget in [frame, inner, lbl_icono, lbl_texto]:
            widget.bind("<Button-1>", lambda e, mid=item_id: self.navegar_a(mid))

        # Hover
        def on_enter(e, f=frame, inn=inner, li=lbl_icono, lt=lbl_texto, mid=item_id):
            if self.modulo_activo != mid:
                hover_bg = COLORS['bg_header']
                f.config(bg=hover_bg)
                inn.config(bg=hover_bg)
                li.config(bg=hover_bg)
                lt.config(bg=hover_bg)

        def on_leave(e, f=frame, inn=inner, li=lbl_icono, lt=lbl_texto, mid=item_id):
            if self.modulo_activo != mid:
                f.config(bg=COLORS['bg_footer'])
                inn.config(bg=COLORS['bg_footer'])
                li.config(bg=COLORS['bg_footer'])
                lt.config(bg=COLORS['bg_footer'])

        frame.bind("<Enter>", on_enter)
        frame.bind("<Leave>", on_leave)

    def _actualizar_sidebar_activo(self, modulo_id: str):
        """Resalta el módulo activo en el sidebar"""
        for mid, item in self.sidebar_items.items():
            if mid == modulo_id:
                color = item['color']
                item['frame'].config(bg=COLORS['bg_header'])
                item['inner'].config(bg=COLORS['bg_header'])
                item['indicator'].config(bg=color)
                item['lbl_icono'].config(bg=COLORS['bg_header'], fg=color)
                item['lbl_texto'].config(bg=COLORS['bg_header'], fg=COLORS['text_primary'], font=FONTS['body_bold'])
            else:
                item['frame'].config(bg=COLORS['bg_footer'])
                item['inner'].config(bg=COLORS['bg_footer'])
                item['indicator'].config(bg=COLORS['bg_footer'])
                item['lbl_icono'].config(bg=COLORS['bg_footer'], fg=COLORS['text_muted'])
                item['lbl_texto'].config(bg=COLORS['bg_footer'], fg=COLORS['text_muted'], font=FONTS['body'])
                
    def toggle_sidebar(self):
        """Altera el estado del sidebar de expandido a colapsado y viceversa"""
        if self.sidebar_expandida:
            # Colapsar
            self.frame_sidebar.config(width=60)
            for item in self.sidebar_items.values():
                item['lbl_texto'].pack_forget()
                item['inner'].pack_configure(padx=(4, 4)) # Menos padding interno
            self.sidebar_expandida = False
        else:
            # Expandir
            self.frame_sidebar.config(width=self.SIDEBAR_WIDTH)
            for item in self.sidebar_items.values():
                item['lbl_texto'].pack(side=tk.LEFT, fill=tk.X, expand=True)
                item['inner'].pack_configure(padx=(8, 15)) # Padding normal
            self.sidebar_expandida = True

    # ================================================================
    # NAVEGACIÓN DINÁMICA
    # ================================================================

    def navegar_a(self, modulo_id: str):
        """Navega al módulo especificado, limpiando el anterior"""
        if self.modulo_activo == modulo_id:
            return

        # Limpiar contenido anterior
        self._limpiar_contenido()

        self.modulo_activo = modulo_id
        self._actualizar_sidebar_activo(modulo_id)

        # Cargar el nuevo módulo
        if modulo_id == "inicio":
            self._cargar_dashboard()
        elif modulo_id == "ventas":
            self._cargar_modulo_ventas()
        elif modulo_id == "productos":
            self._cargar_modulo_productos()
        elif modulo_id == "compras":
            self._cargar_modulo_compras()
        elif modulo_id == "proveedores":
            self._cargar_modulo_proveedores()
        elif modulo_id == "clientes":
            self._cargar_modulo_clientes()
        elif modulo_id == "reportes":
            self._cargar_modulo_reportes()

    def _limpiar_contenido(self):
        """Destruye todos los widgets del área de contenido y limpia bindings"""
        # Limpiar bindings de tecla que las vistas pudieron haber registrado
        for key in ['<F2>', '<F3>', '<F4>', '<Delete>', '<Escape>', '<plus>', '<minus>']:
            try:
                self.frame_content.unbind_all(key)
            except Exception:
                pass

        for widget in self.frame_content.winfo_children():
            widget.destroy()
        self.vista_actual = None

    # ================================================================
    # DASHBOARD DE INICIO
    # ================================================================

    def _cargar_dashboard(self):
        """Crea el dashboard de inicio con tarjetas de resumen"""
        frame_dash = tk.Frame(self.frame_content, bg=COLORS['bg_dark'])
        frame_dash.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        # Título de bienvenida
        tk.Label(
            frame_dash,
            text=f"Bienvenido, {self.usuario['nombre_completo']}",
            font=FONTS['title_xl'], bg=COLORS['bg_dark'], fg=COLORS['text_primary']
        ).pack(anchor='w', pady=(0, 5))

        tk.Label(
            frame_dash,
            text="Resumen general del sistema",
            font=FONTS['body'], bg=COLORS['bg_dark'], fg=COLORS['text_secondary']
        ).pack(anchor='w', pady=(0, 25))

        # ===== TARJETAS DE RESUMEN =====
        frame_cards = tk.Frame(frame_dash, bg=COLORS['bg_dark'])
        frame_cards.pack(fill=tk.X, pady=(0, 20))
        
        # Configurar grid con pesos iguales para que crezcan asimétricamente
        frame_cards.grid_columnconfigure(0, weight=1)
        frame_cards.grid_columnconfigure(1, weight=1)
        frame_cards.grid_columnconfigure(2, weight=1)

        # Obtener datos reales
        stats = self._obtener_estadisticas()

        cards_data = [
            ("$", "Ventas de Hoy", f"${stats['ventas_hoy']:.2f}", COLORS['accent'], f"{stats['num_ventas_hoy']} ventas"),
            ("≡", "Clientes Registrados", str(stats['total_clientes']), "#EC4899", "En el sistema"),
            ("▣", "Productos en Catálogo", str(stats['total_productos']), "#8B5CF6", "Total activos"),
        ]

        for i, (icono, titulo, valor, color, extra) in enumerate(cards_data):
            self._crear_tarjeta(frame_cards, icono, titulo, valor, color, extra, i)

        # ===== ACCESOS RÁPIDOS =====
        tk.Label(
            frame_dash, text="Accesos Rápidos",
            font=FONTS['title_md'], bg=COLORS['bg_dark'], fg=COLORS['text_secondary']
        ).pack(anchor='w', pady=(35, 15))

        frame_accesos = tk.Frame(frame_dash, bg=COLORS['bg_dark'])
        frame_accesos.pack(fill=tk.X)

        # Mostrar accesos según rol
        accesos = [("$  NUEVA VENTA", COLORS['accent'], lambda: self.navegar_a("ventas"))]

        if self.usuario['rol'] == 'administrador':
            accesos.extend([
                ("▣  Ver Productos", "#8B5CF6", lambda: self.navegar_a("productos")),
                ("⊞  Nueva Compra", "#F59E0B", lambda: self.navegar_a("compras")),
                ("◧  Ver Reportes", "#EF4444", lambda: self.navegar_a("reportes")),
            ])

        for texto, color, cmd in accesos:
            btn = tk.Button(
                frame_accesos, text=texto, font=FONTS['body_bold'],
                bg=color, fg='white', relief='flat', cursor='hand2',
                command=cmd, padx=25, pady=15, bd=0,
                activebackground=self._lighten_color(color), activeforeground='white'
            )
            btn.pack(side=tk.LEFT, padx=(0, 12))

            hover_color = self._lighten_color(color)
            btn.bind('<Enter>', lambda e, b=btn, hc=hover_color: b.config(bg=hc))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.config(bg=c))



    def _crear_tarjeta(self, parent, icono, titulo, valor, color, extra, index):
        """Crea una tarjeta de resumen estadístico con diseño premium y soporte Grid"""
        # Outer frame para simular un borde muy sutil
        border_frame = tk.Frame(parent, bg=COLORS['border'], padx=1, pady=1)
        border_frame.grid(row=0, column=index, sticky='nsew', padx=(0 if index == 0 else 8, 8 if index < 2 else 0))
        
        card = tk.Frame(border_frame, bg=COLORS['bg_card'], padx=25, pady=25)
        card.pack(fill=tk.BOTH, expand=True)

        # Header de la tarjeta: Título e Ícono
        header = tk.Frame(card, bg=COLORS['bg_card'])
        header.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(
            header, text=titulo.upper(), font=FONTS['small_bold'],
            bg=COLORS['bg_card'], fg=COLORS['text_muted']
        ).pack(side=tk.LEFT)
        
        tk.Label(
            header, text=icono, font=(FONT_FAMILY, 20),
            bg=COLORS['bg_card'], fg=color
        ).pack(side=tk.RIGHT)

        # Valor central grande
        tk.Label(
            card, text=valor, font=(FONT_FAMILY, 34, 'bold'),
            bg=COLORS['bg_card'], fg=COLORS['text_primary']
        ).pack(anchor='w', pady=(5, 5))

        # Información extra (bottom)
        bot = tk.Frame(card, bg=COLORS['bg_card'])
        bot.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(
            bot, text=str(extra), font=FONTS['small'],
            bg=COLORS['bg_card'], fg=color
        ).pack(side=tk.LEFT)

    def _obtener_estadisticas(self) -> dict:
        """Obtiene estadísticas reales de la base de datos"""
        stats = {
            'ventas_hoy': 0.0, 'num_ventas_hoy': 0,
            'total_clientes': 0, 'total_productos': 0
        }
        try:
            hoy = datetime.now().strftime("%Y-%m-%d")
            # Ventas del día
            result = self.db.ejecutar_consulta(
                "SELECT COALESCE(SUM(total_venta), 0), COUNT(*) FROM ventas WHERE DATE(fecha_venta) = ? AND estado = 'completada'",
                (hoy,)
            )
            if result:
                stats['ventas_hoy'] = float(result[0][0] or 0)
                stats['num_ventas_hoy'] = int(result[0][1] or 0)

            # Total clientes
            result = self.db.ejecutar_consulta("SELECT COUNT(*) FROM clientes WHERE activo = 1")
            if result:
                stats['total_clientes'] = int(result[0][0] or 0)

            # Total productos
            result = self.db.ejecutar_consulta("SELECT COUNT(*) FROM productos WHERE activo = 1")
            if result:
                stats['total_productos'] = int(result[0][0] or 0)
        except Exception as e:
            print(f"⚠ Error obteniendo estadísticas: {e}")

        return stats



    # ================================================================
    # CARGA DE MÓDULOS EN EL CONTENT AREA
    # ================================================================

    def _cargar_modulo_ventas(self):
        from views.ventana_ventas import VentanaVentas
        self.vista_actual = VentanaVentas(self.frame_content, self.db, self.usuario['id_usuario'])

    def _cargar_modulo_productos(self):
        from views.ventana_inventario import VentanaInventario
        self.vista_actual = VentanaInventario(self.frame_content, self.db, self.usuario)

    def _cargar_modulo_compras(self):
        from views.ventana_compras import VentanaCompras
        self.vista_actual = VentanaCompras(self.frame_content, self.db, self.usuario)

    def _cargar_modulo_clientes(self):
        from views.ventana_clientes import VentanaClientes
        self.vista_actual = VentanaClientes(self.frame_content, self.db, self.usuario)

    def _cargar_modulo_reportes(self):
        from views.ventana_reportes import VentanaReportes
        self.vista_actual = VentanaReportes(self.frame_content, self.db, self.usuario)

    def _cargar_modulo_proveedores(self):
        from views.ventana_proveedores import VentanaProveedores
        self.vista_actual = VentanaProveedores(self.frame_content, self.db, self.usuario)

    # ================================================================
    # CONFIGURACIÓN (se abre como Toplevel porque es admin-only)
    # ================================================================

    def abrir_configuracion(self):
        from views.ventana_configuracion import VentanaConfiguracion
        ventana = tk.Toplevel(self.root)
        VentanaConfiguracion(ventana, self.db, self.usuario)

    # ================================================================
    # UTILIDADES
    # ================================================================

    def actualizar_reloj(self):
        ahora = datetime.now()
        self.label_hora.config(text=ahora.strftime("%H:%M:%S"))
        dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
        meses = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
                 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
        fecha = f"{dias[ahora.weekday()]} {ahora.day} de {meses[ahora.month - 1]}, {ahora.year}"
        self.label_fecha.config(text=fecha)
        self.root.after(1000, self.actualizar_reloj)

    def _cargar_logo(self, parent):
        if os.path.exists(self.LOGO_PATH):
            try:
                from PIL import Image, ImageTk
                img = Image.open(self.LOGO_PATH)
                img = img.resize((40, 40), Image.Resampling.LANCZOS)
                self.logo_img = ImageTk.PhotoImage(img)
                tk.Label(parent, image=self.logo_img, bg=COLORS['bg_header']).pack(side=tk.LEFT)
                return
            except:
                pass
        tk.Label(
            parent, text=ICONS['store'], font=(FONT_FAMILY, 20),
            bg=COLORS['bg_header'], fg=COLORS['accent']
        ).pack(side=tk.LEFT)

    def _lighten_color(self, color):
        try:
            color = color.lstrip('#')
            r = min(255, int(color[0:2], 16) + 25)
            g = min(255, int(color[2:4], 16) + 25)
            b = min(255, int(color[4:6], 16) + 25)
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return color

    def cerrar_sesion(self):
        if DarkMessageBox.ask_yes_no(self.root, "Cerrar Sesión", "¿Desea cerrar sesión?"):
            self.root.destroy()