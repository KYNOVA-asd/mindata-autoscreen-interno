import tkinter as tk
from config.config_manager import load_config, save_config


class SelectionOverlay:
    def __init__(self, offset_x, offset_y, width, height):

        self.root = tk.Toplevel()

        # Quitamos la barra de título nativa de Windows
        self.root.overrideredirect(True)
        # Posicionamos la ventana exactamente en el monitor seleccionado
        self.root.geometry(f"{width}x{height}+{offset_x}+{offset_y}")

        self.root.attributes("-alpha", 0.3)
        self.root.configure(cursor="cross")
        # Aseguramos que la ventana aparezca siempre por encima de todo
        self.root.attributes("-topmost", True)

        self.canvas = tk.Canvas(self.root, cursor="cross", bg="gray")
        self.canvas.pack(fill="both", expand=True)

        self.start_x = None
        self.start_y = None
        self.rect_id = None

        # Guardamos el desplazamiento del monitor para calcular las coordenadas globales reales
        self.offset_x = offset_x
        self.offset_y = offset_y

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.rect_id = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            self.start_x,
            self.start_y,
            outline="red",
            width=3,
            fill="",
        )

    def on_drag(self, event):
        self.canvas.coords(self.rect_id, self.start_x, self.start_y, event.x, event.y)

    def on_release(self, event):
        # Calculamos las posiciones relativas dentro del lienzo
        rel_x1 = min(self.start_x, event.x)
        rel_y1 = min(self.start_y, event.y)
        rel_x2 = max(self.start_x, event.x)
        rel_y2 = max(self.start_y, event.y)

        # Las convertimos a coordenadas globales sumando el offset del monitor
        # Esto es crucial para que ImageGrab sepa de qué parte de qué pantalla tomar la foto
        config = load_config()
        config["region"] = {
            "x1": rel_x1 + self.offset_x,
            "y1": rel_y1 + self.offset_y,
            "x2": rel_x2 + self.offset_x,
            "y2": rel_y2 + self.offset_y,
        }

        save_config(config)

        self.root.destroy()


def start_overlay(offset_x, offset_y, width, height):
    overlay = SelectionOverlay(offset_x, offset_y, width, height)
    overlay.root.wait_window()
