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
from PySide6.QtWidgets import QPlainTextEdit, QWidget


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
    text_color: str = "#111111"
    font_size: int = 13
    style: str = "rounded"  # "rect" | "rounded" | "callout" | "plain"
    is_callout: bool = False  # 하위 호환용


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


def _text_note_rect(item: TextNoteItem) -> QRectF:
    font = QFont("Malgun Gothic", item.font_size, QFont.Weight.Bold)
    fm = QFontMetricsF(font)
    lines = item.text.split("\n") or [""]
    max_w = max(fm.horizontalAdvance(line) for line in lines)
    total_h = fm.height() * len(lines)
    pad_x, pad_y = 12.0, 8.0
    return QRectF(item.pos[0], item.pos[1], max(50.0, max_w + pad_x * 2), total_h + pad_y * 2)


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
        painter.setFont(QFont("Malgun Gothic", item.font_size, QFont.Weight.Bold))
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


class InlineTextEditor(QPlainTextEdit):
    """캔버스 위에서 바로 글을 입력하는 인라인 편집기 (Enter: 확정, Shift+Enter: 줄바꿈, ESC: 취소)"""

    commit_requested = Signal()
    cancel_requested = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                super().keyPressEvent(event)
            else:
                self.commit_requested.emit()
            return
        if event.key() == Qt.Key.Key_Escape:
            self.cancel_requested.emit()
            return
        super().keyPressEvent(event)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.commit_requested.emit()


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

        # 도구 상태
        self.tool: str = "pen"  # select, pen, highlighter, eraser, shape, crop, ocr, stamp, text, spotlight, mosaic, eyedropper, measure
        self.shape_type: str = "rect"
        self.pen_color: str = "#E81123"
        self.pen_width: float = 4.0
        self.highlighter_color: str = "#FFF100"
        self.highlighter_width: float = 18.0
        self.shape_stroke_color: str = "#E81123"
        self.shape_fill_color: str = "none"
        self.shape_width: float = 3.0
        self.stamp_color: str = "#E81123"
        self.text_style: str = "rounded"  # "rect" | "rounded" | "callout" | "plain"
        self.text_bg_color: str = "#FFFFFF"
        self.text_border_color: str = "#0078D4"
        self.text_color: str = "#111111"
        self.text_font_size: int = 13

        self._inline_editor: InlineTextEditor | None = None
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

        # 자르기(Crop) 상태
        self._crop_rect = QRectF()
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
        if not self.items:
            return
        self._push_undo()
        self.items.clear()
        self._selected_index = -1
        self._emit_stamps()
        self.update()

    def set_tool(self, tool: str):
        self._commit_inline_editor()
        self.tool = tool
        if tool not in ("shape", "select", "stamp", "text"):
            self._selected_index = -1
        if tool == "crop" and self.has_image():
            self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self._update_cursor()
        self.update()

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
            style = item.style
            bg = item.bg_color
            border = item.border_color
            fg = item.text_color
            fsize = item.font_size
            self._editing_note_pos = QPointF(*item.pos)
        else:
            init_text = ""
            style = self.text_style
            bg = self.text_bg_color
            border = self.text_border_color
            fg = self.text_color
            fsize = self.text_font_size

        ed = InlineTextEditor(self)
        ed.setPlainText(init_text)
        ed.setPlaceholderText("글 입력 (Enter: 확정, Shift+Enter: 줄바꿈)")
        radius = "0px" if style == "rect" else ("8px" if style in ("rounded", "callout") else "4px")
        bg_css = "rgba(255,255,255,220)" if style == "plain" else bg
        border_css = f"2px dashed {border}" if style == "plain" else f"2px solid {border}"
        ed.setStyleSheet(
            f"""
            QPlainTextEdit {{
                background-color: {bg_css};
                color: {fg};
                border: {border_css};
                border-radius: {radius};
                padding: 4px 8px;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: {max(10, int(round(fsize * self.zoom)))}pt;
                font-weight: bold;
            }}
            """
        )
        wpt = self._image_to_widget(self._editing_note_pos)
        ed.setGeometry(int(wpt.x()), int(wpt.y()), max(210, int(220 * self.zoom)), max(44, int(48 * self.zoom)))
        ed.textChanged.connect(self._resize_inline_editor)
        ed.commit_requested.connect(self._commit_inline_editor)
        ed.cancel_requested.connect(self._cancel_inline_editor)
        ed.show()
        ed.setFocus()
        ed.selectAll()
        self._inline_editor = ed
        self._resize_inline_editor()

    def _resize_inline_editor(self):
        if self._inline_editor is None:
            return
        ed = self._inline_editor
        txt = ed.toPlainText() or "글 입력 (Enter: 확정)"
        fm = QFontMetricsF(ed.font())
        lines = txt.split("\n")
        max_w = max(fm.horizontalAdvance(line) for line in lines)
        w = max(180, int(max_w) + 38)
        h = max(42, int(fm.height() * len(lines)) + 24)
        ed.resize(w, h)

    def _commit_inline_editor(self):
        if self._inline_editor is None:
            return
        ed = self._inline_editor
        self._inline_editor = None
        txt = ed.toPlainText().strip()
        edit_idx = self._editing_note_index
        pos = self._editing_note_pos
        self._editing_note_index = -1
        ed.hide()
        ed.deleteLater()

        if not txt:
            self.update()
            return

        if 0 <= edit_idx < len(self.items) and isinstance(self.items[edit_idx], TextNoteItem):
            self._push_undo()
            self.items[edit_idx].text = txt
            self._selected_index = edit_idx
        else:
            self._push_undo()
            self.items.append(
                TextNoteItem(
                    text=txt,
                    pos=(pos.x(), pos.y()),
                    bg_color=self.text_bg_color,
                    border_color=self.text_border_color,
                    text_color=self.text_color,
                    font_size=self.text_font_size,
                    style=self.text_style,
                    is_callout=(self.text_style == "callout"),
                )
            )
            self._selected_index = len(self.items) - 1
        self.update()

    def _cancel_inline_editor(self):
        if self._inline_editor is None:
            return
        ed = self._inline_editor
        self._inline_editor = None
        self._editing_note_index = -1
        ed.hide()
        ed.deleteLater()
        self.update()

    def apply_crop(self) -> bool:
        if not self.has_image():
            return False
        img_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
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
        self._update_canvas_size()
        self._emit_stamps()
        self.state_changed.emit()
        self.update()
        return True

    def cancel_crop(self):
        if self.has_image():
            self._crop_rect = QRectF(0, 0, self.base_image.width(), self.base_image.height())
        self.set_tool("pen")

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
                self._selected_index = -1
                self._emit_stamps()
                self.update()
                return
        elif event.key() == Qt.Key.Key_Return and self.tool == "crop":
            self.apply_crop()
            return
        elif event.key() == Qt.Key.Key_Escape and self.tool == "crop":
            self.cancel_crop()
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
        img_pt = self._widget_to_image(event.position())

        if self.ruler_visible and self._is_inside_ruler(img_pt):
            self._dragging_ruler = True
            self._ruler_drag_offset = img_pt - self.ruler_center
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        if self.tool == "eyedropper":
            px = int(max(0, min(self.base_image.width() - 1, round(img_pt.x()))))
            py = int(max(0, min(self.base_image.height() - 1, round(img_pt.y()))))
            hex_col = self.base_image.pixelColor(px, py).name().upper()
            self.color_picked.emit(hex_col)
            return

        if self.tool == "crop":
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

        if self.tool in ("spotlight", "mosaic", "measure"):
            self._push_undo()
            if self.tool == "spotlight":
                item = SpotlightItem(p1=(img_pt.x(), img_pt.y()), p2=(img_pt.x(), img_pt.y()))
            elif self.tool == "mosaic":
                item = MosaicItem(p1=(img_pt.x(), img_pt.y()), p2=(img_pt.x(), img_pt.y()))
            else:
                item = MeasureItem(p1=(img_pt.x(), img_pt.y()), p2=(img_pt.x(), img_pt.y()))
            self.items.append(item)
            self._active_item = item
            self._selected_index = len(self.items) - 1
            self._drawing = True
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

        if self.tool == "shape":
            for idx in range(len(self.items) - 1, -1, -1):
                if isinstance(self.items[idx], (ShapeItem, NumberStampItem, TextNoteItem)) and _hit_test_item(self.items[idx], img_pt):
                    self._selected_index = idx
                    self._moving_item = True
                    self._move_last_pt = img_pt
                    self._push_undo()
                    self.update()
                    return
            self._selected_index = -1
            self._push_undo()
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
        else:
            self._update_cursor()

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

        self._drawing = False
        self._active_item = None
        self._moving_item = False
        self._snapped_to_ruler_edge = None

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

        # 자르기(Crop) 오버레이
        if self.tool == "crop":
            full_r = QRectF(0, 0, self.base_image.width(), self.base_image.height())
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
