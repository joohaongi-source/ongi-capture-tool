import json
import os
import sys
from pathlib import Path


def _get_real_pictures_dir() -> Path:
    """OneDrive 사진 폴더를 포함한 Windows 실제 사진 폴더 경로를 조회합니다."""
    if os.name == "nt":
        try:
            import winreg
            for subkey in (
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders",
            ):
                try:
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, subkey) as key:
                        val, _ = winreg.QueryValueEx(key, "My Pictures")
                        expanded = os.path.expandvars(str(val))
                        if expanded and os.path.isdir(expanded):
                            return Path(expanded)
                except OSError:
                    pass
        except Exception:
            pass
    return Path.home() / "Pictures"


_LEGACY_PICTURES_SAVE_DIR = str(Path.home() / "Pictures" / "Screenshots")
DEFAULT_SAVE_DIR = str(_get_real_pictures_dir() / "Screenshots")
_EXE_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent


def _resolve_settings_file() -> Path:
    """C:\\Program Files 설치 시 권한 오류가 없도록 Windows 표준 %APPDATA% 경로에 설정을 저장합니다."""
    appdata = os.environ.get("APPDATA")
    if appdata:
        cfg_dir = Path(appdata) / "ONGI Capture Tool"
        try:
            cfg_dir.mkdir(parents=True, exist_ok=True)
            target = cfg_dir / "settings.json"
            legacy = _EXE_DIR / "settings.json"
            if not target.exists() and legacy.exists():
                try:
                    target.write_text(legacy.read_text(encoding="utf-8"), encoding="utf-8")
                except OSError:
                    pass
            return target
        except OSError:
            pass
    return _EXE_DIR / "settings.json"


SETTINGS_FILE = _resolve_settings_file()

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
                # 예전 기본값(로컬 Pictures\Screenshots)이 그대로 남아 있으면 실제 사진 폴더(OneDrive 등)로 자동 보정
                if (
                    data.get("save_dir", "").lower() == _LEGACY_PICTURES_SAVE_DIR.lower()
                    and DEFAULT_SAVE_DIR.lower() != _LEGACY_PICTURES_SAVE_DIR.lower()
                ):
                    data["save_dir"] = DEFAULT_SAVE_DIR
                    save_settings(data)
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
