import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")
LEADERBOARD_PATH = os.path.join(BASE_DIR, "leaderboard.json")

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "blue",
    "difficulty": "normal",  # easy, normal, hard
}

CAR_COLORS = {
    "blue": (45, 115, 235),
    "red": (220, 50, 50),
    "green": (40, 180, 90),
    "gold": (245, 195, 25),
}

DIFFICULTY_CONFIG = {
    "easy": {"enemy_speed": 4.5, "spawn_interval": 1.35, "speed_scale": 0.85},
    "normal": {"enemy_speed": 6.0, "spawn_interval": 1.0, "speed_scale": 1.0},
    "hard": {"enemy_speed": 7.8, "spawn_interval": 0.72, "speed_scale": 1.25},
}


def load_settings():
    """Загружает настройки из settings.json или создаёт файл по умолчанию."""
    if not os.path.exists(SETTINGS_PATH):
        save_settings(DEFAULT_SETTINGS)
        return dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        merged = dict(DEFAULT_SETTINGS)
        merged.update(data)
        if merged["car_color"] not in CAR_COLORS:
            merged["car_color"] = "blue"
        if merged["difficulty"] not in DIFFICULTY_CONFIG:
            merged["difficulty"] = "normal"
        return merged
    except (OSError, json.JSONDecodeError):
        return dict(DEFAULT_SETTINGS)


def save_settings(settings):
    """Сохраняет настройки в settings.json."""
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)


def load_leaderboard():
    """Загружает топ результатов из leaderboard.json."""
    if not os.path.exists(LEADERBOARD_PATH):
        save_leaderboard([])
        return []
    try:
        with open(LEADERBOARD_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_leaderboard(entries):
    """Сохраняет топ-10 результатов в leaderboard.json."""
    top10 = sorted(entries, key=lambda x: x.get("score", 0), reverse=True)[:10]
    with open(LEADERBOARD_PATH, "w", encoding="utf-8") as f:
        json.dump(top10, f, indent=2, ensure_ascii=False)


def add_score_entry(name, score, distance, coins):
    """Добавляет новый результат в таблицу и возвращает обновлённый топ-10."""
    entries = load_leaderboard()
    clean_name = (name or "Player").strip()[:16] or "Player"
    entries.append(
        {
            "name": clean_name,
            "score": int(score),
            "distance": round(float(distance), 1),
            "coins": int(coins),
        }
    )
    top10 = sorted(entries, key=lambda x: x.get("score", 0), reverse=True)[:10]
    save_leaderboard(top10)
    return top10