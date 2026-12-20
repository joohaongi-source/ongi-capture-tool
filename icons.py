"""윈도우 11 스타일의 선명한 벡터(SVG) 아이콘 생성기 (테마 색상 자동 연동)"""

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer


ICON_PATHS = {
    "camera": (
        '<rect x="3" y="6" width="18" height="13" rx="2.5"/>'
        '<circle cx="12" cy="12.5" r="3.2"/>'
        '<path d="M8.5 6l1.2-2h4.6l1.2 2"/>'
    ),
    "video": (
        '<rect x="2.5" y="6.5" width="13.5" height="11" rx="2.2"/>'
        '<path d="M16 10l5-2.8v9.6L16 14z"/>'
    ),
    "region": (
        '<rect x="3.5" y="4.5" width="15" height="13" rx="2" stroke-dasharray="3 2"/>'
        '<path d="M18.5 15v5M16 17.5h5"/>'
    ),
    "delay": (
        '<circle cx="12" cy="13" r="7"/>'
        '<path d="M12 9.5v3.8l2.6 1.5M9.5 3.5h5M12 3.5V6"/>'
    ),
    "pen": (
        '<path d="M15.8 4.2l4 4L9.2 18.8 4 20l1.2-5.2L15.8 4.2z"/>'
        '<path d="M13.5 6.5l4 4"/>'
    ),
    "highlighter": (
        '<path d="M14.5 4l5.5 5.5-8.5 8.5H6v-5.5L14.5 4z"/>'
        '<path d="M4 20.5h16"/>'
    ),
    "eraser": (
        '<path d="M7.5 19.5h11M4.2 14.5l8.3-8.3a2 2 0 0 1 2.8 0l4.5 4.5a2 2 0 0 1 0 2.8l-5.3 5.3H8.5l-4.3-4.3z"/>'
        '<path d="M9.5 9.2l5.8 5.8"/>'
    ),
    "shapes": (
        '<rect x="3.5" y="4" width="9.5" height="9.5" rx="1.5"/>'
        '<circle cx="15.5" cy="15.5" r="5"/>'
    ),
    "crop": (
        '<path d="M6.5 3v14.5H21M3 6.5h14.5V21"/>'
    ),
    "ocr": (
        '<path d="M4 7V4h3M17 4h3v3M4 17v3h3M17 20h3v-3"/>'
        '<path d="M8 9h8M8 12.5h8M8 16h5"/>'
    ),
    "undo": (
        '<path d="M9 7L4 12l5 5"/>'
        '<path d="M4.5 12H15a5 5 0 0 1 0 10h-2"/>'
    ),
    "redo": (
        '<path d="M15 7l5 5-5 5"/>'
        '<path d="M19.5 12H9a5 5 0 0 0 0 10h2"/>'
    ),
    "external": (
        '<rect x="3.5" y="4.5" width="17" height="15" rx="2.2"/>'
        '<circle cx="9" cy="10" r="1.5"/>'
        '<path d="M4.5 17l4.5-4.5 3.5 3.5 3-3 4 4"/>'
    ),
    "save": (
        '<path d="M5 4h11l3 3v13H5V4z"/>'
        '<path d="M8 4v5h7V4M8 20v-6h8v6"/>'
    ),
    "copy": (
        '<rect x="8" y="8" width="11.5" height="12.5" rx="2"/>'
        '<path d="M6 16H5a1.5 1.5 0 0 1-1.5-1.5V5A1.5 1.5 0 0 1 5 3.5h9.5A1.5 1.5 0 0 1 16 5v1"/>'
    ),
    "help": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M9.6 9.3a2.6 2.6 0 0 1 4.9 1.1c0 1.8-2.5 2.1-2.5 3.6"/>'
        '<circle cx="12" cy="17.2" r="0.7"/>'
    ),
    "more": (
        '<circle cx="6" cy="12" r="1.4"/>'
        '<circle cx="12" cy="12" r="1.4"/>'
        '<circle cx="18" cy="12" r="1.4"/>'
    ),
    "stamp": (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M10.5 9.2L12 8v8M10 16h4"/>'
    ),
    "text_btn": (
        '<rect x="4" y="4" width="16" height="16" rx="1.8"/>'
        '<path d="M8.5 8.5h7M12 8.5v7.5"/>'
    ),
    "new_capture": (
        '<path d="M6.5 3v14.5H21M3 6.5h14.5V21"/>'
        '<path d="M12 9.2v5.6M9.2 12h5.6"/>'
    ),
    "scroll_capture": (
        '<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/>'
        '<polygon points="12,7.2 8.2,10.8 15.8,10.8" fill="currentColor" stroke="none"/>'
        '<polygon points="12,16.8 8.2,13.2 15.8,13.2" fill="currentColor" stroke="none"/>'
    ),
    "stitch_capture": (
        '<rect x="3.5" y="3.5" width="12" height="7" rx="1.4"/>'
        '<rect x="3.5" y="13.5" width="12" height="7" rx="1.4"/>'
        '<path d="M18.5 9.5v5M16 12h5"/>'
    ),
    "mouse_menu": (
        '<rect x="6.5" y="3.5" width="11" height="17" rx="5.5"/>'
        '<path d="M12 3.5v6.5M6.5 10h11"/>'
    ),
    "spotlight": (
        '<circle cx="12" cy="11" r="4.5"/>'
        '<path d="M12 3v2M12 17v2M4 11h2M18 11h2M6.3 5.3l1.4 1.4M16.3 15.3l1.4 1.4M17.7 5.3l-1.4 1.4M7.7 15.3l-1.4 1.4"/>'
    ),
    "mosaic": (
        '<rect x="4" y="4" width="6.5" height="6.5" rx="1"/>'
        '<rect x="13.5" y="4" width="6.5" height="6.5" rx="1"/>'
        '<rect x="4" y="13.5" width="6.5" height="6.5" rx="1"/>'
        '<rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1"/>'
    ),
    "measure": (
        '<path d="M4 16L16 4l4 4L8 20H4v-4z"/>'
        '<path d="M11 9l2 2M8 12l2 2M14 6l2 2"/>'
    ),
    "color_picker": (
        '<path d="M12 3.5C7.3 3.5 3.5 7.3 3.5 12s3.8 8.5 8.5 8.5c1.3 0 2.2-.8 2.2-1.8 0-.5-.2-.9-.5-1.3-.3-.4-.4-.7-.4-1.1 0-.9.7-1.5 1.6-1.5h1.8c2.2 0 3.8-1.6 3.8-3.7 0-4.2-3.8-7.6-8.5-7.6z"/>'
        '<circle cx="8" cy="11" r="1"/>'
        '<circle cx="11" cy="7.8" r="1"/>'
        '<circle cx="15" cy="8.5" r="1"/>'
    ),
    "padding": (
        '<rect x="3" y="3" width="18" height="18" rx="2" stroke-dasharray="3 2"/>'
        '<rect x="7" y="7" width="10" height="10" rx="1"/>'
    ),
    "ai_notes": (
        '<rect x="4.5" y="3.5" width="15" height="17" rx="2"/>'
        '<path d="M8 8.5h8M8 12.5h8M8 16.5h5"/>'
    ),
    "precision": (
        '<circle cx="12" cy="12" r="7"/>'
        '<circle cx="12" cy="12" r="2.2"/>'
        '<path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3"/>'
    ),
}


def make_svg_icon(name: str, color: str = "#1F2328", size: int = 20) -> QIcon:
    body = ICON_PATHS.get(name, "")
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" color="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
        f'{body}</svg>'
    )
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    # 고해상도(2x)로 렌더링해 Retina/HiDPI에서도 칼같이 선명하게 표시
    px = size * 2
    pixmap = QPixmap(px, px)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(2.0)
    return QIcon(pixmap)
