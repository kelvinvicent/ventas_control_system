"""
Ventana de Alertas Inteligentes - Diseño Dark Mode

RESPONSABILIDADES:
1. Mostrar panel de alertas activas
2. Categorizar por severidad (crítico, advertencia, info)
3. Permitir acciones rápidas (ir a inventario, etc.)
4. Actualizar en tiempo real
"""

import tkinter as tk
from tkinter import ttk
from database.database_manager import DatabaseManager
from models.alertas import AlertasInteligentes
from views.styles import COLORS, FONTS, ICONS, configure_styles, create_styled_button
from views.dialogos_dark import DarkMessageBox
from typing import Dict


class VentanaAlertas:
    """Interfaz visual para mostrar alertas del sistema"""
    
    def __init__(self, root: tk.Toplevel, db_manager: DatabaseManager, 
                 datos_usuario: dict, callback_ir_inventario=None):
        """Constructor"""
        self.root = root
        self.db = db_manager
        self.usuario = datos_usuario
        self.callback_ir_inventario = callback_ir_inventario
        self.alertas_model = AlertasInteligentes(db_manager)
        self.alertas_data = None
        
        configure_styles(self.root)
        self.configurar_ventana()
        self.crear_interfaz()
        self.cargar_alertas()
    
    def configurar_ventana(self):
        """Configura propiedades de la ventana"""
        self.root.title(f"{ICONS['bell']} Centro de Alertas - Sistema de Ventas")
        self.root.geometry("950x700")
        self.root.minsize(850, 600)
        self.root.configure(bg=COLORS['bg_dark'])
    
    def crear_interfaz(self):
        """Construye la interfaz completa"""
        self.crear_header()
        self.crear_panel_resumen()
        self.crear_contenido_principal()
        self.crear_barra_inferior()
    
    def crear_header(self):
        """Crea el encabezado de la ventana"""
        frame_header = tk.Frame(self.root, bg=COLORS['bg_header'], height=70)
        frame_header.pack(fill=tk.X)
        frame_header.pack_propagate(False)
        
        inner = tk.Frame(frame_header, bg=COLORS['bg_header'])
        inner.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        
        tk.Label(
            inner, text=f"{ICONS['bell']} Centro de Alertas Inteligentes",
            font=FONTS['title_lg'], bg=COLORS['bg_header'], fg=COLORS['warning']
        ).pack(side=tk.LEFT)
        
        btn_cerrar = create_styled_button(
            inner, text="✕ Cerrar", command=self.root.destroy,
            style_type='secondary', width=10, height=1
        )
        btn_cerrar.pack(side=tk.RIGHT, padx=5)
        
        btn_refresh = create_styled_button(
            inner, text=f"{ICONS['refresh']} Actualizar", command=self.cargar_alertas,
            style_type='info', width=12, height=1
        )
        btn_refresh.pack(side=tk.RIGHT, padx=5)
    
    def crear_panel_resumen(self):
        """Crea el panel con estadísticas rápidas"""
        self.frame_resumen = tk.Frame(self.root, bg=COLORS['bg_dark'])
        self.frame_resumen.pack(fill=tk.X, padx=20, pady=(20, 10))
        self.cards_resumen = []
    
    def crear_card_resumen(self, parent, titulo, valor, color, icono=""):
        """Crea una tarjeta de resumen"""
        card = tk.Frame(parent, bg=COLORS['bg_card'])
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8)
        
        # Barra de color superior
        barra = tk.Frame(card, bg=color, height=4)
        barra.pack(fill=tk.X)
        
        tk.Label(
            card, text=f"{icono} {titulo}",
            font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_secondary']
        ).pack(pady=(15, 5))
        
        tk.Label(
            card, text=str(valor),
            font=FONTS['price'], bg=COLORS['bg_card'], fg=color
        ).pack(pady=(5, 15))
        
        return card
    
    def crear_contenido_principal(self):
        """Crea el área principal con listas de alertas"""
        self.frame_contenido = tk.Frame(self.root, bg=COLORS['bg_dark'])
        self.frame_contenido.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.frame_columna_izq = tk.Frame(self.frame_contenido, bg=COLORS['bg_dark'])
        self.frame_columna_izq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        
        self.frame_columna_der = tk.Frame(self.frame_contenido, bg=COLORS['bg_dark'])
        self.frame_columna_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))
    
    def crear_panel_alertas(self, parent, titulo, color, alertas):
        """Crea un panel con lista de alertas"""
        panel = tk.Frame(parent, bg=COLORS['bg_card'])
        panel.pack(fill=tk.BOTH, expand=True)
        
        # Encabezado del panel
        header = tk.Frame(panel, bg=color, height=45)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header, text=f" {titulo} ({len(alertas)})",
            font=FONTS['body_bold'], bg=color, fg='white'
        ).pack(side=tk.LEFT, padx=15, pady=10)
        
        # Área scrolleable
        canvas = tk.Canvas(panel, bg=COLORS['bg_card'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['bg_card'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        if alertas:
            for alerta in alertas:
                self.crear_item_alerta(scrollable_frame, alerta, color)
        else:
            tk.Label(
                scrollable_frame, text="✓ No hay alertas",
                font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_muted']
            ).pack(pady=25)
        
        return panel
    
    def crear_item_alerta(self, parent, alerta, color):
        """Crea un item individual de alerta"""
        item = tk.Frame(parent, bg=COLORS['bg_card'])
        item.pack(fill=tk.X, padx=12, pady=5)
        
        # Línea separadora
        tk.Frame(item, bg=COLORS['border'], height=1).pack(fill=tk.X)
        
        contenido = tk.Frame(item, bg=COLORS['bg_card'])
        contenido.pack(fill=tk.X, pady=10)
        
        icono = alerta.get('icono', '•')
        mensaje = alerta.get('mensaje', 'Alerta')
        
        tk.Label(
            contenido, text=f"{icono} {mensaje}",
            font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_primary'],
            wraplength=350, justify="left", anchor="w"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        if 'stock_actual' in alerta:
            valor_texto = f"{alerta['stock_actual']} uds"
            tk.Label(
                contenido, text=valor_texto,
                font=FONTS['body_bold'], bg=COLORS['bg_card'], fg=color
            ).pack(side=tk.RIGHT, padx=5)
        
        if 'dias_restantes' in alerta and alerta['dias_restantes'] < 999:
            dias_texto = f"~{alerta['dias_restantes']} días"
            tk.Label(
                contenido, text=dias_texto,
                font=FONTS['small'], bg=COLORS['bg_card'], fg=COLORS['text_muted']
            ).pack(side=tk.RIGHT, padx=5)
    
    def crear_barra_inferior(self):
        """Crea la barra con resumen de ventas"""
        self.frame_inferior = tk.Frame(self.root, bg=COLORS['bg_card'])
        self.frame_inferior.pack(fill=tk.X, padx=20, pady=(10, 20))
        
        inner = tk.Frame(self.frame_inferior, bg=COLORS['bg_card'])
        inner.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(
            inner, text=f"{ICONS['chart']} Resumen del Día",
            font=FONTS['body_bold'], bg=COLORS['bg_card'], fg=COLORS['accent']
        ).pack(side=tk.LEFT)
        
        self.label_resumen_ventas = tk.Label(
            inner, text="Cargando...",
            font=FONTS['body'], bg=COLORS['bg_card'], fg=COLORS['text_secondary']
        )
        self.label_resumen_ventas.pack(side=tk.LEFT, padx=20)
        
        if self.callback_ir_inventario:
            btn_inv = create_styled_button(
                inner, text=f"{ICONS['box']} Ir a Inventario", command=self.ir_a_inventario,
                style_type='info', width=14, height=1
            )
            btn_inv.pack(side=tk.RIGHT)
    
    def cargar_alertas(self):
        """Carga y muestra todas las alertas"""
        try:
            self.alertas_data = self.alertas_model.obtener_todas_alertas()
            
            # Limpiar contenido
            for widget in self.frame_resumen.winfo_children():
                widget.destroy()
            for widget in self.frame_columna_izq.winfo_children():
                widget.destroy()
            for widget in self.frame_columna_der.winfo_children():
                widget.destroy()
            
            # Cards resumen
            self.crear_card_resumen(
                self.frame_resumen, "Alertas Críticas",
                self.alertas_data['total_criticas'], COLORS['danger'], ICONS['warning']
            )
            self.crear_card_resumen(
                self.frame_resumen, "Advertencias",
                self.alertas_data['total_advertencias'], COLORS['warning'], ICONS['info']
            )
            self.crear_card_resumen(
                self.frame_resumen, "Total Alertas",
                self.alertas_data['total_alertas'], COLORS['info'], ICONS['chart']
            )
            
            # Panel críticas
            alertas_criticas = self.alertas_data['criticas'].get('stock_critico', [])
            self.crear_panel_alertas(
                self.frame_columna_izq, f"{ICONS['warning']} Stock Crítico",
                COLORS['danger'], alertas_criticas
            )
            
            # Panel advertencias
            alertas_stock_bajo = self.alertas_data['advertencias'].get('stock_bajo', [])
            self.crear_panel_alertas(
                self.frame_columna_der, f"{ICONS['info']} Stock Bajo",
                COLORS['warning'], alertas_stock_bajo
            )
            
            # Resumen ventas
            resumen = self.alertas_data['info']['resumen_ventas']
            variacion = resumen['variacion_porcentaje']
            signo = "+" if variacion >= 0 else ""
            color_var = COLORS['accent'] if variacion >= 0 else COLORS['danger']
            
            self.label_resumen_ventas.config(
                text=f"Ventas hoy: Bs. {resumen['total_vendido_hoy']:.2f} | "
                     f"{resumen['transacciones_hoy']} transacciones | "
                     f"{signo}{variacion:.1f}% vs promedio",
                fg=color_var
            )
        except Exception as e:
            DarkMessageBox.show_error(self.root, "Error", f"No se pudieron cargar las alertas:\n{str(e)}")
    
    def ir_a_inventario(self):
        """Cierra esta ventana y abre inventario"""
        if self.callback_ir_inventario:
            self.root.destroy()
            self.callback_ir_inventario()


class NotificadorAlertas:
    """Clase auxiliar para mostrar notificaciones de alertas"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.alertas_model = AlertasInteligentes(db_manager)
    
    def verificar_alertas_inicio(self) -> Dict:
        """Verifica alertas al iniciar el sistema"""
        alertas = self.alertas_model.obtener_todas_alertas()
        return {
            'hay_alertas': alertas['hay_alertas'],
            'hay_criticas': alertas['hay_alertas_criticas'],
            'total': alertas['total_alertas'],
            'criticas': alertas['total_criticas'],
            'advertencias': alertas['total_advertencias'],
            'mensaje': self._generar_mensaje_resumen(alertas)
        }
    
    def _generar_mensaje_resumen(self, alertas: Dict) -> str:
        """Genera un mensaje resumen para la notificación"""
        if not alertas['hay_alertas']:
            return "✓ No hay alertas pendientes"
        
        partes = []
        if alertas['total_criticas'] > 0:
            partes.append(f"{ICONS['warning']} {alertas['total_criticas']} alertas críticas")
        if alertas['total_advertencias'] > 0:
            partes.append(f"{ICONS['info']} {alertas['total_advertencias']} advertencias")
        return "\n".join(partes)
    
    def mostrar_notificacion_emergente(self, parent: tk.Tk):
        """Muestra una notificación emergente si hay alertas"""
        resumen = self.verificar_alertas_inicio()
        
        if resumen['hay_criticas']:
            respuesta = DarkMessageBox.ask_yes_no(
                parent, f"{ICONS['warning']} Alertas Críticas Detectadas",
                f"Se detectaron alertas:\n\n{resumen['mensaje']}\n\n"
                f"¿Desea ver el Centro de Alertas ahora?"
            )
            return respuesta
        elif resumen['hay_alertas']:
            DarkMessageBox.show_info(
                parent, f"{ICONS['bell']} Alertas Pendientes",
                f"Hay alertas pendientes:\n\n{resumen['mensaje']}\n\n"
                f"Puede revisarlas en el Centro de Alertas."
            )
            return False
        return False
