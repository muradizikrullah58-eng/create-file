"""Pure-Python theme engine, WCAG 2.1 contrast checker, and dynamic QSS builder.

Zero Qt imports so all theme math, validation, persistence, and stylesheet
generation can be unit-tested on any Python 3.10+ environment.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

HEX_COLOR_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")

# Fixed semantic status colors (preserve meaning across ALL themes)
SEMANTIC_DARK = {
    "success": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
}
SEMANTIC_LIGHT = {
    "success": "#15803D",
    "warning": "#B45309",
    "error": "#B91C1C",
}


@dataclass
class ThemePreset:
    id: str
    name: str
    is_dark: bool
    bg_start: str
    bg_end: str
    card_color: str
    button_color: str
    text_color: str
    accent_color: str
    card_opacity: int = 72
    corner_radius: int = 16
    shadow_intensity: int = 55


PRESET_THEMES: list[ThemePreset] = [
    ThemePreset(
        id="galaxy",
        name="شب کهکشانی",
        is_dark=True,
        bg_start="#0F1029",
        bg_end="#3B1D6E",
        card_color="#1B1D42",
        button_color="#2A2D5E",
        text_color="#F1F5F9",
        accent_color="#22D3EE",
        card_opacity=48,
        corner_radius=18,
        shadow_intensity=55,
    ),
    ThemePreset(
        id="sakura",
        name="ساکورا",
        is_dark=True,
        bg_start="#2A1030",
        bg_end="#7A2E5D",
        card_color="#3E1945",
        button_color="#5B245C",
        text_color="#FFF1F7",
        accent_color="#FF8FC7",
        card_opacity=48,
        corner_radius=20,
        shadow_intensity=52,
    ),
    ThemePreset(
        id="ocean",
        name="اقیانوس",
        is_dark=True,
        bg_start="#06202F",
        bg_end="#0E5A6B",
        card_color="#0D3145",
        button_color="#144963",
        text_color="#ECFEFF",
        accent_color="#5EEAD4",
        card_opacity=48,
        corner_radius=18,
        shadow_intensity=52,
    ),
    ThemePreset(
        id="sunset",
        name="غروب",
        is_dark=True,
        bg_start="#2B1220",
        bg_end="#8A3B24",
        card_color="#431E2A",
        button_color="#632B2E",
        text_color="#FFF7ED",
        accent_color="#FFB454",
        card_opacity=50,
        corner_radius=18,
        shadow_intensity=55,
    ),
    ThemePreset(
        id="forest",
        name="جنگل",
        is_dark=True,
        bg_start="#0B1F17",
        bg_end="#1F5A40",
        card_color="#133326",
        button_color="#1D4B38",
        text_color="#F0FDF4",
        accent_color="#A3E635",
        card_opacity=50,
        corner_radius=18,
        shadow_intensity=50,
    ),
    ThemePreset(
        id="ice_light",
        name="روشن یخی",
        is_dark=False,
        bg_start="#EEF4FF",
        bg_end="#DCE6FF",
        card_color="#FFFFFF",
        button_color="#E8EEFC",
        text_color="#0F172A",
        accent_color="#4F46E5",
        card_opacity=56,
        corner_radius=18,
        shadow_intensity=38,
    ),
]

PRESET_MAP: dict[str, ThemePreset] = {p.id: p for p in PRESET_THEMES}
DEFAULT_PRESET_ID = "galaxy"
DEFAULT_LIGHT_PRESET_ID = "ice_light"


@dataclass
class ThemeConfig:
    preset_id: str = "galaxy"
    bg_start: str = "#0F1029"
    bg_end: str = "#3B1D6E"
    card_color: str = "#1B1D42"
    button_color: str = "#2A2D5E"
    text_color: str = "#F1F5F9"
    accent_color: str = "#22D3EE"
    card_opacity: int = 72       # 40..95
    corner_radius: int = 16      # 6..24
    shadow_intensity: int = 55   # 0..100
    enable_acrylic: bool = True
    last_dark_preset_id: str = "galaxy"

    def clamped(self) -> "ThemeConfig":
        """Return a sanitized copy with valid hex colors and bounded sliders."""
        fallback = PRESET_MAP.get(self.preset_id, PRESET_THEMES[0])
        return ThemeConfig(
            preset_id=self.preset_id if self.preset_id in PRESET_MAP or self.preset_id == "custom" else DEFAULT_PRESET_ID,
            bg_start=normalize_hex(self.bg_start) or fallback.bg_start,
            bg_end=normalize_hex(self.bg_end) or fallback.bg_end,
            card_color=normalize_hex(self.card_color) or fallback.card_color,
            button_color=normalize_hex(self.button_color) or fallback.button_color,
            text_color=normalize_hex(self.text_color) or fallback.text_color,
            accent_color=normalize_hex(self.accent_color) or fallback.accent_color,
            card_opacity=max(40, min(95, int(self.card_opacity))),
            corner_radius=max(6, min(24, int(self.corner_radius))),
            shadow_intensity=max(0, min(100, int(self.shadow_intensity))),
            enable_acrylic=bool(self.enable_acrylic),
            last_dark_preset_id=self.last_dark_preset_id if self.last_dark_preset_id in PRESET_MAP else "galaxy",
        )

    @property
    def is_dark(self) -> bool:
        mid = blend_rgb(hex_to_rgb(self.bg_start), hex_to_rgb(self.bg_end), 0.5)
        return relative_luminance(mid) < 0.42

    def semantic_colors(self) -> dict[str, str]:
        return SEMANTIC_DARK if self.is_dark else SEMANTIC_LIGHT


def theme_from_preset(preset_id: str, *, enable_acrylic: bool = True, last_dark: str | None = None) -> ThemeConfig:
    p = PRESET_MAP.get(preset_id, PRESET_THEMES[0])
    chosen_dark = p.id if p.is_dark else (last_dark if last_dark in PRESET_MAP and PRESET_MAP[last_dark].is_dark else "galaxy")
    return ThemeConfig(
        preset_id=p.id,
        bg_start=p.bg_start,
        bg_end=p.bg_end,
        card_color=p.card_color,
        button_color=p.button_color,
        text_color=p.text_color,
        accent_color=p.accent_color,
        card_opacity=p.card_opacity,
        corner_radius=p.corner_radius,
        shadow_intensity=p.shadow_intensity,
        enable_acrylic=enable_acrylic,
        last_dark_preset_id=chosen_dark,
    )


def default_theme() -> ThemeConfig:
    return theme_from_preset(DEFAULT_PRESET_ID)


def is_valid_hex(value: str) -> bool:
    return bool(HEX_COLOR_RE.match((value or "").strip()))


def normalize_hex(value: str) -> str | None:
    m = HEX_COLOR_RE.match((value or "").strip())
    if not m:
        return None
    return f"#{m.group(1).upper()}"


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    norm = normalize_hex(hex_color) or "#000000"
    h = norm[1:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def blend_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
    )


def alpha_composite(fg_rgb: tuple[int, int, int], bg_rgb: tuple[int, int, int], alpha: float) -> tuple[int, int, int]:
    alpha = max(0.0, min(1.0, alpha))
    return (
        int(round(fg_rgb[0] * alpha + bg_rgb[0] * (1.0 - alpha))),
        int(round(fg_rgb[1] * alpha + bg_rgb[1] * (1.0 - alpha))),
        int(round(fg_rgb[2] * alpha + bg_rgb[2] * (1.0 - alpha))),
    )


def _linearize_channel(c: int) -> float:
    s = c / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.2126 * _linearize_channel(r) + 0.7152 * _linearize_channel(g) + 0.0722 * _linearize_channel(b)


def contrast_ratio(fg_rgb: tuple[int, int, int], bg_rgb: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg_rgb)
    l2 = relative_luminance(bg_rgb)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def suggest_readable_text_color(bg_rgb: tuple[int, int, int]) -> str:
    light = (248, 250, 252)  # #F8FAFC
    dark = (15, 23, 42)      # #0F172A
    return rgb_to_hex(light if contrast_ratio(light, bg_rgb) >= contrast_ratio(dark, bg_rgb) else dark)


def effective_card_rgb(theme: ThemeConfig) -> tuple[int, int, int]:
    bg_mid = blend_rgb(hex_to_rgb(theme.bg_start), hex_to_rgb(theme.bg_end), 0.5)
    return alpha_composite(hex_to_rgb(theme.card_color), bg_mid, theme.card_opacity / 100.0)


@dataclass
class ReadabilityReport:
    ok: bool
    card_contrast: float
    button_contrast: float
    accent_contrast: float
    accent_text_color: str
    warnings: list[str]
    suggested_text_color: str


def evaluate_readability(theme: ThemeConfig) -> ReadabilityReport:
    """Compute real WCAG AA contrast ratios across card, button, and accent surfaces."""
    t = theme.clamped()
    text_rgb = hex_to_rgb(t.text_color)
    card_eff = effective_card_rgb(t)
    btn_eff = alpha_composite(hex_to_rgb(t.button_color), card_eff, 0.88)
    accent_rgb = hex_to_rgb(t.accent_color)
    accent_text_hex = suggest_readable_text_color(accent_rgb)
    accent_text_rgb = hex_to_rgb(accent_text_hex)

    card_cr = contrast_ratio(text_rgb, card_eff)
    btn_cr = contrast_ratio(text_rgb, btn_eff)
    accent_cr = contrast_ratio(accent_text_rgb, accent_rgb)

    warnings: list[str] = []
    if card_cr < 4.5:
        warnings.append(
            f"کنتراست متن روی کارت‌ها کم است ({card_cr:.1f}:1 — حداقل پیشنهادی ۴.۵:۱)."
        )
    if btn_cr < 4.5:
        warnings.append(
            f"کنتراست متن روی دکمه‌ها کم است ({btn_cr:.1f}:1 — ممکن است نوشته سخت خوانده شود)."
        )
    if t.card_opacity < 48:
        warnings.append("شفافیت کارت‌ها خیلی زیاد است؛ ممکن است متن روی پس‌زمینه‌ی روشن/تیره محو شود.")

    suggested = suggest_readable_text_color(card_eff)
    return ReadabilityReport(
        ok=len(warnings) == 0,
        card_contrast=round(card_cr, 2),
        button_contrast=round(btn_cr, 2),
        accent_contrast=round(accent_cr, 2),
        accent_text_color=accent_text_hex,
        warnings=warnings,
        suggested_text_color=suggested,
    )


def rgba_css(hex_color: str, alpha_0_1: float) -> str:
    r, g, b = hex_to_rgb(hex_color)
    a = max(0.0, min(1.0, alpha_0_1))
    return f"rgba({r}, {g}, {b}, {a:.3f})"


def shift_brightness(hex_color: str, delta: float) -> str:
    """Lighten (delta > 0) or darken (delta < 0) a hex color cleanly."""
    r, g, b = hex_to_rgb(hex_color)
    if delta >= 0:
        return rgb_to_hex(blend_rgb((r, g, b), (255, 255, 255), delta))
    return rgb_to_hex(blend_rgb((r, g, b), (0, 0, 0), -delta))


def build_stylesheet(theme: ThemeConfig) -> str:
    """Generate the complete dynamic PySide6 QSS stylesheet from ThemeConfig."""
    t = theme.clamped()
    sem = t.semantic_colors()
    rep = evaluate_readability(t)
    dark = t.is_dark

    card_alpha = t.card_opacity / 100.0
    subtle_alpha = max(0.28, card_alpha - 0.16)
    sidebar_alpha = min(0.92, card_alpha + 0.06)

    border_col = "rgba(255, 255, 255, 0.18)" if dark else "rgba(15, 23, 42, 0.12)"
    border_strong = "rgba(255, 255, 255, 0.30)" if dark else "rgba(15, 23, 42, 0.22)"
    muted_col = rgba_css(t.text_color, 0.72)
    faint_col = rgba_css(t.text_color, 0.50)

    r_card = t.corner_radius
    r_ctrl = max(6, r_card - 4)
    r_btn = max(6, r_card - 4)
    r_small = max(4, r_card - 8)

    accent_hi = shift_brightness(t.accent_color, 0.16)
    accent_lo = shift_brightness(t.accent_color, -0.14)
    btn_hover = shift_brightness(t.button_color, 0.12 if dark else -0.05)
    btn_press = shift_brightness(t.button_color, -0.08 if dark else -0.10)
    input_bg = rgba_css("#0B1022" if dark else "#FFFFFF", 0.52 if dark else 0.78)
    input_focus_bg = rgba_css("#0B1022" if dark else "#FFFFFF", 0.74 if dark else 0.96)
    row_hover = rgba_css(t.accent_color, 0.11 if dark else 0.08)
    row_alt = rgba_css("#FFFFFF" if dark else "#0F172A", 0.035 if dark else 0.025)
    row_sel = rgba_css(t.accent_color, 0.20 if dark else 0.14)
    scroll_thumb = rgba_css(t.text_color, 0.24)
    scroll_thumb_hover = rgba_css(t.text_color, 0.38)

    return f"""
/* ==== Global Typography & Base ==== */
QWidget {{
    color: {t.text_color};
    font-family: "Vazirmatn", "Segoe UI", "Tahoma", sans-serif;
    font-size: 10pt;
}}

QMainWindow, QDialog {{
    background: transparent;
}}

QLabel {{
    background: transparent;
    border: none;
}}

QLabel#PageTitle {{
    font-size: 15pt;
    font-weight: 700;
    color: {t.text_color};
}}

QLabel#SectionTitle {{
    font-size: 11.5pt;
    font-weight: 600;
    color: {t.text_color};
}}

QLabel#MutedText {{
    color: {muted_col};
    font-size: 9.2pt;
}}

QLabel#MonoText {{
    font-family: "Cascadia Mono", "JetBrains Mono", "Consolas", monospace;
    color: {t.text_color};
}}

QLabel#StatusSuccess {{ color: {sem["success"]}; font-weight: 600; }}
QLabel#StatusWarning {{ color: {sem["warning"]}; font-weight: 600; }}
QLabel#StatusError   {{ color: {sem["error"]};   font-weight: 600; }}

/* ==== Glass Panels & Chrome ==== */
QFrame#TopBar {{
    background-color: {rgba_css(t.card_color, sidebar_alpha)};
    border-bottom: 1px solid {border_col};
}}

QFrame#Sidebar {{
    background-color: {rgba_css(t.card_color, sidebar_alpha)};
    border: 1px solid {border_col};
    border-radius: {r_card}px;
}}

QFrame#GlassCard {{
    background-color: {rgba_css(t.card_color, card_alpha)};
    border: 1px solid {border_col};
    border-radius: {r_card}px;
}}

QFrame#GlassSubtle {{
    background-color: {rgba_css(t.card_color, subtle_alpha)};
    border: 1px solid {border_col};
    border-radius: {r_ctrl}px;
}}

QFrame#DropZone {{
    background-color: {rgba_css(t.card_color, subtle_alpha)};
    border: 1.5px dashed {border_strong};
    border-radius: {r_card}px;
}}

QFrame#DropZone[dragActive="true"] {{
    background-color: {rgba_css(t.accent_color, 0.16)};
    border: 2px dashed {t.accent_color};
}}

QFrame#ActionBar {{
    background-color: {rgba_css(t.card_color, min(0.95, sidebar_alpha + 0.04))};
    border-top: 1px solid {border_col};
}}

QFrame#WarningBanner {{
    background-color: {rgba_css(sem["warning"], 0.18)};
    border: 1px solid {rgba_css(sem["warning"], 0.55)};
    border-radius: {r_ctrl}px;
}}

QFrame#InfoBanner {{
    background-color: {rgba_css(t.accent_color, 0.14)};
    border: 1px solid {rgba_css(t.accent_color, 0.42)};
    border-radius: {r_ctrl}px;
}}

QFrame#DividerLine {{
    background-color: {border_col};
    max-height: 1px;
    min-height: 1px;
    border: none;
}}

/* ==== Sidebar Navigation Buttons ==== */
QPushButton#NavButton {{
    background: transparent;
    border: 1px solid transparent;
    border-radius: {r_btn}px;
    color: {muted_col};
    text-align: right;
    padding: 9px 12px;
    font-size: 9.8pt;
    font-weight: 500;
}}

QPushButton#NavButton:hover {{
    background-color: {rgba_css("#FFFFFF" if dark else "#0F172A", 0.08)};
    color: {t.text_color};
}}

QPushButton#NavButton:checked {{
    background-color: {rgba_css(t.accent_color, 0.18)};
    border: 1px solid {rgba_css(t.accent_color, 0.45)};
    color: {t.text_color};
    font-weight: 700;
}}

/* ==== Buttons ==== */
QPushButton {{
    background-color: {rgba_css(t.button_color, 0.88)};
    border: 1px solid {border_col};
    border-radius: {r_btn}px;
    color: {t.text_color};
    padding: 8px 16px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {rgba_css(btn_hover, 0.96)};
    border-color: {border_strong};
}}

QPushButton:pressed {{
    background-color: {rgba_css(btn_press, 0.98)};
}}

QPushButton:disabled {{
    background-color: {rgba_css(t.button_color, 0.35)};
    color: {faint_col};
    border-color: {rgba_css(t.text_color, 0.08)};
}}

QPushButton#PrimaryButton {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {accent_hi}, stop:1 {accent_lo});
    border: 1px solid {rgba_css("#FFFFFF", 0.35)};
    border-radius: {r_btn}px;
    color: {rep.accent_text_color};
    font-weight: 700;
    padding: 9px 18px;
}}

QPushButton#PrimaryButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {shift_brightness(t.accent_color, 0.24)}, stop:1 {t.accent_color});
    border-color: {rgba_css("#FFFFFF", 0.58)};
}}

QPushButton#PrimaryButton:disabled {{
    background: {rgba_css(t.button_color, 0.42)};
    color: {faint_col};
    border-color: {border_col};
}}

QPushButton#HeroButton {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {accent_hi}, stop:0.55 {t.accent_color}, stop:1 {accent_lo});
    border: 1.5px solid {rgba_css("#FFFFFF", 0.45)};
    border-radius: {r_card}px;
    color: {rep.accent_text_color};
    font-size: 13.5pt;
    font-weight: 700;
    padding: 16px 28px;
}}

QPushButton#HeroButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {shift_brightness(t.accent_color, 0.26)}, stop:1 {t.accent_color});
    border-color: {rgba_css("#FFFFFF", 0.72)};
}}

QPushButton#SuccessButton {{
    background-color: {rgba_css(sem["success"], 0.88)};
    border: 1px solid {rgba_css("#FFFFFF", 0.25)};
    color: #FFFFFF;
    font-weight: 700;
}}

QPushButton#SuccessButton:hover {{
    background-color: {sem["success"]};
}}

QPushButton#DangerButton {{
    background-color: {rgba_css(sem["error"], 0.86)};
    border: 1px solid {rgba_css("#FFFFFF", 0.25)};
    color: #FFFFFF;
    font-weight: 700;
}}

QPushButton#DangerButton:hover {{
    background-color: {sem["error"]};
}}

QPushButton#FilterChip {{
    background-color: {rgba_css(t.button_color, 0.45)};
    border: 1px solid {border_col};
    border-radius: {r_small + 4}px;
    padding: 5px 12px;
    font-size: 9pt;
    color: {muted_col};
}}

QPushButton#FilterChip:checked {{
    background-color: {rgba_css(t.accent_color, 0.24)};
    border-color: {t.accent_color};
    color: {t.text_color};
    font-weight: 700;
}}

QPushButton#GhostButton {{
    background: transparent;
    border: 1px solid {border_col};
    color: {t.text_color};
    padding: 6px 12px;
}}

QPushButton#GhostButton:hover {{
    background-color: {rgba_css("#FFFFFF" if dark else "#0F172A", 0.08)};
}}

/* ==== Inputs & Combos ==== */
QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QComboBox {{
    background-color: {input_bg};
    border: 1px solid {border_col};
    border-radius: {r_ctrl}px;
    padding: 7px 11px;
    color: {t.text_color};
    selection-background-color: {t.accent_color};
    selection-color: {rep.accent_text_color};
}}

QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
    background-color: {input_focus_bg};
    border: 1.5px solid {t.accent_color};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QComboBox QAbstractItemView {{
    background-color: {shift_brightness(t.card_color, -0.05 if dark else 0.0)};
    border: 1px solid {border_strong};
    selection-background-color: {rgba_css(t.accent_color, 0.25)};
    color: {t.text_color};
}}

/* ==== Checkboxes ==== */
QCheckBox {{
    spacing: 8px;
    color: {t.text_color};
    background: transparent;
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 5px;
    border: 1px solid {border_strong};
    background-color: {input_bg};
}}

QCheckBox::indicator:checked {{
    background-color: {t.accent_color};
    border-color: {t.accent_color};
}}

/* ==== Tables ==== */
QTableWidget, QTableView {{
    background-color: {rgba_css(t.card_color, subtle_alpha)};
    alternate-background-color: {row_alt};
    border: 1px solid {border_col};
    border-radius: {r_ctrl}px;
    gridline-color: {rgba_css(t.text_color, 0.07)};
    color: {t.text_color};
    selection-background-color: {row_sel};
    selection-color: {t.text_color};
    outline: none;
}}

QTableWidget::item {{
    padding: 6px 8px;
    border: none;
}}

QTableWidget::item:hover {{
    background-color: {row_hover};
}}

QHeaderView::section {{
    background-color: {rgba_css(t.button_color, 0.72)};
    color: {t.text_color};
    border: none;
    border-bottom: 1px solid {border_col};
    padding: 8px 10px;
    font-weight: 700;
    font-size: 9.2pt;
}}

/* ==== Tabs ==== */
QTabWidget::pane {{
    border: none;
    background: transparent;
}}

QTabBar::tab {{
    background-color: {rgba_css(t.button_color, 0.48)};
    border: 1px solid {border_col};
    border-radius: {r_ctrl}px;
    color: {muted_col};
    padding: 7px 16px;
    margin-left: 6px;
    font-weight: 600;
}}

QTabBar::tab:hover {{
    color: {t.text_color};
    background-color: {rgba_css(t.button_color, 0.74)};
}}

QTabBar::tab:selected {{
    background-color: {rgba_css(t.accent_color, 0.22)};
    border-color: {t.accent_color};
    color: {t.text_color};
}}

/* ==== Sliders ==== */
QSlider::groove:horizontal {{
    height: 6px;
    border-radius: 3px;
    background: {rgba_css(t.text_color, 0.16)};
}}

QSlider::sub-page:horizontal {{
    border-radius: 3px;
    background: {t.accent_color};
}}

QSlider::handle:horizontal {{
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
    background: #FFFFFF;
    border: 2px solid {t.accent_color};
}}

/* ==== Progress Bar ==== */
QProgressBar {{
    background-color: {rgba_css(t.text_color, 0.12)};
    border: 1px solid {border_col};
    border-radius: 6px;
    text-align: center;
    color: {t.text_color};
    font-size: 8.5pt;
    min-height: 14px;
    max-height: 14px;
}}

QProgressBar::chunk {{
    border-radius: 5px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t.accent_color}, stop:1 {accent_hi});
}}

/* ==== Scrollbars & ScrollArea ==== */
QScrollArea {{
    border: none;
    background: transparent;
}}

QScrollArea > QWidget > QWidget {{
    background: transparent;
}}

QScrollBar:vertical {{
    width: 8px;
    background: transparent;
    margin: 2px;
}}

QScrollBar::handle:vertical {{
    background: {scroll_thumb};
    border-radius: 4px;
    min-height: 28px;
}}

QScrollBar::handle:vertical:hover {{
    background: {scroll_thumb_hover};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
    height: 0px;
}}

QScrollBar:horizontal {{
    height: 8px;
    background: transparent;
    margin: 2px;
}}

QScrollBar::handle:horizontal {{
    background: {scroll_thumb};
    border-radius: 4px;
    min-width: 28px;
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: transparent;
    width: 0px;
}}

/* ==== Log Console ==== */
QPlainTextEdit#LogConsole {{
    background-color: {rgba_css("#090C18" if dark else "#0F172A", 0.88)};
    color: #E2E8F0;
    border: 1px solid {border_col};
    border-radius: {r_ctrl}px;
    font-family: "Cascadia Mono", "JetBrains Mono", "Consolas", monospace;
    font-size: 8.8pt;
}}

QToolTip {{
    background-color: {rgba_css(t.card_color, 0.96)};
    color: {t.text_color};
    border: 1px solid {border_strong};
    border-radius: 6px;
    padding: 5px 8px;
}}
"""


def load_theme(path: Path) -> ThemeConfig:
    try:
        if path.is_file():
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                return ThemeConfig(**{k: raw[k] for k in ThemeConfig.__dataclass_fields__ if k in raw}).clamped()
    except Exception:
        pass
    return default_theme()


def save_theme(theme: ThemeConfig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(theme.clamped().__dict__, ensure_ascii=False, indent=2), encoding="utf-8")


def theme_to_dict(theme: ThemeConfig) -> dict[str, Any]:
    return asdict(theme.clamped())
