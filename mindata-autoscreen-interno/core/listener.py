import keyboard
import threading
from config.config_manager import load_config
from core.capture import capture_and_paste


class SniperListener:
    def __init__(self):
        self.is_running = False
        self.hotkey_hook = None
        self.is_capturing = False  # <-- NUESTRO SEMÁFORO

    def start(self, on_trigger_callback=None):
        if self.is_running:
            return

        config = load_config()
        hotkey = config.get("hotkey", "ctrl+alt+s")

        def trigger_wrapper():
            # Si ya está tomando una captura, ignoramos el teclazo para evitar colapsos
            if self.is_capturing:
                print("[Debug] Ignorando pulsación: Una captura ya está en proceso...")
                return

            self.is_capturing = True  # Ponemos el semáforo en rojo
            print("\n[Debug 1] Atajo interceptado. Lanzando hilo de trabajo...")

            # Función interna para el hilo, que libera el semáforo al terminar
            def thread_target():
                try:
                    capture_and_paste()
                finally:
                    self.is_capturing = False  # Ponemos el semáforo en verde
                    if on_trigger_callback:
                        on_trigger_callback()

            threading.Thread(target=thread_target, daemon=True).start()

        try:
            self.hotkey_hook = keyboard.add_hotkey(
                hotkey, trigger_wrapper, suppress=True
            )
            self.is_running = True
            print(f"[Motor] Escuchador activado. Atajo: {hotkey}")
        except Exception as e:
            print(f"[Error] No se pudo registrar el atajo: {e}")

    def stop(self):
        if not self.is_running:
            return
        if self.hotkey_hook:
            try:
                keyboard.remove_hotkey(self.hotkey_hook)
            except KeyError:
                pass
            self.hotkey_hook = None

        self.is_running = False
        print("[Motor] Escuchador desactivado.")
