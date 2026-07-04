import customtkinter as ctk
from tkinter import messagebox, Canvas
import json
import os
import random
import time
from datetime import datetime

# Configuración estética global
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class Colors:
    BG_DARK = "#0B0F19"
    FRAME_BG = "#161B2A"
    ACCENT_CYAN = "#00F5FF"
    ACCENT_GREEN = "#00FF66"
    TEXT_MUTED = "#8A99AD"
    TEXT_WHITE = "#FFFFFF"
    ALERT_RED = "#FF3366"
    ALERT_ORANGE = "#FF9900"

class InventoryManager:
    """Clase encargada de manejar la base de datos persistente en formato JSON."""
    def __init__(self, filename="inventario.json"):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.filename = os.path.join(script_dir, filename)
        self.data = self._load_data()

    def _load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def save_data(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"Error al guardar base de datos: {e}")

    def add_product(self, id_prod, name, category, model, stock, price):
        self.data[id_prod] = {
            "nombre": name,
            "categoria": category,
            "modelo": model,
            "stock": int(stock),
            "precio": float(price)
        }
        self.save_data()

    def delete_product(self, id_prod):
        if id_prod in self.data:
            del self.data[id_prod]
            self.save_data()
            return True
        return False

    def seed_demo_cars(self):
        """Genera datos de vehículos realistas para demostración."""
        demo_cars = {
            "CAR-001": {"nombre": "Tesla", "categoria": "Eléctrico", "modelo": "Model S", "stock": 3, "precio": 89000.0},
            "CAR-002": {"nombre": "Porsche", "categoria": "Eléctrico", "modelo": "Taycan", "stock": 1, "precio": 110000.0},
            "CAR-003": {"nombre": "BMW", "categoria": "Eléctrico", "modelo": "iX Electric", "stock": 5, "precio": 95000.0},
            "CAR-004": {"nombre": "Ford", "categoria": "Híbrido", "modelo": "Mustang Mach-E", "stock": 2, "precio": 59000.0},
            "CAR-005": {"nombre": "Honda", "categoria": "Combustión", "modelo": "Civic Type R", "stock": 4, "precio": 43000.0},
            "CAR-006": {"nombre": "BYD", "categoria": "Eléctrico", "modelo": "Seal", "stock": 6, "precio": 48000.0},
            "CAR-007": {"nombre": "Toyota", "categoria": "Híbrido", "modelo": "RAV4 Hybrid", "stock": 8, "precio": 35000.0},
            "CAR-008": {"nombre": "Audi", "categoria": "Eléctrico", "modelo": "e-tron GT", "stock": 2, "precio": 104000.0},
            "CAR-009": {"nombre": "Mercedes-Benz", "categoria": "Combustión", "modelo": "AMG GT", "stock": 1, "precio": 135000.0},
            "CAR-010": {"nombre": "Chevrolet", "categoria": "Combustión", "modelo": "Corvette C8", "stock": 2, "precio": 72000.0}
        }
        self.data.update(demo_cars)
        self.save_data()

class AutoFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AUTO-FLOW OS v3.0 - Sistema Integrado E-Commerce & Concesionario")
        self.geometry("1200x750")
        self.configure(fg_color=Colors.BG_DARK)

        # Control estricto de procesos en segundo plano
        self._pending_after_ids = set()
        self._is_destroying = False

        # Interceptamos el protocolo de cierre
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Base de Datos y Memoria de Sesión
        self.db = InventoryManager()
        self.selected_car_id = None
        self.selected_car_data = None
        self.order_id = None
        self.customer_email = ""
        self.customer_address = ""
        self.orders_history = [
            {"id": "ORD-4820", "vehiculo": "Tesla Model S", "cliente": "juan.perez@gmail.com", "monto": 89000.0, "calificacion": 5, "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")},
            {"id": "ORD-1937", "vehiculo": "Porsche Taycan", "cliente": "maria.gonzalez@outlook.com", "monto": 110000.0, "calificacion": 5, "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")},
            {"id": "ORD-8294", "vehiculo": "Toyota RAV4 Hybrid", "cliente": "carlos.lopez@yahoo.com", "monto": 35000.0, "calificacion": 4, "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")}
        ]
        
        self.ecommerce_step = 1

        # Diseño de Pantalla Principal
        self.grid_columnconfigure(0, weight=0)  # Sidebar
        self.grid_columnconfigure(1, weight=1)  # Contenido Central
        self.grid_rowconfigure(0, weight=1)

        # SIDEBAR FRAME
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=Colors.FRAME_BG)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="AUTO-FLOW OS", font=ctk.CTkFont(family="Inter", size=22, weight="bold"), text_color=Colors.ACCENT_CYAN)
        self.logo_label.pack(pady=(30, 5), padx=20)
        self.sub_logo = ctk.CTkLabel(self.sidebar, text="V3.0 Enterprise", font=ctk.CTkFont(family="Inter", size=11), text_color=Colors.TEXT_MUTED)
        self.sub_logo.pack(pady=(0, 25))

        self.btn_nav_ecommerce = ctk.CTkButton(self.sidebar, text="🛒 Simulador E-Commerce", anchor="w", fg_color="transparent", text_color=Colors.TEXT_WHITE, hover_color="#242B3D", height=40, font=ctk.CTkFont(weight="bold"), command=self.show_ecommerce_view)
        self.btn_nav_ecommerce.pack(fill="x", padx=15, pady=5)

        self.btn_nav_inventory = ctk.CTkButton(self.sidebar, text="📦 Gestión de Inventario", anchor="w", fg_color="transparent", text_color=Colors.TEXT_WHITE, hover_color="#242B3D", height=40, font=ctk.CTkFont(weight="bold"), command=self.show_inventory_view)
        self.btn_nav_inventory.pack(fill="x", padx=15, pady=5)

        self.btn_nav_history = ctk.CTkButton(self.sidebar, text="📊 Historial de Ventas", anchor="w", fg_color="transparent", text_color=Colors.TEXT_WHITE, hover_color="#242B3D", height=40, font=ctk.CTkFont(weight="bold"), command=self.show_history_view)
        self.btn_nav_history.pack(fill="x", padx=15, pady=5)

        self.sep = ctk.CTkFrame(self.sidebar, height=2, fg_color="#242B3D")
        self.sep.pack(fill="x", padx=20, pady=15)

        self.steps_panel = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.steps_panel.pack(fill="both", expand=True, padx=10, pady=5)

        self.steps_labels = []
        pasos = [
            "1. Atracción", "2. Catálogo", "3. Checkout", 
            "4. Pago Seguro", "5. Procesamiento", "6. Almacén", 
            "7. Alistamiento", "8. Logística", "9. Entrega", 
            "10. Postventa"
        ]
        
        for p in pasos:
            lbl = ctk.CTkLabel(self.steps_panel, text=p, anchor="w", text_color="gray", font=ctk.CTkFont(size=12))
            lbl.pack(fill="x", padx=15, pady=3)
            self.steps_labels.append(lbl)

        self.footer = ctk.CTkLabel(self.sidebar, text="© 2026 AutoFlow Inc.", font=ctk.CTkFont(size=10), text_color=Colors.TEXT_MUTED)
        self.footer.pack(side="bottom", pady=15)

        # CONTENEDOR CENTRAL DE VISTAS
        self.main_view = ctk.CTkFrame(self, corner_radius=15, fg_color="transparent")
        self.main_view.grid(row=0, column=1, padx=25, pady=25, sticky="nsew")
        self.main_view.grid_columnconfigure(0, weight=1)
        self.main_view.grid_rowconfigure(0, weight=1)

        self.active_tab = "ecommerce"
        self.show_ecommerce_view()

    def safe_after(self, delay, callback, *args):
        """Registra de manera segura y controlada las tareas programadas futuras."""
        if self._is_destroying:
            return None
            
        def wrapped_callback(*a):
            if not self._is_destroying:
                # Quitamos el ID de la lista una vez ejecutado para no saturar memoria
                self._pending_after_ids.discard(after_id)
                callback(*a)

        after_id = self.after(delay, wrapped_callback, *args)
        self._pending_after_ids.add(after_id)
        return after_id

    def on_closing(self):
        """Finaliza fulminantemente todas las animaciones pendientes antes de destruir la ventana."""
        self._is_destroying = True
        
        # Cancelar de raíz todas las llamadas pendientes que queden activas
        for after_id in list(self._pending_after_ids):
            try:
                self.after_cancel(after_id)
            except Exception:
                pass
                
        self._pending_after_ids.clear()
        
        # Forzar la destrucción limpia de la app y liberar los hilos de tkinter
        self.quit()
        self.destroy()

    # --- NAVEGACIÓN ---
    def select_nav_button(self, tab):
        self.active_tab = tab
        self.btn_nav_ecommerce.configure(fg_color=Colors.FRAME_BG if tab == "ecommerce" else "transparent", text_color=Colors.ACCENT_CYAN if tab == "ecommerce" else Colors.TEXT_WHITE)
        self.btn_nav_inventory.configure(fg_color=Colors.FRAME_BG if tab == "inventory" else "transparent", text_color=Colors.ACCENT_CYAN if tab == "inventory" else Colors.TEXT_WHITE)
        self.btn_nav_history.configure(fg_color=Colors.FRAME_BG if tab == "history" else "transparent", text_color=Colors.ACCENT_CYAN if tab == "history" else Colors.TEXT_WHITE)
        
        if tab == "ecommerce":
            self.steps_panel.pack(fill="both", expand=True, padx=10, pady=5)
            self.update_sidebar_steps()
        else:
            self.steps_panel.pack_forget()

    def clear_main_view(self):
        for widget in self.main_view.winfo_children():
            widget.destroy()

    def update_sidebar_steps(self):
        for i, lbl in enumerate(self.steps_labels):
            if i == self.ecommerce_step - 1:
                lbl.configure(text_color=Colors.ACCENT_CYAN, font=ctk.CTkFont(size=13, weight="bold"))
            elif i < self.ecommerce_step - 1:
                lbl.configure(text_color=Colors.ACCENT_GREEN, font=ctk.CTkFont(size=12, weight="normal"))
            else:
                lbl.configure(text_color="gray", font=ctk.CTkFont(size=12, weight="normal"))

    # =========================================================================
    # VISTA 1: SIMULADOR E-COMMERCE
    # =========================================================================
    def show_ecommerce_view(self):
        self.select_nav_button("ecommerce")
        self.render_ecommerce_step()

    def render_ecommerce_step(self):
        if self._is_destroying: return
        self.clear_main_view()
        self.update_sidebar_steps()

        content_box = ctk.CTkFrame(self.main_view, fg_color=Colors.FRAME_BG, corner_radius=15, border_width=1, border_color="#242B3D")
        content_box.pack(fill="both", expand=True, padx=10, pady=10)

        step = self.ecommerce_step

        if step == 1:
            self.render_step_1_attraction(content_box)
        elif step == 2:
            self.render_step_2_catalog(content_box)
        elif step == 3:
            self.render_step_3_checkout(content_box)
        elif step == 4:
            self.render_step_4_payment(content_box)
        elif step in [5, 6, 7, 8]:
            self.render_step_5_logistics(content_box)
        elif step == 9:
            self.render_step_9_delivery(content_box)
        elif step == 10:
            self.render_step_10_post_sale(content_box)

    def render_step_1_attraction(self, parent):
        ctk.CTkLabel(parent, text="ETAPA 1: DESCUBRIMIENTO Y ATRACCIÓN", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(40, 20))
        
        info_txt = (
            "El ciclo comercial comienza con la atracción de tráfico cualificado.\n"
            "Simula un impacto publicitario en canales digitales haciendo clic en un anuncio."
        )
        ctk.CTkLabel(parent, text=info_txt, font=ctk.CTkFont(size=14), text_color=Colors.TEXT_MUTED, justify="center").pack(pady=10)

        channels_frame = ctk.CTkFrame(parent, fg_color="transparent")
        channels_frame.pack(pady=30)

        ads = [
            ("📱 Instagram Ad", "Campaña de video del nuevo Porsche Taycan eléctrico.", "Alta Conversión"),
            ("🔍 Google Search (SEO)", "Búsqueda: 'comprar coche eléctrico con entrega a domicilio'.", "Intención de compra"),
            ("✉️ Email Remarketing", "Oferta exclusiva con tasa de financiamiento al 0% para clientes registrados.", "Fidelización")
        ]

        for i, (title, desc, tag) in enumerate(ads):
            card = ctk.CTkFrame(channels_frame, width=240, height=180, fg_color="#1F2638", border_width=1, border_color="#2E374D")
            card.grid(row=0, column=i, padx=15, pady=10)
            card.grid_propagate(False)

            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=16, weight="bold"), text_color=Colors.TEXT_WHITE).pack(pady=(15, 5))
            ctk.CTkLabel(card, text=tag, font=ctk.CTkFont(size=11, weight="bold"), text_color=Colors.ACCENT_CYAN).pack()
            ctk.CTkLabel(card, text=desc, font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED, wraplength=200, justify="center").pack(pady=(15, 10))

        btn = ctk.CTkButton(parent, text="Hacer Clic en Anuncio Publicitario ➔", font=ctk.CTkFont(size=14, weight="bold"), fg_color=Colors.ACCENT_CYAN, text_color=Colors.BG_DARK, hover_color="#00D5DF", height=45, command=self.next_ecommerce_step)
        btn.pack(pady=20)

    def render_step_2_catalog(self, parent):
        ctk.CTkLabel(parent, text="ETAPA 2: SALÓN DE EXHIBICIÓN DIGITAL", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(25, 10))
        ctk.CTkLabel(parent, text="El cliente navega por nuestro concesionario online interactivo. Selecciona un vehículo en stock.", font=ctk.CTkFont(size=13), text_color=Colors.TEXT_MUTED).pack(pady=(0, 15))

        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=30, pady=10)

        vehicles = {k: v for k, v in self.db.data.items() if v.get("stock", 0) > 0}

        if not vehicles:
            ctk.CTkLabel(scroll_frame, text="⚠️ No hay vehículos disponibles en stock.\nPor favor, ve a la sección de Inventario y genera autos demo o agrégalos manualmente.", font=ctk.CTkFont(size=15, weight="bold"), text_color=Colors.ALERT_RED).pack(pady=50)
            return

        col = 0
        row = 0
        grid_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        grid_frame.pack(fill="x", expand=True)
        grid_frame.grid_columnconfigure((0, 1, 2), weight=1)

        for car_id, info in vehicles.items():
            card = ctk.CTkFrame(grid_frame, fg_color="#1F2638", corner_radius=10, border_width=1, border_color="#2E374D", height=240)
            card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
            card.grid_propagate(False)

            title = f"{info.get('nombre', 'Vehículo')} {info.get('modelo', 'Sin Modelo')}"
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=15, weight="bold"), text_color=Colors.TEXT_WHITE).pack(pady=(15, 5))
            
            badge_color = Colors.ACCENT_CYAN if info.get('categoria', '') == "Eléctrico" else "#A5A6F6"
            ctk.CTkLabel(card, text=info.get('categoria', 'Otros'), font=ctk.CTkFont(size=11, weight="bold"), text_color=badge_color).pack()
            
            ctk.CTkLabel(card, text=f"Precio: ${int(info.get('precio', 0)):,} USD", font=ctk.CTkFont(size=13), text_color=Colors.ACCENT_GREEN).pack(pady=8)
            
            stock_txt = f"Stock: {info.get('stock', 0)} unid."
            stock_color = Colors.ALERT_ORANGE if int(info.get('stock', 0)) == 1 else Colors.TEXT_MUTED
            ctk.CTkLabel(card, text=stock_txt, font=ctk.CTkFont(size=12), text_color=stock_color).pack(pady=(0, 10))

            btn_buy = ctk.CTkButton(card, text="Comprar", width=140, height=30, font=ctk.CTkFont(weight="bold"), fg_color=Colors.ACCENT_CYAN, text_color=Colors.BG_DARK, hover_color="#00D5DF", command=lambda cid=car_id, cinfo=info: self.select_car_for_purchase(cid, cinfo))
            btn_buy.pack(side="bottom", pady=(0, 15))

            col += 1
            if col > 2:
                col = 0
                row += 1

    def select_car_for_purchase(self, car_id, car_info):
        self.selected_car_id = car_id
        self.selected_car_data = car_info
        self.next_ecommerce_step()

    def render_step_3_checkout(self, parent):
        ctk.CTkLabel(parent, text="ETAPA 3: CARRITO Y CHECKOUT", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(30, 20))

        checkout_frame = ctk.CTkFrame(parent, fg_color="transparent")
        checkout_frame.pack(fill="both", expand=True, padx=50, pady=10)
        checkout_frame.grid_columnconfigure(0, weight=1)
        checkout_frame.grid_columnconfigure(1, weight=1)

        col_summary = ctk.CTkFrame(checkout_frame, fg_color="#1F2638", corner_radius=12, border_width=1, border_color="#2E374D")
        col_summary.grid(row=0, column=0, padx=15, pady=10, sticky="nsew")

        ctk.CTkLabel(col_summary, text="Resumen de Compra", font=ctk.CTkFont(size=16, weight="bold"), text_color=Colors.TEXT_WHITE).pack(anchor="w", pady=(0, 15))
        
        item_lbl = f"📦 {self.selected_car_data.get('nombre', 'Vehículo')} {self.selected_car_data.get('modelo', 'Sin Modelo')}"
        ctk.CTkLabel(col_summary, text=item_lbl, font=ctk.CTkFont(size=14, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(anchor="w", pady=5)
        ctk.CTkLabel(col_summary, text=f"Categoría: {self.selected_car_data.get('categoria', 'Otros')}", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w")
        
        ctk.CTkFrame(col_summary, height=1, fg_color="#2E374D").pack(fill="x", pady=15)
        
        ctk.CTkLabel(col_summary, text=f"Subtotal: ${int(self.selected_car_data.get('precio', 0)):,} USD", font=ctk.CTkFont(size=13), text_color=Colors.TEXT_WHITE).pack(anchor="w", pady=2)
        ctk.CTkLabel(col_summary, text="Gastos de Logística: ¡Gratis!", font=ctk.CTkFont(size=12), text_color=Colors.ACCENT_GREEN).pack(anchor="w", pady=2)
        
        ctk.CTkFrame(col_summary, height=1, fg_color="#2E374D").pack(fill="x", pady=15)
        ctk.CTkLabel(col_summary, text=f"Total: ${int(self.selected_car_data.get('precio', 0)):,} USD", font=ctk.CTkFont(size=18, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(anchor="w")

        col_form = ctk.CTkFrame(checkout_frame, fg_color="transparent")
        col_form.grid(row=0, column=1, padx=15, pady=10, sticky="nsew")

        ctk.CTkLabel(col_form, text="Datos del Propietario y Envío", font=ctk.CTkFont(size=16, weight="bold"), text_color=Colors.TEXT_WHITE).pack(anchor="w", pady=(0, 15))

        ctk.CTkLabel(col_form, text="Correo Electrónico de Facturación:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.entry_email = ctk.CTkEntry(col_form, placeholder_text="ejemplo@correo.com", width=320, height=35)
        self.entry_email.pack(anchor="w", pady=(0, 10))
        if self.customer_email:
            self.entry_email.insert(0, self.customer_email)

        ctk.CTkLabel(col_form, text="Dirección Física de Despacho:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.entry_address = ctk.CTkEntry(col_form, placeholder_text="Calle, Ciudad, Provincia, País", width=320, height=35)
        self.entry_address.pack(anchor="w", pady=(0, 15))
        if self.customer_address:
            self.entry_address.insert(0, self.customer_address)

        btn_box = ctk.CTkFrame(col_form, fg_color="transparent")
        btn_box.pack(anchor="w", fill="x", pady=10)

        ctk.CTkButton(btn_box, text="← Volver al Catálogo", fg_color="transparent", text_color=Colors.TEXT_WHITE, hover_color="#242B3D", border_width=1, border_color="#2E374D", width=140, height=35, command=self.prev_ecommerce_step).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_box, text="Proceder al Pago →", fg_color=Colors.ACCENT_GREEN, text_color=Colors.BG_DARK, hover_color="#00D95A", width=170, height=35, font=ctk.CTkFont(weight="bold"), command=self.validate_checkout_data).pack(side="left")

    def validate_checkout_data(self):
        email = self.entry_email.get().strip()
        address = self.entry_address.get().strip()

        if not email or not address:
            messagebox.showwarning("Formulario Incompleto", "Por favor, introduce tu correo electrónico y la dirección de envío.")
            return

        self.customer_email = email
        self.customer_address = address
        self.next_ecommerce_step()

    def render_step_4_payment(self, parent):
        ctk.CTkLabel(parent, text="ETAPA 4: PASARELA DE PAGO SEGURO", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(40, 20))
        
        status_lbl = ctk.CTkLabel(parent, text="Iniciando conexión encriptada de 256 bits con entidad bancaria...", font=ctk.CTkFont(size=13), text_color=Colors.TEXT_MUTED)
        status_lbl.pack(pady=10)

        progress = ctk.CTkProgressBar(parent, width=450, height=12)
        progress.pack(pady=20)
        progress.set(0.0)

        percentage_lbl = ctk.CTkLabel(parent, text="0%", font=ctk.CTkFont(size=14, weight="bold"), text_color=Colors.ACCENT_CYAN)
        percentage_lbl.pack()

        def update_progress(val):
            if self._is_destroying: 
                return
            if not progress.winfo_exists() or not percentage_lbl.winfo_exists() or not status_lbl.winfo_exists():
                return
                
            if val <= 100:
                progress.set(val / 100)
                percentage_lbl.configure(text=f"{val}%")
                
                if val == 30:
                    status_lbl.configure(text="🔒 Verificando token bancario...")
                elif val == 60:
                    status_lbl.configure(text="💸 Procesando transacción de cobro...")
                elif val == 85:
                    status_lbl.configure(text="✏️ Firmando comprobante digital...")
                
                self.safe_after(30, lambda: update_progress(val + 2))
            else:
                self.order_id = f"ORD-{random.randint(10000, 99999)}"
                if self.selected_car_id in self.db.data:
                    self.db.data[self.selected_car_id]["stock"] = max(0, int(self.db.data[self.selected_car_id].get("stock", 0)) - 1)
                    self.db.save_data()
                
                status_lbl.configure(text="✅ Transacción autorizada de forma exitosa.")
                messagebox.showinfo("Pago Confirmado", f"Se ha verificado la transacción.\n\nCódigo de Pedido: {self.order_id}\nSe envió el comprobante a {self.customer_email}")
                self.next_ecommerce_step()

        self.safe_after(500, lambda: update_progress(0))

    def render_step_5_logistics(self, parent):
        ctk.CTkLabel(parent, text="ETAPAS 5-8: MONITOR DE LOGÍSTICA Y PREPARACIÓN", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(25, 10))
        ctk.CTkLabel(parent, text=f"Pedido Activo: {self.order_id} | Unidad: {self.selected_car_data.get('nombre', 'Vehículo')} {self.selected_car_data.get('modelo', 'Sin Modelo')}", font=ctk.CTkFont(size=13), text_color=Colors.TEXT_MUTED).pack(pady=(0, 15))

        console = ctk.CTkTextbox(parent, width=650, height=280, font=ctk.CTkFont(family="Courier", size=12), fg_color="#090D1A", border_width=1, border_color="#242B3D")
        console.pack(pady=10)

        pipeline_progress = ctk.CTkProgressBar(parent, width=650)
        pipeline_progress.pack(pady=10)
        pipeline_progress.set(0.0)

        btn_continue = ctk.CTkButton(parent, text="Simular Arribo a Ubicación", fg_color="#2E374D", text_color=Colors.TEXT_MUTED, state="disabled", width=250, height=40, font=ctk.CTkFont(weight="bold"))
        btn_continue.pack(pady=15)

        tracking_code = f"TRK-{random.randint(100000, 999999)}"

        eventos = [
            (0.15, "[SISTEMA] Etapa 5: Pedido verificado. Generando orden de preparación...", 0),
            (0.30, "[ALMACÉN] Etapa 6: Iniciando 'Picking' de la unidad en estantería central...", 800),
            (0.45, "[ALMACÉN] Etapa 6: Escaneando número de serie VIN del vehículo...", 1600),
            (0.60, "[TALLER]  Etapa 7: Control de calidad estético y de fluidos finalizado...", 2400),
            (0.75, "[TALLER]  Etapa 7: Colocación de protecciones en carrocería y llaves aprobadas...", 3200),
            (0.90, f"[SISTEMA] Etapa 8: Asignando transportador. Guía de seguimiento: {tracking_code}", 4000),
            (1.00, "[LOGÍSTICA] Vehículo despachado en camión plataforma. En tránsito...", 4800)
        ]

        def ejecutar_evento(progreso, mensaje):
            if self._is_destroying: 
                return
            if not console.winfo_exists() or not pipeline_progress.winfo_exists() or not btn_continue.winfo_exists():
                return
                
            console.insert("end", mensaje + "\n")
            console.see("end")
            pipeline_progress.set(progreso)

            if progreso < 0.30: self.ecommerce_step = 5
            elif progreso < 0.60: self.ecommerce_step = 6
            elif progreso < 0.90: self.ecommerce_step = 7
            else: self.ecommerce_step = 8
            self.update_sidebar_steps()

            if progreso >= 1.0:
                btn_continue.configure(
                    text="Simular Arribo de Plataforma ➔",
                    fg_color=Colors.ACCENT_CYAN,
                    text_color=Colors.BG_DARK,
                    hover_color="#00D5DF",
                    state="normal",
                    command=self.next_ecommerce_step
                )

        for progreso, msg, delay in eventos:
            self.safe_after(delay, lambda p=progreso, m=msg: ejecutar_evento(p, m))

    def render_step_9_delivery(self, parent):
        ctk.CTkLabel(parent, text="ETAPA 9: ENTREGA DEL VEHÍCULO", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(25, 10))
        
        info_txt = (
            f"El camión de remolque ha llegado al destino:\n📍 {self.customer_address}\n\n"
            "Por favor, firma digitalmente en el recuadro para validar la recepción de tu carro."
        )
        ctk.CTkLabel(parent, text=info_txt, font=ctk.CTkFont(size=13), text_color=Colors.TEXT_WHITE, justify="center").pack(pady=5)

        signature_frame = ctk.CTkFrame(parent, fg_color="transparent")
        signature_frame.pack(pady=10)

        ctk.CTkLabel(signature_frame, text="Recuadro de Firma Digital de Aceptación:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=2)
        
        canvas = Canvas(signature_frame, width=450, height=130, bg="#0A0D18", highlightthickness=1, highlightbackground="#242B3D")
        canvas.pack()

        self.signature_drawn = False
        def draw(event):
            x, y = event.x, event.y
            if hasattr(self, '_last_x') and hasattr(self, '_last_y'):
                canvas.create_line(self._last_x, self._last_y, x, y, fill=Colors.ACCENT_CYAN, width=3, smooth=True)
            self._last_x = x
            self._last_y = y
            self.signature_drawn = True

        def reset_last_pos(event):
            if hasattr(self, '_last_x'): del self._last_x
            if hasattr(self, '_last_y'): del self._last_y

        canvas.bind("<B1-Motion>", draw)
        canvas.bind("<ButtonRelease-1>", reset_last_pos)

        btn_canvas_box = ctk.CTkFrame(signature_frame, fg_color="transparent")
        btn_canvas_box.pack(fill="x", pady=8)

        def clear_canvas():
            canvas.delete("all")
            self.signature_drawn = False

        ctk.CTkButton(btn_canvas_box, text="Borrar Firma", fg_color="transparent", text_color=Colors.TEXT_WHITE, border_width=1, border_color="#2E374D", width=120, height=28, command=clear_canvas).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_canvas_box, text="Aceptar y Recibir", fg_color=Colors.ACCENT_GREEN, text_color=Colors.BG_DARK, hover_color="#00D95A", width=150, height=28, font=ctk.CTkFont(weight="bold"), command=self.confirm_signature).pack(side="left")

    def confirm_signature(self):
        if not self.signature_drawn:
            messagebox.showwarning("Firma Faltante", "Debes firmar el acta digital antes de realizar la entrega final del vehículo.")
            return
        
        messagebox.showinfo("Entrega Formalizada", "¡Acta digital firmada! El transportista hace entrega de las llaves y la documentación.")
        self.next_ecommerce_step()

    def render_step_10_post_sale(self, parent):
        ctk.CTkLabel(parent, text="ETAPA 10: SERVICIO POSTVENTA Y CALIDAD", font=ctk.CTkFont(size=22, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(pady=(35, 10))
        ctk.CTkLabel(parent, text="Gracias por comprar con Auto-Flow. Tu experiencia es de suma importancia.", font=ctk.CTkFont(size=13), text_color=Colors.TEXT_MUTED).pack(pady=(0, 20))

        survey_frame = ctk.CTkFrame(parent, fg_color="#1F2638", corner_radius=12, border_width=1, border_color="#2E374D", width=500, height=220)
        survey_frame.pack(pady=10)
        survey_frame.pack_propagate(False)

        ctk.CTkLabel(survey_frame, text="¿Cómo calificaría la experiencia de compra y logística?", font=ctk.CTkFont(size=14, weight="bold"), text_color=Colors.TEXT_WHITE).pack(pady=(20, 10))

        slider = ctk.CTkSlider(survey_frame, from_=1, to_=5, number_of_steps=4, width=350)
        slider.pack(pady=15)
        slider.set(5)

        label_slider_box = ctk.CTkFrame(survey_frame, fg_color="transparent")
        label_slider_box.pack(fill="x", padx=65)

        ctk.CTkLabel(label_slider_box, text="1 - Pobre", font=ctk.CTkFont(size=11), text_color=Colors.TEXT_MUTED).pack(side="left")
        ctk.CTkLabel(label_slider_box, text="5 - Excelente", font=ctk.CTkFont(size=11), text_color=Colors.ACCENT_CYAN).pack(side="right")

        def submit_feedback():
            calificacion = int(slider.get())
            
            order_record = {
                "id": self.order_id,
                "vehiculo": f"{self.selected_car_data.get('nombre', 'Vehículo')} {self.selected_car_data.get('modelo', 'Sin Modelo')}",
                "cliente": self.customer_email,
                "monto": self.selected_car_data.get('precio', 0.0),
                "calificacion": calificacion,
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            self.orders_history.append(order_record)

            messagebox.showinfo("Flujo Completado", f"Hemos recibido tu feedback de {calificacion}/5.\nSe ha activado el plan de fidelización y garantía.\n¡Gracias por tu preferencia!")
            
            self.selected_car_id = None
            self.selected_car_data = None
            self.order_id = None
            self.ecommerce_step = 1
            self.show_ecommerce_view()

        ctk.CTkButton(parent, text="Enviar Calificación y Finalizar", fg_color=Colors.ACCENT_CYAN, text_color=Colors.BG_DARK, hover_color="#00D5DF", width=260, height=45, font=ctk.CTkFont(weight="bold"), command=submit_feedback).pack(pady=25)

    def next_ecommerce_step(self):
        if self.ecommerce_step == 4:
            self.ecommerce_step = 5
        elif self.ecommerce_step == 5:
            self.ecommerce_step = 9
        else:
            self.ecommerce_step += 1
        self.render_ecommerce_step()

    def prev_ecommerce_step(self):
        if self.ecommerce_step > 1:
            self.ecommerce_step -= 1
            self.render_ecommerce_step()


    # =========================================================================
    # VISTA 2: GESTOR DE INVENTARIO (CRUD)
    # =========================================================================
    def show_inventory_view(self):
        self.select_nav_button("inventory")
        self.clear_main_view()

        gestor_frame = ctk.CTkFrame(self.main_view, fg_color="transparent")
        gestor_frame.pack(fill="both", expand=True)
        gestor_frame.grid_columnconfigure(0, weight=2)
        gestor_frame.grid_columnconfigure(1, weight=3)
        gestor_frame.grid_rowconfigure(0, weight=1)

        form_panel = ctk.CTkFrame(gestor_frame, fg_color=Colors.FRAME_BG, corner_radius=12, border_width=1, border_color="#242B3D")
        form_panel.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        ctk.CTkLabel(form_panel, text="Detalles del Vehículo", font=ctk.CTkFont(size=18, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(anchor="w", pady=(0, 15))

        ctk.CTkLabel(form_panel, text="Código / ID Único:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.form_id = ctk.CTkEntry(form_panel, placeholder_text="ej: CAR-011", height=32)
        self.form_id.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(form_panel, text="Marca / Fabricante:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.form_brand = ctk.CTkEntry(form_panel, placeholder_text="ej: Tesla", height=32)
        self.form_brand.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(form_panel, text="Modelo / Línea:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.form_model = ctk.CTkEntry(form_panel, placeholder_text="ej: Model X", height=32)
        self.form_model.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(form_panel, text="Categoría de Combustible:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.form_category = ctk.CTkComboBox(form_panel, values=["Eléctrico", "Híbrido", "Combustión"], height=32)
        self.form_category.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(form_panel, text="Unidades en Stock:", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.form_stock = ctk.CTkEntry(form_panel, placeholder_text="ej: 5", height=32)
        self.form_stock.pack(fill="x", pady=(0, 5))

        ctk.CTkLabel(form_panel, text="Precio de Venta ($ USD):", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(5, 2))
        self.form_price = ctk.CTkEntry(form_panel, placeholder_text="ej: 85000", height=32)
        self.form_price.pack(fill="x", pady=(0, 15))

        self.btn_save = ctk.CTkButton(form_panel, text="💾 Guardar / Actualizar", fg_color=Colors.ACCENT_CYAN, text_color=Colors.BG_DARK, hover_color="#00D5DF", height=35, font=ctk.CTkFont(weight="bold"), command=self.inventory_save)
        self.btn_save.pack(fill="x", pady=4)

        self.btn_delete = ctk.CTkButton(form_panel, text="🗑️ Eliminar Vehículo", fg_color=Colors.ALERT_RED, text_color=Colors.TEXT_WHITE, hover_color="#D52A55", height=35, font=ctk.CTkFont(weight="bold"), command=self.inventory_delete)
        self.btn_delete.pack(fill="x", pady=4)

        self.btn_clear = ctk.CTkButton(form_panel, text="🧼 Limpiar Formulario", fg_color="transparent", text_color=Colors.TEXT_WHITE, hover_color="#242B3D", border_width=1, border_color="#2E374D", height=35, command=self.inventory_clear_form)
        self.btn_clear.pack(fill="x", pady=4)

        self.btn_seed = ctk.CTkButton(form_panel, text="⚡ Inyectar 10 Autos Demo", fg_color="#A5A6F6", text_color=Colors.BG_DARK, hover_color="#898AE6", height=35, font=ctk.CTkFont(weight="bold"), command=self.inventory_seed)
        self.btn_seed.pack(fill="x", pady=(15, 0))

        list_panel = ctk.CTkFrame(gestor_frame, fg_color="transparent")
        list_panel.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        search_box = ctk.CTkFrame(list_panel, fg_color=Colors.FRAME_BG, corner_radius=10, border_width=1, border_color="#242B3D", height=50)
        search_box.pack(fill="x", pady=(0, 10))
        search_box.pack_propagate(False)

        ctk.CTkLabel(search_box, text="🔍 Buscar:", font=ctk.CTkFont(size=13, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(side="left", padx=(15, 5))
        self.entry_search = ctk.CTkEntry(search_box, placeholder_text="Filtrar por marca, modelo o categoría...", fg_color="#0E131F", border_color="#242B3D", height=32)
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(5, 15))
        self.entry_search.bind("<KeyRelease>", self.inventory_filter_list)

        table_header = ctk.CTkFrame(list_panel, fg_color="#1F2638", height=30, corner_radius=0)
        table_header.pack(fill="x")
        
        headers = [("ID", 70), ("Marca", 100), ("Modelo", 120), ("Categoría", 90), ("Stock", 60), ("Precio", 90)]
        for text, width in headers:
            lbl = ctk.CTkLabel(table_header, text=text, font=ctk.CTkFont(size=11, weight="bold"), text_color=Colors.TEXT_WHITE, width=width, anchor="w")
            lbl.pack(side="left", padx=5)

        self.table_scroll = ctk.CTkScrollableFrame(list_panel, fg_color="#131824", corner_radius=0)
        self.table_scroll.pack(fill="both", expand=True)

        self.inventory_populate_table()

    def inventory_populate_table(self, filter_query=""):
        for widget in self.table_scroll.winfo_children():
            widget.destroy()

        filter_query = filter_query.lower()
        
        for idx, (car_id, info) in enumerate(self.db.data.items()):
            match_id = filter_query in car_id.lower()
            match_name = filter_query in info.get('nombre', '').lower()
            match_model = filter_query in info.get('modelo', '').lower()
            match_cat = filter_query in info.get('categoria', '').lower()

            if filter_query and not (match_id or match_name or match_model or match_cat):
                continue

            row_frame = ctk.CTkFrame(self.table_scroll, fg_color="#182030" if idx % 2 == 0 else "#1D263A", corner_radius=4, height=35)
            row_frame.pack(fill="x", pady=2)
            row_frame.pack_propagate(False)

            row_frame.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

            stock = info.get("stock", 0)
            stock_color = Colors.TEXT_WHITE
            row_border_accent = None

            if stock == 0:
                stock_color = Colors.ALERT_RED
                row_border_accent = Colors.ALERT_RED
            elif stock <= 2:
                stock_color = Colors.ALERT_ORANGE
                row_border_accent = Colors.ALERT_ORANGE

            if row_border_accent:
                indicator = ctk.CTkFrame(row_frame, width=4, fg_color=row_border_accent)
                indicator.pack(side="left", fill="y")

            c_id = ctk.CTkLabel(row_frame, text=car_id, width=70, anchor="w", font=ctk.CTkFont(size=12))
            c_id.pack(side="left", padx=5)
            c_id.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

            c_brand = ctk.CTkLabel(row_frame, text=info.get('nombre', 'N/A'), width=100, anchor="w", font=ctk.CTkFont(size=12))
            c_brand.pack(side="left", padx=5)
            c_brand.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

            c_model = ctk.CTkLabel(row_frame, text=info.get('modelo', 'N/A'), width=120, anchor="w", font=ctk.CTkFont(size=12))
            c_model.pack(side="left", padx=5)
            c_model.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

            c_cat = ctk.CTkLabel(row_frame, text=info.get('categoria', 'N/A'), width=90, anchor="w", font=ctk.CTkFont(size=12))
            c_cat.pack(side="left", padx=5)
            c_cat.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

            c_stock = ctk.CTkLabel(row_frame, text=str(stock), width=60, anchor="w", font=ctk.CTkFont(size=12, weight="bold"), text_color=stock_color)
            c_stock.pack(side="left", padx=5)
            c_stock.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

            c_price = ctk.CTkLabel(row_frame, text=f"${info.get('precio', 0.0):,}", width=90, anchor="w", font=ctk.CTkFont(size=12), text_color=Colors.ACCENT_GREEN)
            c_price.pack(side="left", padx=5)
            c_price.bind("<Button-1>", lambda e, cid=car_id: self.inventory_load_row(cid))

    def inventory_load_row(self, car_id):
        info = self.db.data.get(car_id)
        if not info:
            return

        self.inventory_clear_form()
        self.form_id.insert(0, car_id)
        self.form_id.configure(state="disabled")
        self.form_brand.insert(0, info.get("nombre", ""))
        self.form_model.insert(0, info.get("modelo", ""))
        self.form_category.set(info.get("categoria", "Eléctrico"))
        self.form_stock.insert(0, str(info.get("stock", 0)))
        self.form_price.insert(0, str(int(info.get("precio", 0.0))))

    def inventory_clear_form(self):
        self.form_id.configure(state="normal")
        self.form_id.delete(0, "end")
        self.form_brand.delete(0, "end")
        self.form_model.delete(0, "end")
        self.form_category.set("Eléctrico")
        self.form_stock.delete(0, "end")
        self.form_price.delete(0, "end")

    def inventory_save(self):
        car_id = self.form_id.get().strip().upper()
        brand = self.form_brand.get().strip()
        model = self.form_model.get().strip()
        category = self.form_category.get()
        stock_str = self.form_stock.get().strip()
        price_str = self.form_price.get().strip()

        if not all([car_id, brand, model, stock_str, price_str]):
            messagebox.showwarning("Campos Requeridos", "Por favor completa todos los campos del formulario.")
            return

        try:
            stock = int(stock_str)
            price = float(price_str)
            if stock < 0 or price < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error de Formato", "El stock debe ser un entero positivo y el precio un número válido.")
            return

        self.db.add_product(car_id, brand, category, model, stock, price)
        self.inventory_populate_table()
        self.inventory_clear_form()
        messagebox.showinfo("Éxito", f"Vehículo {car_id} registrado/actualizado de forma persistente.")

    def inventory_delete(self):
        car_id = self.form_id.get().strip().upper()
        if not car_id:
            messagebox.showwarning("Atención", "Selecciona un vehículo de la tabla para eliminar.")
            return

        confirm = messagebox.askyesno("Confirmar Eliminación", f"¿Estás seguro de que deseas eliminar permanentemente el vehículo {car_id}?")
        if confirm:
            if self.db.delete_product(car_id):
                self.inventory_populate_table()
                self.inventory_clear_form()
                messagebox.showinfo("Eliminado", "El vehículo ha sido eliminado del inventario.")
            else:
                messagebox.showerror("Error", f"No se encontró el vehículo con código {car_id}.")

    def inventory_seed(self):
        confirm = messagebox.askyesno("Generar Demostración", "¿Deseas generar 10 autos de prueba realistas?\nEsto se sumará o actualizará tu inventario actual.")
        if confirm:
            self.db.seed_demo_cars()
            self.inventory_populate_table()
            messagebox.showinfo("Éxito", "Se inyectaron 10 vehículos realistas en inventario.json")

    def inventory_filter_list(self, event=None):
        query = self.entry_search.get()
        self.inventory_populate_table(query)


    # =========================================================================
    # VISTA 3: HISTORIAL DE VENTAS
    # =========================================================================
    def show_history_view(self):
        self.select_nav_button("history")
        self.clear_main_view()

        content_box = ctk.CTkFrame(self.main_view, fg_color=Colors.FRAME_BG, corner_radius=15, border_width=1, border_color="#242B3D")
        content_box.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(content_box, text="HISTORIAL DE ORDENES Y AUDITORÍA", font=ctk.CTkFont(size=20, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(anchor="w", pady=(0, 5))
        ctk.CTkLabel(content_box, text="Registro histórico de ventas y calificaciones recibidas en la sesión actual.", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(anchor="w", pady=(0, 20))

        if not self.orders_history:
            ctk.CTkLabel(content_box, text="📭 Aún no se han registrado transacciones comerciales.\nCompleta una simulación en el módulo de E-Commerce para generar registros.", font=ctk.CTkFont(size=14), text_color=Colors.TEXT_MUTED).pack(pady=60)
            return

        order_table_header = ctk.CTkFrame(content_box, fg_color="#1F2638", height=35, corner_radius=0)
        order_table_header.pack(fill="x")

        headers = [("ID Orden", 110), ("Vehículo Adquirido", 220), ("Cliente", 220), ("Total", 110), ("Calificación", 100), ("Fecha", 130)]
        for text, width in headers:
            lbl = ctk.CTkLabel(order_table_header, text=text, font=ctk.CTkFont(size=11, weight="bold"), text_color=Colors.TEXT_WHITE, width=width, anchor="w")
            lbl.pack(side="left", padx=5)

        scroll_history = ctk.CTkScrollableFrame(content_box, fg_color="#131824", corner_radius=0)
        scroll_history.pack(fill="both", expand=True)

        for idx, order in enumerate(self.orders_history):
            row = ctk.CTkFrame(scroll_history, fg_color="#182030" if idx % 2 == 0 else "#1D263A", corner_radius=4, height=35)
            row.pack(fill="x", pady=2)
            row.pack_propagate(False)

            ctk.CTkLabel(row, text=order["id"], width=110, anchor="w", font=ctk.CTkFont(size=12, weight="bold"), text_color=Colors.ACCENT_CYAN).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=order["vehiculo"], width=220, anchor="w", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=order["cliente"], width=220, anchor="w", font=ctk.CTkFont(size=12), text_color=Colors.TEXT_MUTED).pack(side="left", padx=5)
            ctk.CTkLabel(row, text=f"${order['monto']:,} USD", width=110, anchor="w", font=ctk.CTkFont(size=12, weight="bold"), text_color=Colors.ACCENT_GREEN).pack(side="left", padx=5)
            
            stars = "⭐" * order["calificacion"]
            ctk.CTkLabel(row, text=stars, width=100, anchor="w", font=ctk.CTkFont(size=11)).pack(side="left", padx=5)
            
            ctk.CTkLabel(row, text=order["fecha"], width=130, anchor="w", font=ctk.CTkFont(size=11), text_color=Colors.TEXT_MUTED).pack(side="left", padx=5)

if __name__ == "__main__":
    app = AutoFlowApp()
    app.mainloop()