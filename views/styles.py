"""
Sistema de Estilos Centralizado

RESPONSABILIDADES:
1. Definir paletas de colores Dark y Light Mode
2. Configurar estilos ttk para widgets modernos
3. Proveer funciones helper para aplicar estilos
4. Mantener consistencia visual en toda la aplicación
5. Gestionar cambio dinámico de tema (ThemeManager)
"""

import tkinter as tk
from tkinter import ttk

# ===== PALETAS DE TEMAS =====
THEMES = {
    'dark': {
        # Fondos (OLED / GitHub Dark style)
        'bg_dark': '#0D1117',
        'bg_card': '#161B22',
        'bg_input': '#21262D',
        'bg_header': '#161B22',
        'bg_footer': '#010409',
        # Bordes
        'border': '#30363D',
        'border_focus': '#10B981',
        # Texto
        'text_primary': '#F0F6FC',
        'text_secondary': '#C9D1D9',
        'text_muted': '#8B949E',
        # Acento (Verde Esmeralda FinTech)
        'accent': '#10B981',
        'accent_hover': '#34D399',
        'accent_dark': '#059669',
        # Semánticos
        'danger': '#F85149',
        'danger_hover': '#FF7B72',
        'warning': '#D29922',
        'info': '#58A6FF',
        'success': '#2EA043',
        # Específicos
        'total_price': '#D29922',
        'usd_price': '#58A6FF',
        'stock_low': '#F85149',
        'focus_ring': '#10B981',
        'btn_disabled': '#21262D',
    },
    'light': {
        # Fondos
        'bg_dark': '#F3F4F6',
        'bg_card': '#FFFFFF',
        'bg_input': '#E5E7EB',
        'bg_header': '#FFFFFF',
        'bg_footer': '#F9FAFB',
        # Bordes
        'border': '#D1D5DB',
        'border_focus': '#059669',
        # Texto
        'text_primary': '#111827',
        'text_secondary': '#4B5563',
        'text_muted': '#6B7280',
        # Acento (Verde Esmeralda Oscuro)
        'accent': '#059669',
        'accent_hover': '#10B981',
        'accent_dark': '#047857',
        # Semánticos
        'danger': '#DC2626',
        'danger_hover': '#EF4444',
        'warning': '#D97706',
        'info': '#2563EB',
        'success': '#16A34A',
        # Específicos
        'total_price': '#B45309',
        'usd_price': '#2563EB',
        'stock_low': '#DC2626',
        'focus_ring': '#059669',
        'btn_disabled': '#D1D5DB',
    }
}


class ThemeManager:
    """Gestiona el tema activo y permite cambiar entre dark/light"""
    
    _current = 'dark'
    
    @classmethod
    def load(cls, theme_name: str):
        """Carga un tema actualizando COLORS in-place"""
        if theme_name not in THEMES:
            theme_name = 'dark'
        cls._current = theme_name
        COLORS.clear()
        COLORS.update(THEMES[theme_name])
    
    @classmethod
    def current(cls) -> str:
        return cls._current
    
    @classmethod
    def toggle(cls) -> str:
        """Alterna entre dark y light. Retorna el nuevo tema."""
        nuevo = 'light' if cls._current == 'dark' else 'dark'
        cls.load(nuevo)
        return nuevo
    
    @classmethod
    def is_dark(cls) -> bool:
        return cls._current == 'dark'


# ===== COLORES ACTIVOS (se actualizan via ThemeManager.load) =====
COLORS = {}
ThemeManager.load('dark')


def aplicar_tema_recursivo(widget, tema_anterior: str = None):
    """
    Recorre TODOS los widgets recursivamente y actualiza sus colores
    del tema anterior al tema actual (ya cargado en COLORS).
    
    Funciona comparando el color actual de cada widget con los colores
    del tema anterior. Si coincide, lo reemplaza por el equivalente del
    tema nuevo.
    
    Args:
        widget: Widget raíz desde donde recorrer
        tema_anterior: Nombre del tema previo ('dark' o 'light')
    """
    if tema_anterior is None:
        # Si no se especifica, asumir el opuesto al actual
        tema_anterior = 'light' if ThemeManager.is_dark() else 'dark'
    
    old_colors = THEMES[tema_anterior]
    new_colors = COLORS  # Ya tiene el tema nuevo cargado
    
    # Mapeo: color_viejo → color_nuevo (para cada key del tema)
    color_map = {}
    for key in old_colors:
        if key in new_colors:
            color_map[old_colors[key].lower()] = new_colors[key]
    
    def _actualizar_widget(w):
        """Actualiza un widget individual"""
        clase = w.winfo_class()
        
        # Saltar widgets ttk (se manejan con configure_styles)
        if clase.startswith('T') and clase not in ('Tk', 'Toplevel'):
            return
        
        try:
            # --- Background ---
            try:
                bg = str(w.cget('bg')).lower()
                if bg in color_map:
                    w.configure(bg=color_map[bg])
            except Exception:
                pass
            
            # --- Foreground ---
            try:
                fg = str(w.cget('fg')).lower()
                if fg in color_map:
                    w.configure(fg=color_map[fg])
            except Exception:
                pass
            
            # --- Entry: insertbackground ---
            if clase == 'Entry':
                try:
                    ibg = str(w.cget('insertbackground')).lower()
                    if ibg in color_map:
                        w.configure(insertbackground=color_map[ibg])
                except Exception:
                    pass
            
            # --- Radiobutton / Checkbutton: selectcolor, activebackground ---
            if clase in ('Radiobutton', 'Checkbutton'):
                try:
                    sc = str(w.cget('selectcolor')).lower()
                    if sc in color_map:
                        w.configure(selectcolor=color_map[sc])
                except Exception:
                    pass
                try:
                    ab = str(w.cget('activebackground')).lower()
                    if ab in color_map:
                        w.configure(activebackground=color_map[ab])
                except Exception:
                    pass
                try:
                    af = str(w.cget('activeforeground')).lower()
                    if af in color_map:
                        w.configure(activeforeground=color_map[af])
                except Exception:
                    pass
            
        except Exception:
            pass  # Widget sin soporte para esas propiedades
    
    def _recorrer(w):
        """Recursión sobre todos los hijos"""
        _actualizar_widget(w)
        for child in w.winfo_children():
            _recorrer(child)
    
    _recorrer(widget)
    
    # Actualizar estilos ttk (Treeview, Scrollbar, Buttons)
    try:
        configure_styles(widget)
    except Exception:
        pass

# ===== GESTIÓN DE ICONOS SVG =====
import re
import tksvg
from views.iconos_svg import SVG_ICONS

class IconManager:
    _cache = {}
    _root_id = None
    
    @classmethod
    def _check_root(cls):
        """Detecta si la raíz Tk cambió y limpia caché si es necesario"""
        try:
            root = tk._default_root
            root_id = id(root) if root else None
            if root_id != cls._root_id:
                cls._cache.clear()
                cls._root_id = root_id
        except Exception:
            pass
    
    @classmethod
    def get(cls, name, size=24, color="#e8eaed"):
        cls._check_root()
        key = f"{name}_{size}_{color}"
        if key in cls._cache:
            return cls._cache[key]
            
        svg_data = SVG_ICONS.get(name)
        if not svg_data:
            return None
            
        # Forzar color de relleno
        if '<path ' in svg_data and 'fill=' not in svg_data:
            svg_colored = svg_data.replace('<path ', f'<path fill="{color}" ')
        else:
            svg_colored = svg_data.replace('<svg ', f'<svg fill="{color}" ')
            
        try:
            img = tksvg.SvgImage(data=svg_colored)
            cls._cache[key] = img
            return img
        except Exception as e:
            print(f"Error procesando SVG {name}: {e}")
            return None


class _IconDict(dict):
    """
    Diccionario mágico para reemplazar compatibilidad antigua hacia SVG.
    En lugar de "⌕", devuelve un código especial "[[ICON:nombre]]" que
    será procesado por los widgets modificados.
    """
    # Mapeo de nombres viejos (usados en todo el sistema) a nombres nuevos (Material Symbols)
    _MAPEADO = {
        'search': 'search',         'add': 'add',                 'save': 'save',
        'delete': 'delete',         'edit': 'edit',               'confirm': 'save',
        'clean': 'delete',          'refresh': 'refresh',         'close': 'delete',
        'money': 'point_of_sale',   'box': 'inventory',           'users': 'groups',
        'chart': 'bar_chart',       'config': 'settings',         'bell': 'warning',
        'door': 'logout',           'key': 'settings',            'store': 'store',
        'cart': 'shopping_cart',    'pdf': 'picture_as_pdf',      'trophy': 'monitoring',
        'filter': 'monitoring',     'pin': 'home',                'tip': 'search',
        'warning': 'warning',       'info': 'settings',           'block': 'warning'
    }
    
    def __getitem__(self, key):
        real_name = self._MAPEADO.get(key, key)
        return f"[[ICON:{real_name}]] "

ICONS = _IconDict()

# ===== PARCHE GLOBAL PARA WIDGETS TKINTER =====
# Este es el núcleo de la magia que permite usar SVGs sin reescribir 10 mil líneas.
_orig_Label = tk.Label

class _SmartLabel(_orig_Label):
    def __init__(self, master=None, cnf={}, **kw):
        text = kw.get('text', cnf.get('text', ''))
        self._svg_icon_name = None
        
        if isinstance(text, str) and '[[ICON:' in text:
            match = re.search(r'\[\[ICON:(.+?)\]\]', text)
            if match:
                icon_name = match.group(1)
                self._svg_icon_name = icon_name
                text = text.replace(match.group(0), "").strip()
                kw['text'] = text
                
                # Obtener color original de fg o tema
                color = kw.get('fg', cnf.get('fg', COLORS['text_primary']))
                
                img = IconManager.get(icon_name, size=24, color=color)
                if img:
                    kw['image'] = img
                    kw['compound'] = tk.LEFT
                    
        try:
            super().__init__(master, cnf, **kw)
        except Exception:
            # Imagen inválida (contexto Tk diferente), reintentar sin imagen
            kw.pop('image', None)
            kw.pop('compound', None)
            IconManager._cache.clear()
            super().__init__(master, cnf, **kw)
        
    def config(self, cnf=None, **kw):
        text = kw.get('text', '')
        if isinstance(text, str) and '[[ICON:' in text:
            match = re.search(r'\[\[ICON:(.+?)\]\]', text)
            if match:
                self._svg_icon_name = match.group(1)
                text = text.replace(match.group(0), "").strip()
                kw['text'] = text
                
        # Regenerar SVG si cambia el color o apenas configuró texto mágico
        if hasattr(self, '_svg_icon_name') and self._svg_icon_name:
            if 'fg' in kw or 'text' in kw:
                color = kw.get('fg', self.cget('fg'))
                img = IconManager.get(self._svg_icon_name, size=24, color=color)
                if img:
                    kw['image'] = img
                    kw['compound'] = tk.LEFT
                    
        try:
            super().config(cnf, **kw)
        except Exception:
            kw.pop('image', None)
            kw.pop('compound', None)
            IconManager._cache.clear()
            super().config(cnf, **kw)

tk.Label = _SmartLabel


# ===== TIPOGRAFÍA =====
# Inter: diseñada para UI digital — legibilidad excepcional en dark y light
# JetBrains Mono: números perfectamente alineados — ideal para precios
FONT_FAMILY = 'Inter'
FONT_MONO = 'JetBrains Mono'

FONTS = {
    'title_xl': (FONT_FAMILY, 24, 'bold'),
    'title_lg': (FONT_FAMILY, 18, 'bold'),
    'title_md': (FONT_FAMILY, 14, 'bold'),
    'title_sm': (FONT_FAMILY, 12, 'bold'),
    'body': (FONT_FAMILY, 12),
    'body_bold': (FONT_FAMILY, 12, 'bold'),
    'small': (FONT_FAMILY, 11),
    'small_bold': (FONT_FAMILY, 11, 'bold'),
    'mono': (FONT_MONO, 12),
    'price_large': (FONT_MONO, 22, 'bold'),
    'price_medium': (FONT_MONO, 14, 'bold'),
    'price': (FONT_MONO, 18, 'bold'),
}

# ===== DIMENSIONES =====
DIMENSIONS = {
    'border_radius': 8,
    'padding_sm': 5,
    'padding_md': 10,
    'padding_lg': 15,
    'padding_xl': 20,
    'button_height': 40,
    'input_height': 36,
    'header_height': 60,
    'footer_height': 80,
}


def configure_styles(root):
    """
    Configura los estilos ttk para toda la aplicación
    
    Args:
        root: Ventana raíz de Tkinter
        
    Debe llamarse una vez al iniciar la aplicación
    """
    style = ttk.Style(root)
    
    # Intentar usar tema clam como base (más personalizable)
    try:
        style.theme_use('clam')
    except:
        pass
    
    # ===== TREEVIEW MODERNO =====
    style.configure(
        'Modern.Treeview',
        background=COLORS['bg_card'],
        foreground=COLORS['text_primary'],
        fieldbackground=COLORS['bg_card'],
        borderwidth=0,
        font=FONTS['body'],
        rowheight=32
    )
    
    style.configure(
        'Modern.Treeview.Heading',
        background=COLORS['bg_header'],
        foreground=COLORS['text_primary'],
        borderwidth=0,
        font=FONTS['body_bold'],
        padding=(10, 8)
    )
    
    style.map(
        'Modern.Treeview',
        background=[('selected', COLORS['accent'])],
        foreground=[('selected', COLORS['bg_dark'])]
    )
    
    style.map(
        'Modern.Treeview.Heading',
        background=[('active', COLORS['border'])]
    )
    
    # ===== SCROLLBAR MODERNO =====
    style.configure(
        'Modern.Vertical.TScrollbar',
        background=COLORS['bg_card'],
        troughcolor=COLORS['bg_dark'],
        borderwidth=0,
        arrowsize=0,
        width=10
    )
    
    style.map(
        'Modern.Vertical.TScrollbar',
        background=[('active', COLORS['border']), ('disabled', COLORS['bg_card'])]
    )
    
    # ===== BOTONES =====
    # Botón primario (verde)
    style.configure(
        'Primary.TButton',
        background=COLORS['accent'],
        foreground=COLORS['bg_dark'],
        font=FONTS['body_bold'],
        padding=(20, 12),
        borderwidth=0
    )
    
    style.map(
        'Primary.TButton',
        background=[('active', COLORS['accent_hover']), ('pressed', COLORS['accent_dark'])]
    )
    
    # Botón secundario (gris)
    style.configure(
        'Secondary.TButton',
        background=COLORS['border'],
        foreground=COLORS['text_primary'],
        font=FONTS['body_bold'],
        padding=(15, 10),
        borderwidth=0
    )
    
    style.map(
        'Secondary.TButton',
        background=[('active', COLORS['bg_input'])]
    )
    
    # Botón peligro (rojo)
    style.configure(
        'Danger.TButton',
        background=COLORS['danger'],
        foreground='white',
        font=FONTS['body_bold'],
        padding=(15, 10),
        borderwidth=0
    )
    
    style.map(
        'Danger.TButton',
        background=[('active', COLORS['danger_hover'])]
    )
    
    # ===== ENTRY =====
    style.configure(
        'Modern.TEntry',
        fieldbackground=COLORS['bg_input'],
        foreground=COLORS['text_primary'],
        borderwidth=1,
        padding=8
    )
    
    # ===== LABELFRAME =====
    style.configure(
        'Modern.TLabelframe',
        background=COLORS['bg_card'],
        foreground=COLORS['text_primary'],
        borderwidth=1,
        relief='flat'
    )
    
    style.configure(
        'Modern.TLabelframe.Label',
        background=COLORS['bg_card'],
        foreground=COLORS['accent'],
        font=FONTS['title_sm']
    )
    
    # ===== RADIOBUTTON =====
    style.configure(
        'Modern.TRadiobutton',
        background=COLORS['bg_card'],
        foreground=COLORS['text_primary'],
        font=FONTS['body'],
        padding=5
    )
    
    style.map(
        'Modern.TRadiobutton',
        background=[('active', COLORS['bg_input'])]
    )
    
    # ===== CHECKBUTTON =====
    style.configure(
        'Modern.TCheckbutton',
        background=COLORS['bg_card'],
        foreground=COLORS['text_primary'],
        font=FONTS['body'],
        padding=5
    )
    
    return style


def disable_button_during(btn, callback):
    """
    Deshabilita un botón durante la ejecución de callback para prevenir doble-click.
    
    Args:
        btn: Botón tk.Button a deshabilitar
        callback: Función a ejecutar mientras el botón está deshabilitado
    """
    original_bg = btn.cget('bg')
    original_text = btn.cget('text')
    
    try:
        btn.config(
            state='disabled',
            bg=COLORS['btn_disabled'],
            text=f"{original_text} ...",
            cursor='watch'
        )
        btn.update_idletasks()
        callback()
    finally:
        btn.config(
            state='normal',
            bg=original_bg,
            text=original_text,
            cursor='hand2'
        )


def add_focus_ring(widget, color=None):
    """
    Agrega un focus ring visible a un widget para accesibilidad.
    
    Args:
        widget: Widget al que agregar el focus ring
        color: Color del ring (default: accent verde)
    """
    ring_color = color or COLORS['focus_ring']
    original_highlight = widget.cget('highlightthickness') if 'highlightthickness' in widget.keys() else 0
    original_color = widget.cget('highlightcolor') if 'highlightcolor' in widget.keys() else COLORS['border']
    
    def on_focus_in(e):
        try:
            widget.config(highlightthickness=2, highlightcolor=ring_color, highlightbackground=COLORS['border'])
        except:
            pass
    
    def on_focus_out(e):
        try:
            widget.config(highlightthickness=original_highlight, highlightcolor=original_color)
        except:
            pass
    
    widget.bind('<FocusIn>', on_focus_in, add='+')
    widget.bind('<FocusOut>', on_focus_out, add='+')


def create_styled_button(parent, text, command, style_type='primary', **kwargs):
    """
    Crea un botón estilizado con efectos hover
    
    Args:
        parent: Widget padre
        text: Texto del botón
        command: Función a ejecutar
        style_type: 'primary', 'secondary', 'danger', 'success'
        **kwargs: Argumentos adicionales para el botón
    
    Returns:
        tk.Button configurado con estilos
    """
    styles = {
        'primary': {
            'bg': COLORS['accent'],
            'fg': COLORS['bg_dark'],
            'hover_bg': COLORS['accent_hover'],
            'active_bg': COLORS['accent_dark']
        },
        'secondary': {
            'bg': COLORS['border'],
            'fg': COLORS['text_primary'],
            'hover_bg': COLORS['bg_input'],
            'active_bg': COLORS['bg_card']
        },
        'danger': {
            'bg': COLORS['danger'],
            'fg': 'white',
            'hover_bg': COLORS['danger_hover'],
            'active_bg': '#d32f2f'
        },
        'success': {
            'bg': COLORS['success'],
            'fg': COLORS['bg_dark'],
            'hover_bg': COLORS['accent_hover'],
            'active_bg': COLORS['accent_dark']
        },
        'info': {
            'bg': COLORS['info'],
            'fg': 'white',
            'hover_bg': '#42a5f5',
            'active_bg': '#1976d2'
        }
    }
    
    s = styles.get(style_type, styles['primary'])
    
    # PARCHE SVG PARA BOTONES
    import re
    img_obj = None
    if isinstance(text, str) and '[[ICON:' in text:
        match = re.search(r'\[\[ICON:(.+?)\]\]', text)
        if match:
            icon_name = match.group(1)
            text = text.replace(match.group(0), "").strip()
            # Usar force-color blanco o oscuro según el fg del botón
            img_obj = IconManager.get(icon_name, size=24, color=s['fg'])
    
    # Mantenemos los kwargs pero inyectamos imagen si logramos procesarla
    btn_args = {
        'text': text,
        'command': command,
        'bg': s['bg'],
        'fg': s['fg'],
        'font': FONTS['body_bold'],
        'cursor': 'hand2',
        'relief': 'flat',
        'borderwidth': 0,
        'activebackground': s['active_bg'],
        'activeforeground': s['fg']
    }
    
    # Mezclar extras
    for k, v in kwargs.items():
        btn_args[k] = v
        
    # FIX: Si hay imagen, width y height se interpretan en píxeles. 
    # Eliminarlos para que el botón se auto-ajuste al contenido.
    if img_obj:
        btn_args.pop('width', None)
        btn_args.pop('height', None)
        btn_args['padx'] = 15
        btn_args['pady'] = 5
        
    btn = tk.Button(parent, **btn_args)
    
    if img_obj:
        try:
            btn.config(image=img_obj, compound=tk.LEFT)
        except Exception:
            IconManager._cache.clear()
            pass
    
    # Efectos hover
    def on_enter(e):
        btn.config(bg=s['hover_bg'])
    
    def on_leave(e):
        btn.config(bg=s['bg'])
    
    btn.bind('<Enter>', on_enter)
    btn.bind('<Leave>', on_leave)
    
    return btn


def create_styled_entry(parent, **kwargs):
    """
    Crea un Entry estilizado con bordes redondeados simulados
    
    Args:
        parent: Widget padre
        **kwargs: Argumentos adicionales
    
    Returns:
        tk.Entry configurado con estilos
    """
    # Frame contenedor para simular bordes redondeados
    frame = tk.Frame(
        parent,
        bg=COLORS['border'],
        padx=1,
        pady=1
    )
    
    entry = tk.Entry(
        frame,
        bg=COLORS['bg_input'],
        fg=COLORS['text_primary'],
        font=FONTS['body'],
        relief='flat',
        insertbackground=COLORS['text_primary'],
        selectbackground=COLORS['accent'],
        selectforeground=COLORS['bg_dark'],
        **kwargs
    )
    entry.pack(fill=tk.X, padx=2, pady=2)
    
    # Cambiar color del borde al enfocar
    def on_focus_in(e):
        frame.config(bg=COLORS['accent'])
    
    def on_focus_out(e):
        frame.config(bg=COLORS['border'])
    
    entry.bind('<FocusIn>', on_focus_in)
    entry.bind('<FocusOut>', on_focus_out)
    
    # Devolver tanto el frame como el entry
    entry.container = frame
    return entry


def create_styled_label(parent, text, style='body', **kwargs):
    """
    Crea un Label con el estilo especificado
    
    Args:
        parent: Widget padre
        text: Texto del label
        style: 'title_xl', 'title_lg', 'title_md', 'title_sm', 'body', 'small'
        **kwargs: Argumentos adicionales
    
    Returns:
        tk.Label configurado
    """
    return tk.Label(
        parent,
        text=text,
        bg=kwargs.pop('bg', COLORS['bg_card']),
        fg=kwargs.pop('fg', COLORS['text_primary']),
        font=FONTS.get(style, FONTS['body']),
        **kwargs
    )


def apply_dark_theme(widget):
    """
    Aplica el tema oscuro a un widget y sus hijos
    
    Args:
        widget: Widget raíz para aplicar el tema
    """
    try:
        widget.configure(bg=COLORS['bg_dark'])
    except:
        pass
    
    for child in widget.winfo_children():
        apply_dark_theme(child)


def flash_success(widget, duration=300):
    """
    Micro-animación: flash verde para confirmar acción exitosa.
    
    Args:
        widget: Widget a animar
        duration: Duración del flash en ms
    """
    try:
        original_bg = widget.cget('bg')
    except Exception:
        return
    
    widget.config(bg=COLORS['accent'])
    widget.after(duration, lambda: widget.config(bg=original_bg))
