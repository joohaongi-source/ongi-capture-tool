import ctypes
from ctypes import wintypes
import math
from PySide6.QtCore import Qt, QPoint, QRect, QRectF, Signal
from PySide6.QtGui import (
    QColor,
    QCursor,
    QFont,
    QGuiApplication,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)


user32 = ctypes.windll.user32
dwmapi = ctypes.windll.dwmapi

DWMWA_EXTENDED_FRAME_BOUNDS = 9
DWMWA_CLOAKED = 14


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG),
        ("top", wintypes.LONG),
        ("right", wintypes.LONG),
        ("bottom", wintypes.LONG),
    ]


def get_visible_window_rects(exclude_hwnd: int = 0) -> list[tuple[int, QRect]]:
    """현재 화면에 보이는 일반 창들의 물리 픽셀 좌표 목록을 Z-order(앞에서 뒤) 순으로 반환합니다."""
    rects: list[tuple[int, QRect]] = []
    EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def callback(hwnd, _lparam):
        if hwnd == exclude_hwnd:
            return True
        if not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            return True
        cloaked = wintypes.DWORD(0)
        dwmapi.DwmGetWindowAttribute(
            hwnd,
            DWMWA_CLOAKED,
            ctypes.byref(cloaked),
            ctypes.sizeof(cloaked),
        )
        if cloaked.value != 0:
            return True

        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True

        rect = RECT()
        res = dwmapi.DwmGetWindowAttribute(
            hwnd,
            DWMWA_EXTENDED_FRAME_BOUNDS,
            ctypes.byref(rect),
            ctypes.sizeof(rect),
        )
        if res != 0:
            user32.GetWindowRect(hwnd, ctypes.byref(rect))

        w = rect.right - rect.left
        h = rect.bottom - rect.top
        if w > 30 and h > 30:
            rects.append((hwnd, QRect(rect.left, rect.top, w, h)))
        return True

    user32.EnumWindows(EnumWindowsProc(callback), 0)
    return rects


def grab_virtual_desktop() -> tuple[QPixmap, QRect, float]:
    """모든 모니터를 하나의 QPixmap으로 캡처합니다."""
    screens = QGuiApplication.screens()
    if not screens:
        return QPixmap(), QRect(), 1.0

    virtual_rect = QRect()
    max_dpr = 1.0
    for s in screens:
        virtual_rect = virtual_rect.united(s.geometry())
        max_dpr = max(max_dpr, s.devicePixelRatio())

    canvas_w = int(round(virtual_rect.width() * max_dpr))
    canvas_h = int(round(virtual_rect.height() * max_dpr))
    full_img = QImage(canvas_w, canvas_h, QImage.Format.Format_ARGB32)
    full_img.fill(Qt.GlobalColor.black)

    painter = QPainter(full_img)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    for s in screens:
        pix = s.grabWindow(0)
        geo = s.geometry()
        target = QRectF(
            (geo.x() - virtual_rect.x()) * max_dpr,
            (geo.y() - virtual_rect.y()) * max_dpr,
            geo.width() * max_dpr,
            geo.height() * max_dpr,
        )
        painter.drawPixmap(target, pix, QRectF(pix.rect()))
    painter.end()

    full_pix = QPixmap.fromImage(full_img)
    full_pix.setDevicePixelRatio(max_dpr)
    return full_pix, virtual_rect, max_dpr


class CaptureOverlay(QWidget):
    """윈도우 11 캡처 도구 스타일의 전체 화면 오버레이 선택기 (영역 이동·크기조절·확정 지원)"""

    image_captured = Signal(QImage)
    region_selected = Signal(QRect)  # 물리 픽셀 좌표 (동영상 녹화용)
    scroll_region_selected = Signal(QRect)  # 물리 픽셀 좌표 (스크롤 캡처용)
    cancelled = Signal()

    def __init__(
        self,
        mode: str = "rect",
        for_recording: bool = False,
        exclude_hwnd: int = 0,
        adjust_before_capture: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self.mode = "rect" if for_recording else mode
        self.for_recording = for_recording
        self.adjust_before_capture = adjust_before_capture
        self.full_pixmap, self.virtual_rect, self.dpr = grab_virtual_desktop()
        self.window_rects_phys = get_visible_window_rects(exclude_hwnd=exclude_hwnd)

        # 선택 및 미세조정 상태 (오버레이 로컬 논리 좌표)
        self.dragging = False
        self.start_pos = QPoint()
        self.current_pos = QPoint()
        self.selection_rect: QRect | None = None
        self.adjust_handle: str | None = None  # "move", "tl", "tr", "bl", "br", "t", "b", "l", "r"
        self.adjust_drag_start = QPoint()
        self.adjust_orig_rect = QRect()

        self.freeform_points: list[QPoint] = []
        self.hovered_window_rect: QRect | None = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setGeometry(self.virtual_rect)
        self.setCursor(Qt.CursorShape.CrossCursor)

        self._build_floating_bar()
        self._build_confirm_bar()
        self.setFocus()

    def _build_floating_bar(self):
        """상단 중앙 플로팅 캡처 모드 선택 바"""
        self.bar = QFrame(self)
        self.bar.setObjectName("FloatingBar")
        self.bar.setStyleSheet(
            """
            #FloatingBar {
                background-color: rgba(32, 32, 32, 235);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 10px;
            }
            QPushButton {
                color: #F3F3F3;
                background: transparent;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                font-family: "Malgun Gothic", "Segoe UI";
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 30);
            }
            QPushButton[active="true"] {
                background-color: #0078D4;
                color: white;
                font-weight: bold;
            }
            QLabel {
                color: #E0E0E0;
                font-size: 12px;
                font-family: "Malgun Gothic", "Segoe UI";
                padding: 0 8px;
            }
            """
        )
        layout = QHBoxLayout(self.bar)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)

        self.mode_buttons: dict[str, QPushButton] = {}
        if self.for_recording:
            lbl = QLabel("녹화할 영역을 드래그 후 크기 조절 → 우클릭/Enter로 확정")
            layout.addWidget(lbl)
        else:
            modes = [
                ("rect", "사각형"),
                ("scroll", "스크롤"),
                ("freeform", "자유형"),
                ("window", "창"),
                ("fullscreen", "전체 화면"),
            ]
            for key, label in modes:
                btn = QPushButton(label)
                btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                btn.setCursor(Qt.CursorShape.ArrowCursor)
                btn.clicked.connect(lambda _checked=False, m=key: self.set_mode(m))
                layout.addWidget(btn)
                self.mode_buttons[key] = btn

            self.btn_adjust_toggle = QPushButton()
            self.btn_adjust_toggle.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.btn_adjust_toggle.setCursor(Qt.CursorShape.ArrowCursor)
            self.btn_adjust_toggle.clicked.connect(self._toggle_adjust_mode)
            layout.addWidget(self.btn_adjust_toggle)
            self._refresh_adjust_toggle_label()

        btn_close = QPushButton("✕ 취소")
        btn_close.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_close.setCursor(Qt.CursorShape.ArrowCursor)
        btn_close.clicked.connect(self._cancel)
        layout.addWidget(btn_close)

        self.bar.adjustSize()
        primary_geo = QGuiApplication.primaryScreen().geometry()
        bar_x = (primary_geo.x() - self.virtual_rect.x()) + (primary_geo.width() - self.bar.width()) // 2
        bar_y = (primary_geo.y() - self.virtual_rect.y()) + 20
        self.bar.move(bar_x, bar_y)
        self._refresh_bar_styles()

    def _build_confirm_bar(self):
        """영역 선택 후 이동·크기조절 완료 시 확정하는 플로팅 액션 바"""
        self.confirm_bar = QFrame(self)
        self.confirm_bar.setObjectName("ConfirmBar")
        self.confirm_bar.setStyleSheet(
            """
            #ConfirmBar {
                background-color: rgba(28, 28, 28, 240);
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 8px;
            }
            QPushButton {
                color: #FFFFFF;
                background-color: #3D3D3D;
                border: none;
                border-radius: 5px;
                padding: 6px 12px;
                font-size: 12px;
                font-family: "Malgun Gothic", "Segoe UI";
            }
            QPushButton:hover {
                background-color: #555555;
            }
            QPushButton#ConfirmBtn {
                background-color: #0078D4;
                font-weight: bold;
            }
            QPushButton#ConfirmBtn:hover {
                background-color: #1A88E0;
            }
            """
        )
        layout = QHBoxLayout(self.confirm_bar)
        layout.setContentsMargins(8, 5, 8, 5)
        layout.setSpacing(6)

        btn_ok = QPushButton("✓ 캡처 확정 (우클릭 / Enter)")
        btn_ok.setObjectName("ConfirmBtn")
        btn_ok.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_ok.setCursor(Qt.CursorShape.ArrowCursor)
        btn_ok.clicked.connect(self._confirm_selection)
        layout.addWidget(btn_ok)

        btn_reset = QPushButton("↺ 다시 지정")
        btn_reset.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_reset.setCursor(Qt.CursorShape.ArrowCursor)
        btn_reset.clicked.connect(self._reset_selection)
        layout.addWidget(btn_reset)

        btn_cancel = QPushButton("✕ 취소")
        btn_cancel.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_cancel.setCursor(Qt.CursorShape.ArrowCursor)
        btn_cancel.clicked.connect(self._cancel)
        layout.addWidget(btn_cancel)

        self.confirm_bar.adjustSize()
        self.confirm_bar.setVisible(False)

    def _position_confirm_bar(self):
        if not self.selection_rect:
            self.confirm_bar.setVisible(False)
            return
        self.confirm_bar.adjustSize()
        r = self.selection_rect
        bx = r.right() - self.confirm_bar.width()
        bx = max(8, min(self.width() - self.confirm_bar.width() - 8, bx))
        by = r.bottom() + 10
        if by + self.confirm_bar.height() > self.height() - 8:
            by = r.top() - self.confirm_bar.height() - 10
        if by < 8:
            by = r.bottom() - self.confirm_bar.height() - 10
        self.confirm_bar.move(bx, by)
        self.confirm_bar.setVisible(True)
        self.confirm_bar.raise_()
        self.setFocus()

    def _toggle_adjust_mode(self):
        self.adjust_before_capture = not self.adjust_before_capture
        self._refresh_adjust_toggle_label()
        self.bar.adjustSize()

    def _refresh_adjust_toggle_label(self):
        if hasattr(self, "btn_adjust_toggle"):
            txt = "영역 미세조정: 켜짐" if self.adjust_before_capture else "영역 미세조정: 꺼짐"
            self.btn_adjust_toggle.setText(txt)
            self.btn_adjust_toggle.setProperty("active", self.adjust_before_capture)
            self.btn_adjust_toggle.style().unpolish(self.btn_adjust_toggle)
            self.btn_adjust_toggle.style().polish(self.btn_adjust_toggle)

    def _refresh_bar_styles(self):
        for key, btn in self.mode_buttons.items():
            btn.setProperty("active", key == self.mode)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def set_mode(self, mode: str):
        self.mode = mode
        self.dragging = False
        self.selection_rect = None
        self.adjust_handle = None
        self.confirm_bar.setVisible(False)
        self.freeform_points.clear()
        self._refresh_bar_styles()
        if mode == "fullscreen":
            self._capture_fullscreen()
            return
        self.update()

    def _reset_selection(self):
        self.selection_rect = None
        self.adjust_handle = None
        self.dragging = False
        self.confirm_bar.setVisible(False)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.update()

    def _confirm_selection(self):
        if not self.selection_rect or self.selection_rect.width() < 5 or self.selection_rect.height() < 5:
            return
        rect = self.selection_rect.normalized()
        if self.for_recording:
            phys = self._local_rect_to_physical_screen_rect(rect)
            self.region_selected.emit(phys)
            self.close()
        elif self.mode == "scroll":
            phys = self._local_rect_to_physical_screen_rect(rect)
            self.scroll_region_selected.emit(phys)
            self.close()
        else:
            img = self._local_rect_to_pixmap_crop(rect)
            if not img.isNull():
                self.image_captured.emit(img)
            self.close()

    def _cancel(self):
        self.cancelled.emit()
        self.close()

    def _handle_at(self, pos: QPoint) -> str | None:
        if not self.selection_rect:
            return None
        r = self.selection_rect.normalized()
        tol = 11
        handles = {
            "tl": r.topLeft(),
            "tr": r.topRight(),
            "bl": r.bottomLeft(),
            "br": r.bottomRight(),
            "t": QPoint(r.center().x(), r.top()),
            "b": QPoint(r.center().x(), r.bottom()),
            "l": QPoint(r.left(), r.center().y()),
            "r": QPoint(r.right(), r.center().y()),
        }
        for name, hpt in handles.items():
            if math.hypot(pos.x() - hpt.x(), pos.y() - hpt.y()) <= tol:
                return name
        if r.contains(pos):
            return "move"
        return None

    def _cursor_for_handle(self, handle: str | None) -> Qt.CursorShape:
        if handle in ("tl", "br"):
            return Qt.CursorShape.SizeFDiagCursor
        if handle in ("tr", "bl"):
            return Qt.CursorShape.SizeBDiagCursor
        if handle in ("t", "b"):
            return Qt.CursorShape.SizeVerCursor
        if handle in ("l", "r"):
            return Qt.CursorShape.SizeHorCursor
        if handle == "move":
            return Qt.CursorShape.SizeAllCursor
        return Qt.CursorShape.CrossCursor

    def _phys_rect_to_local_logical(self, phys_rect: QRect) -> QRect:
        cx = phys_rect.center().x()
        cy = phys_rect.center().y()
        dpr = self.dpr
        for s in QGuiApplication.screens():
            g = s.geometry()
            sdpr = s.devicePixelRatio()
            pg = QRect(
                int(round(g.x() * sdpr)),
                int(round(g.y() * sdpr)),
                int(round(g.width() * sdpr)),
                int(round(g.height() * sdpr)),
            )
            if pg.contains(cx, cy):
                dpr = sdpr
                break
        lx = int(round(phys_rect.x() / dpr)) - self.virtual_rect.x()
        ly = int(round(phys_rect.y() / dpr)) - self.virtual_rect.y()
        lw = int(round(phys_rect.width() / dpr))
        lh = int(round(phys_rect.height() / dpr))
        return QRect(lx, ly, lw, lh).intersected(self.rect())

    def _local_rect_to_pixmap_crop(self, local_rect: QRect) -> QImage:
        src = QRect(
            int(round(local_rect.x() * self.dpr)),
            int(round(local_rect.y() * self.dpr)),
            int(round(local_rect.width() * self.dpr)),
            int(round(local_rect.height() * self.dpr)),
        )
        full_img = self.full_pixmap.toImage()
        src = src.intersected(full_img.rect())
        if src.width() <= 0 or src.height() <= 0:
            return QImage()
        return full_img.copy(src)

    def _local_rect_to_physical_screen_rect(self, local_rect: QRect) -> QRect:
        global_x = local_rect.x() + self.virtual_rect.x()
        global_y = local_rect.y() + self.virtual_rect.y()
        screen = QGuiApplication.screenAt(
            QPoint(global_x + local_rect.width() // 2, global_y + local_rect.height() // 2)
        )
        dpr = screen.devicePixelRatio() if screen else self.dpr
        px = int(round(global_x * dpr))
        py = int(round(global_y * dpr))
        pw = int(round(local_rect.width() * dpr))
        ph = int(round(local_rect.height() * dpr))
        pw = max(2, pw - (pw % 2))
        ph = max(2, ph - (ph % 2))
        return QRect(px, py, pw, ph)

    def _capture_fullscreen(self):
        cursor_pos = QCursor.pos()
        screen = QGuiApplication.screenAt(cursor_pos) or QGuiApplication.primaryScreen()
        geo = screen.geometry()
        local_rect = QRect(
            geo.x() - self.virtual_rect.x(),
            geo.y() - self.virtual_rect.y(),
            geo.width(),
            geo.height(),
        )
        img = self._local_rect_to_pixmap_crop(local_rect)
        if not img.isNull():
            self.image_captured.emit(img)
        self.close()

    def _capture_freeform(self):
        if len(self.freeform_points) < 3:
            self._cancel()
            return
        poly = QPolygonF([QPoint(p.x(), p.y()) for p in self.freeform_points])
        bounds = poly.boundingRect().toAlignedRect().intersected(self.rect())
        if bounds.width() < 5 or bounds.height() < 5:
            self._cancel()
            return

        cropped = self._local_rect_to_pixmap_crop(bounds)
        if cropped.isNull():
            self._cancel()
            return

        result = QImage(cropped.size(), QImage.Format.Format_ARGB32)
        result.fill(Qt.GlobalColor.transparent)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        path = QPainterPath()
        shifted = QPolygonF(
            [
                QPoint(
                    int(round((p.x() - bounds.x()) * self.dpr)),
                    int(round((p.y() - bounds.y()) * self.dpr)),
                )
                for p in self.freeform_points
            ]
        )
        path.addPolygon(shifted)
        path.closeSubpath()
        painter.setClipPath(path)
        painter.drawImage(0, 0, cropped)
        painter.end()

        self.image_captured.emit(result)
        self.close()

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key.Key_Escape:
            if self.selection_rect is not None:
                self._reset_selection()
            else:
                self._cancel()
            return
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            if self.selection_rect is not None:
                self._confirm_selection()
                return
        # 키보드 방향키로 1px(Shift 누르면 10px) 미세 이동
        if self.selection_rect is not None and key in (
            Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down
        ):
            step = 10 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else 1
            r = QRect(self.selection_rect)
            if key == Qt.Key.Key_Left:
                r.translate(-step, 0)
            elif key == Qt.Key.Key_Right:
                r.translate(step, 0)
            elif key == Qt.Key.Key_Up:
                r.translate(0, -step)
            elif key == Qt.Key.Key_Down:
                r.translate(0, step)
            r = r.intersected(self.rect())
            if r.width() >= 5 and r.height() >= 5:
                self.selection_rect = r
                self._position_confirm_bar()
                self.update()
            return
        super().keyPressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.selection_rect is not None:
            pos = event.position().toPoint()
            if self.selection_rect.contains(pos):
                self._confirm_selection()
                return
        super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event):
        pos = event.position().toPoint()
        if self.bar.geometry().contains(pos) or (self.confirm_bar.isVisible() and self.confirm_bar.geometry().contains(pos)):
            return

        # 우클릭 동작: 영역이 이미 지정되어 있으면 확정 캡처! 영역이 없으면 취소!
        if event.button() == Qt.MouseButton.RightButton:
            if self.selection_rect is not None:
                self._confirm_selection()
            else:
                self._cancel()
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.mode == "window":
            if self.hovered_window_rect and self.hovered_window_rect.width() > 5:
                if self.adjust_before_capture:
                    self.mode = "rect"
                    self.selection_rect = QRect(self.hovered_window_rect)
                    self._refresh_bar_styles()
                    self._position_confirm_bar()
                    self.update()
                else:
                    img = self._local_rect_to_pixmap_crop(self.hovered_window_rect)
                    if not img.isNull():
                        self.image_captured.emit(img)
                    self.close()
            return

        if self.mode == "fullscreen":
            self._capture_fullscreen()
            return

        # 이미 사각형/스크롤 영역이 있는 경우: 핸들/내부 클릭 시 이동 및 크기 조절
        if self.mode in ("rect", "scroll") and self.selection_rect is not None:
            h = self._handle_at(pos)
            if h is not None:
                self.adjust_handle = h
                self.adjust_drag_start = pos
                self.adjust_orig_rect = QRect(self.selection_rect)
                self.confirm_bar.setVisible(False)
                return
            # 바깥을 클릭하면 새 영역으로 다시 드래그 시작
            self.selection_rect = None
            self.confirm_bar.setVisible(False)

        self.dragging = True
        self.start_pos = pos
        self.current_pos = pos
        if self.mode == "freeform":
            self.freeform_points = [pos]
        self.update()

    def mouseMoveEvent(self, event):
        pos = event.position().toPoint()
        self.current_pos = pos

        if self.mode == "window" and not self.dragging:
            found = None
            for _hwnd, phys_rect in self.window_rects_phys:
                lr = self._phys_rect_to_local_logical(phys_rect)
                if lr.contains(pos):
                    found = lr
                    break
            self.hovered_window_rect = found
            self.update()
            return

        # 사각형 영역 미세조정(이동 / 8방향 리사이즈)
        if self.adjust_handle is not None:
            r = QRect(self.adjust_orig_rect)
            dx = pos.x() - self.adjust_drag_start.x()
            dy = pos.y() - self.adjust_drag_start.y()
            h = self.adjust_handle

            if h == "move":
                r.translate(dx, dy)
                if r.left() < 0:
                    r.moveLeft(0)
                if r.top() < 0:
                    r.moveTop(0)
                if r.right() > self.width() - 1:
                    r.moveRight(self.width() - 1)
                if r.bottom() > self.height() - 1:
                    r.moveBottom(self.height() - 1)
            else:
                if "l" in h:
                    r.setLeft(max(0, min(r.right() - 10, r.left() + dx)))
                if "r" in h:
                    r.setRight(min(self.width() - 1, max(r.left() + 10, r.right() + dx)))
                if "t" in h:
                    r.setTop(max(0, min(r.bottom() - 10, r.top() + dy)))
                if "b" in h:
                    r.setBottom(min(self.height() - 1, max(r.top() + 10, r.bottom() + dy)))
            self.selection_rect = r
            self.update()
            return

        if self.dragging:
            if self.mode == "freeform":
                if not self.freeform_points or (self.freeform_points[-1] - pos).manhattanLength() >= 4:
                    self.freeform_points.append(pos)
            self.update()
            return

        # 호버 커서 변경 (핸들/이동 커서)
        if self.mode in ("rect", "scroll") and self.selection_rect is not None:
            h = self._handle_at(pos)
            self.setCursor(self._cursor_for_handle(h))
        else:
            self.setCursor(Qt.CursorShape.CrossCursor)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return

        if self.adjust_handle is not None:
            self.adjust_handle = None
            self._position_confirm_bar()
            self.update()
            return

        if not self.dragging:
            return
        self.dragging = False
        self.current_pos = event.position().toPoint()

        if self.mode == "freeform":
            self._capture_freeform()
            return

        rect = QRect(self.start_pos, self.current_pos).normalized()
        if rect.width() < 5 or rect.height() < 5:
            self.update()
            return

        # 미세조정 모드가 켜져 있으면 바로 닫지 않고 크기 조절·이동 상태로 진입
        if self.adjust_before_capture:
            self.selection_rect = rect
            self._position_confirm_bar()
            self.update()
            return

        self.selection_rect = rect
        self._confirm_selection()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        painter.drawPixmap(0, 0, self.full_pixmap)
        overlay_color = QColor(0, 0, 0, 125)

        active_rect: QRect | None = None
        if self.mode in ("rect", "scroll"):
            if self.dragging:
                active_rect = QRect(self.start_pos, self.current_pos).normalized()
            elif self.selection_rect is not None:
                active_rect = self.selection_rect.normalized()

        if active_rect is not None and active_rect.width() > 2 and active_rect.height() > 2:
            path = QPainterPath()
            path.addRect(QRectF(self.rect()))
            path.addRect(QRectF(active_rect))
            path.setFillRule(Qt.FillRule.OddEvenFill)
            painter.fillPath(path, overlay_color)

            pen_color = QColor("#E81123") if self.for_recording else QColor("#00A4EF")
            pen = QPen(pen_color, 2)
            if self.for_recording:
                pen.setStyle(Qt.PenStyle.DashLine)
            painter.setPen(pen)
            painter.drawRect(active_rect)

            # 미세조정 상태일 때 8개 조절 핸들 표시
            if self.selection_rect is not None and not self.dragging:
                hs = 10
                painter.setBrush(QColor("#FFFFFF"))
                painter.setPen(QPen(QColor("#0078D4"), 2))
                pts = [
                    active_rect.topLeft(), active_rect.topRight(),
                    active_rect.bottomLeft(), active_rect.bottomRight(),
                    QPoint(active_rect.center().x(), active_rect.top()),
                    QPoint(active_rect.center().x(), active_rect.bottom()),
                    QPoint(active_rect.left(), active_rect.center().y()),
                    QPoint(active_rect.right(), active_rect.center().y()),
                ]
                for pt in pts:
                    painter.drawRect(pt.x() - hs // 2, pt.y() - hs // 2, hs, hs)

            # 크기 배지 표시
            w_px = int(round(active_rect.width() * self.dpr))
            h_px = int(round(active_rect.height() * self.dpr))
            hint = "  (이동/크기조절 후 우클릭 확정)" if (self.selection_rect is not None and not self.dragging) else ""
            badge_text = f"{w_px} × {h_px}{hint}"
            painter.setFont(QFont("Malgun Gothic", 9, QFont.Weight.Bold))
            fm = painter.fontMetrics()
            tw = fm.horizontalAdvance(badge_text) + 16
            th = fm.height() + 8
            bx = active_rect.x()
            by = active_rect.y() - th - 6
            if by < 8:
                by = active_rect.y() + 6
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(24, 24, 24, 220))
            painter.drawRoundedRect(QRect(bx, by, tw, th), 5, 5)
            painter.setPen(QColor("#FFFFFF"))
            painter.drawText(QRect(bx, by, tw, th), Qt.AlignmentFlag.AlignCenter, badge_text)

        elif self.mode == "freeform" and self.dragging and len(self.freeform_points) >= 2:
            path = QPainterPath()
            path.addRect(QRectF(self.rect()))
            poly_path = QPainterPath()
            poly_path.moveTo(self.freeform_points[0])
            for pt in self.freeform_points[1:]:
                poly_path.lineTo(pt)
            poly_path.closeSubpath()
            path.addPath(poly_path)
            path.setFillRule(Qt.FillRule.OddEvenFill)
            painter.fillPath(path, overlay_color)

            painter.setPen(QPen(QColor("#00A4EF"), 2.5))
            painter.drawPath(poly_path)

        elif self.mode == "window" and self.hovered_window_rect:
            sel = self.hovered_window_rect
            path = QPainterPath()
            path.addRect(QRectF(self.rect()))
            path.addRect(QRectF(sel))
            path.setFillRule(Qt.FillRule.OddEvenFill)
            painter.fillPath(path, overlay_color)

            painter.setPen(QPen(QColor("#0078D4"), 3))
            painter.drawRect(sel)

        else:
            painter.fillRect(self.rect(), overlay_color)

        painter.end()
