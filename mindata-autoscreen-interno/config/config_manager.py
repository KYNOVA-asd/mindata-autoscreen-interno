import json
import os
import sys

# 1. Definimos una carpeta segura para los datos (Fuera del .exe)
# Esto crea una carpeta "AutoSnipper" en Documentos del usuario
APP_DATA_DIR = os.path.join(os.path.expanduser("~"), "Documents", "AutoSnipper")
CONFIG_FILE = os.path.join(APP_DATA_DIR, "config.json")


def load_config():
    """Carga la configuración desde la carpeta del usuario."""
    # Aseguramos que la carpeta exista
    if not os.path.exists(APP_DATA_DIR):
        os.makedirs(APP_DATA_DIR)

    default_config = {
        "region": {"x1": 0, "y1": 0, "x2": 100, "y2": 100},
        "hotkey": "ctrl+alt+s",
        "save_path": os.path.join(
            os.path.expanduser("~"), "Pictures", "AutoSnipperCapturas"
        ),
        "show_onboarding": True,
    }

    if not os.path.exists(CONFIG_FILE):
        save_config(default_config)
        return default_config

    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return default_config


def save_config(config_data):
    """Guarda los datos en la carpeta del usuario."""
    if not os.path.exists(APP_DATA_DIR):
        os.makedirs(APP_DATA_DIR)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_data, f, indent=4)


def get_resource_path(relative_path):
    """
    IMPORTANTE: Usa esto solo para archivos que el programa TRAE (iconos, imágenes).
    Si PyInstaller está funcionando, buscará en la carpeta temporal.
    Si estás en modo desarrollo, busca en la carpeta normal.
    """
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)
