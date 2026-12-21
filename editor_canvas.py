import copy
import math
import re
from dataclasses import dataclass, field
from PySide6.QtCore import Qt, QPoint, QPointF, QRect, QRectF, Signal, QSize
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)
from PySide6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QPlainTextEdit,
    QPushButton,
    QWidget,
)


@dataclass
class StrokeItem:
    kind: str  # "pen" | "highlighter"
    points: list[tuple[float, float]] = field(default_factory=list)
    color: str = "#E81123"
    width: float = 4.0
    opacity: float = 1.0


@dataclass
class ShapeItem:
    shape_type: str  # "rect" | "ellipse" | "line" | "arrow" | "redact"
    p1: tuple[float, float] = (0.0, 0.0)
    p2: tuple[float, float] = (0.0, 0.0)
    stroke_color: str = "#E81123"
    fill_color: str = "none"
    width: float = 3.0


@dataclass
class NumberStampItem:
    number: int
    pos: tuple[float, float] = (0.0, 0.0)
    color: str = "#E81123"
    radius: float = 17.0


@dataclass
class TextNoteItem:
    text: str
    pos: tuple[float, float] = (0.0, 0.0)
    bg_color: str = "#FFFFFF"
    border_color: str = "#0078D4"
    text_color: str = "#E81123"
    font_size: int = 12
    style: str = "plain"  # "plain" (화면 바로 글쓰기 기본) | "rect" | "rounded" | "callout"
    is_callout: bool = False  # 하위 호환용
    bold: bool = False
    italic: bool = False
    underline: bool = False


@dataclass
class SpotlightItem:
    p1: tuple[float, float] = (0.0, 0.0)
    p2: tuple[float, float] = (0.0, 0.0)


@dataclass
class MosaicItem:
    p1: tuple[float, float] = (0.0, 0.0)
    p2: tuple[float, float] = (0.0, 0.0)
    block_size: int = 12


@dataclass
class MeasureItem:
    p1: tuple[float, float] = (0.0, 0.0)
    p2: tuple[float, float] = (0.0, 0.0)
    color: str = "#0078D4"


@dataclass
class CanvasState:
    image: QImage
    items: list = field(default_factory=list)


def _clone_items(items: list) -> list:
    return copy.deepcopy(items)


def _make_text_font(item: TextNoteItem) -> QFont:
    font = QFont("Malgun Gothic", item.font_size)
    font.setBold(bool(getattr(item, "bold", False)))
    font.setItalic(bool(getattr(item, "italic", False)))
    font.setUnderline(bool(getattr(item, "underline", False)))
    return font


def _text_note_rect(item: TextNoteItem) -> QRectF:
    font = _make_text_font(item)
    fm = QFontMetricsF(font)
    lines = item.text.split("\n") or [""]
    max_w = max(fm.horizontalAdvance(line) for line in lines)
    total_h = fm.height() * len(lines)
    pad_x, pad_y = (6.0, 4.0) if getattr(item, "style", "plain") == "plain" else (12.0, 8.0)
    return QRectF(item.pos[0], item.pos[1], max(32.0, max_w + pad_x * 2), total_h + pad_y * 2)


def _draw_mosaic(painter: QPainter, base_image: QImage, item: MosaicItem, selected: bool = False):
    rect = QRectF(QPointF(*item.p1), QPointF(*item.p2)).normalized()
    img_rect = QRectF(0, 0, base_image.width(), base_image.height())
    clipped = rect.intersected(img_rect).toAlignedRect()
    if clipped.width() < 2 or clipped.height() < 2:
        return

    crop = base_image.copy(clipped)
    bs = max(4, item.block_size)
    small_w = max(1, clipped.width() // bs)
    small_h = max(1, clipped.height() // bs)
    tiny = crop.scaled(small_w, small_h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation)
    pixelated = tiny.scaled(clipped.width(), clipped.height(), Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.FastTransformation)

    painter.save()
    painter.drawImage(clipped.topLeft(), pixelated)
    if selected:
        painter.setPen(QPen(QColor("#0078D4"), 1.5, Qt.PenStyle.DashLine))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)
    painter.restore()


def _draw_item(painter: QPainter, item, base_image: QImage | None = None, selected: bool = False):
    if isinstance(item, SpotlightItem):
        # 스포트라이트는 별도 레이어에서 전체 합산하여 렌더링
        return

    if isinstance(item, MosaicItem):
        if base_image is not None:
            _draw_mosaic(painter, base_image, item, selected=selected)
        return

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    if isinstance(item, StrokeItem):
        if len(item.points) == 0:
            painter.restore()
            return
        color = QColor(item.color)
        color.setAlphaF(item.opacity)
        cap = Qt.PenCapStyle.FlatCap if item.kind == "highlighter" else Qt.PenCapStyle.RoundCap
        pen = QPen(color, item.width, Qt.PenStyle.SolidLine, cap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if len(item.points) == 1:
            painter.drawPoint(QPointF(*item.points[0]))
        else:
            path = QPainterPath()
            path.moveTo(QPointF(*item.points[0]))
            for i in range(1, len(item.points)):
                prev = QPointF(*item.points[i - 1])
                curr = QPointF(*item.points[i])
                mid = QPointF((prev.x() + curr.x()) / 2.0, (prev.y() + curr.y()) / 2.0)
                path.quadTo(prev, mid)
            path.lineTo(QPointF(*item.points[-1]))
            painter.drawPath(path)

    elif isinstance(item, ShapeItem):
        p1 = QPointF(*item.p1)
        p2 = QPointF(*item.p2)
        rect = QRectF(p1, p2).normalized()

        if item.shape_type == "redact":
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#111111"))
            painter.drawRect(rect)
            painter.restore()
            return

        pen = QPen(QColor(item.stroke_color), item.width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        if item.fill_color and item.fill_color != "none":
            painter.setBrush(QBrush(QColor(item.fill_color)))
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)

        if item.shape_type == "rect":
            painter.drawRect(rect)
        elif item.shape_type == "ellipse":
            painter.drawEllipse(rect)
        elif item.shape_type == "line":
            painter.drawLine(p1, p2)
        elif item.shape_type == "arrow":
            painter.drawLine(p1, p2)
            dx = p2.x() - p1.x()
            dy = p2.y() - p1.y()
            length = math.hypot(dx, dy)
            if length > 2:
                angle = math.atan2(dy, dx)
                head_len = max(12.0, item.width * 4.5)
                head_angle = math.radians(28)
                left = QPointF(
                    p2.x() - head_len * math.cos(angle - head_angle),
                    p2.y() - head_len * math.sin(angle - head_angle),
                )
                right = QPointF(
                    p2.x() - head_len * math.cos(angle + head_angle),
                    p2.y() - head_len * math.sin(angle + head_angle),
                )
                painter.setBrush(QBrush(QColor(item.stroke_color)))
                painter.drawPolygon(QPolygonF([p2, left, right]))

        if selected:
            painter.setPen(QPen(QColor("#0078D4"), 1.5, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            if item.shape_type in ("line", "arrow"):
                painter.setBrush(QColor("#FFFFFF"))
                painter.setPen(QPen(QColor("#0078D4"), 1.5))
                painter.drawEllipse(p1, 5, 5)
                painter.drawEllipse(p2, 5, 5)
            else:
                painter.drawRect(rect.adjusted(-4, -4, 4, 4))

    elif isinstance(item, NumberStampItem):
        center = QPointF(*item.pos)
        r = item.radius
        # 은은한 그림자
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 65))
        painter.drawEllipse(center + QPointF(1.5, 2.0), r, r)
        # 흰 테두리 + 원형 배지
        painter.setPen(QPen(QColor("#FFFFFF"), 2.5))
        painter.setBrush(QColor(item.color))
        painter.drawEllipse(center, r, r)
        # 숫자 텍스트
        painter.setPen(QColor("#FFFFFF"))
        painter.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        painter.drawText(QRectF(center.x() - r, center.y() - r, r * 2, r * 2), Qt.AlignmentFlag.AlignCenter, str(item.number))
        if selected:
            painter.setPen(QPen(QColor("#0078D4"), 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(center, r + 4, r + 4)

    elif isinstance(item, TextNoteItem):
        rect = _text_note_rect(item)
        style = item.style if hasattr(item, "style") else ("callout" if item.is_callout else "rounded")

        if style != "plain":
            radius = 0.0 if style == "rect" else 8.0
            # 그림자
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0, 0, 0, 42))
            painter.drawRoundedRect(rect.translated(2, 3), radius, radius)
            # 말풍선 꼬리
            if style == "callout":
                tail = QPolygonF([
                    QPointF(rect.left() + 14, rect.bottom() - 1),
                    QPointF(rect.left() + 28, rect.bottom() - 1),
                    QPointF(rect.left() + 10, rect.bottom() + 11),
                ])
                painter.setBrush(QColor(item.bg_color))
                painter.setPen(QPen(QColor(item.border_color), 2.0))
                painter.drawPolygon(tail)
            # 본체
            painter.setBrush(QColor(item.bg_color))
            painter.setPen(QPen(QColor(item.border_color), 2.0))
            painter.drawRoundedRect(rect, radius, radius)

        # 텍스트
        painter.setPen(QColor(item.text_color))
        painter.setFont(_make_text_font(item))
        if style == "plain":
            painter.drawText(rect.adjusted(6, 4, -6, -4), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, item.text)
        else:
            painter.drawText(rect.adjusted(10, 6, -10, -6), Qt.AlignmentFlag.AlignCenter, item.text)
        if selected:
            painter.setPen(QPen(QColor("#0078D4"), 1.5, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(rect.adjusted(-4, -4, 4, 4))

    elif isinstance(item, MeasureItem):
        p1 = QPointF(*item.p1)
        p2 = QPointF(*item.p2)
        rect = QRectF(p1, p2).normalized()
        w_px = int(round(rect.width()))
        h_px = int(round(rect.height()))
        dist_px = int(round(math.hypot(p2.x() - p1.x(), p2.y() - p1.y())))

        pen = QPen(QColor(item.color), 2.0, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(QColor(0, 120, 212, 22))
        if w_px > 6 and h_px > 6:
            painter.drawRect(rect)
            label = f"{w_px} × {h_px} px"
            mid = rect.center()
        else:
            painter.drawLine(p1, p2)
            label = f"{dist_px} px"
            mid = QPointF((p1.x() + p2.x()) / 2.0, (p1.y() + p2.y()) / 2.0)

        # 치수 배지
        font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        painter.setFont(font)
        fm = QFontMetricsF(font)
        tw = fm.horizontalAdvance(label) + 14
        th = fm.height() + 6
        badge = QRectF(mid.x() - tw / 2, mid.y() - th / 2, tw, th)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(item.color))
        painter.drawRoundedRect(badge, 5, 5)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(badge, Qt.AlignmentFlag.AlignCenter, label)

    painter.restore()


def _point_to_segment_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx = x2 - x1
    dy = y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _hit_test_item(item, pt: QPointF, tolerance: float = 10.0) -> bool:
    x, y = pt.x(), pt.y()
    if isinstance(item, StrokeItem):
        tol = max(tolerance, item.width * 0.7)
        if len(item.points) == 1:
            return math.hypot(x - item.points[0][0], y - item.points[0][1]) <= tol
        for i in range(1, len(item.points)):
            if _point_to_segment_dist(x, y, item.points[i - 1][0], item.points[i - 1][1], item.points[i][0], item.points[i][1]) <= tol:
                return True
        return False

    if isinstance(item, NumberStampItem):
        return math.hypot(x - item.pos[0], y - item.pos[1]) <= item.radius + 5

    if isinstance(item, TextNoteItem):
        return _text_note_rect(item).adjusted(-5, -5, 5, 5).contains(pt)

    if isinstance(item, (SpotlightItem, MosaicItem, MeasureItem)):
        rect = QRectF(QPointF(*item.p1), QPointF(*item.p2)).normalized()
        return rect.adjusted(-tolerance, -tolerance, tolerance, tolerance).contains(pt)

    if isinstance(item, ShapeItem):
        p1, p2 = item.p1, item.p2
        if item.shape_type in ("line", "arrow"):
            return _point_to_segment_dist(x, y, p1[0], p1[1], p2[0], p2[1]) <= max(tolerance, item.width + 6)
        rect = QRectF(QPointF(*p1), QPointF(*p2)).normalized()
        if item.fill_color != "none" or item.shape_type == "redact":
            return rect.adjusted(-tolerance, -tolerance, tolerance, tolerance).contains(pt)
        outer = rect.adjusted(-tolerance, -tolerance, tolerance, tolerance)
        inner = rect.adjusted(tolerance, tolerance, -tolerance, -tolerance)
        if not outer.contains(pt):
            return False
        if inner.width() > 0 and inner.height() > 0 and inner.contains(pt):
            return False
        return True
    return False


class TextMiniToolbar(QFrame):
    """인라인 텍스트 입력용 미니 서식 바 (크기 · 색상 · B · I · U · ✓ 완료)"""

    format_changed = Signal()
    commit_clicked = Signal()

    SIZES = [8, 9, 10, 11, 12, 14, 16, 18, 20, 24, 28, 32, 36, 48, 64, 72]

    def __init__(self, parent, font_size: int, color: str, bold: bool, italic: bool, underline: bool):
        super().__init__(parent)
        self.current_color = color
        self.setObjectName("TextMiniBar")
        self.setStyleSheet(
            """
            #TextMiniBar {
                background-color: #FFFFFF;
                border: 1px solid #D0D7DE;
                border-radius: 10px;
            }
            QComboBox {
                background-color: #FFFFFF;
                color: #1F2328;
                border: 1px solid #C8CFD6;
                border-radius: 4px;
                padding: 2px 6px;
                font-family: "Segoe UI", "Malgun Gothic";
                font-size: 12px;
                min-width: 52px;
                min-height: 24px;
            }
            QPushButton.fmtBtn {
                background-color: transparent;
                color: #1F2328;
                border: none;
                border-radius: 6px;
                font-family: "Segoe UI", "Malgun Gothic";
                font-size: 14px;
                min-width: 28px;
                max-width: 28px;
                min-height: 28px;
                max-height: 28px;
            }
            QPushButton.fmtBtn:hover {
                background-color: #EEF2F6;
            }
            QPushButton.fmtBtn:checked {
                background-color: #E3F2FD;
                color: #0078D4;
            }
            QPushButton#TextDoneBtn {
                background-color: #0078D4;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 12px;
                font-weight: bold;
                padding: 0px 10px;
                min-height: 28px;
                max-height: 28px;
            }
            QPushButton#TextDoneBtn:hover {
                background-color: #0066B4;
            }
            """
        )
        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 5, 8, 5)
        lay.setSpacing(6)

        self.cmb_size = QComboBox(self)
        for sz in self.SIZES:
            self.cmb_size.addItem(str(sz), sz)
        idx = self.cmb_size.findData(font_size)
        if idx >= 0:
            self.cmb_size.setCurrentIndex(idx)
        else:
            self.cmb_size.setCurrentText(str(font_size))
        self.cmb_size.currentIndexChanged.connect(lambda _i: self.format_changed.emit())
        lay.addWidget(self.cmb_size)

        self.btn_color = QPushButton("", self)
        self.btn_color.setObjectName("TextColorDot")
        self.btn_color.setFixedSize(22, 22)
        self.btn_color.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_color.setToolTip("글자 색상")
        self._refresh_color_btn()
        self.btn_color.clicked.connect(self._pick_color)
        lay.addWidget(self.btn_color)

        self.btn_bold = QPushButton("B", self)
        self.btn_bold.setProperty("class", "fmtBtn")
        self.btn_bold.setCheckable(True)
        self.btn_bold.setChecked(bold)
        self.btn_bold.setStyleSheet("font-weight: 800;")
        self.btn_bold.toggled.connect(lambda _c: self.format_changed.emit())
        lay.addWidget(self.btn_bold)

        self.btn_italic = QPushButton("I", self)
        self.btn_italic.setProperty("class", "fmtBtn")
        self.btn_italic.setCheckable(True)
        self.btn_italic.setChecked(italic)
        self.btn_italic.setStyleSheet("font-style: italic; font-weight: 600;")
        self.btn_italic.toggled.connect(lambda _c: self.format_changed.emit())
        lay.addWidget(self.btn_italic)

        self.btn_underline = QPushButton("U", self)
        self.btn_underline.setProperty("class", "fmtBtn")
        self.btn_underline.setCheckable(True)
        self.btn_underline.setChecked(underline)
        self.btn_underline.setStyleSheet("text-decoration: underline; font-weight: 600;")
        self.btn_underline.toggled.connect(lambda _c: self.format_changed.emit())
        lay.addWidget(self.btn_underline)

        sep = QFrame(self)
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFixedHeight(18)
        sep.setStyleSheet("color: #D0D7DE;")
        lay.addWidget(sep)

        self.btn_done = QPushButton("✓ 완료", self)
        self.btn_done.setObjectName("TextDoneBtn")
        self.btn_done.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_done.setToolTip("글쓰기 확정 (Ctrl+Enter)")
        self.btn_done.clicked.connect(self.commit_clicked.emit)
        lay.addWidget(self.btn_done)

        self.adjustSize()

    def _refresh_color_btn(self):
        self.btn_color.setStyleSheet(
            f"QPushButton#TextColorDot {{ "
            f"background-color: {self.current_color}; "
            f"border: 1.5px solid #9AA4B2; border-radius: 13px; "
            f"min-width: 22px; max-width: 22px; min-height: 22px; max-height: 22px; "
            f"padding: 0px; margin: 0px; }}"
        )

    def _pick_color(self):
        col = QColorDialog.getColor(QColor(self.current_color), self, "글자 색상 선택")
        if col.isValid():
            self.current_color = col.name()
            self._refresh_color_btn()
            self.format_changed.emit()

    def get_values(self) -> tuple[int, str, bool, bool, bool]:
        sz = self.cmb_size.currentData()
        if sz is None:
            try:
                sz = int(self.cmb_size.currentText())
            except ValueError:
                sz = 12
        return (
            int(sz),
            self.current_color,
            self.btn_bold.isChecked(),
            self.btn_italic.isChecked(),
            self.btn_underline.isChecked(),
        )


class InlineTextEditor(QPlainTextEdit):
    """인라인 텍스트 입력창 (Enter: 줄바꿈, Ctrl+Enter 또는 바깥 클릭: 확정, ESC: 취소)"""

    commit_requested = Signal()
    cancel_requested = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                self.commit_requested.emit()
                return
            super().keyPressEvent(event)
            return
        if event.key() == Qt.Key.Key_Escape:
            self.cancel_requested.emit()
            return
        super().keyPressEvent(event)


class EditorCanvas(QWidget):
    """윈도우 11 캡처 도구 + 바이브코딩/디자인 설명 도구가 통합된 편집 캔버스"""

    state_changed = Signal()
    zoom_changed = Signal(float)
    ocr_selection_changed = Signal(str)
    stamps_changed = Signal(list)  # 현재 캔버스에 있는 번호 목록 [1, 2, 3...]
    color_picked = Signal(str)     # 스포이드로 추출한 HEX 색상 코드

    def __init__(self, parent=None):
        super().__init__(parent)
        self.base_image: QImage | None = None
        self.items: list = []
        self.undo_stack: list[CanvasState] = []
        self.redo_stack: list[CanvasState] = []

        # 도구 상태 (기본값 none: 캡처 후 펜이 자동 지정되지 않도록 함)
        self.tool: str = "none"  # none, pen, highlighter, eraser, shape, crop, ocr, stamp, text, spotlight, mosaic, eyedropper, measure
        self.shape_type: str = "rect"
        self.pen_color: str = "#E81123"
        self.pen_width: float = 4.0
        self.highlighter_color: str = "#FFF100"
        self.highlighter_width: float = 18.0
        self.shape_stroke_color: str = "#E81123"
        self.shape_fill_color: str = "none"
        self.shape_width: float = 3.0
        self.stamp_color: str = "#E81123"
        self.text_style: str = "plain"  # 인라인 글쓰기 기본 ("plain")
        self.text_bg_color: str = "#FFFFFF"
        self.text_border_color: str = "#0078D4"
        self.text_color: str = "#E81123"
        self.text_font_size: int = 12
        self.text_bold: bool = False
        self.text_italic: bool = False
        self.text_underline: bool = False

        self._inline_editor: InlineTextEditor | None = None
        self._text_mini_bar: TextMiniToolbar | None = None
        self._editing_note_index: int = -1
        self._editing_note_pos = QPointF()

        self.zoom: float = 1.0
        self.canvas_bg_color: str = "#ECEEF1"

        # 드래그 상태
        self._active_item = None
        self._drawing = False
        self._selected_index: int = -1
        self._moving_item = False
        self._move_last_pt = QPointF()
        self._resizing_handle: str | None = None
        self._resize_drag_start = QPointF()
        self._resize_orig_p1 = (0.0, 0.0)
        self._resize_orig_p2 = (0.0, 0.0)

        # 선택된 도형·영역 확정용 플로팅 [ ✓ 완료 ] 버튼 (저장/복사 이미지에는 절대 미포함)
        self._item_done_btn = QPushButton("✓ 완료", self)
        self._item_done_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._item_done_btn.setToolTip("현재 개체 조정 확정 (Enter)")
        self._item_done_btn.setStyleSheet(
            "QPushButton { background-color: #0078D4; color: #FFFFFF; border: 1px solid #FFFFFF; "
            "border-radius: 6px; font-family: 'Malgun Gothic', 'Segoe UI'; font-size: 12px; "
            "font-weight: bold; padding: 4px 12px; } "
            "QPushButton:hover { background-color: #0066B4; }"
        )
        self._item_done_btn.adjustSize()
        self._item_done_btn.clicked.connect(self._finish_item_edit)
        self._item_done_btn.hide()

        # 자르기(Crop) 및 불필요 구간 삭제(cut_strip) 상태
        self.crop_mode: str = "keep"  # "keep" (남길 부분 자르기) | "cut_strip" (불필요 구간 잘라 버리기)
        self._crop_rect = QRectF()
        self._cut_strip_rect = QRectF()
        self._crop_handle: str | None = None
        self._crop_drag_start = QPointF()
        self._crop_orig_rect = QRectF()

        # 눈금자(Ruler) 상태
        self.ruler_visible: bool = False
        self.ruler_center = QPointF(300, 220)
        self.ruler_angle: float = 0.0
        self.ruler_length: float = 520.0
        self.ruler_thickness: float = 64.0
        self._dragging_ruler = False
        self._ruler_drag_offset = QPointF()
        self._snapped_to_ruler_edge: float | None = None

        # OCR 상태
        self.ocr_data: dict | None = None
        self.ocr_selected_words: set[tuple[int, int]] = set()
        self._ocr_drag_rect: QRectF | None = None
        self._ocr_drag_start = QPointF()

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(300, 200)

    def has_image(self) -> bool:
        return self.base_image is not None and not self.base_image.isNull()

    def set_image(self, image: QImage, reset_history: bool = True):
        self._cancel_inline_editor()
        self._finish_item_edit(redraw=False)
        self.base_image = image.convertToFormat(QImage.Format.Format_ARGB32)
        self.items = []
        self._selected_index = -1
        self.ocr_data = None
        self.ocr_selected_words.clear()
        if reset_history:
            self.undo_stack.clear()
            self.redo_stack.clear()
        self.ruler_center = QPointF(self.base_image.width() / 2.0, self.base_image.height() / 2.0)
        self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self._update_canvas_size()
        self._emit_stamps()
        self.state_changed.emit()
        self.update()

    def _emit_stamps(self):
        nums = sorted(item.number for item in self.items if isinstance(item, NumberStampItem))
        self.stamps_changed.emit(nums)

    def next_stamp_number(self) -> int:
        nums = [item.number for item in self.items if isinstance(item, NumberStampItem)]
        return (max(nums) + 1) if nums else 1

    def expand_canvas_padding(self, pad: int = 80):
        """이미지 상하좌우에 흰색 설명 여백을 추가합니다."""
        if not self.has_image():
            return
        self._commit_inline_editor()
        self._finish_item_edit(redraw=False)
        self._push_undo()
        old = self.base_image
        new_img = QImage(old.width() + pad * 2, old.height() + pad * 2, QImage.Format.Format_ARGB32)
        new_img.fill(QColor("#FFFFFF"))
        p = QPainter(new_img)
        p.drawImage(pad, pad, old)
        p.end()
        self.base_image = new_img

        # 기존 아이템 좌표들도 여백만큼 이동
        for item in self.items:
            if isinstance(item, StrokeItem):
                item.points = [(x + pad, y + pad) for x, y in item.points]
            elif isinstance(item, (ShapeItem, SpotlightItem, MosaicItem, MeasureItem)):
                item.p1 = (item.p1[0] + pad, item.p1[1] + pad)
                item.p2 = (item.p2[0] + pad, item.p2[1] + pad)
            elif isinstance(item, (NumberStampItem, TextNoteItem)):
                item.pos = (item.pos[0] + pad, item.pos[1] + pad)

        self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self._update_canvas_size()
        self.state_changed.emit()
        self.update()

    def _push_undo(self):
        if not self.has_image():
            return
        self.undo_stack.append(CanvasState(self.base_image.copy(), _clone_items(self.items)))
        if len(self.undo_stack) > 50:
            self.undo_stack.pop(0)
        self.redo_stack.clear()
        self.state_changed.emit()

    def can_undo(self) -> bool:
        return len(self.undo_stack) > 0

    def can_redo(self) -> bool:
        return len(self.redo_stack) > 0

    def undo(self):
        if not self.undo_stack or not self.has_image():
            return
        self._cancel_inline_editor()
        self._finish_item_edit(redraw=False)
        self.redo_stack.append(CanvasState(self.base_image.copy(), _clone_items(self.items)))
        prev = self.undo_stack.pop()
        self.base_image = prev.image
        self.items = prev.items
        self._selected_index = -1
        self._update_canvas_size()
        self._emit_stamps()
        self.state_changed.emit()
        self.update()

    def redo(self):
        if not self.redo_stack or not self.has_image():
            return
        self._cancel_inline_editor()
        self._finish_item_edit(redraw=False)
        self.undo_stack.append(CanvasState(self.base_image.copy(), _clone_items(self.items)))
        nxt = self.redo_stack.pop()
        self.base_image = nxt.image
        self.items = nxt.items
        self._selected_index = -1
        self._update_canvas_size()
        self._emit_stamps()
        self.state_changed.emit()
        self.update()

    def clear_all_ink(self):
        self._cancel_inline_editor()
        self._finish_item_edit(redraw=False)
        if not self.items:
            return
        self._push_undo()
        self.items.clear()
        self._selected_index = -1
        self._emit_stamps()
        self.update()

    def append_image_below(self, new_img: QImage):
        """현재 이미지 아래에 새 캡처 이미지를 이어 붙여 한 장으로 합칩니다 (캡처+캡처 합치기)."""
        if new_img.isNull():
            return
        if not self.has_image():
            self.set_image(new_img)
            return
        self._commit_inline_editor()
        self._finish_item_edit(redraw=False)
        self._push_undo()
        top_img = self.render_final_image()
        bot_img = new_img.convertToFormat(QImage.Format.Format_ARGB32)
        w = max(top_img.width(), bot_img.width())
        h = top_img.height() + bot_img.height()
        combined = QImage(w, h, QImage.Format.Format_ARGB32)
        combined.fill(QColor("#FFFFFF"))
        p = QPainter(combined)
        p.drawImage(0, 0, top_img)
        p.drawImage(0, top_img.height(), bot_img)
        p.end()

        self.base_image = combined
        self.items = []
        self._selected_index = -1
        self.ocr_data = None
        self.ocr_selected_words.clear()
        self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self._cut_strip_rect = QRectF()
        self._update_canvas_size()
        self._emit_stamps()
        self.state_changed.emit()
        self.update()

    def set_crop_mode(self, mode: str):
        self.crop_mode = mode if mode in ("keep", "cut_strip") else "keep"
        self._cut_strip_rect = QRectF()
        if self.has_image():
            self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self.update()

    def set_tool(self, tool: str):
        self._commit_inline_editor()
        self._finish_item_edit(redraw=False)
        self.tool = tool
        if tool == "crop" and self.has_image():
            self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
            self._cut_strip_rect = QRectF()
        self._update_cursor()
        self.update()

    def commit_active_edits(self):
        """저장·복사·인쇄 직전에 작성 중인 글쓰기나 조정 상태를 깔끔하게 확정합니다."""
        self._commit_inline_editor()
        self._finish_item_edit(redraw=True)

    def _is_resizable_item(self, item) -> bool:
        if isinstance(item, ShapeItem):
            return item.shape_type != "redact"
        return isinstance(item, (SpotlightItem, MosaicItem, MeasureItem))

    def _is_line_like_item(self, item) -> bool:
        return isinstance(item, ShapeItem) and item.shape_type in ("line", "arrow")

    def _item_bounds_image(self, item) -> QRectF | None:
        if isinstance(item, (ShapeItem, SpotlightItem, MosaicItem, MeasureItem)):
            return QRectF(QPointF(*item.p1), QPointF(*item.p2)).normalized()
        if isinstance(item, TextNoteItem):
            return _text_note_rect(item)
        if isinstance(item, NumberStampItem):
            r = item.radius
            return QRectF(item.pos[0] - r, item.pos[1] - r, r * 2, r * 2)
        return None

    def _resize_handle_at(self, item, img_pt: QPointF) -> str | None:
        if not self._is_resizable_item(item):
            return None
        tol = 11.0 / max(0.25, self.zoom)
        if self._is_line_like_item(item):
            if math.hypot(img_pt.x() - item.p1[0], img_pt.y() - item.p1[1]) <= tol:
                return "p1"
            if math.hypot(img_pt.x() - item.p2[0], img_pt.y() - item.p2[1]) <= tol:
                return "p2"
            return None
        r = QRectF(QPointF(*item.p1), QPointF(*item.p2)).normalized()
        handles = {
            "tl": r.topLeft(), "tr": r.topRight(), "bl": r.bottomLeft(), "br": r.bottomRight(),
            "t": QPointF(r.center().x(), r.top()), "b": QPointF(r.center().x(), r.bottom()),
            "l": QPointF(r.left(), r.center().y()), "r": QPointF(r.right(), r.center().y()),
        }
        for name, hpt in handles.items():
            if math.hypot(img_pt.x() - hpt.x(), img_pt.y() - hpt.y()) <= tol:
                return name
        return None

    def _hit_selected_item_body(self, item, img_pt: QPointF) -> bool:
        """조정 중인(선택된) 개체는 속이 빈 사각형/원이라도 안쪽 아무 곳이나 잡아서 쉽게 이동할 수 있습니다."""
        if self._is_line_like_item(item):
            return _hit_test_item(item, img_pt, tolerance=12.0 / max(0.25, self.zoom))
        if isinstance(item, (ShapeItem, SpotlightItem, MosaicItem, MeasureItem)):
            r = QRectF(QPointF(*item.p1), QPointF(*item.p2)).normalized()
            pad = 10.0 / max(0.25, self.zoom)
            return r.adjusted(-pad, -pad, pad, pad).contains(img_pt)
        return _hit_test_item(item, img_pt, tolerance=10.0)

    def _finish_item_edit(self, redraw: bool = True):
        self._selected_index = -1
        self._moving_item = False
        self._resizing_handle = None
        self._drawing = False
        self._active_item = None
        if hasattr(self, "_item_done_btn") and self._item_done_btn is not None:
            self._item_done_btn.hide()
        if redraw:
            self.update()

    def _update_item_done_btn(self):
        if not hasattr(self, "_item_done_btn") or self._item_done_btn is None:
            return
        if (
            self._drawing
            or self._inline_editor is not None
            or not self.has_image()
            or not (0 <= self._selected_index < len(self.items))
        ):
            self._item_done_btn.hide()
            return
        item = self.items[self._selected_index]
        if not self._is_resizable_item(item):
            self._item_done_btn.hide()
            return
        bounds = self._item_bounds_image(item)
        if bounds is None:
            self._item_done_btn.hide()
            return
        tl = self._image_to_widget(bounds.topLeft())
        br = self._image_to_widget(bounds.bottomRight())
        self._item_done_btn.adjustSize()
        bw = self._item_done_btn.width()
        bh = self._item_done_btn.height()
        bx = int(round(br.x() - bw))
        bx = max(6, min(bx, max(6, self.width() - bw - 6)))
        by = int(round(tl.y() - bh - 10))
        if by < 6:
            by = int(round(br.y() + 10))
        by = max(6, min(by, max(6, self.height() - bh - 6)))
        self._item_done_btn.move(bx, by)
        self._item_done_btn.show()
        self._item_done_btn.raise_()

    def _update_cursor(self):
        if self.tool in ("pen", "highlighter", "shape", "crop", "spotlight", "mosaic", "measure", "eyedropper"):
            self.setCursor(Qt.CursorShape.CrossCursor)
        elif self.tool in ("eraser", "stamp"):
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        elif self.tool in ("ocr", "text"):
            self.setCursor(Qt.CursorShape.IBeamCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def toggle_ruler(self, visible: bool | None = None):
        self.ruler_visible = (not self.ruler_visible) if visible is None else visible
        if self.ruler_visible and self.has_image():
            self.ruler_center = QPointF(self.base_image.width() / 2.0, self.base_image.height() / 2.0)
        self.update()

    def set_zoom(self, zoom: float):
        self.zoom = max(0.25, min(4.0, zoom))
        self._update_canvas_size()
        self._update_item_done_btn()
        if self._inline_editor is not None:
            self._apply_inline_text_format()
        self.zoom_changed.emit(self.zoom)
        self.update()

    def fit_to_viewport(self, viewport_size: QSize):
        if not self.has_image():
            return
        pad = 48
        avail_w = max(100, viewport_size.width() - pad)
        avail_h = max(100, viewport_size.height() - pad)
        self.set_zoom(min(1.0, avail_w / self.base_image.width(), avail_h / self.base_image.height()))

    def _update_canvas_size(self):
        if not self.has_image():
            self.resize(600, 400)
            return
        margin = 60
        w = int(round(self.base_image.width() * self.zoom)) + margin * 2
        h = int(round(self.base_image.height() * self.zoom)) + margin * 2
        self.setMinimumSize(w, h)
        self.resize(w, h)

    def _image_origin(self) -> QPointF:
        if not self.has_image():
            return QPointF(0, 0)
        img_w = self.base_image.width() * self.zoom
        img_h = self.base_image.height() * self.zoom
        return QPointF(max(30.0, (self.width() - img_w) / 2.0), max(30.0, (self.height() - img_h) / 2.0))

    def _widget_to_image(self, pos: QPointF) -> QPointF:
        origin = self._image_origin()
        return QPointF((pos.x() - origin.x()) / self.zoom, (pos.y() - origin.y()) / self.zoom)

    def _image_to_widget(self, pt: QPointF) -> QPointF:
        origin = self._image_origin()
        return QPointF(origin.x() + pt.x() * self.zoom, origin.y() + pt.y() * self.zoom)

    def _start_inline_editor(self, img_pt: QPointF, edit_index: int = -1):
        self._commit_inline_editor()
        self._editing_note_index = edit_index
        self._editing_note_pos = QPointF(img_pt)

        if 0 <= edit_index < len(self.items) and isinstance(self.items[edit_index], TextNoteItem):
            item = self.items[edit_index]
            init_text = item.text
            fg = item.text_color
            fsize = item.font_size
            bold = bool(getattr(item, "bold", False))
            italic = bool(getattr(item, "italic", False))
            underline = bool(getattr(item, "underline", False))
            self._editing_note_pos = QPointF(*item.pos)
        else:
            init_text = ""
            fg = self.text_color
            fsize = self.text_font_size
            bold = self.text_bold
            italic = self.text_italic
            underline = self.text_underline

        ed = InlineTextEditor(self)
        ed.setPlainText(init_text)
        ed.setPlaceholderText("글자 입력...")

        bar = TextMiniToolbar(self, fsize, fg, bold, italic, underline)
        bar.format_changed.connect(self._apply_inline_text_format)
        bar.commit_clicked.connect(self._commit_inline_editor)

        self._finish_item_edit(redraw=False)
        self._inline_editor = ed
        self._text_mini_bar = bar

        self._apply_inline_text_format()

        wpt = self._image_to_widget(self._editing_note_pos)
        ex = max(8, int(wpt.x()))
        ey = max(48, int(wpt.y()))
        ed.setGeometry(ex, ey, max(200, int(220 * self.zoom)), max(44, int(52 * self.zoom)))
        ed.textChanged.connect(self._resize_inline_editor)
        ed.commit_requested.connect(self._commit_inline_editor)
        ed.cancel_requested.connect(self._cancel_inline_editor)

        bar.move(ex, max(4, ey - bar.height() - 8))
        bar.show()
        bar.raise_()
        ed.show()
        ed.raise_()
        ed.setFocus()
        if init_text:
            ed.selectAll()
        self._resize_inline_editor()

    def _apply_inline_text_format(self):
        if self._inline_editor is None or self._text_mini_bar is None:
            return
        fsize, fg, bold, italic, underline = self._text_mini_bar.get_values()
        self.text_font_size = fsize
        self.text_color = fg
        self.text_bold = bold
        self.text_italic = italic
        self.text_underline = underline

        font = QFont("Malgun Gothic", max(8, int(round(fsize * self.zoom))))
        font.setBold(bold)
        font.setItalic(italic)
        font.setUnderline(underline)
        self._inline_editor.setFont(font)

        weight_css = "bold" if bold else "normal"
        italic_css = "italic" if italic else "normal"
        deco_css = "underline" if underline else "none"
        self._inline_editor.setStyleSheet(
            f"""
            QPlainTextEdit {{
                background-color: rgba(255, 255, 255, 210);
                color: {fg};
                border: 1.5px solid #1F2328;
                border-radius: 0px;
                padding: 4px 6px;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: {max(8, int(round(fsize * self.zoom)))}pt;
                font-weight: {weight_css};
                font-style: {italic_css};
                text-decoration: {deco_css};
            }}
            """
        )
        self._resize_inline_editor()
        self._inline_editor.setFocus()

    def _resize_inline_editor(self):
        if self._inline_editor is None:
            return
        ed = self._inline_editor
        raw_txt = ed.toPlainText()
        sample_txt = raw_txt if raw_txt else "글자 입력..."
        fm = QFontMetricsF(ed.font())
        lines = sample_txt.split("\n")
        max_w = max(fm.horizontalAdvance(line) for line in lines)
        w = max(180, int(math.ceil(max_w)) + 44)
        h = max(46, int(math.ceil(fm.lineSpacing() * max(1, len(lines)))) + 24)
        ed.resize(w, h)
        if self._text_mini_bar is not None:
            self._text_mini_bar.adjustSize()
            bx = max(4, min(ed.x(), max(4, self.width() - self._text_mini_bar.width() - 4)))
            by = ed.y() - self._text_mini_bar.height() - 8
            if by < 4:
                by = ed.y() + ed.height() + 8
            self._text_mini_bar.move(bx, by)

    def _commit_inline_editor(self):
        if self._inline_editor is None:
            return
        ed = self._inline_editor
        bar = self._text_mini_bar
        self._inline_editor = None
        self._text_mini_bar = None

        if bar is not None:
            fsize, fg, bold, italic, underline = bar.get_values()
            self.text_font_size = fsize
            self.text_color = fg
            self.text_bold = bold
            self.text_italic = italic
            self.text_underline = underline
            bar.hide()
            bar.deleteLater()

        txt = ed.toPlainText().rstrip("\n")
        edit_idx = self._editing_note_index
        pos = self._editing_note_pos
        self._editing_note_index = -1
        ed.hide()
        ed.deleteLater()

        if not txt.strip():
            self.update()
            return

        if 0 <= edit_idx < len(self.items) and isinstance(self.items[edit_idx], TextNoteItem):
            self._push_undo()
            item = self.items[edit_idx]
            item.text = txt
            item.text_color = self.text_color
            item.font_size = self.text_font_size
            item.bold = self.text_bold
            item.italic = self.text_italic
            item.underline = self.text_underline
            item.style = "plain"
            self._selected_index = edit_idx
        else:
            self._push_undo()
            self.items.append(
                TextNoteItem(
                    text=txt,
                    pos=(pos.x(), pos.y()),
                    bg_color="#FFFFFF",
                    border_color="#1F2328",
                    text_color=self.text_color,
                    font_size=self.text_font_size,
                    style="plain",
                    is_callout=False,
                    bold=self.text_bold,
                    italic=self.text_italic,
                    underline=self.text_underline,
                )
            )
            self._selected_index = len(self.items) - 1
        self.update()

    def _cancel_inline_editor(self):
        if self._inline_editor is None:
            return
        ed = self._inline_editor
        bar = self._text_mini_bar
        self._inline_editor = None
        self._text_mini_bar = None
        self._editing_note_index = -1
        if bar is not None:
            bar.hide()
            bar.deleteLater()
        ed.hide()
        ed.deleteLater()
        self.update()

    def apply_crop(self) -> bool:
        if not self.has_image():
            return False
        self._commit_inline_editor()
        self._finish_item_edit(redraw=False)
        img_w = self.base_image.width()
        img_h = self.base_image.height()
        img_rect = QRectF(0, 0, img_w, img_h)

        if self.crop_mode == "cut_strip":
            cut = self._cut_strip_rect.normalized().intersected(img_rect).toAlignedRect()
            if cut.height() < 5:
                return False
            y1 = max(0, min(img_h, cut.top()))
            y2 = max(0, min(img_h, cut.bottom() + 1))
            new_h = y1 + (img_h - y2)
            if new_h < 5:
                return False
            self._push_undo()
            merged = self.render_final_image()
            result = QImage(img_w, new_h, QImage.Format.Format_ARGB32)
            result.fill(QColor("#FFFFFF"))
            p = QPainter(result)
            if y1 > 0:
                p.drawImage(0, 0, merged.copy(0, 0, img_w, y1))
            if img_h - y2 > 0:
                p.drawImage(0, y1, merged.copy(0, y2, img_w, img_h - y2))
            p.end()
            self.base_image = result
            self.items = []
            self._selected_index = -1
            self.ocr_data = None
            self.ocr_selected_words.clear()
            self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
            self._cut_strip_rect = QRectF()
            self._update_canvas_size()
            self._emit_stamps()
            self.state_changed.emit()
            self.update()
            return True

        crop = self._crop_rect.normalized().intersected(img_rect).toAlignedRect()
        if crop.width() < 5 or crop.height() < 5:
            return False
        self._push_undo()
        merged = self.render_final_image()
        self.base_image = merged.copy(crop)
        self.items = []
        self._selected_index = -1
        self.ocr_data = None
        self.ocr_selected_words.clear()
        self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self._cut_strip_rect = QRectF()
        self._update_canvas_size()
        self._emit_stamps()
        self.state_changed.emit()
        self.update()
        return True

    def cancel_crop(self):
        if self.has_image():
            self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self._cut_strip_rect = QRectF()
        self.set_tool("none")

    # --- OCR 관련 ---
    def set_ocr_data(self, data: dict):
        self.ocr_data = data
        self.ocr_selected_words.clear()
        self.update()

    def get_all_ocr_text(self) -> str:
        if not self.ocr_data:
            return ""
        return "\n".join(line.get("text", "") for line in self.ocr_data.get("lines", [])).strip()

    def get_selected_ocr_text(self) -> str:
        if not self.ocr_data or not self.ocr_selected_words:
            return ""
        lines_out = []
        for li, line in enumerate(self.ocr_data.get("lines", [])):
            words_out = [w.get("text", "") for wi, w in enumerate(line.get("words", [])) if (li, wi) in self.ocr_selected_words]
            if words_out:
                lines_out.append(" ".join(words_out))
        return "\n".join(lines_out)

    def redact_sensitive_info(self) -> int:
        if not self.ocr_data or not self.has_image():
            return 0
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        phone_re = re.compile(r"(01[016789]|02|0[3-9][0-9])[-.\s]?\d{3,4}[-.\s]?\d{4}")
        num_re = re.compile(r"\d{4,}[-.\s]?\d{4,}")

        boxes = []
        for line in self.ocr_data.get("lines", []):
            for w in line.get("words", []):
                txt = w.get("text", "")
                if email_re.search(txt) or phone_re.search(txt) or num_re.search(txt):
                    boxes.append((w["x"], w["y"], w["w"], w["h"]))
        if not boxes:
            return 0
        self._push_undo()
        for x, y, w, h in boxes:
            self.items.append(ShapeItem(shape_type="redact", p1=(x - 2, y - 2), p2=(x + w + 2, y + h + 2)))
        self.update()
        return len(boxes)

    def redact_selected_ocr_words(self) -> int:
        if not self.ocr_data or not self.ocr_selected_words:
            return 0
        self._push_undo()
        count = 0
        for li, line in enumerate(self.ocr_data.get("lines", [])):
            for wi, w in enumerate(line.get("words", [])):
                if (li, wi) in self.ocr_selected_words:
                    self.items.append(ShapeItem(shape_type="redact", p1=(w["x"] - 2, w["y"] - 2), p2=(w["x"] + w["w"] + 2, w["y"] + w["h"] + 2)))
                    count += 1
        self.ocr_selected_words.clear()
        self.update()
        return count

    # --- 스포트라이트 레이어 렌더링 ---
    def _paint_spotlights(self, painter: QPainter):
        spots = [it for it in self.items if isinstance(it, SpotlightItem)]
        if not spots or not self.has_image():
            return
        full_r = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        path = QPainterPath()
        path.addRect(full_r)
        for sp in spots:
            r = QRectF(QPointF(*sp.p1), QPointF(*sp.p2)).normalized()
            if r.width() > 2 and r.height() > 2:
                path.addRoundedRect(r, 6, 6)
        path.setFillRule(Qt.FillRule.OddEvenFill)
        painter.save()
        painter.fillPath(path, QColor(0, 0, 0, 145))
        painter.setPen(QPen(QColor("#FFB900"), 2.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for sp in spots:
            r = QRectF(QPointF(*sp.p1), QPointF(*sp.p2)).normalized()
            if r.width() > 2 and r.height() > 2:
                painter.drawRoundedRect(r, 6, 6)
        painter.restore()

    def render_final_image(self) -> QImage:
        if not self.has_image():
            return QImage()
        result = self.base_image.copy()
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        # 1. 모자이크 먼저 적용
        for item in self.items:
            if isinstance(item, MosaicItem):
                _draw_item(painter, item, base_image=self.base_image, selected=False)
        # 2. 스포트라이트 어두운 마스크 적용
        self._paint_spotlights(painter)
        # 3. 나머지 펜/도형/번호/말풍선/측정선 렌더링
        for item in self.items:
            if not isinstance(item, (MosaicItem, SpotlightItem)):
                _draw_item(painter, item, base_image=self.base_image, selected=False)
        painter.end()
        return result

    # --- 눈금자 헬퍼 ---
    def _point_in_ruler_local(self, img_pt: QPointF) -> QPointF:
        dx = img_pt.x() - self.ruler_center.x()
        dy = img_pt.y() - self.ruler_center.y()
        rad = math.radians(-self.ruler_angle)
        return QPointF(dx * math.cos(rad) - dy * math.sin(rad), dx * math.sin(rad) + dy * math.cos(rad))

    def _ruler_local_to_image(self, local_pt: QPointF) -> QPointF:
        rad = math.radians(self.ruler_angle)
        return QPointF(
            self.ruler_center.x() + local_pt.x() * math.cos(rad) - local_pt.y() * math.sin(rad),
            self.ruler_center.y() + local_pt.x() * math.sin(rad) + local_pt.y() * math.cos(rad),
        )

    def _is_inside_ruler(self, img_pt: QPointF) -> bool:
        if not self.ruler_visible:
            return False
        lp = self._point_in_ruler_local(img_pt)
        return abs(lp.x()) <= self.ruler_length / 2.0 and abs(lp.y()) <= self.ruler_thickness / 2.0

    def _snap_to_ruler_if_near(self, img_pt: QPointF, edge_sign: float | None = None) -> tuple[QPointF, float | None]:
        if not self.ruler_visible:
            return img_pt, None
        lp = self._point_in_ruler_local(img_pt)
        half_t = self.ruler_thickness / 2.0
        half_l = self.ruler_length / 2.0 + 30.0
        if edge_sign is not None:
            return self._ruler_local_to_image(QPointF(lp.x(), edge_sign * (half_t + 2.0))), edge_sign
        if abs(lp.x()) <= half_l:
            if abs(lp.y() - half_t) <= 18.0:
                return self._ruler_local_to_image(QPointF(lp.x(), half_t + 2.0)), 1.0
            if abs(lp.y() + half_t) <= 18.0:
                return self._ruler_local_to_image(QPointF(lp.x(), -(half_t + 2.0))), -1.0
        return img_pt, None

    def _crop_handle_at(self, img_pt: QPointF) -> str | None:
        r = self._crop_rect.normalized()
        tol = 12.0 / self.zoom
        handles = {
            "tl": r.topLeft(), "tr": r.topRight(), "bl": r.bottomLeft(), "br": r.bottomRight(),
            "t": QPointF(r.center().x(), r.top()), "b": QPointF(r.center().x(), r.bottom()),
            "l": QPointF(r.left(), r.center().y()), "r": QPointF(r.right(), r.center().y()),
        }
        for name, hpt in handles.items():
            if math.hypot(img_pt.x() - hpt.x(), img_pt.y() - hpt.y()) <= tol:
                return name
        if r.contains(img_pt):
            return "move"
        return None

    # --- 이벤트 핸들러 ---
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            if 0 <= self._selected_index < len(self.items):
                self._push_undo()
                self.items.pop(self._selected_index)
                self._finish_item_edit(redraw=False)
                self._emit_stamps()
                self.update()
                return
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.tool == "crop":
                self.apply_crop()
                return
            if 0 <= self._selected_index < len(self.items):
                self._finish_item_edit()
                return
        elif event.key() == Qt.Key.Key_Escape:
            if self.tool == "crop":
                self.cancel_crop()
                return
            if 0 <= self._selected_index < len(self.items):
                self._finish_item_edit()
                return
        super().keyPressEvent(event)

    def wheelEvent(self, event):
        if self.ruler_visible and self.has_image():
            img_pt = self._widget_to_image(event.position())
            if self._is_inside_ruler(img_pt):
                step = 15.0 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else 3.0
                delta = 1 if event.angleDelta().y() > 0 else -1
                self.ruler_angle = (self.ruler_angle + delta * step) % 360
                self.update()
                event.accept()
                return
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
            self.set_zoom(self.zoom * factor)
            event.accept()
            return
        super().wheelEvent(event)

    def mouseDoubleClickEvent(self, event):
        if not self.has_image() or event.button() != Qt.MouseButton.LeftButton:
            return
        img_pt = self._widget_to_image(event.position())
        for idx in range(len(self.items) - 1, -1, -1):
            item = self.items[idx]
            if isinstance(item, TextNoteItem) and _hit_test_item(item, img_pt):
                self._start_inline_editor(img_pt, edit_index=idx)
                return
        super().mouseDoubleClickEvent(event)

    def mousePressEvent(self, event):
        if not self.has_image() or event.button() != Qt.MouseButton.LeftButton:
            return
        if self._inline_editor is not None:
            self._commit_inline_editor()
            return
        img_pt = self._widget_to_image(event.position())

        if self.ruler_visible and self._is_inside_ruler(img_pt):
            self._dragging_ruler = True
            self._ruler_drag_offset = img_pt - self.ruler_center
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        if self.tool == "none":
            # 이미 선택된 조정 가능 개체가 있으면: 손잡이 크기 조절 / 안쪽 이동 / 바깥 클릭 시 확정
            if 0 <= self._selected_index < len(self.items):
                sel_item = self.items[self._selected_index]
                if self._is_resizable_item(sel_item):
                    handle = self._resize_handle_at(sel_item, img_pt)
                    if handle:
                        self._resizing_handle = handle
                        self._resize_drag_start = img_pt
                        self._resize_orig_p1 = sel_item.p1
                        self._resize_orig_p2 = sel_item.p2
                        self._push_undo()
                        self._item_done_btn.hide()
                        return
                    if self._hit_selected_item_body(sel_item, img_pt):
                        self._moving_item = True
                        self._move_last_pt = img_pt
                        self._push_undo()
                        self._item_done_btn.hide()
                        return
            # 도구 미지정 상태: 기존 개체 클릭 선택 및 이동/크기 조절 허용 (실수로 펜 선 그려짐 방지!)
            for idx in range(len(self.items) - 1, -1, -1):
                it = self.items[idx]
                if isinstance(it, (ShapeItem, SpotlightItem, MosaicItem, MeasureItem, NumberStampItem, TextNoteItem)) and _hit_test_item(it, img_pt):
                    self._selected_index = idx
                    self._moving_item = True
                    self._move_last_pt = img_pt
                    self._push_undo()
                    self._item_done_btn.hide()
                    self.update()
                    return
            self._finish_item_edit()
            return

        if self.tool == "eyedropper":
            px = int(max(0, min(self.base_image.width() - 1, round(img_pt.x()))))
            py = int(max(0, min(self.base_image.height() - 1, round(img_pt.y()))))
            hex_col = self.base_image.pixelColor(px, py).name().upper()
            self.color_picked.emit(hex_col)
            return

        if self.tool == "crop":
            if self.crop_mode == "cut_strip":
                y = max(0.0, min(float(self.base_image.height()), img_pt.y()))
                self._crop_handle = "cut_strip"
                self._crop_drag_start = QPointF(0.0, y)
                self._cut_strip_rect = QRectF(0.0, y, float(self.base_image.width()), 0.0)
                self.update()
                return
            self._crop_handle = self._crop_handle_at(img_pt)
            self._crop_drag_start = img_pt
            self._crop_orig_rect = QRectF(self._crop_rect)
            return

        if self.tool == "ocr":
            self._ocr_drag_start = img_pt
            self._ocr_drag_rect = QRectF(img_pt, img_pt)
            self.ocr_selected_words.clear()
            self._update_ocr_selection_from_rect(self._ocr_drag_rect)
            self.update()
            return

        if self.tool == "eraser":
            self._drawing = True
            self._erase_at(img_pt)
            return

        if self.tool == "stamp":
            # 기존 번호 클릭 시 이동
            for idx in range(len(self.items) - 1, -1, -1):
                if isinstance(self.items[idx], NumberStampItem) and _hit_test_item(self.items[idx], img_pt):
                    self._selected_index = idx
                    self._moving_item = True
                    self._move_last_pt = img_pt
                    self._push_undo()
                    self.update()
                    return
            self._push_undo()
            num = self.next_stamp_number()
            self.items.append(NumberStampItem(number=num, pos=(img_pt.x(), img_pt.y()), color=self.stamp_color))
            self._selected_index = len(self.items) - 1
            self._emit_stamps()
            self.update()
            return

        if self.tool == "text":
            if self._inline_editor is not None:
                self._commit_inline_editor()
                return
            # 기존 메모 클릭 시 이동
            for idx in range(len(self.items) - 1, -1, -1):
                if isinstance(self.items[idx], TextNoteItem) and _hit_test_item(self.items[idx], img_pt):
                    self._selected_index = idx
                    self._moving_item = True
                    self._move_last_pt = img_pt
                    self._push_undo()
                    self.update()
                    return
            # 빈 공간 클릭 시 화면 그 자리에서 바로 글 입력!
            self._start_inline_editor(img_pt, edit_index=-1)
            return

        if self.tool in ("shape", "spotlight", "mosaic", "measure"):
            # 1) 현재 조정 중인 개체가 있으면: 손잡이=크기 조절, 안쪽=이동, 바깥 클릭=새 개체 생성 없이 깔끔하게 확정!
            if 0 <= self._selected_index < len(self.items):
                sel_item = self.items[self._selected_index]
                if self._is_resizable_item(sel_item):
                    handle = self._resize_handle_at(sel_item, img_pt)
                    if handle:
                        self._resizing_handle = handle
                        self._resize_drag_start = img_pt
                        self._resize_orig_p1 = sel_item.p1
                        self._resize_orig_p2 = sel_item.p2
                        self._push_undo()
                        self._item_done_btn.hide()
                        self.update()
                        return
                    if self._hit_selected_item_body(sel_item, img_pt):
                        self._moving_item = True
                        self._move_last_pt = img_pt
                        self._push_undo()
                        self._item_done_btn.hide()
                        self.update()
                        return
                # 바깥을 클릭했으므로 실수로 새 도형을 만들지 않고 현재 개체만 확정
                self._finish_item_edit()
                return

            # 2) 확정 상태일 때: 기존 개체를 다시 클릭하면 조정 모드로 진입
            for idx in range(len(self.items) - 1, -1, -1):
                it = self.items[idx]
                if self._is_resizable_item(it) and _hit_test_item(it, img_pt):
                    self._selected_index = idx
                    self._moving_item = True
                    self._move_last_pt = img_pt
                    self._push_undo()
                    self._item_done_btn.hide()
                    self.update()
                    return

            # 3) 빈 공간 드래그: 새 개체 생성
            self._push_undo()
            if self.tool == "spotlight":
                item = SpotlightItem(p1=(img_pt.x(), img_pt.y()), p2=(img_pt.x(), img_pt.y()))
            elif self.tool == "mosaic":
                item = MosaicItem(p1=(img_pt.x(), img_pt.y()), p2=(img_pt.x(), img_pt.y()))
            elif self.tool == "measure":
                item = MeasureItem(p1=(img_pt.x(), img_pt.y()), p2=(img_pt.x(), img_pt.y()))
            else:
                item = ShapeItem(
                    shape_type=self.shape_type,
                    p1=(img_pt.x(), img_pt.y()),
                    p2=(img_pt.x(), img_pt.y()),
                    stroke_color=self.shape_stroke_color,
                    fill_color=self.shape_fill_color,
                    width=self.shape_width,
                )
            self.items.append(item)
            self._active_item = item
            self._selected_index = len(self.items) - 1
            self._drawing = True
            self._item_done_btn.hide()
            self.update()
            return

        if self.tool in ("pen", "highlighter"):
            self._push_undo()
            snapped_pt, edge = self._snap_to_ruler_if_near(img_pt)
            self._snapped_to_ruler_edge = edge
            item = StrokeItem(
                kind=self.tool,
                points=[(snapped_pt.x(), snapped_pt.y())],
                color=self.pen_color if self.tool == "pen" else self.highlighter_color,
                width=self.pen_width if self.tool == "pen" else self.highlighter_width,
                opacity=1.0 if self.tool == "pen" else 0.42,
            )
            self.items.append(item)
            self._active_item = item
            self._drawing = True
            self.update()
            return

    def mouseMoveEvent(self, event):
        if not self.has_image():
            return
        img_pt = self._widget_to_image(event.position())

        if self._dragging_ruler:
            self.ruler_center = img_pt - self._ruler_drag_offset
            self.update()
            return

        if self.tool == "crop" and self._crop_handle:
            if self._crop_handle == "cut_strip":
                y1 = self._crop_drag_start.y()
                y2 = max(0.0, min(float(self.base_image.height()), img_pt.y()))
                self._cut_strip_rect = QRectF(0.0, min(y1, y2), float(self.base_image.width()), abs(y2 - y1))
                self.update()
                return
            self._update_crop_rect(img_pt)
            self.update()
            return

        if self.tool == "ocr" and self._ocr_drag_rect is not None:
            self._ocr_drag_rect = QRectF(self._ocr_drag_start, img_pt).normalized()
            self._update_ocr_selection_from_rect(self._ocr_drag_rect)
            self.update()
            return

        if self.tool == "eraser" and self._drawing:
            self._erase_at(img_pt)
            return

        if self._resizing_handle and 0 <= self._selected_index < len(self.items):
            item = self.items[self._selected_index]
            self._apply_item_resize(item, img_pt)
            self.update()
            return

        if self._moving_item and 0 <= self._selected_index < len(self.items):
            item = self.items[self._selected_index]
            dx = img_pt.x() - self._move_last_pt.x()
            dy = img_pt.y() - self._move_last_pt.y()
            if isinstance(item, (NumberStampItem, TextNoteItem)):
                item.pos = (item.pos[0] + dx, item.pos[1] + dy)
            elif hasattr(item, "p1") and hasattr(item, "p2"):
                item.p1 = (item.p1[0] + dx, item.p1[1] + dy)
                item.p2 = (item.p2[0] + dx, item.p2[1] + dy)
            self._move_last_pt = img_pt
            self.update()
            return

        if self._drawing and self._active_item is not None:
            if isinstance(self._active_item, StrokeItem):
                snapped_pt, _ = self._snap_to_ruler_if_near(img_pt, self._snapped_to_ruler_edge)
                self._active_item.points.append((snapped_pt.x(), snapped_pt.y()))
            elif hasattr(self._active_item, "p2"):
                self._active_item.p2 = (img_pt.x(), img_pt.y())
            self.update()
            return

        if self.ruler_visible and self._is_inside_ruler(img_pt):
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        elif 0 <= self._selected_index < len(self.items) and self._is_resizable_item(self.items[self._selected_index]):
            sel_item = self.items[self._selected_index]
            handle = self._resize_handle_at(sel_item, img_pt)
            if handle in ("tl", "br"):
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif handle in ("tr", "bl"):
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif handle in ("t", "b"):
                self.setCursor(Qt.CursorShape.SizeVerCursor)
            elif handle in ("l", "r"):
                self.setCursor(Qt.CursorShape.SizeHorCursor)
            elif handle in ("p1", "p2"):
                self.setCursor(Qt.CursorShape.CrossCursor)
            elif self._hit_selected_item_body(sel_item, img_pt):
                self.setCursor(Qt.CursorShape.SizeAllCursor)
            else:
                self._update_cursor()
        else:
            self._update_cursor()

    def _apply_item_resize(self, item, img_pt: QPointF):
        h = self._resizing_handle
        if not h or not hasattr(item, "p1") or not hasattr(item, "p2"):
            return
        if h == "p1":
            item.p1 = (img_pt.x(), img_pt.y())
            return
        if h == "p2":
            item.p2 = (img_pt.x(), img_pt.y())
            return
        r = QRectF(QPointF(*self._resize_orig_p1), QPointF(*self._resize_orig_p2)).normalized()
        dx = img_pt.x() - self._resize_drag_start.x()
        dy = img_pt.y() - self._resize_drag_start.y()
        if "l" in h:
            r.setLeft(min(r.right() - 6.0, r.left() + dx))
        if "r" in h:
            r.setRight(max(r.left() + 6.0, r.right() + dx))
        if "t" in h:
            r.setTop(min(r.bottom() - 6.0, r.top() + dy))
        if "b" in h:
            r.setBottom(max(r.top() + 6.0, r.bottom() + dy))
        item.p1 = (r.left(), r.top())
        item.p2 = (r.right(), r.bottom())

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        if self._dragging_ruler:
            self._dragging_ruler = False
            self._update_cursor()
            return
        if self.tool == "crop":
            self._crop_handle = None
            return
        if self.tool == "ocr" and self._ocr_drag_rect is not None:
            self._ocr_drag_rect = None
            self.ocr_selection_changed.emit(self.get_selected_ocr_text())
            self.update()
            return

        # 방금 그리던 영역/도형이 실수 클릭(3px 미만)이면 자동 취소해 찌꺼기 도형 방지
        if self._drawing and self._active_item is not None and self._is_resizable_item(self._active_item):
            dist = math.hypot(
                self._active_item.p2[0] - self._active_item.p1[0],
                self._active_item.p2[1] - self._active_item.p1[1],
            )
            if dist < 3.0 and self._active_item in self.items:
                self.items.remove(self._active_item)
                if self.undo_stack:
                    self.undo_stack.pop()
                self._selected_index = -1

        self._drawing = False
        self._active_item = None
        self._moving_item = False
        self._resizing_handle = None
        self._snapped_to_ruler_edge = None
        self._update_item_done_btn()
        self.update()

    def _erase_at(self, img_pt: QPointF):
        for idx in range(len(self.items) - 1, -1, -1):
            if _hit_test_item(self.items[idx], img_pt, tolerance=12.0):
                self._push_undo()
                self.items.pop(idx)
                self._selected_index = -1
                self._emit_stamps()
                self.update()
                return

    def _update_crop_rect(self, img_pt: QPointF):
        img_w = float(self.base_image.width())
        img_h = float(self.base_image.height())
        r = QRectF(self._crop_orig_rect)
        dx = img_pt.x() - self._crop_drag_start.x()
        dy = img_pt.y() - self._crop_drag_start.y()
        h = self._crop_handle

        if h == "move":
            r.translate(dx, dy)
            if r.left() < 0:
                r.moveLeft(0)
            if r.top() < 0:
                r.moveTop(0)
            if r.right() > img_w:
                r.moveRight(img_w)
            if r.bottom() > img_h:
                r.moveBottom(img_h)
        else:
            if "l" in h:
                r.setLeft(max(0.0, min(r.right() - 15, r.left() + dx)))
            if "r" in h:
                r.setRight(min(img_w, max(r.left() + 15, r.right() + dx)))
            if "t" in h:
                r.setTop(max(0.0, min(r.bottom() - 15, r.top() + dy)))
            if "b" in h:
                r.setBottom(min(img_h, max(r.top() + 15, r.bottom() + dy)))
        self._crop_rect = r

    def _update_ocr_selection_from_rect(self, sel_rect: QRectF):
        if not self.ocr_data:
            return
        self.ocr_selected_words.clear()
        click_mode = sel_rect.width() < 4 and sel_rect.height() < 4
        for li, line in enumerate(self.ocr_data.get("lines", [])):
            for wi, w in enumerate(line.get("words", [])):
                wrect = QRectF(w["x"], w["y"], w["w"], w["h"])
                if (click_mode and wrect.contains(sel_rect.topLeft())) or (not click_mode and wrect.intersects(sel_rect)):
                    self.ocr_selected_words.add((li, wi))

    # --- 그리기 ---
    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(self.canvas_bg_color))

        if not self.has_image():
            painter.end()
            return

        origin = self._image_origin()
        img_w = self.base_image.width() * self.zoom
        img_h = self.base_image.height() * self.zoom
        target_rect = QRectF(origin.x(), origin.y(), img_w, img_h)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 22))
        painter.drawRect(target_rect.adjusted(3, 4, 4, 5))
        painter.fillRect(target_rect, QColor("#FFFFFF"))

        painter.save()
        painter.translate(origin)
        painter.scale(self.zoom, self.zoom)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.drawImage(0, 0, self.base_image)

        # 1. 모자이크 레이어
        for idx, item in enumerate(self.items):
            if isinstance(item, MosaicItem):
                _draw_item(painter, item, base_image=self.base_image, selected=(idx == self._selected_index))

        # 2. 스포트라이트 어두운 마스크
        self._paint_spotlights(painter)

        # 3. 펜, 도형, 번호, 말풍선, 측정선
        for idx, item in enumerate(self.items):
            if not isinstance(item, (MosaicItem, SpotlightItem)):
                _draw_item(painter, item, base_image=self.base_image, selected=(idx == self._selected_index))

        # 4. 조정 중인(선택된) 도형·스포트라이트·모자이크·측정선 크기 조절 손잡이 (화면 표시 전용, 저장 이미지엔 미포함)
        if not self._drawing and 0 <= self._selected_index < len(self.items):
            sel_item = self.items[self._selected_index]
            if self._is_resizable_item(sel_item):
                self._paint_resize_handles(painter, sel_item)

        # OCR 오버레이
        if self.tool == "ocr" and self.ocr_data:
            for li, line in enumerate(self.ocr_data.get("lines", [])):
                for wi, w in enumerate(line.get("words", [])):
                    wrect = QRectF(w["x"], w["y"], w["w"], w["h"])
                    if (li, wi) in self.ocr_selected_words:
                        painter.fillRect(wrect, QColor(0, 120, 212, 110))
                        painter.setPen(QPen(QColor("#0078D4"), 1.5 / self.zoom))
                        painter.drawRect(wrect)
                    else:
                        painter.fillRect(wrect, QColor(0, 120, 212, 35))
                        painter.setPen(QPen(QColor(0, 120, 212, 110), 1.0 / self.zoom))
                        painter.drawRect(wrect)
            if self._ocr_drag_rect:
                painter.fillRect(self._ocr_drag_rect, QColor(0, 120, 212, 50))
                painter.setPen(QPen(QColor("#0078D4"), 1.5 / self.zoom))
                painter.drawRect(self._ocr_drag_rect)

        # 자르기(Crop) / 불필요 구간 삭제(cut_strip) 오버레이
        if self.tool == "crop":
            full_r = QRectF(0, 0, self.base_image.width(), self.base_image.height())
            if self.crop_mode == "cut_strip":
                cut_r = self._cut_strip_rect.normalized()
                if cut_r.height() >= 2:
                    painter.fillRect(cut_r, QColor(232, 17, 35, 95))
                    painter.setPen(QPen(QColor("#E81123"), 2.0 / self.zoom, Qt.PenStyle.DashLine))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawRect(cut_r)
                    painter.setPen(QColor("#FFFFFF"))
                    painter.setFont(QFont("Malgun Gothic", max(9, int(round(12 / self.zoom))), QFont.Weight.Bold))
                    painter.drawText(
                        cut_r,
                        Qt.AlignmentFlag.AlignCenter,
                        f"🗑 삭제할 구간 ({int(round(cut_r.height()))}px) — 상단 [삭제 적용] 클릭 또는 Enter",
                    )
            else:
                crop_r = self._crop_rect.normalized()
                mask = QPainterPath()
                mask.addRect(full_r)
                mask.addRect(crop_r)
                mask.setFillRule(Qt.FillRule.OddEvenFill)
                painter.fillPath(mask, QColor(0, 0, 0, 130))

                painter.setPen(QPen(QColor("#FFFFFF"), 2.0 / self.zoom))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawRect(crop_r)

                hs = 9.0 / self.zoom
                painter.setBrush(QColor("#0078D4"))
                painter.setPen(QPen(QColor("#FFFFFF"), 1.5 / self.zoom))
                pts = [
                    crop_r.topLeft(), crop_r.topRight(), crop_r.bottomLeft(), crop_r.bottomRight(),
                    QPointF(crop_r.center().x(), crop_r.top()), QPointF(crop_r.center().x(), crop_r.bottom()),
                    QPointF(crop_r.left(), crop_r.center().y()), QPointF(crop_r.right(), crop_r.center().y()),
                ]
                for pt in pts:
                    painter.drawRect(QRectF(pt.x() - hs / 2, pt.y() - hs / 2, hs, hs))

        if self.ruler_visible:
            self._paint_ruler(painter)

        painter.restore()
        painter.setPen(QPen(QColor("#D0D0D0"), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(target_rect)
        painter.end()

    def _paint_resize_handles(self, painter: QPainter, item):
        painter.save()
        hs = 8.0 / max(0.25, self.zoom)
        if self._is_line_like_item(item):
            p1 = QPointF(*item.p1)
            p2 = QPointF(*item.p2)
            painter.setPen(QPen(QColor("#0078D4"), 1.8 / max(0.25, self.zoom)))
            painter.setBrush(QColor("#FFFFFF"))
            painter.drawEllipse(p1, hs * 0.65, hs * 0.65)
            painter.drawEllipse(p2, hs * 0.65, hs * 0.65)
        else:
            r = QRectF(QPointF(*item.p1), QPointF(*item.p2)).normalized()
            painter.setPen(QPen(QColor("#0078D4"), 1.6 / max(0.25, self.zoom), Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(r)
            painter.setPen(QPen(QColor("#0078D4"), 1.6 / max(0.25, self.zoom)))
            painter.setBrush(QColor("#FFFFFF"))
            pts = [
                r.topLeft(), r.topRight(), r.bottomLeft(), r.bottomRight(),
                QPointF(r.center().x(), r.top()), QPointF(r.center().x(), r.bottom()),
                QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y()),
            ]
            for pt in pts:
                painter.drawRect(QRectF(pt.x() - hs / 2, pt.y() - hs / 2, hs, hs))
        painter.restore()

    def _paint_ruler(self, painter: QPainter):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.translate(self.ruler_center)
        painter.rotate(self.ruler_angle)

        half_l = self.ruler_length / 2.0
        half_t = self.ruler_thickness / 2.0
        ruler_rect = QRectF(-half_l, -half_t, self.ruler_length, self.ruler_thickness)

        painter.setBrush(QColor(245, 245, 245, 220))
        painter.setPen(QPen(QColor(80, 80, 80, 200), 1.5))
        painter.drawRoundedRect(ruler_rect, 4, 4)

        painter.setPen(QPen(QColor(60, 60, 60, 200), 1.0))
        x = -half_l + 10
        idx = 0
        while x <= half_l - 10:
            tick_h = 14 if idx % 5 == 0 else 7
            painter.drawLine(QPointF(x, -half_t), QPointF(x, -half_t + tick_h))
            painter.drawLine(QPointF(x, half_t), QPointF(x, half_t - tick_h))
            x += 10
            idx += 1

        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.setPen(QColor("#222222"))
        angle_display = int(round(self.ruler_angle)) % 360
        painter.drawText(ruler_rect, Qt.AlignmentFlag.AlignCenter, f"{angle_display}°  (드래그: 이동 / 휠: 회전)")
        painter.restore()
