import json
import os

# Размеры окна и сетки
WIDTH = 800
HEIGHT = 600
CELL_SIZE = 20
GRID_WIDTH = WIDTH // CELL_SIZE
GRID_HEIGHT = HEIGHT // CELL_SIZE
TOP_BAR_HEIGHT = 40

# Цвета
BLACK = (18, 18, 24)
WHITE = (240, 240, 240)
GRAY = (50, 50, 65)
LIGHT_GRAY = (120, 120, 140)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
DARK_RED = (130, 15, 25)
GOLD = (241, 196, 15)
CYAN = (52, 152, 219)
ORANGE = (230, 126, 34)
PURPLE = (155, 89, 182)
OBSTACLE_COLOR = (95, 106, 106)

SNAKE_COLORS = [
    ("Green", [46, 204, 113]),
    ("Blue", [52, 152, 219]),
    ("Yellow", [241, 196, 15]),
    ("Pink", [232, 67, 147]),
    ("Cyan", [0, 206, 201]),
]

# Настройки подключения к PostgreSQL (укажите свой пароль)
DB_CONFIG = {
    "dbname": "snake_db",
    "user": "postgres",
    "password": "Temiron_07",
    "host": "127.0.0.1",
    "port": "5432",
    "client_encoding": "utf8",
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

DEFAULT_SETTINGS = {
    "snake_color": [46, 204, 113],
    "grid_overlay": True,
    "sound": True,
}


def load_settings() -> dict:
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {**DEFAULT_SETTINGS, **data}
    except (json.JSONDecodeError, OSError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict) -> None:
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)