
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS_FILE = ROOT / "settings.json"
LEADERBOARD_FILE = ROOT / "leaderboard.json"

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "blue",
    "difficulty": "normal"
}

def load_settings():
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        settings = DEFAULT_SETTINGS.copy()
        settings.update({k: v for k, v in data.items() if k in settings})
        if settings["car_color"] not in ("blue", "red", "green", "yellow"):
            settings["car_color"] = "blue"
        if settings["difficulty"] not in ("easy", "normal", "hard"):
            settings["difficulty"] = "normal"
        settings["sound"] = bool(settings["sound"])
        return settings
    except (OSError, json.JSONDecodeError, AttributeError):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

def save_settings(settings):
    SETTINGS_FILE.write_text(
        json.dumps(settings, indent=4, ensure_ascii=False), encoding="utf-8"
    )

def load_leaderboard():
    try:
        data = json.loads(LEADERBOARD_FILE.read_text(encoding="utf-8"))
        return sorted(data if isinstance(data, list) else [],
                      key=lambda row: row.get("score", 0), reverse=True)[:10]
    except (OSError, json.JSONDecodeError, AttributeError):
        save_leaderboard([])
        return []

def save_leaderboard(entries):
    LEADERBOARD_FILE.write_text(
        json.dumps(entries[:10], indent=4, ensure_ascii=False), encoding="utf-8"
    )

def add_result(name, score, distance, coins):
    entries = load_leaderboard()
    entries.append({
        "name": name[:16] or "Player",
        "score": int(score),
        "distance": round(float(distance), 1),
        "coins": int(coins)
    })
    entries.sort(key=lambda row: (row["score"], row["distance"]), reverse=True)
    save_leaderboard(entries[:10])
