import customtkinter as ctk
import mss
from config.config_manager import load_config
from core.listener import SniperListener

from ui.tabs.tab_motor import TabMotor
from ui.tabs.tab_editor import TabEditor
from ui.tabs.tab_settings import TabSettings


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AutoSnipper Pro v1.0")

        # --- GEOMETRÍA DINÁMICA CORREGIDA ---
        self.update_idletasks()

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # Tamaño fijo inicial bien proporcionado (Evita que inicie gigante)
        window_width = 750
        window_height = 800

        # Algoritmo de centrado matemático exacto
        pos_x = (screen_width // 2) - (window_width // 2)
        # Restamos 40 píxeles para compensar la barra de tareas de Windows y centrar visualmente
        pos_y = max(10, (screen_height // 2) - (window_height // 2) - 40)

        self.geometry(f"{window_width}x{window_height}+{pos_x}+{pos_y}")
        self.minsize(650, 750)

        # --- ESTADO GLOBAL ---
        self.listener = SniperListener()
        self.config = load_config()

        with mss.mss() as sct:
            self.monitors = sct.monitors[1:]

        self.create_widgets()

    def create_widgets(self):
        self.title_label = ctk.CTkLabel(
            self, text="AutoSnipper Pro", font=ctk.CTkFont(size=22, weight="bold")
        )
        self.title_label.pack(pady=(15, 0))

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(padx=15, pady=10, fill="both", expand=True)

        motor_frame = self.tabview.add("Motor")
        editor_frame = self.tabview.add("Editor")
        settings_frame = self.tabview.add("Ajustes")

        # Inyectar las clases modulares
        self.tab_motor = TabMotor(motor_frame, self)
        self.tab_editor = TabEditor(editor_frame, self)
        self.tab_settings = TabSettings(settings_frame, self)
