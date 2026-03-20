"""
Ventana de Login - Diseño Dark Mode

RESPONSABILIDADES:
1. Mostrar formulario de inicio de sesión
2. Validar credenciales con el modelo Usuario
3. Redirigir a la ventana principal si el login es exitoso
"""

import tkinter as tk
import os
from database.database_manager import DatabaseManager
from models.usuario import Usuario
from views.styles import COLORS, FONTS, ICONS, FONT_FAMILY, configure_styles, create_styled_button
from views.ventana_recuperacion import VentanaRecuperacion
from utils.rutas import ruta_recurso
from views.placeholder import add_placeholder
from views.dialogos_dark import DarkMessageBox


class VentanaLogin:
    """
    Primera pantalla que ve el usuario al iniciar el sistema
    
    Componentes:
        - Logo del negocio (placeholder para imagen)
        - Campos de usuario y contraseña
        - Botón de inicio de sesión
    """
    
    # Ruta para el logo del negocio
    LOGO_PATH = ruta_recurso("assets/logo.jpg")
    
    def __init__(self, root: tk.Tk, db_manager: DatabaseManager, callback_exito):
        """
        Constructor
        
        Args:
            root: Ventana raíz de Tkinter
            db_manager: Gestor de base de datos
            callback_exito: Función a llamar cuando el login sea exitoso
        """
        self.root = root
        self.db = db_manager
        self.callback_exito = callback_exito
        self.usuario_model = Usuario(db_manager)
        self.password_visible = False  # Estado del toggle de visibilidad
        
        # Configurar estilos
        configure_styles(self.root)
        
        self.configurar_ventana()
        self.crear_interfaz()
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        self.root.title("Sistema de Ventas - Inicio de Sesión")
        self.root.state('zoomed')
        self.root.configure(bg=COLORS['bg_dark'])
    
    def centrar_ventana(self):
        """Centra la ventana en la pantalla"""
        self.root.update_idletasks()
        
        ancho_ventana = 420
        alto_ventana = 600
        
        ancho_pantalla = self.root.winfo_screenwidth()
        alto_pantalla = self.root.winfo_screenheight()
        
        x = (ancho_pantalla // 2) - (ancho_ventana // 2)
        y = (alto_pantalla // 2) - (alto_ventana // 2)
        
        self.root.geometry(f"{ancho_ventana}x{alto_ventana}+{x}+{y}")
    
    def crear_interfaz(self):
        """Construye todos los elementos visuales en pantalla completa con dos paneles"""
        
        # ===== CONTENEDOR PRINCIPAL =====
        frame_principal = tk.Frame(self.root, bg=COLORS['bg_dark'])
        frame_principal.pack(expand=True, fill=tk.BOTH)
        
        # Grid para dividir la pantalla en dos mitades (Izquierda y Derecha)
        frame_principal.grid_columnconfigure(0, weight=1)
        frame_principal.grid_columnconfigure(1, weight=1)
        frame_principal.grid_rowconfigure(0, weight=1)
        
        # ===== PANEL IZQUIERDO: EMPRESA =====
        panel_izquierdo = tk.Frame(frame_principal, bg=COLORS['bg_footer'])
        panel_izquierdo.grid(row=0, column=0, sticky='nsew')
        
        # Contenedor centrado verticalmente
        inner_izquierdo = tk.Frame(panel_izquierdo, bg=COLORS['bg_footer'])
        inner_izquierdo.place(relx=0.5, rely=0.5, anchor='center')
        
        # Logo de la empresa
        self.frame_logo = tk.Frame(inner_izquierdo, bg=COLORS['bg_footer'], width=180, height=180)
        self.frame_logo.pack(pady=(0, 20))
        self.frame_logo.pack_propagate(False)
        self.cargar_logo()
        
        # Nombre de la empresa
        tk.Label(
            inner_izquierdo,
            text="COMERCIALIZADORA AÑEZ F.P.",
            font=FONTS['title_xl'],
            bg=COLORS['bg_footer'],
            fg=COLORS['text_primary'],
            wraplength=400,
            justify='center'
        ).pack(pady=(10, 5))
        
        # RIF de la empresa
        tk.Label(
            inner_izquierdo,
            text="RIF: J-164673053",
            font=FONTS['title_sm'],
            bg=COLORS['bg_footer'],
            fg=COLORS['text_secondary']
        ).pack(pady=(0, 20))
        
        # ===== PANEL DERECHO: SISTEMA Y LOGIN =====
        panel_derecho = tk.Frame(frame_principal, bg=COLORS['bg_dark'])
        panel_derecho.grid(row=0, column=1, sticky='nsew')
        
        # Contenedor centrado verticalmente
        inner_derecho = tk.Frame(panel_derecho, bg=COLORS['bg_dark'])
        inner_derecho.place(relx=0.5, rely=0.5, anchor='center')
        
        # Nombre y Logo del Programa
        tk.Label(
            inner_derecho,
            text="Ventas Control System",
            font=FONTS['title_lg'],
            bg=COLORS['bg_dark'],
            fg=COLORS['accent']
        ).pack(pady=(0, 5))
        
        # Icono representativo del programa
        tk.Label(
            inner_derecho,
            text=ICONS['money'],
            font=(FONT_FAMILY, 48),
            bg=COLORS['bg_dark'],
            fg=COLORS['accent']
        ).pack(pady=(0, 5))
        
        tk.Label(
            inner_derecho,
            text="Control de Ventas",
            font=FONTS['body'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary']
        ).pack(pady=(0, 30))
        
        # ===== FRAME DE FORMULARIO =====
        frame_formulario = tk.Frame(
            inner_derecho,
            bg=COLORS['bg_card'],
            padx=35,
            pady=30,
            width=400
        )
        frame_formulario.pack()
        
        # Campo de Usuario
        tk.Label(
            frame_formulario,
            text="Usuario:",
            font=FONTS['body_bold'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary']
        ).pack(anchor='w', pady=(0, 5))
        
        self.entry_usuario = tk.Entry(
            frame_formulario,
            font=FONTS['body'],
            width=32,
            bg=COLORS['bg_input'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'],
            relief='flat',
            bd=0
        )
        self.entry_usuario.pack(fill=tk.X, pady=(0, 15), ipady=10)
        self.entry_usuario.focus()
        add_placeholder(self.entry_usuario, "Ingrese su usuario")
        
        # Campo de Contraseña
        tk.Label(
            frame_formulario,
            text="Contraseña:",
            font=FONTS['body_bold'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary']
        ).pack(anchor='w', pady=(0, 5))
        
        # Frame para contraseña + botón de ojo
        frame_password = tk.Frame(frame_formulario, bg=COLORS['bg_input'])
        frame_password.pack(fill=tk.X, pady=(0, 20))
        
        self.entry_contrasena = tk.Entry(
            frame_password,
            font=FONTS['body'],
            bg=COLORS['bg_input'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'],
            relief='flat',
            bd=0,
            show="●"
        )
        self.entry_contrasena.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=10)
        
        self.btn_toggle_pass = tk.Button(
            frame_password,
            text="👁",
            font=(FONT_FAMILY, 11),
            bg=COLORS['bg_input'],
            fg=COLORS['text_secondary'],
            relief='flat',
            cursor='hand2',
            bd=0,
            width=3,
            command=self.toggle_password
        )
        self.btn_toggle_pass.pack(side=tk.RIGHT, ipady=10)
        
        # Permitir login con Enter
        self.entry_usuario.bind("<Return>", lambda e: self.entry_contrasena.focus())
        self.entry_contrasena.bind("<Return>", lambda e: self.iniciar_sesion())
        
        # ===== BOTÓN DE LOGIN =====
        btn_login = create_styled_button(
            frame_formulario,
            text="INICIAR SESIÓN",
            command=self.iniciar_sesion,
            style_type='success',
            height=2
        )
        btn_login.pack(fill=tk.X, pady=(0, 15))
        
        # ===== ENLACES RECUPERAR =====
        frame_enlaces = tk.Frame(frame_formulario, bg=COLORS['bg_card'])
        frame_enlaces.pack(fill=tk.X)
        
        btn_recuperar = tk.Label(
            frame_enlaces,
            text="¿Olvidó su contraseña?",
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent'],
            cursor='hand2'
        )
        btn_recuperar.pack(side=tk.LEFT)
        btn_recuperar.bind("<Button-1>", lambda e: self.abrir_recuperacion())
        btn_recuperar.bind("<Enter>", lambda e: btn_recuperar.config(fg=COLORS['accent_hover']))
        btn_recuperar.bind("<Leave>", lambda e: btn_recuperar.config(fg=COLORS['accent']))
        
        btn_buscar_user = tk.Label(
            frame_enlaces,
            text="¿Olvidó su usuario?",
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_muted'],
            cursor='hand2'
        )
        btn_buscar_user.pack(side=tk.RIGHT)
        btn_buscar_user.bind("<Button-1>", lambda e: self.abrir_buscar_usuario())
        btn_buscar_user.bind("<Enter>", lambda e: btn_buscar_user.config(fg=COLORS['accent']))
        btn_buscar_user.bind("<Leave>", lambda e: btn_buscar_user.config(fg=COLORS['text_muted']))
    
    def cargar_logo(self):
        """
        Intenta cargar el logo del negocio.
        Si no existe, muestra un placeholder con instrucciones.
        """
        logo_cargado = False
        
        # Intentar cargar imagen si existe
        if os.path.exists(self.LOGO_PATH):
            try:
                from PIL import Image, ImageTk
                img = Image.open(self.LOGO_PATH)
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                self.logo_imagen = ImageTk.PhotoImage(img)
                
                label_logo = tk.Label(
                    self.frame_logo,
                    image=self.logo_imagen,
                    bg=COLORS['bg_footer']
                )
                label_logo.pack(expand=True)
                logo_cargado = True
            except Exception as e:
                print(f"Error cargando logo: {e}")
        
        # Si no se cargó, mostrar placeholder
        if not logo_cargado:
            tk.Label(
                self.frame_logo,
                text=ICONS['store'],
                font=(FONT_FAMILY, 72),
                bg=COLORS['bg_footer'],
                fg=COLORS['accent']
            ).pack(expand=True)
            
            # Tooltip para indicar cómo agregar logo
            tk.Label(
                self.frame_logo,
                text="assets/logo.jpg",
                font=FONTS['small'],
                bg=COLORS['bg_footer'],
                fg=COLORS['text_muted']
            ).pack()
    
    def iniciar_sesion(self):
        """Procesa el intento de inicio de sesión"""
        usuario = self.entry_usuario.get().strip()
        contrasena = self.entry_contrasena.get()
        
        # Validar campos vacíos
        if not usuario:
            DarkMessageBox.show_warning(self.root, "Campo Vacío", "Por favor ingrese su usuario")
            self.entry_usuario.focus()
            return
        
        if not contrasena:
            DarkMessageBox.show_warning(self.root, "Campo Vacío", "Por favor ingrese su contraseña")
            self.entry_contrasena.focus()
            return
        
        # Intentar autenticar
        datos_usuario = self.usuario_model.autenticar(usuario, contrasena)
        
        if datos_usuario:
            rol = datos_usuario.get('rol', 'vendedor').lower()
            
            # Verificar si le falta configurar métodos de recuperación
            falta_pregunta = not datos_usuario.get('pregunta_seguridad')
            falta_pregunta_2 = not datos_usuario.get('pregunta_seguridad_2')
            
            if falta_pregunta or falta_pregunta_2:
                DarkMessageBox.show_info(
                    self.root, "Configuración Requerida",
                    "Por seguridad, debe configurar sus preguntas de recuperación antes de continuar."
                )
                self.root.withdraw()
                self._mostrar_setup_seguridad_obligatorio(datos_usuario, falta_pregunta, falta_pregunta_2)
            else:
                self._completar_login(datos_usuario)
        else:
            DarkMessageBox.show_error(
                self.root, "Acceso Denegado",
                "Usuario o contraseña incorrectos.\n"
                "Por favor verifique sus credenciales."
            )
            
            self.entry_contrasena.delete(0, tk.END)
            self.entry_usuario.focus()
            
    def _completar_login(self, datos_usuario):
        """Finaliza el proceso de login exitoso"""
        self.root.deiconify()  # Asegurar que la ventana existe para que el diálogo sea visible
        DarkMessageBox.show_info(
            self.root, "Acceso Concedido",
            f"Bienvenido {datos_usuario['nombre_completo']}\n"
            f"Rol: {datos_usuario['rol'].capitalize()}"
        )
        self.root.withdraw()
        self.callback_exito(datos_usuario)
        
    def _mostrar_setup_seguridad_obligatorio(self, datos_usuario, falta_pregunta, falta_pregunta_2):
        """Obliga al usuario a configurar las 2 preguntas de recuperación"""
        from tkinter import ttk
        
        id_usuario = datos_usuario['id_usuario']
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Configuración de Seguridad Obligatoria")
        dialog.geometry("500x620")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.resizable(False, False)
        
        dialog.grab_set()
        dialog.lift()
        dialog.focus_force()
        
        def al_cerrar():
            DarkMessageBox.show_error(dialog, "Cancelado", "Debe configurar la seguridad para entrar.")
            dialog.destroy()
            self.root.deiconify()
        dialog.protocol("WM_DELETE_WINDOW", al_cerrar)
        
        frame = tk.Frame(dialog, bg=COLORS['bg_card'], padx=30, pady=25)
        frame.pack(expand=True, fill=tk.BOTH, padx=15, pady=15)
        
        tk.Label(frame, text="Configuración de Seguridad", font=FONTS['title_sm'],
                 bg=COLORS['bg_card'], fg=COLORS['accent']).pack(anchor='w', pady=(0, 5))
                 
        tk.Label(frame, text="Paso 1 de 1: Preguntas de Seguridad", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_secondary']).pack(anchor='w', pady=(0, 10))
        
        tk.Label(frame, text="Complete estas 2 preguntas. Serán su única forma de\nrecuperar la contraseña si la olvida. Elija respuestas\nque solo usted conozca.",
                 font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['warning'],
                 justify=tk.LEFT).pack(anchor='w', pady=(0, 15))
        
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
        
        frame_resp1 = tk.Frame(frame, bg=COLORS['bg_card'])
        frame_resp1.pack(fill=tk.X, pady=(0, 8))
        
        entry_resp_1 = tk.Entry(
            frame_resp1, font=FONTS['body'], show="●",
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
            frame_resp1, text="👁", font=(FONT_FAMILY, 10),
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
        
        frame_resp2 = tk.Frame(frame, bg=COLORS['bg_card'])
        frame_resp2.pack(fill=tk.X, pady=(0, 8))
        
        entry_resp_2 = tk.Entry(
            frame_resp2, font=FONTS['body'], show="●",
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
            frame_resp2, text="👁", font=(FONT_FAMILY, 10),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', bd=0, width=3,
            command=toggle_resp2
        ).pack(side=tk.RIGHT, ipady=6)
        
        tk.Frame(frame, bg=COLORS['bg_card']).pack(expand=True, fill=tk.BOTH)
        
        def guardar_y_continuar():
            respuesta_1 = entry_resp_1.get().strip()
            respuesta_2 = entry_resp_2.get().strip()
            if not respuesta_1 or not respuesta_2:
                DarkMessageBox.show_warning(dialog, "Campos Vacíos", "Debe responder ambas preguntas de seguridad.")
                return
            
            pregunta_1 = combo_preg_1.get().strip()
            pregunta_2 = combo_preg_2.get().strip()
            
            self.usuario_model.configurar_pregunta_seguridad(
                id_usuario, pregunta_1, respuesta_1, pregunta_2, respuesta_2
            )
            
            dialog.destroy()
            self._completar_login(datos_usuario)
        
        btn_continuar = create_styled_button(
            frame, text="Guardar y Continuar", command=guardar_y_continuar,
            style_type='success', height=2
        )
        btn_continuar.pack(fill=tk.X, pady=(15, 0))
    
    def toggle_password(self):
        """Alterna la visibilidad de la contraseña en el campo de login"""
        if self.password_visible:
            self.entry_contrasena.config(show="●")
            self.password_visible = False
        else:
            self.entry_contrasena.config(show="")
            self.password_visible = True
    
    def abrir_recuperacion(self):
        """Abre la ventana de recuperación de contraseñas"""
        self.root.withdraw()  # Ocultar login
        
        def volver_al_login():
            self.root.deiconify()  # Mostrar login de nuevo
        
        VentanaRecuperacion(self.root, self.db, volver_al_login)
    
    def abrir_buscar_usuario(self):
        """Abre un diálogo para buscar el nombre de usuario por nombre completo"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Buscar mi Usuario")
        dialog.geometry("400x350")
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        frame = tk.Frame(dialog, bg=COLORS['bg_card'], padx=25, pady=20)
        frame.pack(expand=True, fill=tk.BOTH, padx=15, pady=15)
        
        tk.Label(frame, text="Buscar mi Usuario", font=FONTS['title_sm'],
                 bg=COLORS['bg_card'], fg=COLORS['accent']).pack(pady=(0, 10))
        
        tk.Label(frame, text="Escriba su nombre (o parte de él):",
                 font=FONTS['body'], bg=COLORS['bg_card'],
                 fg=COLORS['text_primary']).pack(anchor='w', pady=(5, 3))
        
        entry_nombre = tk.Entry(
            frame, font=FONTS['body'],
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        entry_nombre.pack(fill=tk.X, ipady=8, pady=(0, 10))
        entry_nombre.focus()
        
        # Área de resultados
        label_resultado = tk.Label(
            frame, text="", font=FONTS['body'],
            bg=COLORS['bg_card'], fg=COLORS['text_primary'],
            justify=tk.LEFT, wraplength=340
        )
        label_resultado.pack(fill=tk.X, pady=5)
        
        def buscar():
            nombre = entry_nombre.get().strip()
            if not nombre:
                DarkMessageBox.show_warning(dialog, "Campo Vacío", "Escriba su nombre para buscar.")
                return
            
            resultados = self.usuario_model.buscar_por_nombre(nombre)
            if resultados:
                texto = ""
                for r in resultados:
                    texto += f"• {r['nombre_completo']}\n   Usuario: {r['usuario']}  ({r['rol']})\n\n"
                label_resultado.config(text=texto, fg=COLORS['accent'])
            else:
                label_resultado.config(
                    text="No se encontró ningún usuario con ese nombre.",
                    fg=COLORS['danger']
                )
        
        from views.styles import create_styled_button as csb
        btn_buscar = csb(frame, text="Buscar", command=buscar,
                         style_type='info', height=1)
        btn_buscar.pack(fill=tk.X, pady=(0, 5))
        
        entry_nombre.bind("<Return>", lambda e: buscar())