"""
Diálogos personalizados con tema Dark Mode.
Reemplazan messagebox y simpledialog nativos de Tkinter.
"""
import tkinter as tk
from views.styles import COLORS, FONTS, FONT_FAMILY, create_styled_button, add_focus_ring


class DarkMessageBox:
    """Reemplazo de messagebox con tema dark mode"""
    
    # Configuración de tipos de mensaje
    TYPES = {
        'info': {
            'icon': '✓',
            'icon_color': COLORS['accent'],
            'title_default': 'Información'
        },
        'warning': {
            'icon': '⚠',
            'icon_color': COLORS['warning'],
            'title_default': 'Advertencia'
        },
        'error': {
            'icon': '✕',
            'icon_color': COLORS['danger'],
            'title_default': 'Error'
        },
        'question': {
            'icon': '?',
            'icon_color': COLORS['info'],
            'title_default': 'Confirmar'
        }
    }
    
    @staticmethod
    def _create_dialog(parent, title, message, msg_type, buttons):
        """Crea el diálogo base dark mode"""
        config = DarkMessageBox.TYPES.get(msg_type, DarkMessageBox.TYPES['info'])
        
        # Ventana
        dialog = tk.Toplevel(parent)
        dialog.title(title or config['title_default'])
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.resizable(False, False)
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrar — alto dinámico según contenido
        num_lineas = message.count('\n') + 1
        alto = min(max(250, 200 + num_lineas * 24), 550)
        dialog.geometry(f"420x{alto}")
        dialog.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - 420) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - alto) // 2
        dialog.geometry(f"+{max(0,x)}+{max(0,y)}")
        
        # Resultado
        result = {'value': None}
        
        # ===== CONTENIDO =====
        frame_content = tk.Frame(dialog, bg=COLORS['bg_dark'], padx=25, pady=20)
        frame_content.pack(fill=tk.BOTH, expand=True)
        
        # Icono
        tk.Label(
            frame_content,
            text=config['icon'],
            font=(FONT_FAMILY, 36),
            bg=COLORS['bg_dark'],
            fg=config['icon_color']
        ).pack(pady=(0, 10))
        
        # Título
        tk.Label(
            frame_content,
            text=title or config['title_default'],
            font=FONTS['title_md'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_primary']
        ).pack()
        
        # Mensaje
        tk.Label(
            frame_content,
            text=message,
            font=FONTS['body'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary'],
            wraplength=370,
            justify=tk.CENTER
        ).pack(pady=(8, 15))
        
        # ===== BOTONES =====
        frame_buttons = tk.Frame(frame_content, bg=COLORS['bg_dark'])
        frame_buttons.pack()
        
        for btn_text, btn_value, btn_style in buttons:
            def make_cmd(val):
                def cmd():
                    result['value'] = val
                    dialog.destroy()
                return cmd
            
            btn = create_styled_button(
                frame_buttons,
                text=btn_text,
                command=make_cmd(btn_value),
                style_type=btn_style,
                width=12
            )
            btn.pack(side=tk.LEFT, padx=5)
        
        # Teclas
        dialog.bind('<Return>', lambda e: [result.update({'value': buttons[0][1]}), dialog.destroy()])
        dialog.bind('<Escape>', lambda e: [result.update({'value': buttons[-1][1]}), dialog.destroy()])
        
        dialog.wait_window()
        return result['value']
    
    @staticmethod
    def show_info(parent, title, message):
        """Muestra mensaje informativo"""
        DarkMessageBox._create_dialog(
            parent, title, message, 'info',
            [('Aceptar', True, 'primary')]
        )
    
    @staticmethod
    def show_warning(parent, title, message):
        """Muestra advertencia"""
        DarkMessageBox._create_dialog(
            parent, title, message, 'warning',
            [('Aceptar', True, 'primary')]
        )
    
    @staticmethod
    def show_error(parent, title, message):
        """Muestra error"""
        DarkMessageBox._create_dialog(
            parent, title, message, 'error',
            [('Aceptar', True, 'danger')]
        )
    
    @staticmethod
    def ask_yes_no(parent, title, message):
        """Pregunta Sí/No, retorna True/False"""
        return DarkMessageBox._create_dialog(
            parent, title, message, 'question',
            [('Sí', True, 'success'), ('No', False, 'secondary')]
        )


class DarkInputDialog:
    """Reemplazo de simpledialog con tema dark mode"""
    
    @staticmethod
    def _create_input(parent, title, prompt, input_type='string', **kwargs):
        """Crea diálogo de entrada dark mode"""
        dialog = tk.Toplevel(parent)
        dialog.title(title)
        dialog.configure(bg=COLORS['bg_dark'])
        dialog.resizable(False, False)
        dialog.transient(parent)
        dialog.grab_set()
        
        dialog.geometry("380x200")
        dialog.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - 380) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - 200) // 2
        dialog.geometry(f"+{max(0,x)}+{max(0,y)}")
        
        result = {'value': None}
        
        # Contenido
        frame = tk.Frame(dialog, bg=COLORS['bg_dark'], padx=25, pady=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        tk.Label(
            frame,
            text=title,
            font=FONTS['title_md'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_primary']
        ).pack(pady=(0, 5))
        
        # Prompt
        tk.Label(
            frame,
            text=prompt,
            font=FONTS['body'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary'],
            wraplength=330
        ).pack(pady=(0, 10))
        
        # Entry
        entry = tk.Entry(
            frame, font=FONTS['body'], width=30,
            bg=COLORS['bg_input'], fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'], relief='flat'
        )
        entry.pack(pady=(0, 15), ipady=5)
        add_focus_ring(entry)
        entry.focus_set()
        
        # Valor inicial
        if 'initialvalue' in kwargs and kwargs['initialvalue'] is not None:
            entry.insert(0, str(kwargs['initialvalue']))
            entry.select_range(0, tk.END)
        
        # Error label
        lbl_error = tk.Label(
            frame,
            text="",
            font=(FONT_FAMILY, 9),
            bg=COLORS['bg_dark'],
            fg=COLORS['danger']
        )
        
        def validar_y_aceptar():
            valor = entry.get().strip()
            if not valor:
                lbl_error.config(text="El campo no puede estar vacío")
                lbl_error.pack()
                return
            
            if input_type == 'integer':
                try:
                    valor = int(valor)
                    min_val = kwargs.get('minvalue')
                    max_val = kwargs.get('maxvalue')
                    if min_val is not None and valor < min_val:
                        lbl_error.config(text=f"El valor mínimo es {min_val}")
                        lbl_error.pack()
                        return
                    if max_val is not None and valor > max_val:
                        lbl_error.config(text=f"El valor máximo es {max_val}")
                        lbl_error.pack()
                        return
                except ValueError:
                    lbl_error.config(text="Ingrese un número entero válido")
                    lbl_error.pack()
                    return
            
            result['value'] = valor
            dialog.destroy()
        
        def cancelar():
            dialog.destroy()
        
        # Botones
        frame_btns = tk.Frame(frame, bg=COLORS['bg_dark'])
        frame_btns.pack()
        
        btn_ok = create_styled_button(
            frame_btns, text="Aceptar",
            command=validar_y_aceptar,
            style_type='success', width=10
        )
        btn_ok.pack(side=tk.LEFT, padx=5)
        
        btn_cancel = create_styled_button(
            frame_btns, text="Cancelar",
            command=cancelar,
            style_type='secondary', width=10
        )
        btn_cancel.pack(side=tk.LEFT, padx=5)
        
        entry.bind('<Return>', lambda e: validar_y_aceptar())
        dialog.bind('<Escape>', lambda e: cancelar())
        
        dialog.wait_window()
        return result['value']
    
    @staticmethod
    def ask_string(parent, title, prompt, **kwargs):
        """Pide texto al usuario. Retorna string o None si cancela."""
        return DarkInputDialog._create_input(parent, title, prompt, 'string', **kwargs)
    
    @staticmethod
    def ask_integer(parent, title, prompt, **kwargs):
        """Pide entero al usuario. Retorna int o None si cancela."""
        return DarkInputDialog._create_input(parent, title, prompt, 'integer', **kwargs)


class LoadingOverlay:
    """Overlay de carga con animación pulsante"""
    
    def __init__(self, parent, message="Procesando..."):
        self.parent = parent
        self.active = True
        self.dots = 0
        self.base_message = message
        
        # Frame overlay  
        self.overlay = tk.Frame(
            parent,
            bg=COLORS['bg_dark']
        )
        self.overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.overlay.lift()
        
        # Contenido centrado
        inner = tk.Frame(self.overlay, bg=COLORS['bg_dark'])
        inner.place(relx=0.5, rely=0.5, anchor='center')
        
        # Spinner text
        self.lbl_spinner = tk.Label(
            inner,
            text="◐",
            font=(FONT_FAMILY, 32),
            bg=COLORS['bg_dark'],
            fg=COLORS['accent']
        )
        self.lbl_spinner.pack()
        
        # Message
        self.lbl_message = tk.Label(
            inner,
            text=message,
            font=FONTS['body'],
            bg=COLORS['bg_dark'],
            fg=COLORS['text_secondary']
        )
        self.lbl_message.pack(pady=(10, 0))
        
        self._animate()
    
    def _animate(self):
        """Anima el spinner y los puntos"""
        if not self.active:
            return
        
        spinners = ['◐', '◓', '◑', '◒']
        self.dots = (self.dots + 1) % 4
        
        self.lbl_spinner.config(text=spinners[self.dots])
        dots_text = '.' * (self.dots + 1)
        self.lbl_message.config(text=f"{self.base_message}{dots_text}")
        
        self.parent.after(250, self._animate)
    
    def destroy(self):
        """Elimina el overlay"""
        self.active = False
        self.overlay.destroy()
