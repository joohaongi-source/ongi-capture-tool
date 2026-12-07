"""4가지 통일된 테마 스타일시트 (그레이, 다크, 라이트 블루, 웜 크림)"""

THEMES = {
    "gray": {
        "name_ko": "그레이",
        "name_en": "Gray",
        "name_ja": "グレー",
        "name_zh": "灰色",
        "canvas_bg": "#ECEEF1",
        "accent": "#0078D4",
        "icon_color": "#1F2328",
        "qss": """
            QMainWindow, QDialog { background-color: #F3F4F6; color: #1F2328; }
            QLabel { color: #1F2328; }
            QLabel#WelcomeSub { color: #57606A; }
            QFrame#TopToolbar { background-color: #FBF9FB; border-bottom: 1px solid #E5E3E6; }
            QFrame#DesignToolbar { background-color: #F5F6F8; border-bottom: 1px solid #E2E5EA; }
            QFrame#SubToolbar { background-color: #FFFFFF; border: 1px solid #D8DCE2; border-radius: 8px; }
            QFrame#SidePanel { background-color: #FFFFFF; border-left: 1px solid #DFE2E6; }
            QPushButton, QToolButton {
                background-color: transparent; border: 1px solid transparent; border-radius: 6px;
                padding: 5px 10px; min-height: 24px; color: #1F2328;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QPushButton:hover, QToolButton:hover { background-color: #EAECEF; }
            QPushButton:pressed, QToolButton:pressed { background-color: #DCE0E5; }
            QPushButton:disabled, QToolButton:disabled { color: #A0A8B0; }
            QPushButton:checked, QToolButton:checked {
                background-color: #E5F1FB; border: 1px solid #0078D4; color: #005A9E; font-weight: bold;
            }
            QPushButton#NewCaptureBtn {
                background-color: #FFFFFF; color: #1F2328; border: 1px solid #D1D5DB;
                padding: 6px 14px; font-weight: bold;
            }
            QPushButton#NewCaptureBtn:hover { background-color: #F3F4F6; border-color: #B8C0CC; }
            QToolButton#PrecisionBtn, QPushButton#SecondaryBtn {
                background-color: #FFFFFF; color: #1F2328; border: 1px solid #D1D5DB;
                padding: 5px 12px; font-weight: bold;
            }
            QToolButton#PrecisionBtn:hover, QPushButton#SecondaryBtn:hover { background-color: #F3F4F6; }
            QPushButton#UndoRedoBtn {
                font-size: 22px; font-weight: bold; min-width: 38px; min-height: 32px; padding: 0px 6px;
            }
            QFrame#ModeToggleGroup { background-color: #EAECEF; border-radius: 6px; padding: 2px; }
            QFrame#ModeToggleGroup QPushButton { padding: 4px 10px; border-radius: 5px; }
            QFrame#ModeToggleGroup QPushButton:checked {
                background-color: #FFFFFF; border: 1px solid #D1D5DB; color: #1F2328;
            }
            QMenu {
                background-color: #FFFFFF; border: 1px solid #D0D5DD; border-radius: 8px;
                padding: 6px; color: #1F2328; font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QMenu::item { padding: 7px 22px 7px 14px; border-radius: 5px; }
            QMenu::item:selected { background-color: #EAECEF; color: #111111; }
            QLineEdit, QComboBox {
                background-color: #FFFFFF; color: #1F2328; border: 1px solid #CFD4DC;
                border-radius: 6px; padding: 5px 8px; font-size: 12px;
            }
            QSpinBox {
                background-color: #FFFFFF; color: #1F2328;
                min-width: 68px; min-height: 26px; font-size: 13px;
            }
            QStatusBar {
                background-color: #FBF9FB; border-top: 1px solid #E5E3E6; color: #4B5563;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 12px;
            }
        """,
    },
    "dark": {
        "name_ko": "블랙",
        "name_en": "Black",
        "name_ja": "ブラック",
        "name_zh": "深邃黑",
        "canvas_bg": "#12141A",
        "accent": "#4F46E5",
        "icon_color": "#F1F5F9",
        "qss": """
            QMainWindow, QDialog { background-color: #181B23; color: #F1F5F9; }
            QLabel { color: #F1F5F9; }
            QLabel#WelcomeSub { color: #CBD5E1; }
            QFrame#TopToolbar { background-color: #1E222D; border-bottom: 1px solid #2E3446; }
            QFrame#DesignToolbar { background-color: #181B23; border-bottom: 1px solid #2E3446; }
            QFrame#SubToolbar { background-color: #252A38; border: 1px solid #3C455E; border-radius: 8px; }
            QFrame#SidePanel { background-color: #1E222D; border-left: 1px solid #2E3446; }
            QPushButton, QToolButton {
                background-color: transparent; border: 1px solid transparent; border-radius: 6px;
                padding: 5px 10px; min-height: 24px; color: #F1F5F9;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QPushButton:hover, QToolButton:hover { background-color: #2D3448; }
            QPushButton:pressed, QToolButton:pressed { background-color: #39425B; }
            QPushButton:disabled, QToolButton:disabled { color: #64748B; }
            QPushButton:checked, QToolButton:checked {
                background-color: #3B82F6; border: 1px solid #60A5FA; color: #FFFFFF; font-weight: bold;
            }
            QPushButton#NewCaptureBtn {
                background-color: #2B3142; color: #FFFFFF; border: 1px solid #475270;
                padding: 6px 14px; font-weight: bold;
            }
            QPushButton#NewCaptureBtn:hover { background-color: #384056; }
            QToolButton#PrecisionBtn, QPushButton#SecondaryBtn {
                background-color: #2B3142; color: #F8FAFC; border: 1px solid #475270;
                padding: 5px 12px; font-weight: bold;
            }
            QToolButton#PrecisionBtn:hover, QPushButton#SecondaryBtn:hover { background-color: #384056; }
            QPushButton#UndoRedoBtn {
                font-size: 22px; font-weight: bold; min-width: 38px; min-height: 32px; padding: 0px 6px; color: #F8FAFC;
            }
            QFrame#ModeToggleGroup { background-color: #2B3142; border-radius: 6px; padding: 2px; }
            QFrame#ModeToggleGroup QPushButton { padding: 4px 10px; border-radius: 5px; color: #E2E8F0; }
            QFrame#ModeToggleGroup QPushButton:checked {
                background-color: #3B82F6; border: 1px solid #60A5FA; color: #FFFFFF;
            }
            QMenu {
                background-color: #232836; border: 1px solid #475270; border-radius: 8px;
                padding: 6px; color: #F8FAFC; font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QMenu::item { padding: 7px 22px 7px 14px; border-radius: 5px; color: #F8FAFC; }
            QMenu::item:selected { background-color: #3B82F6; color: #FFFFFF; }
            QLineEdit, QComboBox {
                background-color: #252A38; color: #F8FAFC; border: 1px solid #475270;
                border-radius: 6px; padding: 5px 8px; font-size: 12px;
            }
            QSpinBox {
                background-color: #252A38; color: #F8FAFC;
                min-width: 68px; min-height: 26px; font-size: 13px;
            }
            QComboBox QAbstractItemView {
                background-color: #232836; color: #F8FAFC; selection-background-color: #3B82F6;
            }
            QCheckBox { color: #F1F5F9; }
            QStatusBar {
                background-color: #1E222D; border-top: 1px solid #2E3446; color: #CBD5E1;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 12px;
            }
        """,
    },
    "soft_blue": {
        "name_ko": "라이트 블루",
        "name_en": "Soft Blue",
        "name_ja": "ソフトブルー",
        "name_zh": "浅蓝",
        "canvas_bg": "#EBF2FA",
        "accent": "#2563EB",
        "icon_color": "#1E3A8A",
        "qss": """
            QMainWindow, QDialog { background-color: #F0F6FC; color: #1E293B; }
            QLabel { color: #1E293B; }
            QLabel#WelcomeSub { color: #475569; }
            QFrame#TopToolbar { background-color: #F7FAFE; border-bottom: 1px solid #D3E3F5; }
            QFrame#DesignToolbar { background-color: #EDF4FC; border-bottom: 1px solid #D3E3F5; }
            QFrame#SubToolbar { background-color: #FFFFFF; border: 1px solid #C6DCF4; border-radius: 8px; }
            QFrame#SidePanel { background-color: #FAFCFF; border-left: 1px solid #D3E3F5; }
            QPushButton, QToolButton {
                background-color: transparent; border: 1px solid transparent; border-radius: 6px;
                padding: 5px 10px; min-height: 24px; color: #1E293B;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QPushButton:hover, QToolButton:hover { background-color: #DCEAF9; }
            QPushButton:pressed, QToolButton:pressed { background-color: #C9DFF6; }
            QPushButton:disabled, QToolButton:disabled { color: #94A3B8; }
            QPushButton:checked, QToolButton:checked {
                background-color: #DBEAFE; border: 1px solid #2563EB; color: #1D4ED8; font-weight: bold;
            }
            QPushButton#NewCaptureBtn {
                background-color: #FFFFFF; color: #1E3A8A; border: 1px solid #B6D2F2;
                padding: 6px 14px; font-weight: bold;
            }
            QPushButton#NewCaptureBtn:hover { background-color: #E6F0FC; }
            QToolButton#PrecisionBtn, QPushButton#SecondaryBtn {
                background-color: #FFFFFF; color: #1E3A8A; border: 1px solid #B6D2F2;
                padding: 5px 12px; font-weight: bold;
            }
            QToolButton#PrecisionBtn:hover, QPushButton#SecondaryBtn:hover { background-color: #E6F0FC; }
            QPushButton#UndoRedoBtn {
                font-size: 22px; font-weight: bold; min-width: 38px; min-height: 32px; padding: 0px 6px;
            }
            QFrame#ModeToggleGroup { background-color: #DCEAF9; border-radius: 6px; padding: 2px; }
            QFrame#ModeToggleGroup QPushButton { padding: 4px 10px; border-radius: 5px; }
            QFrame#ModeToggleGroup QPushButton:checked {
                background-color: #FFFFFF; border: 1px solid #B6D2F2; color: #1E3A8A;
            }
            QMenu {
                background-color: #FFFFFF; border: 1px solid #C6DCF4; border-radius: 8px;
                padding: 6px; color: #1E293B; font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QMenu::item { padding: 7px 22px 7px 14px; border-radius: 5px; }
            QMenu::item:selected { background-color: #DCEAF9; color: #1E3A8A; }
            QLineEdit, QComboBox {
                background-color: #FFFFFF; color: #1E293B; border: 1px solid #BDD6F2;
                border-radius: 6px; padding: 5px 8px; font-size: 12px;
            }
            QSpinBox {
                background-color: #FFFFFF; color: #1E293B;
                min-width: 68px; min-height: 26px; font-size: 13px;
            }
            QStatusBar {
                background-color: #F7FAFE; border-top: 1px solid #D3E3F5; color: #475569;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 12px;
            }
        """,
    },
    "warm_cream": {
        "name_ko": "웜 크림",
        "name_en": "Warm Cream",
        "name_ja": "ウォームクリーム",
        "name_zh": "暖米色",
        "canvas_bg": "#F2EDE4",
        "accent": "#B45309",
        "icon_color": "#292524",
        "qss": """
            QMainWindow, QDialog { background-color: #FAF7F2; color: #292524; }
            QLabel { color: #292524; }
            QLabel#WelcomeSub { color: #57534E; }
            QFrame#TopToolbar { background-color: #FCF9F4; border-bottom: 1px solid #E6DEC8; }
            QFrame#DesignToolbar { background-color: #F6F1E7; border-bottom: 1px solid #E6DEC8; }
            QFrame#SubToolbar { background-color: #FFFFFF; border: 1px solid #E0D5BC; border-radius: 8px; }
            QFrame#SidePanel { background-color: #FDFBF7; border-left: 1px solid #E6DEC8; }
            QPushButton, QToolButton {
                background-color: transparent; border: 1px solid transparent; border-radius: 6px;
                padding: 5px 10px; min-height: 24px; color: #292524;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QPushButton:hover, QToolButton:hover { background-color: #ECE4D4; }
            QPushButton:pressed, QToolButton:pressed { background-color: #E0D5C0; }
            QPushButton:disabled, QToolButton:disabled { color: #A8A29E; }
            QPushButton:checked, QToolButton:checked {
                background-color: #FEF3C7; border: 1px solid #D97706; color: #92400E; font-weight: bold;
            }
            QPushButton#NewCaptureBtn {
                background-color: #FFFFFF; color: #44403C; border: 1px solid #D6CBB4;
                padding: 6px 14px; font-weight: bold;
            }
            QPushButton#NewCaptureBtn:hover { background-color: #F2EBE0; }
            QToolButton#PrecisionBtn, QPushButton#SecondaryBtn {
                background-color: #FFFFFF; color: #44403C; border: 1px solid #D6CBB4;
                padding: 5px 12px; font-weight: bold;
            }
            QToolButton#PrecisionBtn:hover, QPushButton#SecondaryBtn:hover { background-color: #F2EBE0; }
            QPushButton#UndoRedoBtn {
                font-size: 22px; font-weight: bold; min-width: 38px; min-height: 32px; padding: 0px 6px;
            }
            QFrame#ModeToggleGroup { background-color: #ECE4D4; border-radius: 6px; padding: 2px; }
            QFrame#ModeToggleGroup QPushButton { padding: 4px 10px; border-radius: 5px; }
            QFrame#ModeToggleGroup QPushButton:checked {
                background-color: #FFFFFF; border: 1px solid #D6CBB4; color: #292524;
            }
            QMenu {
                background-color: #FFFFFF; border: 1px solid #E0D5BC; border-radius: 8px;
                padding: 6px; color: #292524; font-family: "Malgun Gothic", "Segoe UI"; font-size: 13px;
            }
            QMenu::item { padding: 7px 22px 7px 14px; border-radius: 5px; }
            QMenu::item:selected { background-color: #F2EBE0; color: #78350F; }
            QLineEdit, QComboBox {
                background-color: #FFFFFF; color: #292524; border: 1px solid #D6CBB4;
                border-radius: 6px; padding: 5px 8px; font-size: 12px;
            }
            QSpinBox {
                background-color: #FFFFFF; color: #292524;
                min-width: 68px; min-height: 26px; font-size: 13px;
            }
            QStatusBar {
                background-color: #FCF9F4; border-top: 1px solid #E6DEC8; color: #57534E;
                font-family: "Malgun Gothic", "Segoe UI"; font-size: 12px;
            }
        """,
    },
}


def get_theme(theme_key: str) -> dict:
    return THEMES.get(theme_key, THEMES["gray"])
