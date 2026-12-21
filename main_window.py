import datetime
import os
import subprocess
import tempfile
from PySide6.QtCore import Qt, QPoint, QRect, QSize, QThread, QTimer, Signal
from PySide6.QtGui import (
    QAction,
    QColor,
    QFont,
    QGuiApplication,
    QImage,
    QKeySequence,
    QPainter,
    QShortcut,
    QTextOption,
)
from PySide6.QtPrintSupport import QPrintPreviewDialog, QPrinter
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QStatusBar,
    QTextBrowser,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QWidgetAction,
)

from capture_overlay import CaptureOverlay
from editor_canvas import EditorCanvas
from i18n import LANGUAGES, get_help_html, tr
from icons import make_svg_icon
from ocr_engine import run_windows_ocr
from recorder import ScreenRecorderController
from scroll_capture import MouseMenuCaptureWaiter, MultiCaptureStitchBar, ScrollCaptureController
from settings import load_settings, save_settings
from themes import THEMES, get_theme


PRESET_COLORS = [
    "#111111", "#FFFFFF", "#E81123", "#FF8C00",
    "#FFF100", "#107C10", "#0078D4", "#881798",
    "#00B7C3", "#E3008C", "#767676", "#8E562E",
]


class FlowLayout(QLayout):
    """창이 좁아져도 버튼 간격과 크기를 찌그러뜨리지 않고 자연스럽게 다음 줄로 넘기는 레이아웃"""

    def __init__(self, parent=None, margin: int = 8, h_spacing: int = 6, v_spacing: int = 6):
        super().__init__(parent)
        self._items = []
        self._h_space = h_spacing
        self._v_space = v_spacing
        self.setContentsMargins(margin, 6, margin, 6)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            if item.widget() and item.widget().isHidden():
                continue
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        size += QSize(m.left() + m.right(), m.top() + m.bottom())
        return size

    def _do_layout(self, rect: QRect, test_only: bool) -> int:
        m = self.contentsMargins()
        eff = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        x = eff.x()
        y = eff.y()
        rows: list[tuple[int, int, list[tuple[int, object, QSize]]]] = []
        current_row: list[tuple[int, object, QSize]] = []
        line_h = 0

        for item in self._items:
            w = item.widget()
            if w is not None and w.isHidden():
                continue
            hint = item.sizeHint()
            next_x = x + hint.width() + self._h_space
            if next_x - self._h_space > eff.right() + 1 and line_h > 0:
                rows.append((y, line_h, current_row))
                current_row = []
                x = eff.x()
                y = y + line_h + self._v_space
                next_x = x + hint.width() + self._h_space
                line_h = 0
            current_row.append((x, item, hint))
            x = next_x
            line_h = max(line_h, hint.height())

        if current_row:
            rows.append((y, line_h, current_row))

        if not test_only:
            for row_y, row_h, items_in_row in rows:
                for ix, item, hint in items_in_row:
                    # 모든 아이콘이 위아래로 어긋나지 않도록 행의 세로 중앙에 정확히 정렬
                    centered_y = row_y + (row_h - hint.height()) // 2
                    item.setGeometry(QRect(QPoint(ix, centered_y), hint))

        return y + line_h - rect.y() + m.bottom()


class OcrWorker(QThread):
    finished_ocr = Signal(dict)

    def __init__(self, image: QImage, parent=None):
        super().__init__(parent)
        self.image = image.copy()

    def run(self):
        result = run_windows_ocr(self.image)
        self.finished_ocr.emit(result)


class CountdownOverlay(QWidget):
    """지연 캡처 카운트다운 표시 오버레이"""

    def __init__(self, seconds: int, on_done):
        super().__init__(None)
        self.remaining = seconds
        self.on_done = on_done
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(160, 160)

        geo = QGuiApplication.primaryScreen().geometry()
        self.move(geo.x() + (geo.width() - self.width()) // 2, geo.y() + 60)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._step)
        self.timer.start(1000)

    def _step(self):
        self.remaining -= 1
        if self.remaining <= 0:
            self.timer.stop()
            self.close()
            QTimer.singleShot(120, self.on_done)
        else:
            self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setBrush(QColor(24, 24, 24, 210))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(10, 10, 140, 140)
        painter.setPen(QColor("#FFFFFF"))
        painter.setFont(QFont("Segoe UI", 48, QFont.Weight.Bold))
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, str(self.remaining))
        painter.end()


class HelpDialog(QDialog):
    """언제든 눌러서 볼 수 있는 다국어 사용 설명서"""

    def __init__(self, hotkey: str = "F9", lang: str = "ko", parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr(lang, "help_title"))
        self.resize(780, 660)

        layout = QVBoxLayout(self)
        browser = QTextBrowser(self)
        browser.setStyleSheet(
            "QTextBrowser { background: #FFFFFF; color: #1F2328; border: 1px solid #D0D5DD; border-radius: 8px; padding: 14px; font-family: 'Malgun Gothic', 'Segoe UI'; font-size: 13px; }"
        )
        browser.setHtml(get_help_html(lang, hotkey))
        layout.addWidget(browser)

        btn_close = QPushButton(tr(lang, "close"))
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(self.accept)
        h = QHBoxLayout()
        h.addStretch(1)
        h.addWidget(btn_close)
        layout.addLayout(h)


class SettingsDialog(QDialog):
    def __init__(self, settings: dict, parent=None):
        super().__init__(parent)
        self.settings = dict(settings)
        self.lang = self.settings.get("language", "ko")
        self.setWindowTitle(tr(self.lang, "settings_title"))
        self.setMinimumWidth(460)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # 테마 선택 (4가지)
        self.combo_theme = QComboBox()
        self.theme_keys = list(THEMES.keys())
        for tk in self.theme_keys:
            name_key = f"name_{self.lang}"
            self.combo_theme.addItem(THEMES[tk].get(name_key, THEMES[tk]["name_ko"]), tk)
        cur_theme = self.settings.get("theme", "gray")
        if cur_theme in self.theme_keys:
            self.combo_theme.setCurrentIndex(self.theme_keys.index(cur_theme))
        form.addRow(tr(self.lang, "set_theme"), self.combo_theme)

        # 언어 선택 (4개국어)
        self.combo_lang = QComboBox()
        self.lang_keys = list(LANGUAGES.keys())
        for lk in self.lang_keys:
            self.combo_lang.addItem(LANGUAGES[lk], lk)
        if self.lang in self.lang_keys:
            self.combo_lang.setCurrentIndex(self.lang_keys.index(self.lang))
        form.addRow(tr(self.lang, "set_lang"), self.combo_lang)

        self.chk_auto_copy = QCheckBox(tr(self.lang, "set_auto_copy"))
        self.chk_auto_copy.setChecked(self.settings.get("auto_copy", True))
        form.addRow(self.chk_auto_copy)

        self.chk_auto_save = QCheckBox(tr(self.lang, "set_auto_save"))
        self.chk_auto_save.setChecked(self.settings.get("auto_save", False))
        form.addRow(self.chk_auto_save)

        dir_row = QHBoxLayout()
        self.edit_dir = QLineEdit(self.settings.get("save_dir", ""))
        btn_browse = QPushButton("...")
        btn_browse.setFixedWidth(40)
        btn_browse.clicked.connect(self._pick_dir)
        dir_row.addWidget(self.edit_dir)
        dir_row.addWidget(btn_browse)
        form.addRow(tr(self.lang, "set_save_dir"), dir_row)

        self.combo_hotkey = QComboBox()
        hotkeys = ["F9", "F10", "PrintScreen", "Ctrl+Shift+S", "Ctrl+Shift+A", "Alt+Shift+S", "Ctrl+Alt+S"]
        self.combo_hotkey.addItems(hotkeys)
        cur_hk = self.settings.get("hotkey", "F9")
        if cur_hk not in hotkeys:
            self.combo_hotkey.addItem(cur_hk)
        self.combo_hotkey.setCurrentText(cur_hk)
        form.addRow(tr(self.lang, "set_hotkey"), self.combo_hotkey)

        self.spin_fps = QSpinBox()
        self.spin_fps.setRange(10, 60)
        self.spin_fps.setValue(int(self.settings.get("record_fps", 30)))
        self.spin_fps.setSuffix(" FPS")
        form.addRow(tr(self.lang, "set_fps"), self.spin_fps)

        self.chk_cursor = QCheckBox(tr(self.lang, "set_cursor"))
        self.chk_cursor.setChecked(self.settings.get("include_cursor_in_recording", True))
        form.addRow(self.chk_cursor)

        # 외부 연결 프로그램 (그림판 / 온기이미지뷰어 / 직접 선택)
        self.combo_ext_mode = QComboBox()
        self.combo_ext_mode.addItem("그림판 (mspaint)", "mspaint")
        self.combo_ext_mode.addItem("온기이미지뷰어", "ongi")
        self.combo_ext_mode.addItem("직접 선택 (.exe / .bat)", "custom")
        cur_ext = self.settings.get("external_app_mode", "mspaint")
        idx_ext = self.combo_ext_mode.findData(cur_ext)
        if idx_ext >= 0:
            self.combo_ext_mode.setCurrentIndex(idx_ext)
        form.addRow("외부 연결 프로그램:", self.combo_ext_mode)

        ext_row = QHBoxLayout()
        self.edit_ext_path = QLineEdit(self.settings.get("external_app_path", ""))
        self.edit_ext_path.setPlaceholderText("온기이미지뷰어 실행 파일(.exe / .bat) 경로")
        btn_ext_browse = QPushButton("...")
        btn_ext_browse.setFixedWidth(40)
        btn_ext_browse.clicked.connect(self._pick_ext_app)
        ext_row.addWidget(self.edit_ext_path)
        ext_row.addWidget(btn_ext_browse)
        form.addRow("뷰어 실행 파일 경로:", ext_row)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _pick_dir(self):
        d = QFileDialog.getExistingDirectory(self, tr(self.lang, "set_save_dir"), self.edit_dir.text())
        if d:
            self.edit_dir.setText(d)

    def _pick_ext_app(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "연결할 프로그램(온기이미지뷰어 등) 선택",
            self.edit_ext_path.text(),
            "실행 파일 (*.exe *.bat *.cmd);;모든 파일 (*.*)",
        )
        if path:
            self.edit_ext_path.setText(path)
            if self.combo_ext_mode.currentData() == "mspaint":
                self.combo_ext_mode.setCurrentIndex(1)

    def get_updated_settings(self) -> dict:
        self.settings["theme"] = self.combo_theme.currentData()
        self.settings["language"] = self.combo_lang.currentData()
        self.settings["auto_copy"] = self.chk_auto_copy.isChecked()
        self.settings["auto_save"] = self.chk_auto_save.isChecked()
        self.settings["save_dir"] = self.edit_dir.text().strip() or self.settings["save_dir"]
        self.settings["hotkey"] = self.combo_hotkey.currentText()
        self.settings["record_fps"] = self.spin_fps.value()
        self.settings["include_cursor_in_recording"] = self.chk_cursor.isChecked()
        self.settings["external_app_mode"] = self.combo_ext_mode.currentData()
        self.settings["external_app_path"] = self.edit_ext_path.text().strip()
        return self.settings


class SnippingMainWindow(QMainWindow):
    hotkey_updated = Signal(str)

    def __init__(self):
        super().__init__()
        self.settings = load_settings()
        self.lang = self.settings.get("language", "ko")
        self.theme_key = self.settings.get("theme", "gray")
        self.media_mode = "photo"  # "photo" | "video"
        self.capture_mode = self.settings.get("capture_mode", "rect")
        self.delay_seconds = int(self.settings.get("delay_seconds", 0))
        self._pending_adjust_mode = False
        self._pending_override_mode: str | None = None
        self.overlay: CaptureOverlay | None = None
        self.countdown: CountdownOverlay | None = None
        self.recorder: ScreenRecorderController | None = None
        self.scroll_controller: ScrollCaptureController | None = None
        self.stitch_bar: MultiCaptureStitchBar | None = None
        self.mouse_waiter: MouseMenuCaptureWaiter | None = None
        self._stitch_frames: list[QImage] = []
        self._stitch_session_active: bool = False
        self.ocr_worker: OcrWorker | None = None
        self.last_video_path: str = ""
        self._pending_append_capture: bool = False

        self.setWindowTitle(tr(self.lang, "app_title"))
        self.setMinimumSize(440, 280)
        self.resize(1020, 620)
        self._build_ui()
        self._apply_theme(self.theme_key)
        self._apply_language(self.lang)
        self._apply_initial_settings()
        self._setup_shortcuts()
        self._update_toolbar_visibility()

    def _apply_theme(self, theme_key: str):
        self.theme_key = theme_key
        theme = get_theme(theme_key)
        self.setStyleSheet(theme["qss"])
        if hasattr(self, "canvas"):
            self.canvas.canvas_bg_color = theme["canvas_bg"]
            self.canvas.update()
        if hasattr(self, "scroll_area"):
            self.scroll_area.setStyleSheet(f"QScrollArea {{ background-color: {theme['canvas_bg']}; border: none; }}")
        self._refresh_icons(theme.get("icon_color", "#1F2328"))

    def _refresh_icons(self, color: str):
        """현재 테마 색상에 맞춰 모든 툴바 SVG 아이콘을 선명하게 업데이트합니다."""
        icon_map = [
            (self.btn_new, "new_capture", 20),
            (self.btn_scroll, "scroll_capture", 19),
            (self.btn_stitch, "stitch_capture", 19),
            (self.btn_mouse_menu, "mouse_menu", 19),
            (self.btn_photo_mode, "camera", 19),
            (self.btn_video_mode, "video", 19),
            (self.btn_capture_mode, "region", 19),
            (self.btn_delay, "delay", 19),
            (self.btn_pen, "pen", 19),
            (self.btn_highlighter, "highlighter", 19),
            (self.btn_eraser, "eraser", 19),
            (self.btn_shape, "shapes", 19),
            (self.btn_crop, "crop", 19),
            (self.btn_ocr, "ocr", 19),
            (self.btn_undo, "undo", 21),
            (self.btn_redo, "redo", 21),
            (self.btn_paint, "external", 19),
            (self.btn_save, "save", 19),
            (self.btn_copy, "copy", 19),
            (self.btn_help, "help", 19),
            (self.btn_more, "more", 19),
            (self.btn_stamp, "stamp", 18),
            (self.btn_text, "text_btn", 18),
            (self.btn_spotlight, "spotlight", 18),
            (self.btn_mosaic, "mosaic", 18),
            (self.btn_measure, "measure", 18),
            (self.btn_color_picker, "color_picker", 18),
            (self.btn_padding, "padding", 18),
            (self.btn_toggle_prompt, "ai_notes", 18),
        ]
        for btn, name, sz in icon_map:
            btn.setIcon(make_svg_icon(name, color, sz))
            btn.setIconSize(QSize(sz, sz))

    def _apply_language(self, lang: str):
        self.lang = lang
        self.btn_new.setText("")
        self.btn_new.setToolTip(tr(lang, "new_capture_tip"))
        self.btn_scroll.setText("")
        self.btn_scroll.setToolTip(tr(lang, "scroll_btn_tip"))
        self.btn_stitch.setText("")
        self.btn_stitch.setToolTip(tr(lang, "stitch_btn_tip"))
        self.btn_mouse_menu.setText("")
        self.btn_mouse_menu.setToolTip(tr(lang, "mouse_menu_tip", hk=self.settings.get("hotkey", "F9")))
        self._build_capture_mode_menu()
        self._build_delay_menu()
        self._build_more_menu()

        # 아이콘 전용 버튼들은 깔끔한 툴팁으로 다국어 이름 표시
        self.btn_pen.setText("")
        self.btn_pen.setToolTip(tr(lang, "pen"))
        self.btn_highlighter.setText("")
        self.btn_highlighter.setToolTip(tr(lang, "highlighter"))
        self.btn_eraser.setText("")
        self.btn_eraser.setToolTip(tr(lang, "eraser"))
        self.btn_shape.setText("")
        self.btn_shape.setToolTip(tr(lang, "shape"))
        self.btn_crop.setText("")
        self.btn_crop.setToolTip(tr(lang, "crop"))
        self.btn_ocr.setText("")
        self.btn_ocr.setToolTip(tr(lang, "ocr"))
        self.btn_undo.setText("")
        self.btn_redo.setText("")

        ext_mode = self.settings.get("external_app_mode", "mspaint")
        ext_tip = "온기이미지뷰어에서 열기" if ext_mode == "ongi" else tr(lang, "paint")
        self.btn_paint.setText("")
        self.btn_paint.setToolTip(ext_tip)
        self.btn_save.setText("")
        self.btn_save.setToolTip(tr(lang, "save"))
        self.btn_copy.setText("")
        self.btn_copy.setToolTip(tr(lang, "copy"))
        self.btn_help.setText("")
        self.btn_help.setToolTip(tr(lang, "help") + " (F1)")
        self.btn_more.setText("")

        self.lbl_design.setText(tr(lang, "design_label"))
        self.btn_stamp.setText(" " + tr(lang, "stamp").replace("① ", ""))
        self.btn_stamp.setToolTip(tr(lang, "stamp"))
        self.btn_text.setText(" " + tr(lang, "text_btn").replace("💬 ", ""))
        self.btn_text.setToolTip(tr(lang, "text_btn"))
        self.btn_spotlight.setText(" " + tr(lang, "spotlight").replace("🔦 ", ""))
        self.btn_spotlight.setToolTip(tr(lang, "spotlight"))
        self.btn_mosaic.setText(" " + tr(lang, "mosaic").replace("▦ ", ""))
        self.btn_mosaic.setToolTip(tr(lang, "mosaic"))
        self.btn_measure.setText(" " + tr(lang, "measure").replace("📐 ", ""))
        self.btn_measure.setToolTip(tr(lang, "measure"))
        self.btn_color_picker.setText(" " + tr(lang, "color_picker").replace("🎨 ", ""))
        self.btn_color_picker.setToolTip(tr(lang, "color_picker"))
        self.btn_padding.setText(" " + tr(lang, "padding").replace("⬜ ", ""))
        self.btn_padding.setToolTip(tr(lang, "padding"))
        self.btn_toggle_prompt.setText(" " + tr(lang, "ai_prompt").replace("📝 ", ""))
        self.btn_toggle_prompt.setToolTip(tr(lang, "ai_prompt"))

        self.lbl_welcome_sub.setText(tr(lang, "welcome_sub"))
        self.lbl_prompt_title.setText(tr(lang, "ai_panel_title"))
        self.lbl_prompt_desc.setText(tr(lang, "ai_panel_desc"))
        self.btn_copy_prompt_txt.setText(tr(lang, "ai_copy_text"))
        self.btn_copy_prompt_img.setText(tr(lang, "ai_copy_img"))
        self.lbl_status_info.setText(tr(lang, "ready"))
        self._refresh_welcome_text()

    def _apply_fluent_style(self):
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #FAF8FA;
            }
            QFrame#TopToolbar {
                background-color: #FBF9FB;
                border-bottom: 1px solid #E5E3E6;
            }
            QFrame#SubToolbar {
                background-color: #FFFFFF;
                border: 1px solid #E2E0E3;
                border-radius: 8px;
            }
            QPushButton, QToolButton {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 5px 10px;
                color: #1F1F1F;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 13px;
            }
            QPushButton:hover, QToolButton:hover {
                background-color: #EFECEF;
            }
            QPushButton:pressed, QToolButton:pressed {
                background-color: #E4E1E4;
            }
            QPushButton:checked, QToolButton:checked {
                background-color: #E5F1FB;
                border: 1px solid #0078D4;
                color: #005A9E;
                font-weight: bold;
            }
            QPushButton#NewCaptureBtn {
                background-color: #FFFFFF;
                border: 1px solid #D5D3D6;
                padding: 6px 14px;
                font-weight: bold;
            }
            QPushButton#NewCaptureBtn:hover {
                background-color: #F4F2F5;
            }
            QFrame#ModeToggleGroup {
                background-color: #EFECEF;
                border-radius: 6px;
                padding: 2px;
            }
            QFrame#ModeToggleGroup QPushButton {
                padding: 4px 10px;
                border-radius: 5px;
            }
            QFrame#ModeToggleGroup QPushButton:checked {
                background-color: #FFFFFF;
                border: 1px solid #D8D6D9;
                color: #1F1F1F;
            }
            QMenu {
                background-color: #FFFFFF;
                border: 1px solid #DCDADF;
                border-radius: 8px;
                padding: 6px;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 13px;
            }
            QMenu::item {
                padding: 7px 24px 7px 14px;
                border-radius: 5px;
            }
            QMenu::item:selected {
                background-color: #EFECEF;
                color: #111111;
            }
            QStatusBar {
                background-color: #FBF9FB;
                border-top: 1px solid #E5E3E6;
                color: #555555;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 12px;
            }
            """
        )

    def _build_ui(self):
        central = QWidget(self)
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. 상단 메인 툴바 (창을 줄여도 기본 간격·크기를 유지하며 자연스럽게 줄바꿈)
        toolbar = QFrame(self)
        toolbar.setObjectName("TopToolbar")
        tb_layout = FlowLayout(toolbar, margin=10, h_spacing=6, v_spacing=6)

        # 새 캡처 아이콘 (언제나 사각형 드래그 캡처로 고정!)
        self.btn_new = QPushButton("")
        self.btn_new.setObjectName("NewCaptureBtn")
        self.btn_new.setFixedSize(36, 36)
        self.btn_new.setStyleSheet("padding: 0px; min-height: 0px;")
        self.btn_new.setToolTip("새 캡처 (Ctrl+N)")
        self.btn_new.clicked.connect(lambda: self.start_capture_flow(immediate=False, adjust=False, override_mode="rect"))
        tb_layout.addWidget(self.btn_new)

        # 스크롤 캡처 아이콘 (풀다운 없음, 단독)
        self.btn_scroll = QPushButton("")
        self.btn_scroll.setObjectName("ScrollCaptureBtn")
        self.btn_scroll.setFixedSize(36, 36)
        self.btn_scroll.setToolTip("스크롤 캡처")
        self.btn_scroll.clicked.connect(lambda: self.start_capture_flow(immediate=False, adjust=False, override_mode="scroll"))
        tb_layout.addWidget(self.btn_scroll)

        # 캡처+캡처 합치기 아이콘 (풀다운 없음, 단독)
        self.btn_stitch = QPushButton("")
        self.btn_stitch.setObjectName("StitchCaptureBtn")
        self.btn_stitch.setFixedSize(36, 36)
        self.btn_stitch.setToolTip("캡처+캡처 합치기")
        self.btn_stitch.clicked.connect(self._start_append_capture)
        tb_layout.addWidget(self.btn_stitch)

        # 우클릭·좌클릭 메뉴 캡처 아이콘 (누른 뒤 원하는 곳에서 우/좌클릭 시 즉시 캡처)
        self.btn_mouse_menu = QPushButton("")
        self.btn_mouse_menu.setObjectName("MouseMenuBtn")
        self.btn_mouse_menu.setFixedSize(36, 36)
        self.btn_mouse_menu.setToolTip("우/좌클릭(F9)")
        self.btn_mouse_menu.clicked.connect(self._start_mouse_menu_capture)
        tb_layout.addWidget(self.btn_mouse_menu)

        # 사진 / 동영상 녹화 토글 (하단 잘림 없이 36px 통일)
        mode_group = QFrame(self)
        mode_group.setObjectName("ModeToggleGroup")
        mode_group.setFixedHeight(36)
        mg_layout = QHBoxLayout(mode_group)
        mg_layout.setContentsMargins(3, 3, 3, 3)
        mg_layout.setSpacing(2)

        self.btn_photo_mode = QPushButton("")
        self.btn_photo_mode.setFixedSize(34, 30)
        self.btn_photo_mode.setStyleSheet("padding: 0px; min-height: 0px;")
        self.btn_photo_mode.setToolTip("사진 캡처")
        self.btn_photo_mode.setCheckable(True)
        self.btn_photo_mode.setChecked(True)
        self.btn_photo_mode.clicked.connect(lambda: self._set_media_mode("photo"))

        self.btn_video_mode = QPushButton("")
        self.btn_video_mode.setFixedSize(34, 30)
        self.btn_video_mode.setStyleSheet("padding: 0px; min-height: 0px;")
        self.btn_video_mode.setToolTip("동영상 녹화")
        self.btn_video_mode.setCheckable(True)
        self.btn_video_mode.clicked.connect(lambda: self._set_media_mode("video"))

        mg_layout.addWidget(self.btn_photo_mode)
        mg_layout.addWidget(self.btn_video_mode)
        tb_layout.addWidget(mode_group)

        # 캡처 영역 모드 드롭다운 (36px 통일)
        self.btn_capture_mode = QToolButton()
        self.btn_capture_mode.setFixedSize(44, 36)
        self.btn_capture_mode.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.btn_capture_mode.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self._build_capture_mode_menu()
        tb_layout.addWidget(self.btn_capture_mode)

        # 지연 시간 드롭다운 (36px 통일)
        self.btn_delay = QToolButton()
        self.btn_delay.setFixedSize(44, 36)
        self.btn_delay.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.btn_delay.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self._build_delay_menu()
        tb_layout.addWidget(self.btn_delay)

        # --- 중앙 편집 도구 그룹 (모든 버튼 36px 동일 높이로 한 줄 정렬) ---
        self.edit_tools_container = QWidget(self)
        self.edit_tools_container.setFixedHeight(36)
        et_layout = QHBoxLayout(self.edit_tools_container)
        et_layout.setContentsMargins(4, 0, 4, 0)
        et_layout.setSpacing(6)

        split_btn_qss = (
            "QToolButton { padding: 2px 15px 2px 4px; min-height: 24px; } "
            "QToolButton::menu-button { width: 15px; border: none; background: transparent; }"
        )

        self.pen_menu = self._build_stroke_menu("pen")
        self.btn_pen = QToolButton()
        self.btn_pen.setFixedSize(46, 36)
        self.btn_pen.setCheckable(True)
        self.btn_pen.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.btn_pen.setMenu(self.pen_menu)
        self.btn_pen.setStyleSheet(split_btn_qss)
        self.btn_pen.setToolTip("볼펜 (∨ 클릭 시 색상·굵기)")
        self.btn_pen.clicked.connect(lambda: self._on_popup_tool_clicked("pen", self.btn_pen, self.pen_menu))
        et_layout.addWidget(self.btn_pen)

        self.highlighter_menu = self._build_stroke_menu("highlighter")
        self.btn_highlighter = QToolButton()
        self.btn_highlighter.setFixedSize(46, 36)
        self.btn_highlighter.setCheckable(True)
        self.btn_highlighter.setPopupMode(QToolButton.ToolButtonPopupMode.MenuButtonPopup)
        self.btn_highlighter.setMenu(self.highlighter_menu)
        self.btn_highlighter.setStyleSheet(split_btn_qss)
        self.btn_highlighter.setToolTip("형광펜 (∨ 클릭 시 색상·굵기)")
        self.btn_highlighter.clicked.connect(lambda: self._on_popup_tool_clicked("highlighter", self.btn_highlighter, self.highlighter_menu))
        et_layout.addWidget(self.btn_highlighter)

        self.eraser_menu = QMenu(self)
        act_clear_ink = QAction(tr(self.lang, "clear_all_ink"), self)
        act_clear_ink.triggered.connect(lambda: self.canvas.clear_all_ink())
        self.eraser_menu.addAction(act_clear_ink)
        self.btn_eraser = QPushButton("")
        self.btn_eraser.setFixedSize(36, 36)
        self.btn_eraser.setCheckable(True)
        self.btn_eraser.setToolTip("지우개 (다시 클릭: 모두 지우기)")
        self.btn_eraser.clicked.connect(lambda: self._on_popup_tool_clicked("eraser", self.btn_eraser, self.eraser_menu))
        et_layout.addWidget(self.btn_eraser)

        self.btn_shape = QPushButton("")
        self.btn_shape.setFixedSize(36, 36)
        self.btn_shape.setCheckable(True)
        self.btn_shape.clicked.connect(lambda: self._select_tool("shape"))
        et_layout.addWidget(self.btn_shape)

        self.btn_crop = QPushButton("")
        self.btn_crop.setFixedSize(36, 36)
        self.btn_crop.setCheckable(True)
        self.btn_crop.clicked.connect(lambda: self._select_tool("crop"))
        et_layout.addWidget(self.btn_crop)

        self.btn_ocr = QPushButton("")
        self.btn_ocr.setFixedSize(36, 36)
        self.btn_ocr.setCheckable(True)
        self.btn_ocr.setToolTip("텍스트 추출 (OCR)")
        self.btn_ocr.clicked.connect(self._toggle_ocr_mode)
        et_layout.addWidget(self.btn_ocr)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFixedHeight(22)
        sep.setStyleSheet("color: #C8CCD4;")
        et_layout.addWidget(sep)

        self.btn_undo = QPushButton("")
        self.btn_undo.setObjectName("UndoRedoBtn")
        self.btn_undo.setFixedSize(36, 36)
        self.btn_undo.setToolTip("실행 취소 (Ctrl+Z)")
        self.btn_undo.clicked.connect(lambda: self.canvas.undo())
        et_layout.addWidget(self.btn_undo)

        self.btn_redo = QPushButton("")
        self.btn_redo.setObjectName("UndoRedoBtn")
        self.btn_redo.setFixedSize(36, 36)
        self.btn_redo.setToolTip("다시 실행 (Ctrl+Y)")
        self.btn_redo.clicked.connect(lambda: self.canvas.redo())
        et_layout.addWidget(self.btn_redo)

        tb_layout.addWidget(self.edit_tools_container)

        # --- 우측 액션 버튼들 (36px 동일 높이) ---
        self.btn_paint = QPushButton("")
        self.btn_paint.setFixedSize(36, 36)
        self.btn_paint.setToolTip("그림판(mspaint)에서 편집")
        self.btn_paint.clicked.connect(self._open_in_paint)
        tb_layout.addWidget(self.btn_paint)

        self.btn_save = QPushButton("")
        self.btn_save.setFixedSize(36, 36)
        self.btn_save.setToolTip("저장 (Ctrl+S)")
        self.btn_save.clicked.connect(self.save_image_dialog)
        tb_layout.addWidget(self.btn_save)

        self.btn_copy = QPushButton("")
        self.btn_copy.setFixedSize(36, 36)
        self.btn_copy.setToolTip("복사 (Ctrl+C)")
        self.btn_copy.clicked.connect(self.copy_to_clipboard)
        tb_layout.addWidget(self.btn_copy)

        self.btn_help = QPushButton("")
        self.btn_help.setFixedSize(36, 36)
        self.btn_help.setToolTip("도움말 (F1)")
        self.btn_help.clicked.connect(self.open_help_dialog)
        tb_layout.addWidget(self.btn_help)

        self.btn_more = QToolButton()
        self.btn_more.setFixedSize(44, 36)
        self.btn_more.setToolTip("더 보기")
        self.btn_more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self._build_more_menu()
        tb_layout.addWidget(self.btn_more)

        main_layout.addWidget(toolbar)

        # 1-2. 디자인·구도 설명용 2차 도구 바 (아이콘 + 이름 함께 표기, FlowLayout으로 간격 유지)
        self.design_bar = QFrame(self)
        self.design_bar.setObjectName("DesignToolbar")
        db_layout = FlowLayout(self.design_bar, margin=10, h_spacing=6, v_spacing=5)

        self.lbl_design = QLabel("설명 도구:")
        self.lbl_design.setFixedHeight(30)
        self.lbl_design.setStyleSheet("font-size: 12px; font-weight: bold; padding-right: 4px; opacity: 0.75;")
        db_layout.addWidget(self.lbl_design)

        self.btn_stamp = QPushButton(" 번호표")
        self.btn_stamp.setCheckable(True)
        self.btn_stamp.setMinimumHeight(30)
        self.btn_stamp.setToolTip("클릭할 때마다 1, 2, 3... 번호를 찍고 오른쪽 요청서에 자동 추가")
        self.btn_stamp.clicked.connect(lambda: self._select_tool("stamp"))
        db_layout.addWidget(self.btn_stamp)

        self.btn_text = QPushButton(" 텍스트")
        self.btn_text.setCheckable(True)
        self.btn_text.setMinimumHeight(30)
        self.btn_text.setToolTip("화면 바로 글쓰기 (크기 · 색상 · B · I · U)")
        self.btn_text.clicked.connect(lambda: self._select_tool("text"))
        db_layout.addWidget(self.btn_text)

        self.btn_spotlight = QPushButton(" 스포트라이트")
        self.btn_spotlight.setCheckable(True)
        self.btn_spotlight.setMinimumHeight(30)
        self.btn_spotlight.setToolTip("드래그한 부분만 밝게 강조하고 나머지 배경을 어둡게 처리")
        self.btn_spotlight.clicked.connect(lambda: self._select_tool("spotlight"))
        db_layout.addWidget(self.btn_spotlight)

        self.btn_mosaic = QPushButton(" 모자이크")
        self.btn_mosaic.setCheckable(True)
        self.btn_mosaic.setMinimumHeight(30)
        self.btn_mosaic.setToolTip("드래그한 영역을 모자이크로 가리기")
        self.btn_mosaic.clicked.connect(lambda: self._select_tool("mosaic"))
        db_layout.addWidget(self.btn_mosaic)

        self.btn_measure = QPushButton(" 크기 측정")
        self.btn_measure.setCheckable(True)
        self.btn_measure.setMinimumHeight(30)
        self.btn_measure.setToolTip("드래그해서 버튼/여백의 가로×세로 픽셀 크기 표시")
        self.btn_measure.clicked.connect(lambda: self._select_tool("measure"))
        db_layout.addWidget(self.btn_measure)

        self.btn_color_picker = QPushButton(" 색상 선택")
        self.btn_color_picker.setMinimumHeight(30)
        self.btn_color_picker.setToolTip("색상 선택 창에서 색을 고르거나 화면 색을 찍어 색상 코드(#HEX) 복사")
        self.btn_color_picker.clicked.connect(self._open_color_picker_dialog)
        db_layout.addWidget(self.btn_color_picker)

        self.btn_padding = QPushButton(" 여백 늘리기")
        self.btn_padding.setMinimumHeight(30)
        self.btn_padding.setToolTip("이미지 바깥쪽에 흰색 설명 공간(80px) 추가")
        self.btn_padding.clicked.connect(self._expand_padding)
        db_layout.addWidget(self.btn_padding)

        self.btn_toggle_prompt = QPushButton(" AI 요청서")
        self.btn_toggle_prompt.setCheckable(True)
        self.btn_toggle_prompt.setMinimumHeight(30)
        self.btn_toggle_prompt.setToolTip("번호별 수정 요청 메모 패널 열기/닫기")
        self.btn_toggle_prompt.clicked.connect(self._toggle_prompt_panel)
        db_layout.addWidget(self.btn_toggle_prompt)

        self.design_bar.setVisible(False)
        main_layout.addWidget(self.design_bar)

        # 2. 상황별 서브 툴바 (도형 / 자르기 / OCR)
        self.sub_bar_wrapper = QWidget(self)
        sw_layout = QHBoxLayout(self.sub_bar_wrapper)
        sw_layout.setContentsMargins(12, 6, 12, 6)
        sw_layout.addStretch(1)
        self.sub_bar_stack = QStackedWidget(self)
        self.sub_bar_stack.addWidget(self._build_shape_subbar())  # 0
        self.sub_bar_stack.addWidget(self._build_crop_subbar())   # 1
        self.sub_bar_stack.addWidget(self._build_ocr_subbar())    # 2
        self.sub_bar_stack.addWidget(self._build_text_subbar())   # 3
        sw_layout.addWidget(self.sub_bar_stack)
        sw_layout.addStretch(1)
        self.sub_bar_wrapper.setVisible(False)
        main_layout.addWidget(self.sub_bar_wrapper)

        # 3. 중앙 콘텐츠 영역 (초기 화면 / 편집 캔버스 / 녹화 완료 화면)
        self.content_stack = QStackedWidget(self)

        # Page 0: 초기 안내 화면
        welcome = QWidget()
        w_layout = QVBoxLayout(welcome)
        w_layout.addStretch(1)
        self.lbl_welcome = QLabel()
        self.lbl_welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_welcome.setStyleSheet(
            "font-size: 16px; font-family: 'Malgun Gothic', 'Segoe UI';"
        )
        w_layout.addWidget(self.lbl_welcome)
        self.lbl_welcome_sub = QLabel("캡처 후 볼펜·형광펜·도형·자르기·눈금자·글자 추출(OCR)을 바로 사용할 수 있습니다.")
        self.lbl_welcome_sub.setObjectName("WelcomeSub")
        self.lbl_welcome_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_welcome_sub.setStyleSheet(
            "font-size: 12px; font-family: 'Malgun Gothic', 'Segoe UI'; margin-top: 8px;"
        )
        w_layout.addWidget(self.lbl_welcome_sub)
        w_layout.addStretch(1)
        self.content_stack.addWidget(welcome)

        # Page 1: 편집 캔버스
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(False)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll_area.setStyleSheet("QScrollArea { background-color: #F3F3F3; border: none; }")
        self.canvas = EditorCanvas()
        self.canvas.state_changed.connect(self._update_undo_redo_buttons)
        self.canvas.zoom_changed.connect(self._on_zoom_changed)
        self.canvas.ocr_selection_changed.connect(self._on_ocr_selection_changed)
        self.canvas.stamps_changed.connect(self._on_stamps_changed)
        self.scroll_area.setWidget(self.canvas)

        # Page 1을 [캔버스 + 우측 AI 요청서 패널] 가로 분할로 구성
        editor_split = QWidget()
        es_layout = QHBoxLayout(editor_split)
        es_layout.setContentsMargins(0, 0, 0, 0)
        es_layout.setSpacing(0)
        es_layout.addWidget(self.scroll_area, 1)

        self.prompt_panel = self._build_prompt_panel()
        self.prompt_panel.setVisible(False)
        es_layout.addWidget(self.prompt_panel)

        self.content_stack.addWidget(editor_split)

        # Page 2: 동영상 녹화 완료 화면
        video_page = QWidget()
        vp_layout = QVBoxLayout(video_page)
        vp_layout.addStretch(1)
        self.lbl_video_info = QLabel("화면 녹화가 완료되었습니다.")
        self.lbl_video_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_video_info.setStyleSheet("font-size: 16px; font-weight: bold;")
        vp_layout.addWidget(self.lbl_video_info)

        self.lbl_video_path = QLabel("")
        self.lbl_video_path.setObjectName("WelcomeSub")
        self.lbl_video_path.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_video_path.setStyleSheet("font-size: 12px; margin: 8px 0 16px 0;")
        vp_layout.addWidget(self.lbl_video_path)

        vp_btns = QHBoxLayout()
        vp_btns.addStretch(1)
        btn_play_vid = QPushButton("▶ 동영상 재생")
        btn_play_vid.setObjectName("NewCaptureBtn")
        btn_play_vid.clicked.connect(self._play_last_video)
        btn_open_vid_dir = QPushButton("📁 폴더에서 보기")
        btn_open_vid_dir.setObjectName("NewCaptureBtn")
        btn_open_vid_dir.clicked.connect(self._open_screenshots_folder)
        vp_btns.addWidget(btn_play_vid)
        vp_btns.addWidget(btn_open_vid_dir)
        vp_btns.addStretch(1)
        vp_layout.addLayout(vp_btns)
        vp_layout.addStretch(1)
        self.content_stack.addWidget(video_page)

        main_layout.addWidget(self.content_stack, 1)

        # 4. 하단 상태바
        self.status_bar = QStatusBar(self)
        self.setStatusBar(self.status_bar)
        self.lbl_status_info = QLabel("준비됨")
        self.lbl_zoom_status = QLabel("100%")
        self.status_bar.addWidget(self.lbl_status_info, 1)
        self.status_bar.addPermanentWidget(self.lbl_zoom_status)

    def _start_mouse_menu_capture(self):
        """우클릭·좌클릭 메뉴 캡처: 창을 숨기고 클릭 감지 후 메뉴가 펼쳐진 직후 화면을 고정합니다."""
        if self.mouse_waiter is not None:
            return
        self.hide()
        self.mouse_waiter = MouseMenuCaptureWaiter()
        self.mouse_waiter.click_detected.connect(self._on_mouse_menu_clicked)
        self.mouse_waiter.cancelled.connect(self._on_mouse_menu_cancelled)
        self.mouse_waiter.start()

    def _on_mouse_menu_clicked(self):
        self.mouse_waiter = None
        self.start_capture_flow(immediate=True, adjust=False, override_mode="rect")

    def _on_mouse_menu_cancelled(self):
        self.mouse_waiter = None
        self.showNormal()
        self.activateWindow()
        self._notify("메뉴 캡처가 취소되었습니다.")

    def _start_append_capture(self):
        """캡처 + 캡처 연속 이어 붙이기 (1번 캡처 → 바로 2번 캡처 → 하나로 합치기)"""
        self._stitch_frames = []
        self._stitch_session_active = True
        self._pending_append_capture = False
        self.start_capture_flow(immediate=False, adjust=False, override_mode="rect")

    def _stitch_take_next(self):
        if self.stitch_bar is not None:
            self.stitch_bar.hide()
        QTimer.singleShot(180, lambda: self.start_capture_flow(immediate=False, adjust=False, override_mode="rect"))

    def _stitch_finish(self):
        if self.stitch_bar is not None:
            self.stitch_bar.close()
            self.stitch_bar = None
        frames = list(self._stitch_frames)
        self._stitch_frames = []
        self._stitch_session_active = False
        if not frames:
            self.showNormal()
            self.activateWindow()
            return
        # 모든 캡처를 위→아래로 깔끔하게 1장으로 합치기
        w = max(f.width() for f in frames)
        h = sum(f.height() for f in frames)
        combined = QImage(w, h, QImage.Format.Format_ARGB32)
        combined.fill(QColor("#FFFFFF"))
        p = QPainter(combined)
        y = 0
        for f in frames:
            p.drawImage(0, y, f)
            y += f.height()
        p.end()

        self._reset_prompt_panel()
        self.canvas.set_image(combined, reset_history=True)
        self.content_stack.setCurrentIndex(1)
        self._update_toolbar_visibility()
        self._select_tool("none")
        self.showNormal()
        self.activateWindow()
        self.raise_()
        QTimer.singleShot(30, lambda: self.canvas.set_zoom(1.0))
        if self.settings.get("auto_copy", True):
            QGuiApplication.clipboard().setImage(combined)
        self._notify(f"총 {len(frames)}장 캡처 합치기 완료 ({combined.width()} × {combined.height()})")

    def _stitch_cancel(self):
        if self.stitch_bar is not None:
            self.stitch_bar.close()
            self.stitch_bar = None
        self._stitch_frames = []
        self._stitch_session_active = False
        self.showNormal()
        self.activateWindow()
        self._notify("캡처 이어 붙이기가 취소되었습니다.")

    def _build_capture_mode_menu(self):
        menu = QMenu(self)
        self.capture_mode_labels = {
            "rect": tr(self.lang, "mode_rect"),
            "window": tr(self.lang, "mode_window"),
            "fullscreen": tr(self.lang, "mode_fullscreen"),
            "freeform": tr(self.lang, "mode_freeform"),
        }
        for key, text in self.capture_mode_labels.items():
            act = QAction(text, self)
            act.triggered.connect(lambda _c=False, k=key: self._start_mode_capture(k))
            menu.addAction(act)
        self.btn_capture_mode.setMenu(menu)
        self.btn_capture_mode.setToolTip("캡처 방식 선택 (사각형 · 창 · 전체 화면 · 자유형)")

    def _start_mode_capture(self, mode: str):
        """캡처 방식 메뉴에서 선택하면 새 캡처 기본값을 망가뜨리지 않고 해당 방식으로 즉시 캡처 시작"""
        self.start_capture_flow(immediate=False, adjust=False, override_mode=mode)

    def _build_delay_menu(self):
        menu = QMenu(self)
        self.delay_labels = {
            0: tr(self.lang, "delay_0"),
            3: tr(self.lang, "delay_3"),
            5: tr(self.lang, "delay_5"),
            10: tr(self.lang, "delay_10"),
        }
        for sec, text in self.delay_labels.items():
            act = QAction(text, self)
            act.triggered.connect(lambda _c=False, s=sec: self._set_delay(s))
            menu.addAction(act)
        self.btn_delay.setMenu(menu)
        self._set_delay(self.delay_seconds, save=False)

    def _build_stroke_menu(self, kind: str) -> QMenu:
        """볼펜 / 형광펜 색상 팔레트 & 두께 선택 팝업 메뉴"""
        menu = QMenu(self)
        panel = QWidget(menu)
        vbox = QVBoxLayout(panel)
        vbox.setContentsMargins(10, 10, 10, 10)
        vbox.setSpacing(8)

        lbl = QLabel("색상 선택")
        lbl.setStyleSheet("font-weight: bold; font-size: 12px;")
        vbox.addWidget(lbl)

        grid = QGridLayout()
        grid.setSpacing(6)
        for idx, hex_color in enumerate(PRESET_COLORS):
            btn = QPushButton()
            btn.setFixedSize(26, 26)
            btn.setStyleSheet(
                f"background-color: {hex_color}; border: 1px solid #BDBDBD; border-radius: 13px; "
                "padding: 0px; margin: 0px; min-width: 26px; max-width: 26px; min-height: 26px; max-height: 26px;"
            )
            btn.clicked.connect(
                lambda _c=False, col=hex_color, k=kind, m=menu: self._set_stroke_color(k, col, m)
            )
            grid.addWidget(btn, idx // 4, idx % 4)
        vbox.addLayout(grid)

        btn_custom = QPushButton("더 많은 색상...")
        btn_custom.clicked.connect(lambda _c=False, k=kind, m=menu: self._pick_custom_stroke_color(k, m))
        vbox.addWidget(btn_custom)

        lbl_size = QLabel("굵기")
        lbl_size.setStyleSheet("font-weight: bold; font-size: 12px; margin-top: 4px;")
        vbox.addWidget(lbl_size)

        slider = QSlider(Qt.Orientation.Horizontal)
        if kind == "pen":
            slider.setRange(1, 24)
            slider.setValue(int(self.settings.get("pen_width", 4)))
        else:
            slider.setRange(8, 48)
            slider.setValue(int(self.settings.get("highlighter_width", 18)))
        slider.valueChanged.connect(lambda val, k=kind: self._set_stroke_width(k, val))
        vbox.addWidget(slider)

        wa = QWidgetAction(menu)
        wa.setDefaultWidget(panel)
        menu.addAction(wa)
        return menu

    def _build_shape_subbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("SubToolbar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(6)

        self.shape_btns: dict[str, QPushButton] = {}
        for key, label in [("rect", "□ 사각형"), ("ellipse", "○ 원"), ("line", "╲ 선"), ("arrow", "↗ 화살표")]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _c=False, k=key: self._set_shape_type(k))
            layout.addWidget(btn)
            self.shape_btns[key] = btn
        self.shape_btns["rect"].setChecked(True)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #E0E0E0;")
        layout.addWidget(sep)

        self.btn_shape_fill = QPushButton("채우기: 없음")
        self.btn_shape_fill.clicked.connect(self._pick_shape_fill)
        layout.addWidget(self.btn_shape_fill)

        self.btn_shape_stroke = QPushButton("● 윤곽선")
        self.btn_shape_stroke.clicked.connect(self._pick_shape_stroke)
        layout.addWidget(self.btn_shape_stroke)

        lbl_w = QLabel("굵기:")
        layout.addWidget(lbl_w)
        self.spin_shape_w = QSpinBox()
        self.spin_shape_w.setRange(1, 20)
        self.spin_shape_w.setValue(int(self.settings.get("shape_width", 3)))
        self.spin_shape_w.valueChanged.connect(self._set_shape_width)
        layout.addWidget(self.spin_shape_w)

        return bar

    def _build_crop_subbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("SubToolbar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(6)

        self.btn_crop_keep = QPushButton("✂ 남길 영역 자르기")
        self.btn_crop_keep.setCheckable(True)
        self.btn_crop_keep.setChecked(True)
        self.btn_crop_keep.clicked.connect(lambda: self._set_crop_mode("keep"))
        layout.addWidget(self.btn_crop_keep)

        self.btn_crop_cut = QPushButton("🗑 필요없는 구간 삭제")
        self.btn_crop_cut.setCheckable(True)
        self.btn_crop_cut.clicked.connect(lambda: self._set_crop_mode("cut_strip"))
        layout.addWidget(self.btn_crop_cut)

        self.lbl_crop_hint = QLabel("모서리를 조절한 뒤 적용을 누르세요.")
        layout.addWidget(self.lbl_crop_hint)

        self.btn_crop_apply = QPushButton("✓ 적용")
        self.btn_crop_apply.setStyleSheet("background-color: #0078D4; color: white; font-weight: bold;")
        self.btn_crop_apply.clicked.connect(self._apply_crop)
        btn_cancel = QPushButton("✕ 취소")
        btn_cancel.clicked.connect(self._cancel_crop)
        layout.addWidget(self.btn_crop_apply)
        layout.addWidget(btn_cancel)
        return bar

    def _set_crop_mode(self, mode: str):
        self.canvas.set_crop_mode(mode)
        self.btn_crop_keep.setChecked(mode == "keep")
        self.btn_crop_cut.setChecked(mode == "cut_strip")
        if mode == "cut_strip":
            self.lbl_crop_hint.setText("버릴 구간을 위아래로 드래그한 뒤 [삭제 적용]을 누르세요.")
            self.btn_crop_apply.setText("🗑 삭제 적용")
            self.btn_crop_apply.setStyleSheet("background-color: #E81123; color: white; font-weight: bold;")
        else:
            self.lbl_crop_hint.setText("모서리를 조절한 뒤 적용을 누르세요.")
            self.btn_crop_apply.setText("✓ 적용")
            self.btn_crop_apply.setStyleSheet("background-color: #0078D4; color: white; font-weight: bold;")

    def _build_ocr_subbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("SubToolbar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(8)
        self.lbl_ocr_status = QLabel("텍스트 분석 중...")
        layout.addWidget(self.lbl_ocr_status)

        btn_copy_all = QPushButton("모든 텍스트 복사")
        btn_copy_all.clicked.connect(self._copy_all_ocr)
        layout.addWidget(btn_copy_all)

        self.btn_copy_sel = QPushButton("선택 텍스트 복사")
        self.btn_copy_sel.setEnabled(False)
        self.btn_copy_sel.clicked.connect(self._copy_selected_ocr)
        layout.addWidget(self.btn_copy_sel)

        btn_redact_auto = QPushButton("민감정보 자동 가리기")
        btn_redact_auto.setToolTip("이메일, 전화번호, 숫자열을 자동으로 검은 박스로 가립니다")
        btn_redact_auto.clicked.connect(self._redact_auto)
        layout.addWidget(btn_redact_auto)

        btn_redact_sel = QPushButton("선택 글자 가리기")
        btn_redact_sel.clicked.connect(self._redact_selected)
        layout.addWidget(btn_redact_sel)

        btn_close = QPushButton("닫기")
        btn_close.clicked.connect(lambda: self._select_tool("pen"))
        layout.addWidget(btn_close)
        return bar

    def _build_text_subbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("SubToolbar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(6)

        self.text_style_btns: dict[str, QPushButton] = {}
        styles = [
            ("rounded", "▭ 둥근 버튼"),
            ("rect", "▢ 사각 버튼"),
            ("callout", "💬 말풍선"),
            ("plain", "T 글자만"),
        ]
        for key, label in styles:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _c=False, k=key: self._set_text_style(k))
            layout.addWidget(btn)
            self.text_style_btns[key] = btn
        self.text_style_btns["rounded"].setChecked(True)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #E0E0E0;")
        layout.addWidget(sep)

        btn_bg = QPushButton("배경색")
        btn_bg.clicked.connect(self._pick_text_bg)
        layout.addWidget(btn_bg)

        btn_bd = QPushButton("테두리색")
        btn_bd.clicked.connect(self._pick_text_border)
        layout.addWidget(btn_bd)

        btn_fg = QPushButton("글자색")
        btn_fg.clicked.connect(self._pick_text_fg)
        layout.addWidget(btn_fg)

        layout.addWidget(QLabel("크기:"))
        spin_sz = QSpinBox()
        spin_sz.setRange(9, 36)
        spin_sz.setValue(13)
        spin_sz.valueChanged.connect(lambda v: setattr(self.canvas, "text_font_size", v))
        layout.addWidget(spin_sz)

        hint = QLabel("  (화면 클릭 → 바로 입력 → Enter 확정)")
        hint.setStyleSheet("color: #666666; font-size: 11px;")
        layout.addWidget(hint)
        return bar

    def _set_text_style(self, style_key: str):
        self.canvas.text_style = style_key
        for k, btn in self.text_style_btns.items():
            btn.setChecked(k == style_key)
        if style_key == "callout":
            self.canvas.text_bg_color = "#FFF9C4"
            self.canvas.text_border_color = "#F59E0B"
        elif style_key in ("rounded", "rect"):
            self.canvas.text_bg_color = "#FFFFFF"
            self.canvas.text_border_color = "#0078D4"

    def _pick_text_bg(self):
        col = QColorDialog.getColor(QColor(self.canvas.text_bg_color), self, "버튼/메모 배경색")
        if col.isValid():
            self.canvas.text_bg_color = col.name()

    def _pick_text_border(self):
        col = QColorDialog.getColor(QColor(self.canvas.text_border_color), self, "버튼/메모 테두리색")
        if col.isValid():
            self.canvas.text_border_color = col.name()

    def _pick_text_fg(self):
        col = QColorDialog.getColor(QColor(self.canvas.text_color), self, "글자색")
        if col.isValid():
            self.canvas.text_color = col.name()

    def _build_more_menu(self):
        menu = QMenu(self)

        # 확대/축소 서브메뉴
        zoom_menu = menu.addMenu(tr(self.lang, "menu_zoom"))
        act_zin = QAction(tr(self.lang, "zoom_in"), self)
        act_zin.triggered.connect(lambda: self.canvas.set_zoom(self.canvas.zoom * 1.25))
        act_zout = QAction(tr(self.lang, "zoom_out"), self)
        act_zout.triggered.connect(lambda: self.canvas.set_zoom(self.canvas.zoom / 1.25))
        act_z100 = QAction(tr(self.lang, "zoom_100"), self)
        act_z100.triggered.connect(lambda: self.canvas.set_zoom(1.0))
        act_zfit = QAction(tr(self.lang, "zoom_fit"), self)
        act_zfit.triggered.connect(lambda: self.canvas.fit_to_viewport(self.scroll_area.viewport().size()))
        zoom_menu.addActions([act_zin, act_zout, act_z100, act_zfit])

        # 눈금자 표시
        self.act_ruler = QAction(tr(self.lang, "menu_ruler"), self)
        self.act_ruler.setCheckable(True)
        self.act_ruler.setChecked(self.canvas.ruler_visible if hasattr(self, "canvas") else False)
        self.act_ruler.triggered.connect(self._toggle_ruler)
        menu.addAction(self.act_ruler)

        menu.addSeparator()

        # 테마 4종 빠른 전환
        theme_menu = menu.addMenu(tr(self.lang, "menu_theme"))
        for tk, tdata in THEMES.items():
            label = tdata.get(f"name_{self.lang}", tdata["name_ko"])
            act_t = QAction(label, self)
            act_t.setCheckable(True)
            act_t.setChecked(tk == self.theme_key)
            act_t.triggered.connect(lambda _c=False, k=tk: self._switch_theme(k))
            theme_menu.addAction(act_t)

        # 언어 4개국어 빠른 전환
        lang_menu = menu.addMenu(tr(self.lang, "menu_lang"))
        for lk, lname in LANGUAGES.items():
            act_l = QAction(lname, self)
            act_l.setCheckable(True)
            act_l.setChecked(lk == self.lang)
            act_l.triggered.connect(lambda _c=False, k=lk: self._switch_language(k))
            lang_menu.addAction(act_l)

        menu.addSeparator()

        act_open = QAction(tr(self.lang, "menu_open"), self)
        act_open.triggered.connect(self.open_image_dialog)
        menu.addAction(act_open)

        act_folder = QAction(tr(self.lang, "menu_folder"), self)
        act_folder.triggered.connect(self._open_screenshots_folder)
        menu.addAction(act_folder)

        act_print = QAction(tr(self.lang, "menu_print"), self)
        act_print.triggered.connect(self.print_image)
        menu.addAction(act_print)

        menu.addSeparator()

        act_settings = QAction(tr(self.lang, "menu_settings"), self)
        act_settings.triggered.connect(self.open_settings_dialog)
        menu.addAction(act_settings)

        self.btn_more.setMenu(menu)

    def _switch_theme(self, theme_key: str):
        self.settings["theme"] = theme_key
        save_settings(self.settings)
        self._apply_theme(theme_key)
        self._build_more_menu()

    def _switch_language(self, lang: str):
        self.settings["language"] = lang
        save_settings(self.settings)
        self._apply_language(lang)

    def _apply_initial_settings(self):
        self.canvas.pen_color = self.settings.get("pen_color", "#E81123")
        self.canvas.pen_width = float(self.settings.get("pen_width", 4))
        self.canvas.highlighter_color = self.settings.get("highlighter_color", "#FFF100")
        self.canvas.highlighter_width = float(self.settings.get("highlighter_width", 18))
        self.canvas.shape_stroke_color = self.settings.get("shape_stroke_color", "#E81123")
        self.canvas.shape_fill_color = self.settings.get("shape_fill_color", "none")
        self.canvas.shape_width = float(self.settings.get("shape_width", 3))
        self._refresh_shape_color_buttons()
        self._refresh_welcome_text()

    def _refresh_welcome_text(self):
        hk = self.settings.get("hotkey", "F9")
        self.setWindowTitle(tr(self.lang, "title_fmt", hk=hk))
        if self.media_mode == "photo":
            self.lbl_welcome.setText(tr(self.lang, "welcome_photo", hk=hk))
        else:
            self.lbl_welcome.setText(tr(self.lang, "welcome_video"))

    def _setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+N"), self, self.start_capture_flow)
        QShortcut(QKeySequence("Ctrl+S"), self, self.save_image_dialog)
        QShortcut(QKeySequence("Ctrl+C"), self, self._handle_ctrl_c)
        QShortcut(QKeySequence("Ctrl+O"), self, self.open_image_dialog)
        QShortcut(QKeySequence("Ctrl+P"), self, self.print_image)
        QShortcut(QKeySequence("Ctrl+Z"), self, self._handle_ctrl_z)
        QShortcut(QKeySequence("Ctrl+Y"), self, self._handle_ctrl_y)
        QShortcut(QKeySequence("Ctrl+R"), self, self._toggle_ruler)
        QShortcut(QKeySequence("Ctrl+="), self, lambda: self.canvas.set_zoom(self.canvas.zoom * 1.25))
        QShortcut(QKeySequence("Ctrl+-"), self, lambda: self.canvas.set_zoom(self.canvas.zoom / 1.25))
        QShortcut(QKeySequence("Ctrl+0"), self, lambda: self.canvas.set_zoom(1.0))
        QShortcut(QKeySequence("F1"), self, self.open_help_dialog)

    def _is_text_focus(self):
        fw = self.focusWidget()
        return fw if isinstance(fw, (QPlainTextEdit, QLineEdit)) else None

    def _handle_ctrl_c(self):
        fw = self._is_text_focus()
        if fw is not None:
            fw.copy()
            return
        self.copy_to_clipboard()

    def _handle_ctrl_z(self):
        fw = self._is_text_focus()
        if fw is not None:
            fw.undo()
            return
        self.canvas.undo()

    def _handle_ctrl_y(self):
        fw = self._is_text_focus()
        if fw is not None:
            fw.redo()
            return
        self.canvas.redo()

    # --- 모드 및 도구 제어 ---
    def _set_media_mode(self, mode: str):
        self.media_mode = mode
        self.btn_photo_mode.setChecked(mode == "photo")
        self.btn_video_mode.setChecked(mode == "video")
        self.btn_capture_mode.setVisible(mode == "photo")
        self.btn_delay.setVisible(mode == "photo")
        self._refresh_welcome_text()

    def _set_capture_mode(self, mode: str, save: bool = True):
        self.capture_mode = mode
        self.btn_capture_mode.setToolTip(self.capture_mode_labels.get(mode, "사각형 모드"))
        if save:
            self.settings["capture_mode"] = mode
            save_settings(self.settings)

    def _set_delay(self, seconds: int, save: bool = True):
        self.delay_seconds = seconds
        self.btn_delay.setToolTip(self.delay_labels.get(seconds, "지연 없음"))
        if save:
            self.settings["delay_seconds"] = seconds
            save_settings(self.settings)

    def _on_popup_tool_clicked(self, tool: str, btn: QPushButton, menu: QMenu):
        """처음 클릭하면 도구 선택, 이미 선택된 상태에서 다시 클릭하면 깔끔한 팝업 열기"""
        already_active = (self.canvas.tool == tool)
        self._select_tool(tool)
        if already_active:
            pos = btn.mapToGlobal(btn.rect().bottomLeft())
            menu.exec(pos)

    def _select_tool(self, tool: str):
        self.canvas.set_tool(tool)
        self.btn_pen.setChecked(tool == "pen")
        self.btn_highlighter.setChecked(tool == "highlighter")
        self.btn_eraser.setChecked(tool == "eraser")
        self.btn_shape.setChecked(tool == "shape")
        self.btn_crop.setChecked(tool == "crop")
        self.btn_ocr.setChecked(tool == "ocr")
        self.btn_stamp.setChecked(tool == "stamp")
        self.btn_text.setChecked(tool == "text")
        self.btn_spotlight.setChecked(tool == "spotlight")
        self.btn_mosaic.setChecked(tool == "mosaic")
        self.btn_measure.setChecked(tool == "measure")

        if tool == "shape":
            self.sub_bar_stack.setCurrentIndex(0)
            self.sub_bar_wrapper.setVisible(True)
        elif tool == "crop":
            self.sub_bar_stack.setCurrentIndex(1)
            self.sub_bar_wrapper.setVisible(True)
        elif tool == "ocr":
            self.sub_bar_stack.setCurrentIndex(2)
            self.sub_bar_wrapper.setVisible(True)
        elif tool == "text":
            self.sub_bar_wrapper.setVisible(False)
        else:
            self.sub_bar_wrapper.setVisible(False)

    def _set_stroke_color(self, kind: str, color: str, menu: QMenu):
        if kind == "pen":
            self.canvas.pen_color = color
            self.settings["pen_color"] = color
            self._select_tool("pen")
        else:
            self.canvas.highlighter_color = color
            self.settings["highlighter_color"] = color
            self._select_tool("highlighter")
        save_settings(self.settings)
        menu.close()

    def _pick_custom_stroke_color(self, kind: str, menu: QMenu):
        menu.close()
        cur = self.canvas.pen_color if kind == "pen" else self.canvas.highlighter_color
        col = QColorDialog.getColor(QColor(cur), self, "색상 선택")
        if col.isValid():
            self._set_stroke_color(kind, col.name(), menu)

    def _set_stroke_width(self, kind: str, val: int):
        if kind == "pen":
            self.canvas.pen_width = float(val)
            self.settings["pen_width"] = val
        else:
            self.canvas.highlighter_width = float(val)
            self.settings["highlighter_width"] = val
        save_settings(self.settings)

    def _set_shape_type(self, stype: str):
        self.canvas.shape_type = stype
        for k, btn in self.shape_btns.items():
            btn.setChecked(k == stype)

    def _refresh_shape_color_buttons(self):
        sc = self.canvas.shape_stroke_color
        self.btn_shape_stroke.setStyleSheet(f"color: {sc}; font-weight: bold;")
        fc = self.canvas.shape_fill_color
        if fc == "none":
            self.btn_shape_fill.setText("채우기: 없음")
            self.btn_shape_fill.setStyleSheet("")
        else:
            self.btn_shape_fill.setText("■ 채우기")
            self.btn_shape_fill.setStyleSheet(f"color: {fc}; font-weight: bold;")

    def _pick_shape_fill(self):
        menu = QMenu(self)
        act_none = QAction("채우기 없음", self)
        act_none.triggered.connect(lambda: self._apply_shape_fill("none"))
        menu.addAction(act_none)
        act_pick = QAction("채우기 색상 선택...", self)
        act_pick.triggered.connect(self._open_shape_fill_dialog)
        menu.addAction(act_pick)
        menu.exec(self.btn_shape_fill.mapToGlobal(self.btn_shape_fill.rect().bottomLeft()))

    def _open_shape_fill_dialog(self):
        cur = "#FFFFFF" if self.canvas.shape_fill_color == "none" else self.canvas.shape_fill_color
        col = QColorDialog.getColor(QColor(cur), self, "도형 채우기 색상")
        if col.isValid():
            self._apply_shape_fill(col.name())

    def _apply_shape_fill(self, color_str: str):
        self.canvas.shape_fill_color = color_str
        self.settings["shape_fill_color"] = color_str
        save_settings(self.settings)
        self._refresh_shape_color_buttons()

    def _pick_shape_stroke(self):
        col = QColorDialog.getColor(QColor(self.canvas.shape_stroke_color), self, "도형 윤곽선 색상")
        if col.isValid():
            self.canvas.shape_stroke_color = col.name()
            self.settings["shape_stroke_color"] = col.name()
            save_settings(self.settings)
            self._refresh_shape_color_buttons()

    def _set_shape_width(self, val: int):
        self.canvas.shape_width = float(val)
        self.settings["shape_width"] = val
        save_settings(self.settings)

    def _apply_crop(self):
        was_cut = (self.canvas.crop_mode == "cut_strip")
        if self.canvas.apply_crop():
            self._select_tool("none")
            self.canvas.set_zoom(1.0)
            self._notify("필요없는 구간을 삭제하고 이어 붙였습니다." if was_cut else "이미지를 잘랐습니다.")

    def _cancel_crop(self):
        self.canvas.cancel_crop()
        self._select_tool("none")

    def _toggle_ruler(self):
        if not self.canvas.has_image():
            self.act_ruler.setChecked(False)
            return
        self.canvas.toggle_ruler()
        self.act_ruler.setChecked(self.canvas.ruler_visible)

    # --- OCR 텍스트 작업 ---
    def _toggle_ocr_mode(self):
        if not self.canvas.has_image():
            return
        if self.canvas.tool == "ocr":
            self._select_tool("none")
            return
        self._select_tool("ocr")
        self.lbl_ocr_status.setText("Windows OCR로 글자를 인식하는 중...")
        self.btn_copy_sel.setEnabled(False)
        img = self.canvas.render_final_image()
        self.ocr_worker = OcrWorker(img, self)
        self.ocr_worker.finished_ocr.connect(self._on_ocr_done)
        self.ocr_worker.start()

    def _on_ocr_done(self, data: dict):
        self.canvas.set_ocr_data(data)
        word_count = sum(len(line.get("words", [])) for line in data.get("lines", []))
        if word_count > 0:
            self.lbl_ocr_status.setText(f"텍스트 인식 완료 ({word_count}개 단어) - 드래그하여 선택하세요")
        else:
            err = data.get("error", "")
            self.lbl_ocr_status.setText("인식된 텍스트가 없습니다." if not err else f"인식 오류: {err[:40]}")

    def _on_ocr_selection_changed(self, text: str):
        self.btn_copy_sel.setEnabled(bool(text.strip()))

    def _copy_all_ocr(self):
        txt = self.canvas.get_all_ocr_text()
        if txt:
            QGuiApplication.clipboard().setText(txt)
            self._notify("이미지 속 모든 텍스트를 클립보드에 복사했습니다.")
        else:
            self._notify("복사할 텍스트가 없습니다.")

    def _copy_selected_ocr(self):
        txt = self.canvas.get_selected_ocr_text()
        if txt:
            QGuiApplication.clipboard().setText(txt)
            self._notify("선택한 텍스트를 클립보드에 복사했습니다.")

    def _redact_auto(self):
        cnt = self.canvas.redact_sensitive_info()
        if cnt > 0:
            self._notify(f"민감정보 {cnt}건을 자동으로 가렸습니다.")
        else:
            self._notify("자동으로 감지된 이메일/전화번호가 없습니다. 글자를 드래그 후 [선택 글자 가리기]를 사용해 보세요.")

    def _redact_selected(self):
        cnt = self.canvas.redact_selected_ocr_words()
        if cnt > 0:
            self._notify(f"선택한 단어 {cnt}개를 가렸습니다.")
        else:
            self._notify("가릴 글자를 먼저 드래그하여 선택해 주세요.")

    # --- 캡처 & 녹화 실행 흐름 ---
    def start_capture_flow(
        self,
        immediate: bool = False,
        adjust: bool | None = None,
        override_mode: str | None = None,
        override_delay: int | None = None,
    ):
        if self.overlay is not None:
            return
        # 전역 단축키(immediate=True)는 메뉴 캡처용이므로 미세조정 켜짐, 일반 새 캡처는 즉시 캡처!
        self._pending_adjust_mode = immediate if adjust is None else adjust
        self._pending_override_mode = override_mode
        delay = self.delay_seconds if override_delay is None else override_delay

        if immediate and delay == 0:
            self._launch_overlay()
            self.hide()
            if self.overlay is not None:
                self.overlay.show()
                self.overlay.raise_()
                self.overlay.activateWindow()
                try:
                    import ctypes
                    ctypes.windll.user32.SetForegroundWindow(int(self.overlay.winId()))
                except Exception:
                    pass
            return
        self.hide()
        if self.media_mode == "photo" and delay > 0:
            self.countdown = CountdownOverlay(delay, self._launch_overlay)
            self.countdown.show()
        else:
            QTimer.singleShot(220, self._launch_overlay)

    def _launch_overlay(self):
        for_rec = self.media_mode == "video"
        mode = self._pending_override_mode or "rect"
        self._pending_override_mode = None

        # 전체 화면 캡처는 불필요한 추가 클릭 없이 바로 전체 화면 1장 캡처!
        if not for_rec and mode == "fullscreen":
            from capture_overlay import grab_virtual_desktop
            pix, _vrect, _dpr = grab_virtual_desktop()
            if not pix.isNull():
                self._on_image_captured(pix.toImage())
            else:
                self._on_capture_cancelled()
            return

        self.overlay = CaptureOverlay(
            mode=mode,
            for_recording=for_rec,
            exclude_hwnd=int(self.winId()),
            adjust_before_capture=(True if for_rec else False),
        )
        self.overlay.image_captured.connect(self._on_image_captured)
        self.overlay.region_selected.connect(self._on_record_region_selected)
        self.overlay.scroll_region_selected.connect(self._on_scroll_region_selected)
        self.overlay.cancelled.connect(self._on_capture_cancelled)
        self.overlay.show()
        self.overlay.activateWindow()
        self.overlay.raise_()

    def _on_capture_cancelled(self):
        self.overlay = None
        self._pending_append_capture = False
        if self._stitch_session_active:
            if self._stitch_frames:
                # 1장 이상 찍은 상태에서 ESC 누르면 플로팅 바 다시 표시
                if self.stitch_bar is not None:
                    self.stitch_bar.update_count(len(self._stitch_frames))
                    self.stitch_bar.show()
                    self.stitch_bar.activateWindow()
                return
            self._stitch_session_active = False
        self.showNormal()
        self.activateWindow()

    def _on_image_captured(self, img: QImage):
        self.overlay = None
        if self._stitch_session_active:
            self._stitch_frames.append(img.convertToFormat(QImage.Format.Format_ARGB32))
            if self.stitch_bar is None:
                self.stitch_bar = MultiCaptureStitchBar()
                self.stitch_bar.next_capture_requested.connect(self._stitch_take_next)
                self.stitch_bar.finish_requested.connect(self._stitch_finish)
                self.stitch_bar.cancel_requested.connect(self._stitch_cancel)
            self.stitch_bar.update_count(len(self._stitch_frames))
            self.stitch_bar.show()
            self.stitch_bar.raise_()
            self.stitch_bar.activateWindow()
            return

        is_append = self._pending_append_capture and self.canvas.has_image()
        self._pending_append_capture = False

        if is_append:
            self.canvas.append_image_below(img)
            final_img = self.canvas.render_final_image()
        else:
            self._reset_prompt_panel()
            self.canvas.set_image(img, reset_history=True)
            final_img = img

        self.content_stack.setCurrentIndex(1)
        self._update_toolbar_visibility()
        self._select_tool("none")
        self.showNormal()
        self.activateWindow()
        self.raise_()
        QTimer.singleShot(30, lambda: self.canvas.set_zoom(1.0))

        msgs = [
            f"캡처 이어 붙이기 완료 ({final_img.width()} × {final_img.height()})"
            if is_append
            else f"캡처 완료 ({final_img.width()} × {final_img.height()})"
        ]
        if self.settings.get("auto_copy", True):
            QGuiApplication.clipboard().setImage(final_img)
            msgs.append("클립보드 복사됨")
        if self.settings.get("auto_save", False):
            path = self._auto_save_image(final_img)
            if path:
                msgs.append(f"자동 저장됨: {os.path.basename(path)}")
        self._notify(" · ".join(msgs))

    def _on_scroll_region_selected(self, phys_rect: QRect):
        self.overlay = None
        self.scroll_controller = ScrollCaptureController(phys_rect=phys_rect)
        self.scroll_controller.capture_finished.connect(self._on_scroll_finished)
        self.scroll_controller.capture_cancelled.connect(self._on_scroll_cancelled)
        self.scroll_controller.capture_error.connect(self._on_scroll_error)
        self.scroll_controller.start()

    def _on_scroll_finished(self, img: QImage):
        self.scroll_controller = None
        self._on_image_captured(img)
        self._notify(f"스크롤 캡처 완료 ({img.width()} × {img.height()})")

    def _on_scroll_cancelled(self):
        self.scroll_controller = None
        self.showNormal()
        self.activateWindow()
        self._notify("스크롤 캡처가 취소되었습니다.")

    def _on_scroll_error(self, msg: str):
        self.scroll_controller = None
        self.showNormal()
        self.activateWindow()
        QMessageBox.warning(self, "스크롤 캡처 오류", msg)

    def _on_record_region_selected(self, phys_rect: QRect):
        self.overlay = None
        self.recorder = ScreenRecorderController(
            phys_rect=phys_rect,
            save_dir=self.settings.get("save_dir"),
            fps=int(self.settings.get("record_fps", 30)),
            include_cursor=bool(self.settings.get("include_cursor_in_recording", True)),
        )
        self.recorder.recording_finished.connect(self._on_recording_finished)
        self.recorder.recording_cancelled.connect(self._on_recording_cancelled)
        self.recorder.recording_error.connect(self._on_recording_error)
        self.recorder.show_controls()

    def _on_recording_finished(self, file_path: str):
        self.recorder = None
        self.last_video_path = file_path
        self.lbl_video_path.setText(file_path)
        self.content_stack.setCurrentIndex(2)
        self._update_toolbar_visibility()
        self.showNormal()
        self.activateWindow()
        self._notify(f"화면 녹화 저장 완료: {os.path.basename(file_path)}")

    def _on_recording_cancelled(self):
        self.recorder = None
        self.showNormal()
        self.activateWindow()
        self._notify("화면 녹화가 취소되었습니다.")

    def _on_recording_error(self, msg: str):
        self.recorder = None
        self.showNormal()
        self.activateWindow()
        QMessageBox.warning(self, "화면 녹화 오류", msg)

    # --- 파일 / 클립보드 / 그림판 / 인쇄 / 설정 ---
    def _auto_save_image(self, img: QImage) -> str:
        save_dir = self.settings.get("save_dir")
        os.makedirs(save_dir, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(save_dir, f"스크린샷_{stamp}.png")
        if img.save(path, "PNG"):
            return path
        return ""

    def save_image_dialog(self):
        if not self.canvas.has_image():
            return
        self.canvas.commit_active_edits()
        save_dir = self.settings.get("save_dir")
        os.makedirs(save_dir, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        default_path = os.path.join(save_dir, f"스크린샷_{stamp}.png")
        path, _ = QFileDialog.getSaveFileName(
            self,
            "캡처 저장",
            default_path,
            "PNG 이미지 (*.png);;JPEG 이미지 (*.jpg *.jpeg);;BMP 이미지 (*.bmp)",
        )
        if path:
            final_img = self.canvas.render_final_image()
            if final_img.save(path):
                self._notify(f"저장 완료: {path}")
            else:
                QMessageBox.warning(self, "저장 실패", "이미지를 저장하지 못했습니다.")

    def copy_to_clipboard(self):
        if not self.canvas.has_image():
            return
        self.canvas.commit_active_edits()
        final_img = self.canvas.render_final_image()
        QGuiApplication.clipboard().setImage(final_img)
        self._notify("편집된 이미지를 클립보드에 복사했습니다.")

    def open_image_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "이미지 파일 열기",
            self.settings.get("save_dir", ""),
            "이미지 파일 (*.png *.jpg *.jpeg *.bmp *.gif *.webp)",
        )
        if not path:
            return
        img = QImage(path)
        if img.isNull():
            QMessageBox.warning(self, "열기 실패", "이미지 파일을 열 수 없습니다.")
            return
        self._reset_prompt_panel()
        self.canvas.set_image(img, reset_history=True)
        self.content_stack.setCurrentIndex(1)
        self._update_toolbar_visibility()
        self._select_tool("none")
        QTimer.singleShot(30, lambda: self.canvas.set_zoom(1.0))
        self._notify(f"파일 열림: {os.path.basename(path)}")

    def _open_in_paint(self):
        """설정된 외부 연결 프로그램(그림판 또는 온기이미지뷰어)으로 캡처 이미지를 엽니다."""
        if not self.canvas.has_image():
            return
        self.canvas.commit_active_edits()
        fd, tmp_path = tempfile.mkstemp(prefix="snip_", suffix=".png")
        os.close(fd)
        self.canvas.render_final_image().save(tmp_path, "PNG")

        ext_mode = self.settings.get("external_app_mode", "mspaint")
        ext_path = self.settings.get("external_app_path", "").strip()

        if ext_mode == "mspaint":
            target_cmd = ["mspaint.exe", tmp_path]
            app_label = "그림판"
        else:
            if not ext_path or not os.path.exists(ext_path):
                QMessageBox.information(
                    self,
                    "연결 프로그램 설정 필요",
                    "설정에서 온기이미지뷰어(또는 원하는 프로그램)의 실행 파일 경로를 먼저 지정해 주세요.",
                )
                self.open_settings_dialog()
                return
            target_cmd = [ext_path, tmp_path]
            app_label = "온기이미지뷰어" if ext_mode == "ongi" else os.path.basename(ext_path)

        try:
            subprocess.Popen(target_cmd)
            self._notify(f"{app_label}에서 열었습니다.")
        except Exception as exc:
            QMessageBox.warning(self, "실행 실패", f"{app_label}을(를) 실행할 수 없습니다: {exc}")

    def _open_screenshots_folder(self):
        save_dir = self.settings.get("save_dir")
        os.makedirs(save_dir, exist_ok=True)
        os.startfile(save_dir)

    def _play_last_video(self):
        if self.last_video_path and os.path.exists(self.last_video_path):
            os.startfile(self.last_video_path)

    def print_image(self):
        """A4 용지 위에 실제 출력 모습을 미리 보면서 인쇄하는 인쇄 미리 보기 창"""
        if not self.canvas.has_image():
            return
        self.canvas.commit_active_edits()
        img = self.canvas.render_final_image()
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        preview = QPrintPreviewDialog(printer, self)
        preview.setWindowTitle(tr(self.lang, "menu_print"))
        preview.resize(900, 680)

        def _render_preview(p_obj: QPrinter):
            painter = QPainter(p_obj)
            rect = painter.viewport()
            scaled = img.scaled(
                rect.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (rect.width() - scaled.width()) // 2
            y = (rect.height() - scaled.height()) // 2
            painter.drawImage(x, y, scaled)
            painter.end()

        preview.paintRequested.connect(_render_preview)
        preview.exec()

    def open_help_dialog(self):
        dlg = HelpDialog(self.settings.get("hotkey", "F9"), self.lang, self)
        dlg.exec()

    def open_settings_dialog(self):
        dlg = SettingsDialog(self.settings, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            old_hk = self.settings.get("hotkey")
            self.settings = dlg.get_updated_settings()
            save_settings(self.settings)
            self._apply_theme(self.settings.get("theme", "gray"))
            self._apply_language(self.settings.get("language", "ko"))
            if self.settings.get("hotkey") != old_hk:
                self.hotkey_updated.emit(self.settings["hotkey"])
            self._notify("설정이 저장되었습니다.")

    def _update_toolbar_visibility(self):
        has_img = self.canvas.has_image() and self.content_stack.currentIndex() == 1
        self.edit_tools_container.setVisible(has_img)
        self.design_bar.setVisible(has_img)
        self.btn_paint.setVisible(has_img)
        self.btn_save.setVisible(has_img)
        self.btn_copy.setVisible(has_img)
        if not has_img:
            self.sub_bar_wrapper.setVisible(False)
            self.prompt_panel.setVisible(False)
            self.btn_toggle_prompt.setChecked(False)
        self._update_undo_redo_buttons()

    def _update_undo_redo_buttons(self):
        self.btn_undo.setEnabled(self.canvas.can_undo())
        self.btn_redo.setEnabled(self.canvas.can_redo())

    def _on_zoom_changed(self, zoom: float):
        self.lbl_zoom_status.setText(f"{int(round(zoom * 100))}%")

    # --- 디자인·구도 설명 도구 및 AI 요청서 패널 ---
    def _build_prompt_panel(self) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName("SidePanel")
        panel.setFixedWidth(290)
        vbox = QVBoxLayout(panel)
        vbox.setContentsMargins(12, 12, 12, 12)
        vbox.setSpacing(8)

        self.lbl_prompt_title = QLabel("📝 AI 수정 요청서")
        self.lbl_prompt_title.setStyleSheet("font-size: 14px; font-weight: bold; border: none;")
        vbox.addWidget(self.lbl_prompt_title)

        self.lbl_prompt_desc = QLabel("화면에 ① 번호표를 찍으면 아래에 항목이 자동으로 생깁니다.")
        self.lbl_prompt_desc.setWordWrap(True)
        self.lbl_prompt_desc.setStyleSheet("font-size: 11px; opacity: 0.75; border: none;")
        vbox.addWidget(self.lbl_prompt_desc)

        self.prompt_rows_widget = QWidget()
        self.prompt_rows_layout = QVBoxLayout(self.prompt_rows_widget)
        self.prompt_rows_layout.setContentsMargins(0, 4, 0, 4)
        self.prompt_rows_layout.setSpacing(6)
        self.prompt_rows_layout.addStretch(1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setWidget(self.prompt_rows_widget)
        vbox.addWidget(scroll, 1)

        self.prompt_inputs: dict[int, QPlainTextEdit] = {}
        self.prompt_saved_texts: dict[int, str] = {}

        self.btn_copy_prompt_txt = QPushButton("📋 요청 글 전체 복사")
        self.btn_copy_prompt_txt.setObjectName("NewCaptureBtn")
        self.btn_copy_prompt_txt.clicked.connect(self._copy_prompt_text)
        vbox.addWidget(self.btn_copy_prompt_txt)

        self.btn_copy_prompt_img = QPushButton("🖼 편집된 이미지 복사")
        self.btn_copy_prompt_img.setObjectName("SecondaryBtn")
        self.btn_copy_prompt_img.clicked.connect(self.copy_to_clipboard)
        vbox.addWidget(self.btn_copy_prompt_img)

        return panel

    def _reset_prompt_panel(self):
        """새 캡처·새 파일 열기 시 이전 작업의 AI 요청서 메모와 패널을 완전히 초기화합니다."""
        self.prompt_saved_texts.clear()
        self.prompt_inputs.clear()
        if hasattr(self, "prompt_panel"):
            self.prompt_panel.setVisible(False)
        if hasattr(self, "btn_toggle_prompt"):
            self.btn_toggle_prompt.setChecked(False)

    def _make_auto_wrap_prompt_edit(self, placeholder: str, initial_text: str = "") -> QPlainTextEdit:
        """글이 길어지면 자동으로 줄바꿈되고 세로 높이가 줄 수에 맞춰 시원하게 늘어나는 AI 요청서 입력창"""
        edit = QPlainTextEdit()
        edit.setPlaceholderText(placeholder)
        edit.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        edit.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        edit.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        edit.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        edit.setTabChangesFocus(True)
        edit.setStyleSheet(
            "QPlainTextEdit { padding: 4px 6px; border: 1px solid #C8CFD6; border-radius: 6px; "
            "font-family: 'Malgun Gothic', 'Segoe UI'; font-size: 12px; }"
        )

        def _adjust_height(*_args):
            doc = edit.document()
            # QPlainTextEdit의 document().size().height()는 자동 줄바꿈이 반영된 시각적 줄 수입니다.
            visual_lines = max(1, int(round(doc.size().height())))
            line_h = max(18, edit.fontMetrics().lineSpacing())
            h = visual_lines * line_h + 18
            edit.setFixedHeight(max(36, min(320, h)))

        edit.textChanged.connect(_adjust_height)
        edit.document().documentLayout().documentSizeChanged.connect(_adjust_height)
        if initial_text:
            edit.setPlainText(initial_text)
        edit.setFixedHeight(36)
        QTimer.singleShot(0, _adjust_height)
        return edit

    def _on_stamps_changed(self, numbers: list[int]):
        active_set = set(numbers)
        # 현재 남아 있는 번호의 입력값만 보존하고, 삭제된 번호나 새 작업에서는 이전 메모를 완전히 제거
        for num, edit in self.prompt_inputs.items():
            if num in active_set:
                self.prompt_saved_texts[num] = edit.toPlainText()
        self.prompt_saved_texts = {k: v for k, v in self.prompt_saved_texts.items() if k in active_set}

        # 기존 행 초기화
        while self.prompt_rows_layout.count():
            child = self.prompt_rows_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.prompt_inputs.clear()

        if not numbers:
            empty_lbl = QLabel("아직 찍은 번호표가 없습니다.\n상단 [① 번호표]를 눌러 화면을 클릭해 보세요.")
            empty_lbl.setWordWrap(True)
            empty_lbl.setStyleSheet("color: #888888; font-size: 12px; border: none; padding: 8px 0;")
            self.prompt_rows_layout.addWidget(empty_lbl)
        else:
            for num in numbers:
                row = QWidget()
                row.setStyleSheet("border: none;")
                rl = QHBoxLayout(row)
                rl.setContentsMargins(0, 0, 0, 0)
                rl.setSpacing(6)

                badge = QLabel(str(num))
                badge.setFixedSize(24, 24)
                badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
                badge.setStyleSheet(
                    "background-color: #E81123; color: white; font-weight: bold; border-radius: 12px; font-size: 12px;"
                )
                edit = self._make_auto_wrap_prompt_edit(
                    f"{num}번 수정 요청 입력...",
                    self.prompt_saved_texts.get(num, ""),
                )
                rl.addWidget(badge, 0, Qt.AlignmentFlag.AlignTop)
                rl.addWidget(edit, 1)
                self.prompt_rows_layout.addWidget(row)
                self.prompt_inputs[num] = edit

            # 번호를 처음 찍으면 요청서 패널 자동 열기
            if not self.prompt_panel.isVisible():
                self.prompt_panel.setVisible(True)
                self.btn_toggle_prompt.setChecked(True)

        self.prompt_rows_layout.addStretch(1)

    def _copy_prompt_text(self):
        if not self.prompt_inputs:
            self._notify("복사할 번호별 요청이 없습니다. 먼저 [① 번호표]를 찍어 주세요.")
            return
        lines = ["[화면 수정 요청]"]
        for num in sorted(self.prompt_inputs.keys()):
            txt = self.prompt_inputs[num].toPlainText().strip() or "(내용 입력)"
            lines.append(f"{num}번: {txt}")
        QGuiApplication.clipboard().setText("\n".join(lines))
        self._notify("번호별 수정 요청 글을 클립보드에 복사했습니다.")

    def _toggle_prompt_panel(self):
        vis = not self.prompt_panel.isVisible()
        self.prompt_panel.setVisible(vis)
        self.btn_toggle_prompt.setChecked(vis)

    def _open_color_picker_dialog(self):
        col = QColorDialog.getColor(QColor(self.canvas.pen_color), self, "색상 선택")
        if col.isValid():
            hex_code = col.name().upper()
            QGuiApplication.clipboard().setText(hex_code)
            self.canvas.pen_color = hex_code
            self.canvas.shape_stroke_color = hex_code
            self._notify(f"선택한 색상 코드 {hex_code} 를 클립보드에 복사했습니다.")

    def _expand_padding(self):
        if not self.canvas.has_image():
            return
        self.canvas.expand_canvas_padding(80)
        self.canvas.set_zoom(1.0)
        self._notify("이미지 바깥에 설명 여백(80px)을 추가했습니다.")

    def _notify(self, text: str):
        self.lbl_status_info.setText(text)
