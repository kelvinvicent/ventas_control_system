"""
Ventana de Recuperación de Contraseñas - Rescate Rápido con 2 Preguntas

RESPONSABILIDADES:
1. Rescate Rápido: 2 preguntas de seguridad (administradores y cajeros)
2. Formulario de cambio de contraseña tras recuperación exitosa

SEGURIDAD:
- Las respuestas se estandarizan (trim+lower) antes de comparar
- Nunca se exponen hashes en la interfaz
"""

import tkinter as tk
from database.database_manager import DatabaseManager
from models.usuario import Usuario
from views.styles import COLORS, FONTS, FONT_FAMILY, create_styled_button
from views.dialogos_dark import DarkMessageBox
from utils.seguridad import hash_password


class VentanaRecuperacion(tk.Toplevel):
    """
    Ventana de recuperación con 2 preguntas de seguridad.
    
    Se abre desde VentanaLogin cuando el usuario hace clic en
    '¿Olvidó su contraseña?'. Tras recuperación exitosa,
    permite cambiar la contraseña y vuelve al login.
    """
    
    def __init__(self, parent: tk.Tk, db_manager: DatabaseManager, callback_volver):
        super().__init__(parent)
        self.parent = parent
        self.db = db_manager
        self.callback_volver = callback_volver
        self.usuario_model = Usuario(db_manager)
        
        self.id_usuario_recuperado = None
        
        self.configurar_ventana()
        self.crear_interfaz()
        
        self.protocol("WM_DELETE_WINDOW", self.volver_al_login)
    
    def configurar_ventana(self):
        self.title("Recuperación de Acceso - POS Añez")
        self.geometry("500x650")
        self.resizable(False, False)
        self.configure(bg=COLORS['bg_dark'])
        self.centrar_ventana()
    
    def centrar_ventana(self):
        self.update_idletasks()
        ancho, alto = 500, 650
        x = (self.winfo_screenwidth() // 2) - (ancho // 2)
        y = (self.winfo_screenheight() // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
    
    def crear_interfaz(self):
        """Construye toda la interfaz"""
        
        # === TÍTULO ===
        frame_titulo = tk.Frame(self, bg=COLORS['bg_dark'])
        frame_titulo.pack(fill=tk.X, padx=20, pady=(15, 5))
        
        tk.Label(
            frame_titulo,
            text="⚷  Recuperación de Acceso",
            font=FONTS['title_lg'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_primary']
        ).pack(anchor='w')
        
        tk.Label(
            frame_titulo,
            text="Ingrese su usuario y responda las 2 preguntas de seguridad.",
            font=FONTS['small'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary']
        ).pack(anchor='w', pady=(2, 0))
        
        # === FORMULARIO ===
        frame_form = tk.Frame(self, bg=COLORS['bg_card'])
        frame_form.pack(expand=True, fill=tk.BOTH, padx=15, pady=10)
        
        pad = {'padx': 20, 'pady': 5}
        
        tk.Label(
            frame_form,
            text="Rescate Rápido",
            font=FONTS['title_sm'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent']
        ).pack(pady=(15, 5))
        
        # Campo de usuario
        tk.Label(frame_form, text="Usuario:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', **pad)
        
        self.entry_usuario = tk.Entry(
            frame_form, font=FONTS['body'], width=35,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_usuario.pack(fill=tk.X, **pad, ipady=8)
        
        # Botón buscar preguntas
        btn_buscar = create_styled_button(
            frame_form, text="Buscar Preguntas",
            command=self.buscar_preguntas, style_type='info', height=1
        )
        btn_buscar.pack(fill=tk.X, **pad)
        
        # Label de la pregunta 1
        self.label_pregunta_1 = tk.Label(
            frame_form, text="", font=FONTS['body'],
            bg=COLORS['bg_card'], fg=COLORS['warning'],
            wraplength=400, anchor='w', justify=tk.LEFT
        )
        self.label_pregunta_1.pack(fill=tk.X, **pad)
        
        # Campo de respuesta 1
        tk.Label(frame_form, text="Respuesta 1:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', **pad)
        
        frame_resp1 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_resp1.pack(fill=tk.X, **pad)
        
        self.entry_respuesta_1 = tk.Entry(
            frame_resp1, font=FONTS['body'], width=30, show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_respuesta_1.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        
        self.r1_show = False
        tk.Button(
            frame_resp1, text="👁", font=(FONT_FAMILY, 12),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', width=3,
            command=lambda: self._toggle_vis(self.entry_respuesta_1, 'r1')
        ).pack(side=tk.RIGHT, ipady=8)
        
        # Label de la pregunta 2
        self.label_pregunta_2 = tk.Label(
            frame_form, text="", font=FONTS['body'],
            bg=COLORS['bg_card'], fg=COLORS['warning'],
            wraplength=400, anchor='w', justify=tk.LEFT
        )
        self.label_pregunta_2.pack(fill=tk.X, **pad)
        
        # Campo de respuesta 2
        tk.Label(frame_form, text="Respuesta 2:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', **pad)
        
        frame_resp2 = tk.Frame(frame_form, bg=COLORS['bg_card'])
        frame_resp2.pack(fill=tk.X, **pad)
        
        self.entry_respuesta_2 = tk.Entry(
            frame_resp2, font=FONTS['body'], width=30, show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_respuesta_2.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        
        self.r2_show = False
        tk.Button(
            frame_resp2, text="👁", font=(FONT_FAMILY, 12),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', width=3,
            command=lambda: self._toggle_vis(self.entry_respuesta_2, 'r2')
        ).pack(side=tk.RIGHT, ipady=8)
        
        # Botón verificar
        btn_verificar = create_styled_button(
            frame_form, text="Verificar y Recuperar",
            command=self.validar_respuestas, style_type='success', height=2
        )
        btn_verificar.pack(fill=tk.X, padx=20, pady=(10, 15))
        
        # === BOTÓN VOLVER ===
        frame_bottom = tk.Frame(self, bg=COLORS['bg_dark'])
        frame_bottom.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        btn_volver = create_styled_button(
            frame_bottom,
            text="← Volver al Inicio de Sesión",
            command=self.volver_al_login,
            style_type='secondary',
            height=1
        )
        btn_volver.pack(fill=tk.X)
    
    # ================================================================
    # TOGGLE DE VISIBILIDAD
    # ================================================================
    def _toggle_vis(self, entry_widget, attr_prefix):
        attr_name = f"{attr_prefix}_show"
        estado_actual = getattr(self, attr_name, False)
        
        if estado_actual:
            entry_widget.config(show="●")
            setattr(self, attr_name, False)
        else:
            entry_widget.config(show="")
            setattr(self, attr_name, True)
    
    # ================================================================
    # VALIDACIONES
    # ================================================================
    def buscar_preguntas(self):
        """Busca las 2 preguntas de seguridad del usuario ingresado"""
        usuario = self.entry_usuario.get().strip()
        if not usuario:
            DarkMessageBox.show_warning(self, "Campo Vacío", "Ingrese su nombre de usuario.")
            self.entry_usuario.focus()
            return
        
        datos = self.usuario_model.obtener_pregunta_seguridad(usuario)
        if datos:
            self.label_pregunta_1.config(text=f"Pregunta 1: {datos['pregunta_seguridad']}")
            
            if datos.get('pregunta_seguridad_2'):
                self.label_pregunta_2.config(text=f"Pregunta 2: {datos['pregunta_seguridad_2']}")
            else:
                self.label_pregunta_2.config(text="Pregunta 2: (No configurada)")
            
            self.entry_respuesta_1.focus()
        else:
            self.label_pregunta_1.config(text="")
            self.label_pregunta_2.config(text="")
            DarkMessageBox.show_error(
                self, "Sin Preguntas",
                "Este usuario no tiene preguntas de seguridad configuradas\n"
                "o no existe en el sistema."
            )
    
    def validar_respuestas(self):
        """Valida las 2 respuestas de seguridad"""
        usuario = self.entry_usuario.get().strip()
        respuesta_1 = self.entry_respuesta_1.get().strip()
        respuesta_2 = self.entry_respuesta_2.get().strip()
        
        if not usuario or not respuesta_1 or not respuesta_2:
            DarkMessageBox.show_warning(self, "Campos Vacíos", "Complete todos los campos.")
            return
        
        id_usuario = self.usuario_model.validar_rescate_rapido(usuario, respuesta_1, respuesta_2)
        if id_usuario:
            self.id_usuario_recuperado = id_usuario
            self.mostrar_cambio_contrasena("Rescate Rápido exitoso")
        else:
            DarkMessageBox.show_error(
                self, "Respuestas Incorrectas",
                "Las respuestas de seguridad no coinciden.\nVerifique e intente de nuevo."
            )
    
    # ================================================================
    # FORMULARIO DE CAMBIO DE CONTRASEÑA (POST-RECUPERACIÓN)
    # ================================================================
    def mostrar_cambio_contrasena(self, mensaje_exito: str):
        """Muestra formulario para nueva contraseña tras recuperación exitosa."""
        # Destruir toda la interfaz actual
        for w in self.winfo_children():
            w.destroy()
        
        frame_cambio = tk.Frame(self, bg=COLORS['bg_card'])
        frame_cambio.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        tk.Label(
            frame_cambio,
            text="✓  " + mensaje_exito,
            font=FONTS['title_sm'],
            bg=COLORS['bg_card'],
            fg=COLORS['accent']
        ).pack(pady=(20, 10))
        
        tk.Label(
            frame_cambio,
            text="Establezca su nueva contraseña:",
            font=FONTS['body'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary']
        ).pack(pady=5)
        
        tk.Label(
            frame_cambio,
            text="Mínimo 8, máximo 16 caracteres. Caracteres especiales permitidos: @, #, $, %, &, !, ?",
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_muted'],
            wraplength=400, justify=tk.LEFT
        ).pack(pady=(0, 10))
        
        # Nueva contraseña
        tk.Label(frame_cambio, text="Nueva Contraseña:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', padx=30, pady=(10, 2))
        
        frame_nueva = tk.Frame(frame_cambio, bg=COLORS['bg_card'])
        frame_nueva.pack(fill=tk.X, padx=30)
        
        self.entry_nueva_pass = tk.Entry(
            frame_nueva, font=FONTS['body'], show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_nueva_pass.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        
        self.nueva_pass_show = False
        tk.Button(
            frame_nueva, text="👁", font=(FONT_FAMILY, 12),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', width=3,
            command=lambda: self._toggle_vis(self.entry_nueva_pass, 'nueva_pass')
        ).pack(side=tk.RIGHT, ipady=8)
        
        # Confirmar contraseña
        tk.Label(frame_cambio, text="Confirmar Contraseña:", font=FONTS['body_bold'],
                 bg=COLORS['bg_card'], fg=COLORS['text_primary']).pack(anchor='w', padx=30, pady=(10, 2))
        
        frame_confirma = tk.Frame(frame_cambio, bg=COLORS['bg_card'])
        frame_confirma.pack(fill=tk.X, padx=30)
        
        self.entry_confirmar_pass = tk.Entry(
            frame_confirma, font=FONTS['body'], show="●",
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        self.entry_confirmar_pass.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        
        self.confirmar_pass_show = False
        tk.Button(
            frame_confirma, text="👁", font=(FONT_FAMILY, 12),
            bg=COLORS['bg_input'], fg=COLORS['text_secondary'],
            relief='flat', cursor='hand2', width=3,
            command=lambda: self._toggle_vis(self.entry_confirmar_pass, 'confirmar_pass')
        ).pack(side=tk.RIGHT, ipady=8)
        
        btn_guardar = create_styled_button(
            frame_cambio, text="GUARDAR NUEVA CONTRASEÑA",
            command=self.guardar_nueva_contrasena, style_type='success', height=2
        )
        btn_guardar.pack(fill=tk.X, padx=30, pady=(25, 15))
        
        self.entry_nueva_pass.focus()
    
    def guardar_nueva_contrasena(self):
        nueva = self.entry_nueva_pass.get()
        confirmar = self.entry_confirmar_pass.get()
        
        if not nueva or not confirmar:
            DarkMessageBox.show_warning(self, "Campos Vacíos", "Complete ambos campos.")
            return
        
        import re
        if len(nueva) < 8 or len(nueva) > 16:
            DarkMessageBox.show_warning(
                self, "Contraseña Inválida",
                "La contraseña debe tener entre 8 y 16 caracteres."
            )
            return
            
        if not re.match(r'^[A-Za-z0-9@#\$%&!?]+$', nueva):
            DarkMessageBox.show_warning(
                self, "Contraseña Inválida",
                "Contiene caracteres no permitidos.\n"
                "Solo letras, números y los símbolos: @, #, $, %, &, !, ?"
            )
            return
        
        if nueva != confirmar:
            DarkMessageBox.show_error(
                self, "No Coinciden",
                "Las contraseñas no coinciden.\nIntente de nuevo."
            )
            self.entry_confirmar_pass.delete(0, tk.END)
            self.entry_confirmar_pass.focus()
            return
        
        exito = self.usuario_model.forzar_cambio_contrasena(
            self.id_usuario_recuperado, nueva
        )
        
        if exito:
            DarkMessageBox.show_info(
                self, "Contraseña Actualizada",
                "Su contraseña ha sido cambiada exitosamente.\n"
                "Ahora puede iniciar sesión con su nueva contraseña."
            )
            self.volver_al_login()
        else:
            DarkMessageBox.show_error(
                self, "Error",
                "No se pudo actualizar la contraseña.\nIntente de nuevo."
            )
    
    # ================================================================
    # NAVEGACIÓN
    # ================================================================
    def volver_al_login(self):
        self.destroy()
        if self.callback_volver:
            self.callback_volver()
