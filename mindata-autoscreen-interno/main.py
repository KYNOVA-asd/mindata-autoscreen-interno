import ctypes
import sys

# Forzar el modo consciente de DPI por monitor antes de cargar cualquier otra librería
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(
        2
    )  # 2 = MDT_EFFECTIVE_DPI / Per Monitor DPI Aware
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

import customtkinter as ctk
from ui.main_window import MainWindow


def main():
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
