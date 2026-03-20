"""
AutocompleteEntry - Widget de autocompletado para búsqueda rápida de productos

RESPONSABILIDADES:
1. Mostrar sugerencias en un dropdown flotante mientras el usuario escribe
2. Filtrar productos por nombre o código (mínimo 2 caracteres)
3. Permitir navegación con ↑↓ y selección con → (autocompleta el nombre)
4. Soportar sintaxis *CANTIDAD para agregar múltiples unidades
5. Ejecutar callback al presionar Enter con el producto y cantidad

FLUJO:
1. Usuario escribe "arr" → dropdown muestra productos que coinciden
2. ↑↓ para navegar → → para autocompletar el nombre seleccionado
3. Usuario escribe "*3" → campo muestra "Arroz Blanco 1kg*3"
4. Enter → callback(producto, 3) → campo se limpia
"""

import tkinter as tk
from views.styles import COLORS, FONTS, FONT_FAMILY


class AutocompleteEntry(tk.Frame):
    """
    Campo de entrada con autocompletado y dropdown flotante.
    
    Uso:
        entry = AutocompleteEntry(parent, fetch_suggestions=func, on_submit=func)
        entry.pack(...)
        
    Args:
        parent: Widget padre
        fetch_suggestions: función(texto) → lista de dicts con keys:
            codigo, nombre, precio, stock
        on_submit: función(producto_dict, cantidad) → llamada al presionar Enter
    """
    
    def __init__(self, parent, fetch_suggestions, on_submit, **kwargs):
        super().__init__(parent, bg=kwargs.pop('bg', COLORS['bg_header']))
        
        self.fetch_suggestions = fetch_suggestions
        self.on_submit = on_submit
        
        # Estado interno
        self._sugerencias = []       # Lista de productos sugeridos
        self._indice_seleccion = -1  # Índice seleccionado en el dropdown
        self._producto_seleccionado = None  # Producto autocompletado con →
        self._dropdown_visible = False
        
        # ===== CAMPO DE ENTRADA =====
        self.entry = tk.Entry(
            self,
            font=(FONT_FAMILY, 14),
            width=kwargs.pop('width', 40),
            bg=COLORS['bg_input'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary'],
            relief='flat',
            bd=0
        )
        self.entry.pack(side=tk.LEFT, padx=5, ipady=10)
        
        # ===== DROPDOWN FLOTANTE =====
        self._dropdown = None  # Se crea dinámicamente como Toplevel
        self._listbox = None
        
        # ===== BINDINGS =====
        self.entry.bind('<KeyRelease>', self._on_key_release)
        self.entry.bind('<Down>', self._navegar_abajo)
        self.entry.bind('<Up>', self._navegar_arriba)
        self.entry.bind('<Right>', self._autocompletar_seleccion)
        self.entry.bind('<Return>', self._on_enter)
        self.entry.bind('<Escape>', self._cerrar_dropdown)
        self.entry.bind('<FocusOut>', self._on_focus_out)
    
    def focus_set(self):
        """Delega el foco al entry interno"""
        self.entry.focus_set()
    
    def select_range(self, start, end):
        """Delega select_range al entry interno"""
        self.entry.select_range(start, end)
    
    def get(self):
        """Retorna el texto del entry"""
        return self.entry.get()
    
    def delete(self, first, last):
        """Delega delete al entry interno"""
        self.entry.delete(first, last)
    
    def insert(self, index, string):
        """Delega insert al entry interno"""
        self.entry.insert(index, string)
    
    def _parsear_entrada(self, texto):
        """
        Parsea el texto de entrada para extraer búsqueda y cantidad.
        
        'arroz*3'  → ('arroz', 3)
        'P001*5'   → ('P001', 5)
        'arroz'    → ('arroz', 1)
        'Arroz Blanco 1kg*2' → ('Arroz Blanco 1kg', 2)
        """
        if '*' in texto:
            partes = texto.rsplit('*', 1)
            busqueda = partes[0].strip()
            try:
                cantidad = int(partes[1].strip())
                if cantidad <= 0:
                    cantidad = 1
            except (ValueError, IndexError):
                cantidad = 1
            return busqueda, cantidad
        return texto.strip(), 1
    
    def _on_key_release(self, event):
        """Filtra sugerencias en cada tecla (excepto navegación)"""
        # Ignorar teclas de navegación
        if event.keysym in ('Up', 'Down', 'Right', 'Left', 'Return', 'Escape',
                            'Shift_L', 'Shift_R', 'Control_L', 'Control_R',
                            'Alt_L', 'Alt_R', 'Tab'):
            return
        
        texto = self.entry.get().strip()
        busqueda, _ = self._parsear_entrada(texto)
        
        # Si ya autocompletó con → y está escribiendo *CANT, no buscar
        if self._producto_seleccionado and '*' in texto:
            self._cerrar_dropdown()
            return
        
        # Limpiar producto seleccionado si el texto cambió
        if self._producto_seleccionado:
            nombre_sel = self._producto_seleccionado.get('nombre_producto', '')
            if not texto.startswith(nombre_sel):
                self._producto_seleccionado = None
        
        if len(busqueda) < 2:
            self._cerrar_dropdown()
            return
        
        # Obtener sugerencias
        self._sugerencias = self.fetch_suggestions(busqueda)
        
        if self._sugerencias:
            self._mostrar_dropdown()
        else:
            self._cerrar_dropdown()
    
    def _mostrar_dropdown(self):
        """Muestra o actualiza el dropdown flotante con sugerencias"""
        if not self._sugerencias:
            self._cerrar_dropdown()
            return
        
        # Crear el Toplevel si no existe
        if self._dropdown is None or not self._dropdown.winfo_exists():
            self._dropdown = tk.Toplevel(self)
            self._dropdown.wm_overrideredirect(True)
            self._dropdown.wm_attributes('-topmost', True)
            
            self._listbox = tk.Listbox(
                self._dropdown,
                bg=COLORS['bg_card'],
                fg=COLORS['text_primary'],
                font=(FONT_FAMILY, 12),
                selectbackground=COLORS['accent'],
                selectforeground=COLORS['bg_dark'],
                activestyle='none',
                borderwidth=1,
                relief='solid',
                highlightthickness=0,
                cursor='hand2'
            )
            self._listbox.pack(fill=tk.BOTH, expand=True)
            
            # Click en una sugerencia → autocompletar
            self._listbox.bind('<ButtonRelease-1>', self._on_listbox_click)
        
        # Limpiar y rellenar
        self._listbox.delete(0, tk.END)
        
        for prod in self._sugerencias[:8]:  # Máximo 8 sugerencias
            stock_txt = prod['stock_actual']
            precio = prod['precio_unitario']
            texto = f"  {prod['codigo_producto']}  │  {prod['nombre_producto']}  │  ${precio:.2f}  │  Stock: {stock_txt}"
            self._listbox.insert(tk.END, texto)
        
        # Posicionar debajo del entry
        x = self.entry.winfo_rootx()
        y = self.entry.winfo_rooty() + self.entry.winfo_height() + 2
        ancho = max(self.entry.winfo_width(), 600)
        alto = min(len(self._sugerencias), 8) * 28 + 4
        
        self._dropdown.geometry(f"{ancho}x{alto}+{x}+{y}")
        self._dropdown.deiconify()
        self._dropdown_visible = True
        
        # Reset selección
        self._indice_seleccion = -1
    
    def _cerrar_dropdown(self, event=None):
        """Cierra el dropdown"""
        if self._dropdown and self._dropdown.winfo_exists():
            self._dropdown.withdraw()
        self._dropdown_visible = False
        self._indice_seleccion = -1
    
    def _on_focus_out(self, event):
        """Cierra el dropdown con un delay para permitir clicks en el listbox"""
        self.after(200, self._cerrar_dropdown)
    
    def _navegar_abajo(self, event):
        """Navega hacia abajo en las sugerencias"""
        if not self._dropdown_visible or not self._sugerencias:
            return 'break'
        
        self._indice_seleccion = min(
            self._indice_seleccion + 1,
            len(self._sugerencias) - 1
        )
        self._actualizar_seleccion()
        return 'break'
    
    def _navegar_arriba(self, event):
        """Navega hacia arriba en las sugerencias"""
        if not self._dropdown_visible or not self._sugerencias:
            return 'break'
        
        self._indice_seleccion = max(self._indice_seleccion - 1, 0)
        self._actualizar_seleccion()
        return 'break'
    
    def _actualizar_seleccion(self):
        """Actualiza la selección visual en el listbox"""
        if self._listbox and self._listbox.winfo_exists():
            self._listbox.selection_clear(0, tk.END)
            self._listbox.selection_set(self._indice_seleccion)
            self._listbox.see(self._indice_seleccion)
    
    def _autocompletar_seleccion(self, event):
        """→ autocompleta el nombre del producto seleccionado en el entry"""
        if not self._dropdown_visible or not self._sugerencias:
            return  # Comportamiento normal de la flecha derecha
        
        if self._indice_seleccion < 0:
            self._indice_seleccion = 0
        
        producto = self._sugerencias[self._indice_seleccion]
        nombre = producto['nombre_producto']
        
        # Llenar el entry con el nombre completo
        self.entry.delete(0, tk.END)
        self.entry.insert(0, nombre)
        self.entry.icursor(tk.END)
        
        # Guardar el producto seleccionado
        self._producto_seleccionado = producto
        
        self._cerrar_dropdown()
        return 'break'
    
    def _on_listbox_click(self, event):
        """Click en una sugerencia → autocompletar"""
        sel = self._listbox.curselection()
        if sel:
            self._indice_seleccion = sel[0]
            self._autocompletar_seleccion(event)
    
    def _on_enter(self, event):
        """
        Enter → agregar producto al carrito.
        
        Casos:
        1. Producto ya autocompletado (→ fue presionado): usa ese producto
        2. Dropdown visible con selección: usa el seleccionado
        3. Dropdown visible sin selección: usa el primero
        4. Sin dropdown: intenta buscar por código o nombre exacto
        """
        texto = self.entry.get().strip()
        if not texto:
            return 'break'
        
        busqueda, cantidad = self._parsear_entrada(texto)
        producto = None
        
        # Caso 1: Producto ya seleccionado con →
        if self._producto_seleccionado:
            producto = self._producto_seleccionado
        
        # Caso 2/3: Dropdown visible
        elif self._dropdown_visible and self._sugerencias:
            idx = self._indice_seleccion if self._indice_seleccion >= 0 else 0
            producto = self._sugerencias[idx]
        
        # Caso 4: Buscar directamente
        else:
            resultados = self.fetch_suggestions(busqueda)
            if resultados:
                producto = resultados[0]
        
        if producto:
            # Limpiar y ejecutar callback
            self.entry.delete(0, tk.END)
            self._producto_seleccionado = None
            self._cerrar_dropdown()
            self.on_submit(producto, cantidad)
        
        return 'break'
    
    def limpiar(self):
        """Limpia el campo y el estado"""
        self.entry.delete(0, tk.END)
        self._producto_seleccionado = None
        self._cerrar_dropdown()
        self._sugerencias = []
