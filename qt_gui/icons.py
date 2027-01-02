"""Crisp tinted SVG vector icons rendered via PySide6.QtSvg.

Every sidebar module has its own distinct accent color, and utility/status
icons scale cleanly on Windows 10 HiDPI displays with zero external assets.
"""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

NAV_ICON_COLORS: dict[str, str] = {
    "home": "#22D3EE",
    "unify": "#818CF8",
    "move": "#38BDF8",
    "covers": "#C084FC",
    "missing": "#FBBF24",
    "dupes": "#FB923C",
    "telegram": "#29B6F6",
    "settings": "#94A3B8",
}

SVG_PATHS: dict[str, str] = {
    "home": '<path d="M3 10.5L12 3l9 7.5"/><path d="M5.5 9.5V20a1 1 0 0 0 1 1h11a1 1 0 0 0 1-1V9.5"/><path d="M9.5 21v-6h5v6"/>',
    "unify": '<path d="M12 3l1.9 4.6L18.5 9.5l-4.6 1.9L12 16l-1.9-4.6L5.5 9.5l4.6-1.9z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/>',
    "move": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z"/><path d="M9 13h6"/><path d="M12.5 10.5L15 13l-2.5 2.5"/>',
    "covers": '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8.5" cy="9.5" r="1.7"/><path d="M21 15l-4.8-4.8a1.5 1.5 0 0 0-2.1 0L7 17.5"/>',
    "missing": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    "dupes": '<rect x="8" y="8" width="12" height="12" rx="2.5"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
    "telegram": '<path d="M21.2 4.3L3.2 11.2c-1 .4-.9 1.8.1 2.1l4.4 1.4 1.7 5.2c.3.9 1.4 1.1 2 .4l2.5-2.6 4.5 3.3c.8.6 1.9.1 2.1-.9l2.4-14c.2-1.1-.8-2.1-1.7-1.8z"/><path d="M7.7 14.7l9.8-6.4-6.9 7.8"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.01a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.01a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
    "ready": '<circle cx="12" cy="12" r="9"/><path d="M8.5 12.2l2.4 2.4 4.8-5"/>',
    "unchanged": '<circle cx="12" cy="12" r="9"/><path d="M8.5 12h7"/>',
    "warning": '<path d="M12 3.5l9.2 16.5H2.8L12 3.5z"/><path d="M12 10v4.2"/><circle cx="12" cy="17.2" r=".7"/>',
    "error": '<circle cx="12" cy="12" r="9"/><path d="M9 9l6 6"/><path d="M15 9l-6 6"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>',
    "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z"/>',
    "stop": '<rect x="6" y="6" width="12" height="12" rx="2"/>',
    "undo": '<path d="M9 14L4 9l5-5"/><path d="M20 20v-6a5 5 0 0 0-5-5H4"/>',
    "log": '<path d="M4 6h16M4 12h16M4 18h10"/>',
    "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/>',
    "refresh": '<path d="M20 11a8 8 0 1 0 2 5.3"/><path d="M20 5v6h-6"/>',
    "play": '<polygon points="6,4 20,12 6,20"/>',
    "download": '<path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/>',
    "palette": '<path d="M12 3a9 9 0 1 0 0 18h1.5a2 2 0 0 0 1.4-3.4c-.6-.6-.2-1.6.7-1.6H17a4 4 0 0 0 4-4c0-4.97-4.03-9-9-9z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7.5" r="1"/><circle cx="14.5" cy="7.5" r="1"/>',
    "trash": '<path d="M4 7h16"/><path d="M10 11v6M14 11v6"/><path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"/><path d="M9 7V4h6v3"/>',
}


def render_svg_pixmap(name: str, color: str = "#FFFFFF", size: int = 20, stroke_width: float = 1.9) -> QPixmap:
    inner = SVG_PATHS.get(name, SVG_PATHS["home"])
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
    )
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    px = max(12, int(size * 2))  # render at 2x for crisp HiDPI edges
    pixmap = QPixmap(px, px)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(2.0)
    return pixmap


def svg_icon(name: str, color: str | None = None, size: int = 20, stroke_width: float = 1.9) -> QIcon:
    tint = color or NAV_ICON_COLORS.get(name, "#E2E8F0")
    pm = render_svg_pixmap(name, tint, size=size, stroke_width=stroke_width)
    icon = QIcon()
    icon.addPixmap(pm)
    return icon


def icon_size(px: int = 20) -> QSize:
    return QSize(px, px)
