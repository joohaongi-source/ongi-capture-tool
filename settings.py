import json
import os
import sys
from pathlib import Path


DEFAULT_SAVE_DIR = str(Path.home() / "Pictures" / "Screenshots")
_BASE_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
SETTINGS_FILE = _BASE_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "auto_copy": True,
    "auto_save": False,
    "save_dir": DEFAULT_SAVE_DIR,
    "capture_mode": "rect",  # rect, window, fullscreen, freeform
    "delay_seconds": 0,  # 0, 3, 5, 10
    "hotkey": "F9",
    "theme": "gray",       # gray, dark, soft_blue, warm_cream
    "language": "ko",      # ko, en, ja, zh
    "external_app_mode": "mspaint",  # mspaint | ongi | custom
    "external_app_path": "",
    "pen_color": "#E81123",
    "pen_width": 4,
    "highlighter_color": "#FFF100",
    "highlighter_width": 18,
    "shape_stroke_color": "#E81123",
    "shape_fill_color": "none",
    "shape_width": 3,
    "include_cursor_in_recording": True,
    "record_fps": 30,
}


def load_settings() -> dict:
    data = dict(DEFAULT_SETTINGS)
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                data.update(loaded)
        except Exception:
            pass
    try:
        os.makedirs(data["save_dir"], exist_ok=True)
    except OSError:
        fallback = str(Path(__file__).resolve().parent / "screenshots")
        os.makedirs(fallback, exist_ok=True)
        data["save_dir"] = fallback
    return data


def save_settings(settings: dict) -> None:
    try:
        os.makedirs(settings.get("save_dir", DEFAULT_SAVE_DIR), exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
