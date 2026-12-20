import ctypes
from ctypes import wintypes
import os
import sys
from PySide6.QtCore import QAbstractNativeEventFilter, Qt
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from main_window import SnippingMainWindow


WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000
HOTKEY_ID = 1001

user32 = ctypes.windll.user32


SPECIAL_VK = {
    "printscreen": 0x2C,
    "prtsc": 0x2C,
    "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73,
    "f5": 0x74, "f6": 0x75, "f7": 0x76, "f8": 0x77,
    "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B,
}


def parse_hotkey(hotkey_str: str) -> tuple[int, int]:
    """'Ctrl+Shift+S' 또는 'F9', 'PrintScreen' 같은 문자열을 Win32 (modifiers, vk_code)로 변환합니다."""
    parts = [p.strip().lower() for p in hotkey_str.split("+") if p.strip()]
    mods = MOD_NOREPEAT
    vk = ord("S")
    for p in parts:
        if p in ("ctrl", "control"):
            mods |= MOD_CONTROL
        elif p == "shift":
            mods |= MOD_SHIFT
        elif p == "alt":
            mods |= MOD_ALT
        elif p in ("win", "meta"):
            mods |= MOD_WIN
        elif p in SPECIAL_VK:
            vk = SPECIAL_VK[p]
        elif len(p) == 1:
            vk = ord(p.upper())
    return mods, vk


class WinHotkeyFilter(QAbstractNativeEventFilter):
    """Windows 전역 단축키(WM_HOTKEY) 수신 필터"""

    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def nativeEventFilter(self, event_type, message):
        if event_type in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                self.callback()
                return True, 0
        return False, 0


def create_app_icon() -> QIcon:
    """온기 캡처 도구 전용 아이콘(ongi-capture-icon.ico)을 로드합니다."""
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    for name in ("ongi-capture-icon.ico", "ongi-icon.ico"):
        ico_path = os.path.join(base_dir, name)
        if os.path.exists(ico_path):
            return QIcon(ico_path)

    pix = QPixmap(64, 64)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setBrush(QColor("#0EA5E9"))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(4, 4, 56, 56, 14, 14)
    p.end()
    return QIcon(pix)


def register_global_hotkey(hotkey_str: str) -> bool:
    user32.UnregisterHotKey(None, HOTKEY_ID)
    mods, vk = parse_hotkey(hotkey_str)
    return bool(user32.RegisterHotKey(None, HOTKEY_ID, mods, vk))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("캡처 도구")
    app.setQuitOnLastWindowClosed(True)

    icon = create_app_icon()
    app.setWindowIcon(icon)

    win = SnippingMainWindow()
    win.setWindowIcon(icon)

    # 전역 단축키 등록 (우클릭·좌클릭 메뉴 캡처 F9 통일 — 즉시 화면 고정 후 드래그 캡처)
    hk_filter = WinHotkeyFilter(lambda: win.start_capture_flow(immediate=True, adjust=False))
    app.installNativeEventFilter(hk_filter)
    register_global_hotkey(win.settings.get("hotkey", "F9"))
    win.hotkey_updated.connect(register_global_hotkey)

    # 시스템 트레이 아이콘
    tray = QSystemTrayIcon(icon, app)
    tray.setToolTip("캡처 도구 (전역 단축키 활성화)")
    tray_menu = QMenu()
    act_capture = QAction("＋ 새 캡처 시작", tray_menu)
    act_capture.triggered.connect(win.start_capture_flow)
    act_show = QAction("창 열기", tray_menu)
    act_show.triggered.connect(lambda: (win.showNormal(), win.activateWindow()))
    act_quit = QAction("종료", tray_menu)
    act_quit.triggered.connect(app.quit)
    tray_menu.addActions([act_capture, act_show])
    tray_menu.addSeparator()
    tray_menu.addAction(act_quit)
    tray.setContextMenu(tray_menu)
    tray.activated.connect(
        lambda reason: (win.showNormal(), win.activateWindow())
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick
        else None
    )
    tray.show()

    win.show()
    exit_code = app.exec()
    user32.UnregisterHotKey(None, HOTKEY_ID)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
