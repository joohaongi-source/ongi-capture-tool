import datetime
import os
import shutil
import subprocess
from PySide6.QtCore import Qt, QRect, QTimer, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QWidget


class RecordingBorderOverlay(QWidget):
    """녹화 중인 영역 바깥에 빨간 점선 테두리를 표시하는 클릭 통과 오버레이"""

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
        pen = QPen(QColor("#E81123"), 3, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawRect(1, 1, self.width() - 3, self.height() - 3)
        painter.end()


class ScreenRecorderController(QWidget):
    """ffmpeg 기반 화면 녹화 플로팅 컨트롤 바"""

    recording_finished = Signal(str)
    recording_cancelled = Signal()
    recording_error = Signal(str)

    def __init__(
        self,
        phys_rect: QRect,
        save_dir: str,
        fps: int = 30,
        include_cursor: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self.phys_rect = phys_rect
        self.save_dir = save_dir
        self.fps = fps
        self.include_cursor = include_cursor
        self.process: subprocess.Popen | None = None
        self.output_path: str = ""
        self.elapsed_seconds: int = 0
        self.is_recording: bool = False

        self.border = RecordingBorderOverlay(phys_rect)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._build_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        frame = QFrame(self)
        frame.setObjectName("RecBar")
        frame.setStyleSheet(
            """
            #RecBar {
                background-color: rgba(32, 32, 32, 240);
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
                padding: 6px 14px;
                font-family: "Malgun Gothic", "Segoe UI";
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QPushButton#StartBtn {
                background-color: #E81123;
            }
            QPushButton#StartBtn:hover {
                background-color: #FF2A3B;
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

        self.dot_label = QLabel("●")
        self.dot_label.setStyleSheet("color: #888888; font-size: 14px;")
        layout.addWidget(self.dot_label)

        self.time_label = QLabel("00:00")
        layout.addWidget(self.time_label)

        self.btn_start = QPushButton("● 녹화 시작")
        self.btn_start.setObjectName("StartBtn")
        self.btn_start.clicked.connect(self.start_recording)
        layout.addWidget(self.btn_start)

        self.btn_stop = QPushButton("■ 중지 및 저장")
        self.btn_stop.setObjectName("StopBtn")
        self.btn_stop.setVisible(False)
        self.btn_stop.clicked.connect(self.stop_recording)
        layout.addWidget(self.btn_stop)

        self.btn_cancel = QPushButton("✕ 취소")
        self.btn_cancel.clicked.connect(self.cancel_recording)
        layout.addWidget(self.btn_cancel)

        root.addWidget(frame)
        self.adjustSize()

        primary_geo = QGuiApplication.primaryScreen().geometry()
        x = primary_geo.x() + (primary_geo.width() - self.width()) // 2
        y = primary_geo.y() + 24
        self.move(x, y)

    def show_controls(self):
        self.border.show()
        self.show()

    def _tick(self):
        self.elapsed_seconds += 1
        mins, secs = divmod(self.elapsed_seconds, 60)
        self.time_label.setText(f"{mins:02d}:{secs:02d}")
        color = "#E81123" if self.elapsed_seconds % 2 == 0 else "#FF8888"
        self.dot_label.setStyleSheet(f"color: {color}; font-size: 14px;")

    def start_recording(self):
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            self.cleanup()
            self.recording_error.emit("ffmpeg가 설치되어 있지 않아 화면 녹화를 시작할 수 없습니다.")
            return

        os.makedirs(self.save_dir, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_path = os.path.join(self.save_dir, f"녹화_{stamp}.mp4")

        # libx264 + yuv420p 규격은 가로·세로가 반드시 짝수여야 함
        rec_w = max(2, self.phys_rect.width() - (self.phys_rect.width() % 2))
        rec_h = max(2, self.phys_rect.height() - (self.phys_rect.height() % 2))

        cmd = [
            ffmpeg,
            "-y",
            "-loglevel", "error",
            "-f", "gdigrab",
            "-framerate", str(self.fps),
            "-draw_mouse", "1" if self.include_cursor else "0",
            "-offset_x", str(self.phys_rect.x()),
            "-offset_y", str(self.phys_rect.y()),
            "-video_size", f"{rec_w}x{rec_h}",
            "-i", "desktop",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            self.output_path,
        ]
        try:
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            self.process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creationflags,
            )
        except Exception as exc:
            self.cleanup()
            self.recording_error.emit(f"녹화 시작 실패: {exc}")
            return

        self.is_recording = True
        self.elapsed_seconds = 0
        self.time_label.setText("00:00")
        self.dot_label.setStyleSheet("color: #E81123; font-size: 14px;")
        self.btn_start.setVisible(False)
        self.btn_stop.setVisible(True)
        self.adjustSize()
        self.timer.start(1000)

    def stop_recording(self):
        self.timer.stop()
        if self.process and self.process.poll() is None:
            try:
                if self.process.stdin:
                    self.process.stdin.write(b"q\n")
                    self.process.stdin.flush()
                    self.process.stdin.close()
                self.process.wait(timeout=15)
            except Exception:
                self.process.terminate()
                try:
                    self.process.wait(timeout=3)
                except Exception:
                    self.process.kill()
        self.is_recording = False
        out = self.output_path
        self.cleanup()
        if out and os.path.exists(out) and os.path.getsize(out) > 0:
            self.recording_finished.emit(out)
        else:
            self.recording_error.emit("녹화 파일을 저장하지 못했습니다.")

    def cancel_recording(self):
        self.timer.stop()
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except Exception:
                self.process.kill()
        if self.output_path and os.path.exists(self.output_path):
            try:
                os.remove(self.output_path)
            except OSError:
                pass
        self.is_recording = False
        self.cleanup()
        self.recording_cancelled.emit()

    def cleanup(self):
        self.border.close()
        self.close()
