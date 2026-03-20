"""
Tooltip — Sistema de tooltips reutilizable para Tkinter

Muestra un tooltip al pasar el mouse sobre un widget.
Delay de 500ms antes de mostrar, compatible con dark mode.
"""
import tkinter as tk
from views.styles import COLORS, FONTS


class Tooltip:
    """Tooltip que aparece al hacer hover sobre un widget"""
    
    DELAY = 500  # ms antes de mostrar
    
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        self._after_id = None
        
        widget.bind('<Enter>', self._schedule, add='+')
        widget.bind('<Leave>', self._hide, add='+')
        widget.bind('<ButtonPress>', self._hide, add='+')
    
    def _schedule(self, event=None):
        """Programa la aparición del tooltip tras el delay"""
        self._cancel()
        self._after_id = self.widget.after(self.DELAY, self._show)
    
    def _cancel(self):
        """Cancela el timer pendiente"""
        if self._after_id:
            self.widget.after_cancel(self._after_id)
            self._after_id = None
    
    def _show(self):
        """Muestra el tooltip junto al widget"""
        if self.tip_window:
            return
        
        # Posición: debajo del widget, centrado
        x = self.widget.winfo_rootx() + self.widget.winfo_width() // 2
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_attributes('-topmost', True)
        
        # Frame con borde redondeado
        frame = tk.Frame(
            tw,
            bg=COLORS['bg_card'],
            bd=1,
            relief='solid',
            highlightbackground=COLORS['border'],
            highlightthickness=1
        )
        frame.pack()
        
        label = tk.Label(
            frame,
            text=self.text,
            font=FONTS['small'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            padx=8,
            pady=4
        )
        label.pack()
        
        # Centrar horizontalmente
        tw.update_idletasks()
        tw_width = tw.winfo_width()
        x = x - tw_width // 2
        
        # No salir de pantalla
        screen_width = self.widget.winfo_screenwidth()
        if x + tw_width > screen_width:
            x = screen_width - tw_width - 5
        if x < 5:
            x = 5
        
        tw.wm_geometry(f"+{x}+{y}")
    
    def _hide(self, event=None):
        """Oculta el tooltip"""
        self._cancel()
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


def add_tooltip(widget, text):
    """Helper: agrega tooltip a cualquier widget"""
    return Tooltip(widget, text)
