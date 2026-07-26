import customtkinter as ctk
from ui.overlay import start_overlay
from config.config_manager import load_config, save_config


class TabMotor:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        # Contenedor principal que limpiaremos según el estado
        self.main_container = ctk.CTkFrame(self.parent, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        # Verificar si mostramos el onboarding o el motor directamente
        if self.app.config.get("show_onboarding", True):
            self.build_onboarding()
        else:
            self.build_motor_ui()

    def build_onboarding(self):
        # Limpiar contenedor
        for widget in self.main_container.winfo_children():
            widget.destroy()

        card = ctk.CTkFrame(self.main_container, fg_color="#1e272e", corner_radius=15)
        card.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            card,
            text="👋 Bienvenido a AutoSnipper Pro",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).pack(pady=(20, 10))

        desc = "Esta herramienta optimiza la captura repetitiva de una zona específica de tu pantalla."
        ctk.CTkLabel(
            card,
            text=desc,
            wraplength=600,
            justify="center",
            text_color="#bdc3c7",
            font=ctk.CTkFont(size=13),
        ).pack(padx=20, pady=10)

        # Guía de uso
        guide_frame = ctk.CTkFrame(card, fg_color="transparent")
        guide_frame.pack(fill="both", expand=True, padx=30, pady=10)

        ctk.CTkLabel(
            guide_frame,
            text="🛠️ Guía Rápida:",
            font=ctk.CTkFont(weight="bold", size=15),
        ).pack(anchor="w", pady=(0, 10))

        steps = [
            "1. Selecciona el monitor objetivo en esta pestaña.",
            "2. Haz clic en 'Dibujar Perímetro' y enmarca el área del reproductor de video a vigilar.",
            "3. Enciende el motor de captura (se ejecutará en segundo plano).",
            f"4. Presiona tu atajo ({self.app.config.get('hotkey', 'ctrl+alt+s').upper()}). La imagen se copiará sola."
        ]

        for step in steps:
            ctk.CTkLabel(
                guide_frame,
                text=step,
                font=ctk.CTkFont(size=13),
                anchor="w",
                justify="left",
            ).pack(fill="x", pady=4)

        # Checkbox y botón
        self.check_onboarding = ctk.CTkCheckBox(
            card, text="Entendido. No volver a mostrar esta guía inicial."
        )
        self.check_onboarding.pack(pady=20)

        ctk.CTkButton(
            card,
            text="Comenzar a usar el Motor ▶",
            font=ctk.CTkFont(weight="bold"),
            fg_color="#3498db",
            command=self.finish_onboarding,
        ).pack(pady=(0, 20), ipadx=20, ipady=5)

    def finish_onboarding(self):
        if self.check_onboarding.get():
            self.app.config["show_onboarding"] = False
            save_config(self.app.config)
        self.build_motor_ui()

    def build_motor_ui(self):
        # Limpiar contenedor
        for widget in self.main_container.winfo_children():
            widget.destroy()

        card = ctk.CTkFrame(self.main_container, fg_color="transparent")
        card.pack(fill="both", expand=True, padx=10, pady=10)

        # 1. Selección de monitor
        ctk.CTkLabel(
            card,
            text="📺 1. Pantalla Objetivo",
            font=ctk.CTkFont(weight="bold", size=15),
        ).pack(anchor="w")
        ctk.CTkLabel(
            card,
            text="Indica el monitor donde se encuentra la ventana o sistema que vas a vigilar.",
            text_color="gray",
            font=ctk.CTkFont(size=12),
        ).pack(anchor="w", pady=(0, 5))

        monitor_names = [
            f"Pantalla {i+1} ({m['width']}x{m['height']})"
            for i, m in enumerate(self.app.monitors)
        ]
        self.monitor_var = ctk.StringVar(value=monitor_names[0])
        self.monitor_dropdown = ctk.CTkOptionMenu(
            card,
            values=monitor_names,
            variable=self.monitor_var,
            dynamic_resizing=False,
        )
        self.monitor_dropdown.pack(fill="x", pady=(0, 25))

        # 2. Perímetro
        ctk.CTkLabel(
            card,
            text="📐 2. Área de Recorte (Perímetro)",
            font=ctk.CTkFont(weight="bold", size=15),
        ).pack(anchor="w")
        ctk.CTkLabel(
            card,
            text="Dibuja un rectángulo que cubra únicamente el reproductor de video o la zona de interés. Esto evitará capturar toda tu pantalla.",
            text_color="gray",
            wraplength=600,
            justify="left",
            font=ctk.CTkFont(size=12),
        ).pack(anchor="w", pady=(0, 10))
        self.btn_perimeter = ctk.CTkButton(
            card,
            text="Hacer clic para trazar el perímetro",
            fg_color="#34495e",
            hover_color="#2c3e50",
            height=40,
            command=self.run_overlay,
        )
        self.btn_perimeter.pack(fill="x", pady=(0, 20))

        ctk.CTkFrame(card, fg_color="transparent").pack(fill="both", expand=True)

        # 3. Encendido
        self.hotkey_label = ctk.CTkLabel(
            card,
            text=f"Presiona {self.app.config.get('hotkey', 'ctrl+alt+s').upper()} para tomar fotos una vez iniciado.",
            font=ctk.CTkFont(slant="italic", size=13),
        )
        self.hotkey_label.pack(pady=10)

        self.btn_toggle = ctk.CTkButton(
            card,
            text="▶ ENCENDER MOTOR DE CAPTURA",
            fg_color="#2ecc71",
            hover_color="#27ae60",
            font=ctk.CTkFont(size=15, weight="bold"),
            height=55,
            command=self.toggle_engine,
        )
        self.btn_toggle.pack(fill="x", pady=(0, 10))

    def run_overlay(self):
        selected_index = self.monitor_dropdown._values.index(self.monitor_var.get())
        target_monitor = self.app.monitors[selected_index]
        self.app.withdraw()
        start_overlay(
            target_monitor["left"],
            target_monitor["top"],
            target_monitor["width"],
            target_monitor["height"],
        )
        self.app.config = load_config()
        self.app.deiconify()

    def toggle_engine(self):
        if not self.app.listener.is_running:
            self.btn_perimeter.configure(state="disabled")
            self.monitor_dropdown.configure(state="disabled")
            self.app.listener.start()
            self.btn_toggle.configure(
                text="🛑 DETENER MOTOR DE CAPTURA",
                fg_color="#e74c3c",
                hover_color="#c0392b",
            )
        else:
            self.app.listener.stop()
            self.btn_perimeter.configure(state="normal")
            self.monitor_dropdown.configure(state="normal")
            self.btn_toggle.configure(
                text="▶ ENCENDER MOTOR DE CAPTURA",
                fg_color="#2ecc71",
                hover_color="#27ae60",
            )
