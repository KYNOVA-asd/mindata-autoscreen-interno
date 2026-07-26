import os
import time
from datetime import datetime
from io import BytesIO
import mss  # <-- Importamos mss para la captura limpia
from PIL import Image
import pyautogui
import win32clipboard
import keyboard
from config.config_manager import load_config


def send_image_to_clipboard(image):
    output = BytesIO()
    image.convert("RGB").save(output, "BMP")
    data = output.getvalue()[14:]
    output.close()

    for _ in range(5):
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
            break
        except Exception:
            time.sleep(0.05)


def capture_and_paste():
    config = load_config()
    region = config.get("region", {"x1": 0, "y1": 0, "x2": 100, "y2": 100})

    # Construir el bounding box exacto para mss
    monitor = {
        "top": int(region["y1"]),
        "left": int(region["x1"]),
        "width": int(region["x2"] - region["x1"]),
        "height": int(region["y2"] - region["y1"]),
    }

    try:
        with mss.mss() as sct:
            # mss captura los píxeles reales del buffer de video de Windows de forma directa
            sct_img = sct.grab(monitor)
            screenshot = Image.frombytes(
                "RGB", sct_img.size, sct_img.bgra, "raw", "BGRX"
            )
    except Exception as e:
        print(f"[Error] Falló la captura con mss: {e}")
        return

    save_path = config.get("save_path")
    if not os.path.exists(save_path):
        os.makedirs(save_path, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"AutoSnip_{timestamp}.png"
    full_path = os.path.join(save_path, filename)
    screenshot.save(full_path, "PNG")

    send_image_to_clipboard(screenshot)
    time.sleep(0.2)

    keyboard.release("ctrl")
    keyboard.release("alt")
    keyboard.release("shift")

    pyautogui.hotkey("ctrl", "v")
    print(f"[Motor] Captura limpia (Anti-DPI) guardada y pegada: {filename}")
