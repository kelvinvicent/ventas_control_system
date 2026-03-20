"""
Ventana de Configuración - Diseño Dark Mode

RESPONSABILIDADES:
1. Configurar tasa del dólar
2. Gestionar usuarios (crear, editar, desactivar)
3. Ver configuraciones del sistema

RESTRICCIÓN: Solo accesible por administradores
"""

import tkinter as tk
import threading
from tkinter import ttk
from database.database_manager import DatabaseManager
from models.configuracion import Configuracion
from models.usuario import Usuario
from views.styles import COLORS, FONTS, ICONS, FONT_FAMILY, ThemeManager, configure_styles, create_styled_button, aplicar_tema_recursivo
from views.dialogos_dark import DarkMessageBox, DarkInputDialog


class VentanaConfiguracion:
    """Interfaz de configuración del sistema"""
    
    def __init__(self, root: tk.Toplevel, db_manager: DatabaseManager, datos_usuario: dict):
        """Constructor"""
        self.root = root
        self.db = db_manager
        self.usuario_actual = datos_usuario
        
        self.config_model = Configuracion(db_manager)
        self.usuario_model = Usuario(db_manager)
        
        configure_styles(self.root)
        self.configurar_ventana()
        self.crear_interfaz()
        self.cargar_datos()
        self.root.bind('<Escape>', lambda e: self.root.destroy())
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        self.root.title("Configuración del Sistema - Comercializadora Añez F.P.")
        self.root.geometry("950x650")
        self.root.minsize(850, 550)
        self.root.configure(bg=COLORS['bg_dark'])
    
    def crear_interfaz(self):
        """Construye toda la interfaz"""
        
        # ===== HEADER =====
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'], height=60)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        tk.Label(
            frame_header, text=f"{ICONS['config']} CONFIGURACIÓN DEL SISTEMA",
            font=FONTS['title_lg'], bg=COLORS['bg_header'], fg=COLORS['warning']
        ).pack(side=tk.LEFT, padx=20, pady=15)
        
        # ===== NOTEBOOK (PESTAÑAS) =====
        style = ttk.Style()
        style.configure('Dark.TNotebook', background=COLORS['bg_dark'])
        style.configure('Dark.TNotebook.Tab', padding=[15, 8], font=FONTS['body_bold'])
        
        self.notebook = ttk.Notebook(self.root, style='Dark.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Tab 1: Tasa del Dólar
        self.tab_moneda = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(self.tab_moneda, text="     Tasa del Dólar     ")
        self._crear_tab_moneda()
        
        # Tab 2: Usuarios
        self.tab_usuarios = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(self.tab_usuarios, text="     Usuarios     ")
        self._crear_tab_usuarios()
        
        # Tab 3: Apariencia
        self.tab_apariencia = tk.Frame(self.notebook, bg=COLORS['bg_dark'])
        self.notebook.add(self.tab_apariencia, text="     Apariencia     ")
        self._crear_tab_apariencia()
    
    def _crear_tab_moneda(self):
        """Crea el contenido de la pestaña de moneda"""
        frame_central = tk.Frame(self.tab_moneda, bg=COLORS['bg_card'])
        frame_central.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)
        
        # Título
        tk.Label(
            frame_central, text=f"{ICONS['money']} Configuración de Tasa de Cambio",
            font=FONTS['title_lg'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(pady=(30, 20))
        
        # Tasa actual
        frame_tasa = tk.Frame(frame_central, bg=COLORS['bg_input'], padx=40, pady=30)
        frame_tasa.pack(pady=20)
        
        tk.Label(
            frame_tasa, text="Tasa actual del dólar:",
            font=FONTS['body'], bg=COLORS['bg_input'], fg=COLORS['text_secondary']
        ).pack()
        
        self.label_tasa_actual = tk.Label(
            frame_tasa, text="1 USD = Bs. 37.00",
            font=(FONT_FAMILY, 32, 'bold'), bg=COLORS['bg_input'], fg=COLORS['accent']
        )
        self.label_tasa_actual.pack(pady=10)
        
        # ===== CONSULTA AUTOMÁTICA BCV =====
        frame_bcv = tk.Frame(frame_central, bg=COLORS['bg_card'])
        frame_bcv.pack(pady=(10, 5))
        
        self.btn_bcv = create_styled_button(
            frame_bcv, text=f"{ICONS['refresh']} Consultar BCV",
            command=self.consultar_bcv,
            style_type='primary', width=18, height=1
        )
        self.btn_bcv.pack(side=tk.LEFT, padx=5)
        
        self.label_bcv_status = tk.Label(
            frame_bcv, text="",
            font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_secondary']
        )
        self.label_bcv_status.pack(side=tk.LEFT, padx=10)
        
        # Última consulta BCV
        ultima = self.config_model.obtener_ultima_consulta_bcv()
        self.label_ultima_bcv = tk.Label(
            frame_central,
            text=f"Última consulta BCV: {ultima}",
            font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_muted']
        )
        self.label_ultima_bcv.pack(pady=(0, 10))
        
        # Nueva tasa (manual)
        frame_nueva = tk.Frame(frame_central, bg=COLORS['bg_card'])
        frame_nueva.pack(pady=20)
        
        tk.Label(
            frame_nueva, text="Nueva tasa (Bs por 1 USD):",
            font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary']
        ).pack(side=tk.LEFT, padx=10)
        
        self.entry_nueva_tasa = tk.Entry(
            frame_nueva, font=FONTS['title_md'], width=12,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat',
            justify=tk.CENTER
        )
        self.entry_nueva_tasa.pack(side=tk.LEFT, padx=10, ipady=8)
        
        btn_guardar = create_styled_button(
            frame_nueva, text=f"{ICONS['save']} Guardar Tasa", command=self.guardar_tasa_dolar,
            style_type='success', width=14, height=1
        )
        btn_guardar.pack(side=tk.LEFT, padx=10)
        
        # Ejemplo
        frame_ejemplo = tk.Frame(frame_central, bg=COLORS['success'], padx=20, pady=15)
        frame_ejemplo.pack(fill=tk.X, padx=40, pady=20)
        
        tk.Label(
            frame_ejemplo, text=f"{ICONS['pin']} Ejemplo: Un producto de Bs. 100.00 se mostrará como:",
            font=FONTS['small'], bg=COLORS['success'], fg='white'
        ).pack()
        
        self.label_ejemplo = tk.Label(
            frame_ejemplo, text="Bs. 100.00 ($2.70)",
            font=FONTS['body_bold'], bg=COLORS['success'], fg='white'
        )
        self.label_ejemplo.pack()
    
    def _crear_tab_usuarios(self):
        """Crea el contenido de la pestaña de usuarios"""
        
        # Botones superiores
        frame_acciones = tk.Frame(self.tab_usuarios, bg=COLORS['bg_card'])
        frame_acciones.pack(fill=tk.X, padx=10, pady=(10, 0))
        
        inner_acc = tk.Frame(frame_acciones, bg=COLORS['bg_card'])
        inner_acc.pack(fill=tk.X, padx=15, pady=12)
        
        btn_nuevo = create_styled_button(
            inner_acc, text=f"{ICONS['add']} Nuevo Usuario", command=self.crear_usuario,
            style_type='success', width=14, height=1
        )
        btn_nuevo.pack(side=tk.LEFT, padx=3)
        
        btn_refresh = create_styled_button(
            inner_acc, text=f"{ICONS['refresh']} Actualizar", command=self.cargar_usuarios,
            style_type='secondary', width=12, height=1
        )
        btn_refresh.pack(side=tk.LEFT, padx=3)
        
        # Tabla
        frame_tabla = tk.Frame(self.tab_usuarios, bg=COLORS['bg_card'])
        frame_tabla.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        frame_tree = tk.Frame(frame_tabla, bg=COLORS['bg_card'])
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))
        
        columnas = ("ID", "Nombre", "Usuario", "Rol", "Estado")
        self.tree_usuarios = ttk.Treeview(
            frame_tree, columns=columnas, show="headings", style='Modern.Treeview'
        )
        
        for col in columnas:
            self.tree_usuarios.heading(col, text=col)
        
        self.tree_usuarios.column("ID", width=50, anchor=tk.CENTER)
        self.tree_usuarios.column("Nombre", width=250, anchor=tk.W)
        self.tree_usuarios.column("Usuario", width=150, anchor=tk.CENTER)
        self.tree_usuarios.column("Rol", width=120, anchor=tk.CENTER)
        self.tree_usuarios.column("Estado", width=100, anchor=tk.CENTER)
        
        scroll = ttk.Scrollbar(frame_tree, orient=tk.VERTICAL, command=self.tree_usuarios.yview)
        self.tree_usuarios.configure(yscrollcommand=scroll.set)
        
        self.tree_usuarios.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Acciones de usuario
        frame_acc_user = tk.Frame(self.tab_usuarios, bg=COLORS['bg_card'])
        frame_acc_user.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        inner_acc_user = tk.Frame(frame_acc_user, bg=COLORS['bg_card'])
        inner_acc_user.pack(fill=tk.X, padx=15, pady=12)
        
        btn_pass = create_styled_button(
            inner_acc_user, text=f"{ICONS['key']} Cambiar Contraseña", command=self.cambiar_contrasena_usuario,
            style_type='primary', width=18, height=1
        )
        btn_pass.pack(side=tk.LEFT, padx=3)
        
        btn_seguridad = create_styled_button(
            inner_acc_user, text=f"{ICONS['config']} Config. Seguridad", command=self.configurar_seguridad_usuario,
            style_type='info', width=18, height=1
        )
        btn_seguridad.pack(side=tk.LEFT, padx=3)
        
        btn_desact = create_styled_button(
            inner_acc_user, text=f"{ICONS['block']} Desactivar Usuario", command=self.desactivar_usuario,
            style_type='danger', width=16, height=1
        )
        btn_desact.pack(side=tk.LEFT, padx=3)
    
    def cargar_datos(self):
        """Carga todos los datos iniciales"""
        self.actualizar_display_tasa()
        self.cargar_usuarios()
    
    def actualizar_display_tasa(self):
        """Actualiza la visualización de la tasa del dólar"""
        tasa = self.config_model.obtener_tasa_dolar()
        self.label_tasa_actual.config(text=f"1 USD = Bs. {tasa:.2f}")
        
        precio_ejemplo = 100.00
        precio_usd = precio_ejemplo / tasa
        self.label_ejemplo.config(text=f"Bs. {precio_ejemplo:.2f} (${precio_usd:.2f})")
        
        self.entry_nueva_tasa.delete(0, tk.END)
        self.entry_nueva_tasa.insert(0, f"{tasa:.2f}")
    
    def guardar_tasa_dolar(self):
        """Guarda la nueva tasa del dólar"""
        try:
            nueva_tasa = float(self.entry_nueva_tasa.get().strip())
        except ValueError:
            DarkMessageBox.show_error(self.root, "Error", "Ingrese un número válido")
            return
        
        if nueva_tasa <= 0:
            DarkMessageBox.show_error(self.root, "Error", "La tasa debe ser mayor a 0")
            return
        
        if self.config_model.establecer_tasa_dolar(nueva_tasa):
            DarkMessageBox.show_info(self.root, "Éxito", f"Tasa actualizada a Bs. {nueva_tasa:.2f}")
            self.actualizar_display_tasa()
        else:
            DarkMessageBox.show_error(self.root, "Error", "No se pudo guardar la tasa")
    
    def consultar_bcv(self):
        """Consulta la tasa BCV en un hilo separado para no congelar la UI"""
        # Desactivar botón y mostrar estado
        self.btn_bcv.config(state='disabled', text=f"{ICONS['refresh']} Consultando...")
        self.label_bcv_status.config(text="Conectando con bcv.org.ve...", fg=COLORS['warning'])
        
        def _consultar():
            # Solo hacer el scraping HTTP aquí (NO tocar la BD)
            from utils.bcv_scraper import obtener_tasa_bcv
            resultado = obtener_tasa_bcv()
            # Volver al hilo principal de Tkinter para guardar en BD y actualizar UI
            self.root.after(0, lambda: self._procesar_resultado_bcv(resultado))
        
        hilo = threading.Thread(target=_consultar, daemon=True)
        hilo.start()
    
    def _procesar_resultado_bcv(self, resultado: dict):
        """Procesa el resultado de la consulta BCV (ejecutado en hilo principal)"""
        # Reactivar botón
        self.btn_bcv.config(state='normal', text=f"{ICONS['refresh']} Consultar BCV")
        
        if resultado['exito'] and resultado['tasa']:
            # Guardar en BD desde el hilo principal (evita error SQLite)
            guardado = self.config_model.establecer_tasa_dolar(resultado['tasa'])
            
            if guardado:
                self.config_model.establecer(
                    'ultima_consulta_bcv',
                    resultado['fecha_consulta'],
                    'Fecha de última consulta automática al BCV'
                )
                self.label_bcv_status.config(
                    text=f"✓ Tasa actualizada: Bs. {resultado['tasa']:.4f}",
                    fg=COLORS['success']
                )
                self.actualizar_display_tasa()
                self.label_ultima_bcv.config(
                    text=f"Última consulta BCV: {resultado['fecha_consulta']}"
                )
                DarkMessageBox.show_info(
                    self.root, "Tasa BCV Actualizada",
                    f"La tasa del dólar ha sido actualizada desde el BCV.\n\n"
                    f"Nueva tasa: Bs. {resultado['tasa']:.4f} por 1 USD\n"
                    f"Fecha: {resultado['fecha_consulta']}"
                )
            else:
                self.label_bcv_status.config(
                    text="✗ Error al guardar", fg=COLORS['danger']
                )
                DarkMessageBox.show_error(
                    self.root, "Error",
                    "Se obtuvo la tasa del BCV pero no se pudo guardar en la base de datos."
                )
        else:
            self.label_bcv_status.config(
                text="✗ Error al consultar", fg=COLORS['danger']
            )
            DarkMessageBox.show_error(
                self.root, "Error BCV",
                f"No se pudo obtener la tasa del BCV.\n\n{resultado['mensaje']}"
            )
    
    def cargar_usuarios(self):
        """Carga lista de usuarios en la tabla"""
        self.tree_usuarios.delete(*self.tree_usuarios.get_children())
        usuarios = self.usuario_model.listar_activos()
        
        for user in usuarios:
            estado = "Activo" if user.get('activo', 1) == 1 else "Inactivo"
            self.tree_usuarios.insert("", tk.END, values=(
                user['id_usuario'],
                user['nombre_completo'],
                user['usuario'],
                user['rol'].capitalize(),
                estado
            ))
    
    def crear_usuario(self):
        """Abre diálogo para crear nuevo usuario con configuración de seguridad"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Crear Nuevo Usuario")
        dialog.geometry("500x720")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # --- Frame scrollable ---
        canvas = tk.Canvas(dialog, bg=COLORS['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        frame = tk.Frame(canvas, bg=COLORS['bg_card'], padx=35, pady=25)
        
        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw", width=460)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Bind mousewheel
        def _on_mousewheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # --- Título ---
        tk.Label(frame, text="Crear Nuevo Usuario", font=FONTS['title_md'],
                 bg=COLORS['bg_card'], fg=COLORS['accent']).pack(pady=(0, 15), anchor='w')
        
        # --- Datos básicos ---
        tk.Label(frame, text="Paso 1: DATOS DE ACCESO", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(anchor='w', pady=(5, 8))
        
        tk.Label(frame, text="Contraseña: 8 a 16 caracteres.\nPermitidos: letras, números y @, #, $, %, &, !, ?",
                 font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_muted'], justify=tk.LEFT).pack(anchor='w', pady=(0, 10))
        
        campos = [
            ("Nombre Completo:", "nombre", False),
            ("Usuario:", "usuario", False),
            ("Contraseña:", "contrasena", True),
            ("Confirmar:", "confirmar", True)
        ]
        
        entries = {}
        for label_text, key, oculto in campos:
            tk.Label(frame, text=label_text, font=FONTS['body'],
                     bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
            
            entry_frame = tk.Frame(frame, bg=COLORS['bg_card'])
            entry_frame.pack(fill=tk.X, pady=(0, 5))
            
            entry = tk.Entry(
                entry_frame, font=FONTS['body'],
                bg=COLORS['bg_input'], fg=COLORS['text_primary'],
                insertbackground=COLORS['text_primary'], relief='flat'
            )
            if oculto:
                entry.config(show="●")
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
            
            if oculto:
                # Botón ojo para campos de contraseña
                show_var = tk.BooleanVar(value=False)
                def make_toggle(e=entry, sv=show_var):
                    def toggle():
                        if sv.get():
                            e.config(show="●")
                            sv.set(False)
                        else:
                            e.config(show="")
                            sv.set(True)
                    return toggle
                
                tk.Button(
                    entry_frame, text="👁", font=(FONT_FAMILY, 10),
                    bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
                    relief='flat', cursor='hand2', bd=0, width=3,
                    command=make_toggle()
                ).pack(side=tk.RIGHT, ipady=6)
            
            entries[key] = entry
        
        # --- Rol ---
        tk.Label(frame, text="Rol:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        combo_rol = ttk.Combobox(frame, values=["vendedor", "administrador"],
                                  width=25, state="readonly")
        combo_rol.set("vendedor")
        combo_rol.pack(anchor='w', pady=(0, 10))
        
        # --- Separador ---
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(fill=tk.X, pady=10)
        
        # --- Segunda parte: Preguntas de seguridad ---
        tk.Label(frame, text="Paso 2: RECUPERACIÓN DE CONTRASEÑA", font=FONTS['small_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(anchor='w', pady=(5, 8))
        
        tk.Label(frame, text="Pregunta de Seguridad 1:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        
        preguntas_predefinidas_1 = [
            "¿Cuál es el nombre de su primera mascota?",
            "¿En qué ciudad nació?",
            "¿Cuál es el nombre de su madre?",
            "¿Cuál es su comida favorita?",
            "¿Cómo se llama su mejor amigo de la infancia?"
        ]
        combo_pregunta = ttk.Combobox(frame, values=preguntas_predefinidas_1, width=40)
        combo_pregunta.set(preguntas_predefinidas_1[0])
        combo_pregunta.pack(anchor='w', pady=(0, 5))
        
        tk.Label(frame, text="Respuesta 1:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        
        resp_frame = tk.Frame(frame, bg=COLORS['bg_card'])
        resp_frame.pack(fill=tk.X, pady=(0, 5))
        
        entry_respuesta = tk.Entry(
            resp_frame, font=FONTS['body'], show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        entry_respuesta.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        
        resp_show = tk.BooleanVar(value=False)
        def toggle_resp():
            if resp_show.get():
                entry_respuesta.config(show="●")
                resp_show.set(False)
            else:
                entry_respuesta.config(show="")
                resp_show.set(True)
        
        tk.Button(
            resp_frame, text="👁", font=(FONT_FAMILY, 10),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', bd=0, width=3,
            command=toggle_resp
        ).pack(side=tk.RIGHT, ipady=6)
        
        # --- Pregunta 2 ---
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(fill=tk.X, pady=5)
        
        tk.Label(frame, text="Pregunta de Seguridad 2:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        
        preguntas_predefinidas_2 = [
            "¿Cuál es su color favorito?",
            "¿En qué año se graduó?",
            "¿Cuál es el nombre de su colegio?",
            "¿Cuál es su película favorita?",
            "¿Cuál es su número de la suerte?"
        ]
        combo_pregunta_2 = ttk.Combobox(frame, values=preguntas_predefinidas_2, width=40)
        combo_pregunta_2.set(preguntas_predefinidas_2[0])
        combo_pregunta_2.pack(anchor='w', pady=(0, 5))
        
        tk.Label(frame, text="Respuesta 2:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        
        resp_frame_2 = tk.Frame(frame, bg=COLORS['bg_card'])
        resp_frame_2.pack(fill=tk.X, pady=(0, 5))
        
        entry_respuesta_2 = tk.Entry(
            resp_frame_2, font=FONTS['body'], show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        entry_respuesta_2.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        
        resp2_show = tk.BooleanVar(value=False)
        def toggle_resp2():
            if resp2_show.get():
                entry_respuesta_2.config(show="●")
                resp2_show.set(False)
            else:
                entry_respuesta_2.config(show="")
                resp2_show.set(True)
        
        tk.Button(
            resp_frame_2, text="👁", font=(FONT_FAMILY, 10),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', bd=0, width=3,
            command=toggle_resp2
        ).pack(side=tk.RIGHT, ipady=6)
        
        tk.Label(frame, text="(Ambas preguntas son necesarias para recuperar la contraseña)",
                 font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_muted']).pack(anchor='w')
        
        # --- Guardar ---
        def guardar():
            nombre = entries["nombre"].get().strip()
            usuario = entries["usuario"].get().strip()
            contrasena = entries["contrasena"].get()
            confirmar = entries["confirmar"].get()
            rol = combo_rol.get()
            pregunta = combo_pregunta.get().strip()
            respuesta = entry_respuesta.get().strip()
            
            if not all([nombre, usuario, contrasena]):
                DarkMessageBox.show_error(dialog, "Error", "Complete todos los campos obligatorios")
                return
            
            if contrasena != confirmar:
                DarkMessageBox.show_error(dialog, "Error", "Las contraseñas no coinciden")
                return
            
            import re
            if len(contrasena) < 8 or len(contrasena) > 16:
                DarkMessageBox.show_error(dialog, "Error", "La contraseña debe tener entre 8 y 16 caracteres")
                return
            
            if not re.match(r'^[A-Za-z0-9@#\$%&!?]+$', contrasena):
                DarkMessageBox.show_error(dialog, "Error", "Caracteres especiales no permitidos en la contraseña.\nSolo se permiten: @, #, $, %, &, !, ?")
                return
            
            # Crear usuario
            if not self.usuario_model.crear_usuario(nombre, usuario, contrasena, rol):
                DarkMessageBox.show_error(dialog, "Error", "No se pudo crear el usuario.\n¿El nombre de usuario ya existe?")
                return
            
            # Obtener el ID del usuario recién creado
            usuarios = self.usuario_model.listar_activos()
            nuevo_user = next((u for u in usuarios if u['usuario'] == usuario), None)
            
            if not nuevo_user:
                DarkMessageBox.show_info(dialog, "Éxito Parcial",
                    f"Usuario '{usuario}' creado, pero no se pudo configurar la recuperación.")
                dialog.destroy()
                self.cargar_usuarios()
                return
            
            id_nuevo = nuevo_user['id_usuario']
            
            # Configurar preguntas de seguridad
            pregunta = combo_pregunta.get().strip()
            respuesta = entry_respuesta.get().strip()
            pregunta_2 = combo_pregunta_2.get().strip()
            respuesta_2 = entry_respuesta_2.get().strip()
            
            if pregunta and respuesta and pregunta_2 and respuesta_2:
                self.usuario_model.configurar_pregunta_seguridad(
                    id_nuevo, pregunta, respuesta, pregunta_2, respuesta_2
                )
            
            canvas.unbind_all("<MouseWheel>")
            DarkMessageBox.show_info(dialog, "Éxito", f"Usuario '{usuario}' creado exitosamente")
            dialog.destroy()
            self.cargar_usuarios()
        
        btn_guardar = create_styled_button(
            frame, text=f"{ICONS['save']} Crear Usuario", command=guardar,
            style_type='success', height=2
        )
        btn_guardar.pack(fill=tk.X, pady=(20, 10))
        
        # Limpieza al cerrar
        def on_close():
            canvas.unbind_all("<MouseWheel>")
            dialog.destroy()
        dialog.protocol("WM_DELETE_WINDOW", on_close)
    

    def configurar_seguridad_usuario(self):
        """Configura las 2 preguntas de seguridad para un usuario existente"""
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione un usuario de la tabla")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        id_usuario = item['values'][0]
        nombre = item['values'][1]
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Configurar Seguridad — {nombre}")
        dialog.geometry("500x550")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        frame = tk.Frame(dialog, bg=COLORS['bg_card'], padx=30, pady=20)
        frame.pack(expand=True, fill=tk.BOTH, padx=15, pady=15)
        
        tk.Label(frame, text=f"Seguridad de: {nombre}", font=FONTS['title_sm'],
                 bg=COLORS['bg_card'], fg=COLORS['accent']).pack(anchor='w', pady=(0, 15))
        
        preguntas_1 = [
            "¿Cuál es el nombre de su primera mascota?",
            "¿En qué ciudad nació?",
            "¿Cuál es el nombre de su madre?",
            "¿Cuál es su comida favorita?",
            "¿Cómo se llama su mejor amigo de la infancia?"
        ]
        
        preguntas_2 = [
            "¿Cuál es su color favorito?",
            "¿En qué año se graduó?",
            "¿Cuál es el nombre de su colegio?",
            "¿Cuál es su película favorita?",
            "¿Cuál es su número de la suerte?"
        ]
        
        # --- Pregunta 1 ---
        tk.Label(frame, text="Pregunta 1:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        combo_preg_1 = ttk.Combobox(frame, values=preguntas_1, width=45)
        combo_preg_1.set(preguntas_1[0])
        combo_preg_1.pack(anchor='w', pady=(0, 5))
        
        tk.Label(frame, text="Respuesta 1:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        
        resp_frame_1 = tk.Frame(frame, bg=COLORS['bg_card'])
        resp_frame_1.pack(fill=tk.X, pady=(0, 8))
        
        entry_resp_1 = tk.Entry(
            resp_frame_1, font=FONTS['body'], show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        entry_resp_1.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        
        resp1_show = tk.BooleanVar(value=False)
        def toggle_resp1():
            if resp1_show.get():
                entry_resp_1.config(show="●")
                resp1_show.set(False)
            else:
                entry_resp_1.config(show="")
                resp1_show.set(True)
        
        tk.Button(
            resp_frame_1, text="👁", font=(FONT_FAMILY, 10),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', bd=0, width=3,
            command=toggle_resp1
        ).pack(side=tk.RIGHT, ipady=6)
        
        # --- Pregunta 2 ---
        tk.Frame(frame, bg=COLORS['border'], height=1).pack(fill=tk.X, pady=8)
        
        tk.Label(frame, text="Pregunta 2:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        combo_preg_2 = ttk.Combobox(frame, values=preguntas_2, width=45)
        combo_preg_2.set(preguntas_2[0])
        combo_preg_2.pack(anchor='w', pady=(0, 5))
        
        tk.Label(frame, text="Respuesta 2:", font=FONTS['body'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 2))
        
        resp_frame_2 = tk.Frame(frame, bg=COLORS['bg_card'])
        resp_frame_2.pack(fill=tk.X, pady=(0, 8))
        
        entry_resp_2 = tk.Entry(
            resp_frame_2, font=FONTS['body'], show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        entry_resp_2.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        
        resp2_show = tk.BooleanVar(value=False)
        def toggle_resp2():
            if resp2_show.get():
                entry_resp_2.config(show="●")
                resp2_show.set(False)
            else:
                entry_resp_2.config(show="")
                resp2_show.set(True)
        
        tk.Button(
            resp_frame_2, text="👁", font=(FONT_FAMILY, 10),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', bd=0, width=3,
            command=toggle_resp2
        ).pack(side=tk.RIGHT, ipady=6)
        
        def guardar_preguntas():
            pregunta_1 = combo_preg_1.get().strip()
            respuesta_1 = entry_resp_1.get().strip()
            pregunta_2 = combo_preg_2.get().strip()
            respuesta_2 = entry_resp_2.get().strip()
            if not respuesta_1 or not respuesta_2:
                DarkMessageBox.show_warning(dialog, "Campos Vacíos", "Escriba ambas respuestas de seguridad.")
                return
            self.usuario_model.configurar_pregunta_seguridad(
                id_usuario, pregunta_1, respuesta_1, pregunta_2, respuesta_2
            )
            DarkMessageBox.show_info(dialog, "Éxito", "Preguntas de seguridad configuradas correctamente.")
            dialog.destroy()
        
        btn_guardar = create_styled_button(
            frame, text="Guardar Preguntas de Seguridad", command=guardar_preguntas,
            style_type='success', height=2
        )
        btn_guardar.pack(fill=tk.X, pady=(15, 5))
    
    def cambiar_contrasena_usuario(self):
        """Cambia contraseña del usuario seleccionado"""
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione un usuario")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        id_usuario = item['values'][0]
        nombre = item['values'][1]
        
        nueva = DarkInputDialog.ask_string(
            self.root,
            "Nueva Contraseña",
            f"Nueva contraseña para {nombre}:"
        )
        
        if nueva and 8 <= len(nueva) <= 16:
            import re
            if not re.match(r'^[A-Za-z0-9@#\$%&!?]+$', nueva):
                DarkMessageBox.show_error(self.root, "Error", "Caracteres no permitidos.\nSolo letras, números y @, #, $, %, &, !, ?")
                return
                
            if self.usuario_model.cambiar_contrasena(id_usuario, nueva):
                DarkMessageBox.show_info(self.root, "Éxito", "Contraseña actualizada")
            else:
                DarkMessageBox.show_error(self.root, "Error", "No se pudo cambiar la contraseña")
        elif nueva:
            DarkMessageBox.show_error(self.root, "Error", "La contraseña debe tener entre 8 y 16 caracteres")
    
    def desactivar_usuario(self):
        """Desactiva el usuario seleccionado"""
        seleccion = self.tree_usuarios.selection()
        if not seleccion:
            DarkMessageBox.show_warning(self.root, "Advertencia", "Seleccione un usuario")
            return
        
        item = self.tree_usuarios.item(seleccion[0])
        id_usuario = item['values'][0]
        nombre = item['values'][1]
        
        if id_usuario == self.usuario_actual['id_usuario']:
            DarkMessageBox.show_error(self.root, "Error", "No puede desactivar su propio usuario")
            return
        
        if DarkMessageBox.ask_yes_no(self.root, "Confirmar", f"¿Desactivar usuario '{nombre}'?"):
            if self.usuario_model.desactivar_usuario(id_usuario):
                DarkMessageBox.show_info(self.root, "Éxito", f"Usuario '{nombre}' desactivado")
                self.cargar_usuarios()
            else:
                DarkMessageBox.show_error(self.root, "Error", "No se pudo desactivar el usuario")
    
    # ===== TAB APARIENCIA =====
    
    def _crear_tab_apariencia(self):
        """Crea el contenido de la pestaña de apariencia"""
        frame_central = tk.Frame(self.tab_apariencia, bg=COLORS['bg_card'])
        frame_central.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)
        
        # Título
        tk.Label(
            frame_central, text=f"{ICONS['edit']} Tema de la Aplicación",
            font=FONTS['title_lg'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(pady=(30, 10))
        
        tk.Label(
            frame_central, text="Seleccione el modo de apariencia para la interfaz",
            font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_secondary']
        ).pack(pady=(0, 30))
        
        # Contenedor de opciones
        frame_opciones = tk.Frame(frame_central, bg=COLORS['bg_card'])
        frame_opciones.pack()
        
        tema_actual = ThemeManager.current()
        
        # ===== Opción DARK =====
        self._crear_card_tema(
            frame_opciones, "dark", "Modo Oscuro\n(FinTech Premium)",
            "Esquema OLED con acentos esmeralda.\nIdeal para uso prolongado.",
            bg_preview='#0D1117', fg_preview='#F0F6FC',
            activo=(tema_actual == 'dark')
        )
        
        # Espacio
        tk.Frame(frame_opciones, bg=COLORS['bg_card'], width=30).pack(side=tk.LEFT)
        
        # ===== Opción LIGHT =====
        self._crear_card_tema(
            frame_opciones, "light", "Modo Claro\n(Minimalista)",
            "Alto contraste y claridad visual.\nLegibilidad máxima.",
            bg_preview='#F3F4F6', fg_preview='#111827',
            activo=(tema_actual == 'light')
        )
        
        # Nota
        tk.Label(
            frame_central,
            text="El cambio de tema se aplica al instante",
            font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_muted']
        ).pack(pady=(30, 0))
    
    def _crear_card_tema(self, parent, tema_id, titulo, descripcion, bg_preview, fg_preview, activo):
        """Crea una tarjeta de selección de tema"""
        borde_color = COLORS['accent'] if activo else COLORS['border']
        
        frame_border = tk.Frame(parent, bg=borde_color, padx=3, pady=3)
        frame_border.pack(side=tk.LEFT)
        
        card = tk.Frame(frame_border, bg=COLORS['bg_input'], width=250, height=220, cursor='hand2')
        card.pack()
        card.pack_propagate(False)
        
        # Preview de colores
        preview = tk.Frame(card, bg=bg_preview, height=80)
        preview.pack(fill=tk.X, padx=15, pady=(15, 10))
        preview.pack_propagate(False)
        
        tk.Label(
            preview, text="Aa Bb 123", font=FONTS['title_md'],
            bg=bg_preview, fg=fg_preview
        ).pack(expand=True)
        
        # Título
        tk.Label(
            card, text=titulo, font=FONTS['title_sm'],
            bg=COLORS['bg_input'], fg=COLORS['text_primary']
        ).pack(pady=(5, 3))
        
        # Descripción
        tk.Label(
            card, text=descripcion, font=FONTS['small'],
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            justify=tk.CENTER
        ).pack()
        
        # Indicador activo
        if activo:
            tk.Label(
                card, text=f"{ICONS['confirm']} Activo", font=FONTS['small_bold'],
                bg=COLORS['bg_input'], fg=COLORS['accent']
            ).pack(pady=(8, 0))
        
        # Click handler
        def on_click(e):
            if not activo:
                self.cambiar_tema(tema_id)
        
        for w in [card, preview] + card.winfo_children() + preview.winfo_children():
            w.bind("<Button-1>", on_click)
    
    def cambiar_tema(self, nuevo_tema):
        """Cambia el tema y lo aplica en vivo sin reiniciar"""
        tema_anterior = ThemeManager.current()
        
        if tema_anterior == nuevo_tema:
            return  # Ya está en ese tema
        
        # Guardar preferencia en la BD
        self.config_model.establecer('tema', nuevo_tema, 'Tema de la interfaz (dark/light)')
        
        # Cargar nuevos colores
        ThemeManager.load(nuevo_tema)
        
        # Obtener la ventana raíz REAL (Tk), no solo este Toplevel
        # Esto cubre la ventana principal + todas las ventanas secundarias
        try:
            ventana_raiz = self.root.nametowidget('.')
        except Exception:
            ventana_raiz = self.root.winfo_toplevel()
        
        # Aplicar el tema recursivamente a TODOS los widgets de TODAS las ventanas
        aplicar_tema_recursivo(ventana_raiz, tema_anterior)
        
        # Reconstruir la pestaña de apariencia para reflejar el nuevo estado activo
        for child in self.tab_apariencia.winfo_children():
            child.destroy()
        self._crear_tab_apariencia()

