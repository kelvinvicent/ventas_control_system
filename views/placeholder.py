"""
Placeholder — Texto placeholder para Entry de Tkinter

Muestra texto gris cuando el campo está vacío,
desaparece al enfocar y reaparece al perder foco si está vacío.
"""
import tkinter as tk
from views.styles import COLORS


def add_placeholder(entry, placeholder_text, color=None):
    """
    Agrega placeholder a un Entry de Tkinter.
    
    Args:
        entry: Widget tk.Entry o ttk.Entry
        placeholder_text: Texto a mostrar cuando está vacío
        color: Color del placeholder (default: text_muted)
    """
    ph_color = color or COLORS['text_muted']
    
    # Guardar color original del texto
    try:
        original_fg = entry.cget('fg')
    except Exception:
        original_fg = COLORS['text_primary']
    
    entry._placeholder_text = placeholder_text
    entry._placeholder_color = ph_color
    entry._original_fg = original_fg
    entry._has_placeholder = False
    
    def _show_placeholder():
        """Muestra el placeholder si el campo está vacío"""
        if not entry.get():
            entry._has_placeholder = True
            entry.delete(0, tk.END)
            entry.insert(0, placeholder_text)
            entry.config(fg=ph_color)
    
    def _hide_placeholder():
        """Oculta el placeholder al enfocar"""
        if entry._has_placeholder:
            entry._has_placeholder = False
            entry.delete(0, tk.END)
            entry.config(fg=original_fg)
    
    def on_focus_in(event):
        _hide_placeholder()
    
    def on_focus_out(event):
        _show_placeholder()
    
    entry.bind('<FocusIn>', on_focus_in, add='+')
    entry.bind('<FocusOut>', on_focus_out, add='+')
    
    # Mostrar placeholder inicial (si el campo está vacío)
    _show_placeholder()
    
    # Monkey-patch get() para que no devuelva el texto placeholder
    original_get = entry.get
    
    def patched_get():
        if entry._has_placeholder:
            return ''
        return original_get()
    
    entry.get = patched_get
    
    return entry
