import customtkinter as ctk
from tkinter import filedialog
from config.config_manager import save_config


class TabSettings:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.build_ui()

    def build_ui(self):
        scroll = ctk.CTkScrollableFrame(self.parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        # --- 1. ALMACENAMIENTO ---
        ctk.CTkLabel(
            scroll,
            text="📁 Destino de las Capturas",
            font=ctk.CTkFont(weight="bold", size=15),
        ).pack(anchor="w", pady=(10, 0))
        ctk.CTkLabel(
            scroll,
            text="Elige la carpeta de tu computadora donde se guardarán los archivos originales automáticamente.",
            text_color="gray",
            font=ctk.CTkFont(size=12),
            wraplength=600,
            justify="left",
        ).pack(anchor="w", pady=(0, 5))

        path_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        path_frame.pack(fill="x", pady=5)

        self.path_entry = ctk.CTkEntry(path_frame)
        self.path_entry.insert(0, self.app.config.get("save_path", ""))
        self.path_entry.pack(side="left", expand=True, fill="x", padx=(0, 5))
        ctk.CTkButton(
            path_frame,
            text="Examinar",
            width=80,
            fg_color="#34495e",
            command=self.browse_folder,
        ).pack(side="right")

        # --- 2. CONFIGURACIÓN DEL MOTOR ---
        ctk.CTkLabel(
            scroll,
            text="⚙️ Configuración del Motor",
            font=ctk.CTkFont(weight="bold", size=15),
        ).pack(anchor="w", pady=(25, 0))

        capture_frame = ctk.CTkFrame(scroll, fg_color="#2c3e50")
        capture_frame.pack(fill="x", pady=10)

        # Delay
        ctk.CTkLabel(
            capture_frame,
            text="Retardo de Captura (Segundos):",
            font=ctk.CTkFont(weight="bold"),
        ).pack(anchor="w", padx=15, pady=(15, 0))
        ctk.CTkLabel(
            capture_frame,
            text="Agrega un pequeño tiempo de espera entre que presionas el atajo y se toma la foto. Útil si tu máquina virtual suele ir lenta o se congela al teclear.",
            text_color="#bdc3c7",
            font=ctk.CTkFont(size=12),
            wraplength=600,
            justify="left",
        ).pack(anchor="w", padx=15, pady=(0, 5))

        self.delay_entry = ctk.CTkEntry(
            capture_frame, placeholder_text="Ej: 0.5", width=100
        )
        self.delay_entry.insert(0, str(self.app.config.get("delay", 0.0)))
        self.delay_entry.pack(anchor="w", padx=15, pady=(0, 15))

        # --- 3. COMPORTAMIENTO Y EXTRAS (Placeholders funcionales) ---
        ctk.CTkLabel(
            scroll,
            text="🛠️ Comportamiento de la Interfaz",
            font=ctk.CTkFont(weight="bold", size=15),
        ).pack(anchor="w", pady=(20, 0))

        window_frame = ctk.CTkFrame(scroll, fg_color="#2c3e50")
        window_frame.pack(fill="x", pady=10)

        # Checkbox Inyección Portapapeles
        self.check_clipboard = ctk.CTkCheckBox(
            window_frame, text="Inyectar directamente al Portapapeles"
        )
        self.check_clipboard.pack(anchor="w", padx=15, pady=(15, 5))
        ctk.CTkLabel(
            window_frame,
            text="Al tomar la foto, además de guardarse en disco, quedará lista para pegarse con Ctrl+V en reportes o documentos.",
            text_color="#bdc3c7",
            font=ctk.CTkFont(size=11),
            justify="left",
            wraplength=550,
        ).pack(anchor="w", padx=45, pady=(0, 10))
        self.check_clipboard.select()  # Por defecto activo en tu script

        # Checkbox Minimizar
        self.check_auto_close = ctk.CTkCheckBox(
            window_frame, text="Ocultar interfaz al iniciar captura"
        )
        self.check_auto_close.pack(anchor="w", padx=15, pady=5)
        ctk.CTkLabel(
            window_frame,
            text="La aplicación se minimizará automáticamente cuando enciendas el Motor, dejándote el escritorio limpio.",
            text_color="#bdc3c7",
            font=ctk.CTkFont(size=11),
            justify="left",
            wraplength=550,
        ).pack(anchor="w", padx=45, pady=(0, 15))
        if self.app.config.get("auto_close", False):
            self.check_auto_close.select()

        # Botón para restaurar la guía de bienvenida
        self.btn_reset_guide = ctk.CTkButton(
            scroll,
            text="Restablecer Guía de Bienvenida",
            fg_color="transparent",
            border_width=1,
            text_color="gray",
            command=self.reset_onboarding,
        )
        self.btn_reset_guide.pack(anchor="w", pady=(20, 5))

        # Botón de guardado principal
        self.btn_save_settings = ctk.CTkButton(
            scroll,
            text="💾 Aplicar y Guardar Ajustes",
            font=ctk.CTkFont(weight="bold"),
            fg_color="#27ae60",
            hover_color="#219a52",
            height=45,
            command=self.apply_advanced_settings,
        )
        self.btn_save_settings.pack(fill="x", pady=(10, 20))

    def reset_onboarding(self):
        """Permite al usuario volver a ver el tutorial en la pestaña Motor"""
        self.app.config["show_onboarding"] = True
        save_config(self.app.config)
        if hasattr(self.app, "tab_editor"):
            self.app.tab_editor.show_toast("ℹ️ Guía restaurada. Ve a la pestaña Motor.")
        if hasattr(self.app, "tab_motor"):
            self.app.tab_motor.build_onboarding()

    def browse_folder(self):
        selected_dir = filedialog.askdirectory(initialdir=self.path_entry.get())
        if selected_dir:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, selected_dir)
            self.app.config["save_path"] = selected_dir
            save_config(self.app.config)

    def apply_advanced_settings(self):
        # Actualizar variables
        self.app.config["save_path"] = self.path_entry.get()
        self.app.config["auto_close"] = bool(self.check_auto_close.get())

        try:
            self.app.config["delay"] = float(self.delay_entry.get())
        except ValueError:
            self.app.config["delay"] = 0.0
            self.delay_entry.delete(0, "end")
            self.delay_entry.insert(0, "0.0")

        save_config(self.app.config)

        if hasattr(self.app, "tab_editor"):
            self.app.tab_editor.show_toast("✅ Ajustes guardados correctamente")
