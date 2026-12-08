import ctypes
import time
import mss
from PIL import Image
from PySide6.QtCore import Qt, QRect, QThread, Signal
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QWidget


user32 = ctypes.windll.user32
MOUSEEVENTF_WHEEL = 0x0800
VK_SPACE = 0x20
VK_ESCAPE = 0x1B


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def _get_cursor_pos() -> tuple[int, int]:
    pt = _POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


def _pil_to_qimage(pil_img: Image.Image) -> QImage:
    rgb = pil_img.convert("RGBA")
    data = rgb.tobytes("raw", "RGBA")
    qimg = QImage(data, rgb.width, rgb.height, QImage.Format.Format_RGBA8888)
    return qimg.copy()


def _images_almost_equal(img1: Image.Image, img2: Image.Image) -> bool:
    """두 프레임이 거의 동일한지 빠르게 비교 (스크롤 끝 감지)"""
    if img1.size != img2.size:
        return False
    s1 = img1.convert("L").resize((80, 80))
    s2 = img2.convert("L").resize((80, 80))
    b1 = s1.tobytes()
    b2 = s2.tobytes()
    diff = sum(abs(a - b) for a, b in zip(b1, b2)) / len(b1)
    return diff < 1.2


def find_vertical_overlap(prev_img: Image.Image, curr_img: Image.Image) -> int:
    """
    prev_img의 하단과 curr_img의 상단이 겹치는 픽셀 높이를 찾습니다.
    고정 헤더(sticky header)나 미세한 스크롤 오차에도 강하도록 템플릿 밴드 매칭을 사용합니다.
    """
    w, h = prev_img.size
    if curr_img.size[0] != w or h < 40:
        return 0

    # 가로를 120px로 줄여 고속 탐색 (세로는 원본 유지하여 1px 정확도 확보)
    tw = min(120, w)
    g_prev = prev_img.convert("L").resize((tw, h), Image.Resampling.BILINEAR)
    g_curr = curr_img.convert("L").resize((tw, curr_img.size[1]), Image.Resampling.BILINEAR)

    p_bytes = g_prev.tobytes()
    c_bytes = g_curr.tobytes()
    ch = curr_img.size[1]

    # prev 하단에서 약간의 여백(하단 고정바 회피용 6%)을 두고 높이 band_h짜리 기준 띠 추출
    bottom_margin = min(24, max(4, int(h * 0.06)))
    band_h = min(44, max(16, int(h * 0.12)))
    ref_y = h - bottom_margin - band_h
    if ref_y < 10:
        return 0

    ref_slice = p_bytes[ref_y * tw : (ref_y + band_h) * tw]

    best_score = 999999.0
    best_cy = -1

    # curr의 위쪽부터 아래쪽(ref_y 미만)까지 스캔하여 기준 띠가 가장 잘 맞는 위치 찾기
    max_search_y = min(ch - band_h, ref_y)
    # 1차: 2px 간격으로 빠르게 후보 탐색
    step = 2
    for cy in range(0, max_search_y, step):
        cand = c_bytes[cy * tw : (cy + band_h) * tw]
        # 4픽셀마다 샘플링해 속도 최적화
        score = sum(abs(ref_slice[i] - cand[i]) for i in range(0, len(ref_slice), 4))
        if score < best_score:
            best_score = score
            best_cy = cy

    if best_cy < 0:
        return 0

    # 2차: 최적 후보 주변 ±4px를 1px 단위로 정밀 탐색
    fine_best_score = 999999.0
    fine_best_cy = best_cy
    for cy in range(max(0, best_cy - 4), min(max_search_y, best_cy + 5)):
        cand = c_bytes[cy * tw : (cy + band_h) * tw]
        score = sum(abs(ref_slice[i] - cand[i]) for i in range(0, len(ref_slice), 2))
        if score < fine_best_score:
            fine_best_score = score
            fine_best_cy = cy

    # 픽셀당 평균 오차 확인
    avg_err = fine_best_score / (len(ref_slice) / 2.0)
    if avg_err > 18.0:
        # 겹침 매칭 신뢰도가 낮으면 안전하게 0(단순 이어붙이기) 반환
        return 0

    # ref_y (prev에서) == fine_best_cy (curr에서) 이므로
    # prev의 바닥(h)은 curr의 (fine_best_cy + band_h + bottom_margin) 위치에 해당
    overlap = fine_best_cy + band_h + bottom_margin
    if overlap <= 0 or overlap >= ch:
        return 0
    return overlap


def stitch_vertical_images(frames: list[Image.Image]) -> Image.Image:
    """여러 프레임 이미지를 세로로 매끄럽게 이어 붙여 한 장의 긴 이미지로 만듭니다."""
    if not frames:
        return Image.new("RGBA", (1, 1))
    if len(frames) == 1:
        return frames[0].copy()

    segments: list[Image.Image] = [frames[0]]
    total_h = frames[0].height
    width = frames[0].width

    for i in range(1, len(frames)):
        prev = frames[i - 1]
        curr = frames[i]
        overlap = find_vertical_overlap(prev, curr)
        crop_y = max(0, min(curr.height - 1, overlap))
        new_part = curr.crop((0, crop_y, width, curr.height))
        if new_part.height > 2:
            segments.append(new_part)
            total_h += new_part.height

    result = Image.new("RGBA", (width, total_h))
    y = 0
    for seg in segments:
        result.paste(seg, (0, y))
        y += seg.height
    return result


class ScrollBorderOverlay(QWidget):
    """스크롤 캡처 영역 바깥에 파란 점선 테두리를 표시하는 클릭 통과 오버레이"""

    def __init__(self, phys_rect: QRect):
        super().__init__(None)
        dpr = QGuiApplication.primaryScreen().devicePixelRatio()
        lx = int(round(phys_rect.x() / dpr)) - 3
        ly = int(round(phys_rect.y() / dpr)) - 3
        lw = int(round(phys_rect.width() / dpr)) + 6
        lh = int(round(phys_rect.height() / dpr)) + 6

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setGeometry(lx, ly, lw, lh)

    def paintEvent(self, _event):
        painter = QPainter(self)
        pen = QPen(QColor("#0078D4"), 3, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawRect(1, 1, self.width() - 3, self.height() - 3)
        painter.end()


class ScrollCaptureWorker(QThread):
    progress = Signal(int)
    finished_image = Signal(QImage)
    failed = Signal(str)

    def __init__(self, phys_rect: QRect, max_frames: int = 35, bar_rect_getter=None, parent=None):
        super().__init__(parent)
        self.phys_rect = phys_rect
        self.max_frames = max_frames
        self._bar_rect_getter = bar_rect_getter
        self._stop_requested = False

    def request_stop(self):
        self._stop_requested = True

    def _is_stop_key_pressed(self) -> bool:
        return bool((user32.GetAsyncKeyState(VK_SPACE) & 0x8000) or (user32.GetAsyncKeyState(VK_ESCAPE) & 0x8000))

    def _is_cursor_near_bar(self) -> bool:
        if not self._bar_rect_getter:
            return False
        bar_rect = self._bar_rect_getter()
        if bar_rect is None:
            return False
        px, py = _get_cursor_pos()
        # 중단 버튼 근처(여유 36px)에 마우스가 있으면 커서를 강제로 빼앗지 않음
        return (
            bar_rect.left() - 36 <= px <= bar_rect.right() + 36
            and bar_rect.top() - 36 <= py <= bar_rect.bottom() + 36
        )

    def _sleep_with_stop_check(self, total_sec: float) -> bool:
        """짧은 간격으로 나누어 대기하며 중단 버튼·키보드(Space/ESC)를 즉시 감지합니다."""
        deadline = time.monotonic() + total_sec
        while time.monotonic() < deadline:
            if self._stop_requested or self._is_stop_key_pressed():
                self._stop_requested = True
                return True
            time.sleep(0.04)
        return self._stop_requested

    def run(self):
        frames: list[Image.Image] = []
        monitor = {
            "left": self.phys_rect.x(),
            "top": self.phys_rect.y(),
            "width": self.phys_rect.width(),
            "height": self.phys_rect.height(),
        }
        cx = self.phys_rect.x() + self.phys_rect.width() // 2
        cy = self.phys_rect.y() + self.phys_rect.height() // 2

        try:
            # 시작 전 키 상태 초기화
            user32.GetAsyncKeyState(VK_SPACE)
            user32.GetAsyncKeyState(VK_ESCAPE)

            if self._sleep_with_stop_check(0.18):
                pass

            with mss.mss() as sct:
                for idx in range(self.max_frames):
                    if self._stop_requested or self._is_stop_key_pressed():
                        self._stop_requested = True
                        break
                    raw = sct.grab(monitor)
                    img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")

                    if frames and _images_almost_equal(frames[-1], img):
                        # 페이지 맨 아래에 도달
                        break

                    frames.append(img)
                    self.progress.emit(len(frames))

                    if self._stop_requested or idx >= self.max_frames - 1:
                        break

                    # 현재 마우스 위치 저장 (사용자가 중단 버튼 위에 마우스를 두고 있어도 뺏지 않고 즉시 복원)
                    saved_x, saved_y = _get_cursor_pos()
                    cursor_in_capture = (
                        self.phys_rect.left() <= saved_x <= self.phys_rect.right()
                        and self.phys_rect.top() <= saved_y <= self.phys_rect.bottom()
                    )
                    if not cursor_in_capture:
                        user32.SetCursorPos(cx, cy)

                    # 마우스 휠 아래로 스크롤 (4노치, 초고속 전송 후 즉시 원래 마우스 위치 복원)
                    for _ in range(4):
                        if self._stop_requested or self._is_stop_key_pressed():
                            self._stop_requested = True
                            break
                        user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, ctypes.c_uint32(-120).value, 0)
                        time.sleep(0.005)

                    if not cursor_in_capture:
                        user32.SetCursorPos(saved_x, saved_y)

                    if self._sleep_with_stop_check(0.42):
                        break

            if not frames:
                self.failed.emit("캡처된 화면이 없습니다.")
                return

            stitched = stitch_vertical_images(frames)
            self.finished_image.emit(_pil_to_qimage(stitched))
        except Exception as exc:
            self.failed.emit(f"스크롤 캡처 중 오류 발생: {exc}")


class ScrollCaptureController(QWidget):
    """스크롤 캡처 진행 상황 표시 및 즉시 완료/취소 플로팅 바"""

    capture_finished = Signal(QImage)
    capture_cancelled = Signal()
    capture_error = Signal(str)

    def __init__(self, phys_rect: QRect, parent=None):
        super().__init__(parent)
        self.phys_rect = phys_rect
        self.border = ScrollBorderOverlay(phys_rect)
        self._bar_phys_rect: QRect | None = None
        self.worker = ScrollCaptureWorker(
            phys_rect,
            bar_rect_getter=lambda: self._bar_phys_rect,
            parent=self,
        )
        self._cancelled = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._build_ui()

        self.worker.progress.connect(self._on_progress)
        self.worker.finished_image.connect(self._on_finished)
        self.worker.failed.connect(self._on_failed)

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        frame = QFrame(self)
        frame.setObjectName("ScrollBar")
        frame.setStyleSheet(
            """
            #ScrollBar {
                background-color: rgba(28, 28, 28, 240);
                border: 1px solid rgba(255, 255, 255, 45);
                border-radius: 10px;
            }
            QLabel {
                color: #FFFFFF;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 13px;
            }
            QPushButton {
                background-color: #3A3A3A;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton#StopBtn {
                background-color: #0078D4;
            }
            QPushButton#StopBtn:hover {
                background-color: #1A88E0;
            }
            """
        )
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        self.lbl_status = QLabel("📜 스크롤 중... (1장)")
        layout.addWidget(self.lbl_status)

        btn_stop = QPushButton("■ 여기서 완료 (Space)")
        btn_stop.setObjectName("StopBtn")
        btn_stop.clicked.connect(self.stop_now)
        layout.addWidget(btn_stop)

        btn_cancel = QPushButton("✕ 취소")
        btn_cancel.clicked.connect(self.cancel)
        layout.addWidget(btn_cancel)

        root.addWidget(frame)
        self.adjustSize()
        self._position_near_capture_rect()

    def _position_near_capture_rect(self):
        """확정 버튼을 눌렀던 자리(캡처 영역 바로 아래 바깥쪽)에 중단 바를 배치합니다."""
        screen = QGuiApplication.primaryScreen()
        dpr = screen.devicePixelRatio() if screen else 1.0
        geo = screen.availableGeometry() if screen else QRect(0, 0, 1920, 1080)

        lx = int(round(self.phys_rect.x() / dpr))
        ly = int(round(self.phys_rect.y() / dpr))
        lw = int(round(self.phys_rect.width() / dpr))
        lh = int(round(self.phys_rect.height() / dpr))

        bw = self.width()
        bh = self.height()

        # 1순위: 캡처 영역 바로 아래 오른쪽 정렬 (확정 버튼이 있던 바로 그 자리)
        tx = lx + lw - bw
        tx = max(geo.left() + 8, min(tx, geo.right() - bw - 8))

        if ly + lh + 10 + bh <= geo.bottom() - 4:
            ty = ly + lh + 10
        elif ly - bh - 10 >= geo.top() + 4:
            # 2순위: 아래 공간이 부족하면 영역 바로 위 바깥쪽
            ty = ly - bh - 10
        else:
            # 3순위: 전체 화면 수준이면 화면 우측 하단
            ty = geo.bottom() - bh - 16
            tx = geo.right() - bw - 16

        self.move(tx, ty)
        self._bar_phys_rect = QRect(
            int(round(tx * dpr)),
            int(round(ty * dpr)),
            int(round(bw * dpr)),
            int(round(bh * dpr)),
        )

    def start(self):
        self.border.show()
        self.show()
        self._position_near_capture_rect()
        self.worker.start()

    def _on_progress(self, count: int):
        self.lbl_status.setText(f"📜 스크롤 중... ({count}장)")
        self.adjustSize()
        self._position_near_capture_rect()

    def stop_now(self):
        self.lbl_status.setText("이미지 이어 붙이는 중...")
        self.worker.request_stop()

    def cancel(self):
        self._cancelled = True
        self.worker.request_stop()
        self.worker.wait(2000)
        self.cleanup()
        self.capture_cancelled.emit()

    def _on_finished(self, qimg: QImage):
        self.cleanup()
        if not self._cancelled:
            self.capture_finished.emit(qimg)

    def _on_failed(self, msg: str):
        self.cleanup()
        if not self._cancelled:
            self.capture_error.emit(msg)

    def cleanup(self):
        self.border.close()
        self.close()
