"""Reusable Glassmorphism Qt 6 widgets for the PySide6 desktop manager.

Includes gradient GlassCanvas, shadowed GlassCard, drag-and-drop folder picker,
glowing Hero/Primary button, ThemeSwatchCard, ColorPickerRow, PreviewTableWidget
with live search/filter/checkboxes/BiDi isolation, ConfirmActionDialog, and LogDrawer.
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    Signal,
)
from PySide6.QtGui import (
    QBrush,
    QColor,
    QDragEnterEvent,
    QDropEvent,
    QFont,
    QGuiApplication,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QColorDialog,
    QDialog,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMenu,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from qt_gui.core_logic import PreviewRow, filter_preview_rows, ltr_isolate
from qt_gui.icons import icon_size, svg_icon
from qt_gui.theme_engine import (
    ThemeConfig,
    ThemePreset,
    default_theme,
    hex_to_rgb,
    is_valid_hex,
    normalize_hex,
)


def make_shadow(parent: QWidget, intensity: int = 50, color_hex: str = "#000000", blur_scale: float = 0.45) -> QGraphicsDropShadowEffect:
    eff = QGraphicsDropShadowEffect(parent)
    eff.setOffset(0, 6)
    alpha = int(max(0, min(145, round(intensity * 1.4))))
    r, g, b = hex_to_rgb(color_hex)
    eff.setColor(QColor(r, g, b, alpha))
    eff.setBlurRadius(max(0.0, intensity * blur_scale))
    return eff


class GlassCanvas(QWidget):
    """Main root background painting a smooth multi-stop gradient and soft glass orbs."""

    def __init__(self, theme: ThemeConfig | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._theme = (theme or default_theme()).clamped()
        self._acrylic_active = False

    def set_theme(self, theme: ThemeConfig, *, acrylic_active: bool = False) -> None:
        self._theme = theme.clamped()
        self._acrylic_active = acrylic_active
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()

        c1 = QColor(self._theme.bg_start)
        c2 = QColor(self._theme.bg_end)
        if self._acrylic_active:
            c1.setAlpha(205)
            c2.setAlpha(212)

        grad = QLinearGradient(0, 0, rect.width(), rect.height())
        grad.setColorAt(0.0, c1)
        grad.setColorAt(1.0, c2)
        p.fillRect(rect, grad)

        # Subtle decorative ambient glow orbs for frosted glass depth
        accent = QColor(self._theme.accent_color)
        orb_alpha = 46 if self._theme.is_dark else 34
        accent.setAlpha(orb_alpha)

        orb1 = QRadialGradient(rect.width() * 0.14, rect.height() * 0.18, max(rect.width(), 400) * 0.36)
        orb1.setColorAt(0.0, accent)
        orb1.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 0))
        p.fillRect(rect, orb1)

        second = QColor(self._theme.bg_end).lighter(145 if self._theme.is_dark else 108)
        second.setAlpha(40 if self._theme.is_dark else 26)
        orb2 = QRadialGradient(rect.width() * 0.88, rect.height() * 0.82, max(rect.width(), 400) * 0.42)
        orb2.setColorAt(0.0, second)
        orb2.setColorAt(1.0, QColor(second.red(), second.green(), second.blue(), 0))
        p.fillRect(rect, orb2)

        p.end()


class GlassCard(QFrame):
    """Translucent rounded card with soft elevation shadow controlled by theme."""

    def __init__(self, parent: QWidget | None = None, *, subtle: bool = False) -> None:
        super().__init__(parent)
        self.setObjectName("GlassSubtle" if subtle else "GlassCard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._shadow = make_shadow(self, 45)
        self._subtle = subtle
        if not subtle:
            self.setGraphicsEffect(self._shadow)

    def update_shadow(self, intensity: int, is_dark: bool = True) -> None:
        if self._subtle:
            return
        if intensity <= 2:
            self._shadow.setBlurRadius(0)
            self._shadow.setColor(QColor(0, 0, 0, 0))
            return
        base_alpha = intensity * (1.55 if is_dark else 0.72)
        self._shadow.setColor(QColor(0, 0, 0, int(max(0, min(160, base_alpha)))))
        self._shadow.setBlurRadius(max(6.0, intensity * 0.46))


class PrimaryGlowButton(QPushButton):
    """Gradient CTA button with smooth soft hover glow animation (<= 180ms)."""

    def __init__(self, text: str, parent: QWidget | None = None, *, hero: bool = False) -> None:
        super().__init__(text, parent)
        self.setObjectName("HeroButton" if hero else "PrimaryButton")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._accent = QColor("#22D3EE")
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setOffset(0, 4)
        self._shadow.setBlurRadius(12.0 if hero else 6.0)
        self._shadow.setColor(QColor(self._accent.red(), self._accent.green(), self._accent.blue(), 85 if hero else 45))
        self.setGraphicsEffect(self._shadow)

        self._anim = QPropertyAnimation(self._shadow, b"blurRadius", self)
        self._anim.setDuration(170)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._hero = hero

    def set_accent(self, hex_color: str) -> None:
        self._accent = QColor(hex_color)
        alpha = 95 if self._hero else 55
        self._shadow.setColor(QColor(self._accent.red(), self._accent.green(), self._accent.blue(), alpha))

    def enterEvent(self, event: QEvent) -> None:  # noqa: N802
        super().enterEvent(event)
        if not self.isEnabled():
            return
        self._anim.stop()
        self._anim.setStartValue(self._shadow.blurRadius())
        self._anim.setEndValue(30.0 if self._hero else 20.0)
        self._shadow.setColor(QColor(self._accent.red(), self._accent.green(), self._accent.blue(), 165 if self._hero else 120))
        self._anim.start()

    def leaveEvent(self, event: QEvent) -> None:  # noqa: N802
        super().leaveEvent(event)
        self._anim.stop()
        self._anim.setStartValue(self._shadow.blurRadius())
        self._anim.setEndValue(12.0 if self._hero else 6.0)
        self._shadow.setColor(QColor(self._accent.red(), self._accent.green(), self._accent.blue(), 85 if self._hero else 45))
        self._anim.start()


class DropFolderCard(QFrame):
    """Drag-and-drop folder selector backed by native Qt QFileDialog."""

    folderChanged = Signal(str)

    def __init__(self, title: str = "انتخاب پوشه انیمه / مانهوا", placeholder: str = "پوشه را اینجا رها کنید یا دکمه انتخاب را بزنید", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("DropZone")
        self.setProperty("dragActive", False)
        self.setAcceptDrops(True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self._path = ""

        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(12)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(svg_icon("folder", "#22D3EE", 28).pixmap(QSize(28, 28)))
        icon_lbl.setFixedSize(36, 36)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(icon_lbl)

        text_col = QVBoxLayout()
        text_col.setSpacing(4)
        self.title_lbl = QLabel(title)
        self.title_lbl.setObjectName("SectionTitle")
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText(placeholder)
        self.path_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.path_edit.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.path_edit.textChanged.connect(self._on_text_edited)
        text_col.addWidget(self.title_lbl)
        text_col.addWidget(self.path_edit)
        lay.addLayout(text_col, 1)

        btn_pick = QPushButton("انتخاب پوشه")
        btn_pick.setIcon(svg_icon("folder", "#FFFFFF", 16))
        btn_pick.setIconSize(icon_size(16))
        btn_pick.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pick.clicked.connect(self.open_dialog)
        lay.addWidget(btn_pick)

        btn_clear = QPushButton("پاک کردن")
        btn_clear.setObjectName("GhostButton")
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.clicked.connect(lambda: self.set_path(""))
        lay.addWidget(btn_clear)

    def path(self) -> str:
        return self.path_edit.text().strip()

    def set_path(self, path: str) -> None:
        cleaned = (path or "").strip()
        if cleaned != self.path_edit.text():
            self.path_edit.setText(cleaned)
        else:
            self._path = cleaned
            self.folderChanged.emit(cleaned)

    def _on_text_edited(self, text: str) -> None:
        self._path = text.strip()
        self.folderChanged.emit(self._path)

    def open_dialog(self) -> None:
        start = self.path() if self.path() and Path(self.path()).is_dir() else str(Path.home())
        selected = QFileDialog.getExistingDirectory(self, self.title_lbl.text(), start)
        if selected:
            self.set_path(str(Path(selected)))

    def _set_drag_state(self, active: bool) -> None:
        self.setProperty("dragActive", active)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # noqa: N802
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile() and Path(url.toLocalFile()).is_dir():
                    event.acceptProposedAction()
                    self._set_drag_state(True)
                    return
        event.ignore()

    def dragLeaveEvent(self, event) -> None:  # noqa: N802
        self._set_drag_state(False)
        super().dragLeaveEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:  # noqa: N802
        self._set_drag_state(False)
        for url in event.mimeData().urls():
            if url.isLocalFile():
                p = Path(url.toLocalFile())
                if p.is_dir():
                    self.set_path(str(p))
                    event.acceptProposedAction()
                    return
        event.ignore()


class ThemeSwatchCard(QFrame):
    """Visual mini preview swatch for one of the 6 preset themes."""

    selected = Signal(str)

    def __init__(self, preset: ThemePreset, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.preset = preset
        self._active = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(96)
        self.setMinimumWidth(148)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_active(self, active: bool) -> None:
        self._active = active
        self.update()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.selected.emit(self.preset.id)
        super().mousePressEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)

        path = QPainterPath()
        path.addRoundedRect(r, 12, 12)
        grad = QLinearGradient(r.topLeft(), r.bottomRight())
        grad.setColorAt(0.0, QColor(self.preset.bg_start))
        grad.setColorAt(1.0, QColor(self.preset.bg_end))
        p.fillPath(path, QBrush(grad))

        # Mini glass card preview inside swatch
        card_rect = QRectF(r.left() + 10, r.top() + 10, r.width() - 20, 44)
        card_color = QColor(self.preset.card_color)
        card_color.setAlpha(int(self.preset.card_opacity * 2.55))
        card_path = QPainterPath()
        card_path.addRoundedRect(card_rect, 8, 8)
        p.fillPath(card_path, card_color)
        border_c = QColor(255, 255, 255, 55) if self.preset.is_dark else QColor(15, 23, 42, 35)
        p.setPen(QPen(border_c, 1))
        p.drawPath(card_path)

        # Mini accent pill & text bar inside card
        accent_rect = QRectF(card_rect.right() - 42, card_rect.top() + 14, 30, 14)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self.preset.accent_color))
        p.drawRoundedRect(accent_rect, 5, 5)

        bar_color = QColor(self.preset.text_color)
        bar_color.setAlpha(180)
        p.setBrush(bar_color)
        p.drawRoundedRect(QRectF(card_rect.left() + 10, card_rect.top() + 13, 48, 6), 3, 3)
        bar_color.setAlpha(95)
        p.setBrush(bar_color)
        p.drawRoundedRect(QRectF(card_rect.left() + 10, card_rect.top() + 24, 34, 5), 2.5, 2.5)

        # Label at bottom
        p.setPen(QColor(self.preset.text_color))
        f = QFont(self.font())
        f.setBold(True)
        f.setPointSize(9)
        p.setFont(f)
        text_rect = QRectF(r.left() + 10, r.bottom() - 32, r.width() - 20, 24)
        p.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.preset.name)

        # Outer border (highlighted in accent when selected)
        if self._active:
            p.setPen(QPen(QColor(self.preset.accent_color), 2.5))
        else:
            p.setPen(QPen(border_c, 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)

        p.end()


class ColorPickerRow(QWidget):
    """Individual color picker row combining swatch QColorDialog button + validated HEX input."""

    colorChanged = Signal(str)

    def __init__(self, label: str, initial_hex: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._color = normalize_hex(initial_hex) or "#FFFFFF"

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        lay.setSpacing(10)

        lbl = QLabel(label)
        lbl.setMinimumWidth(145)
        lay.addWidget(lbl)

        self.hex_edit = QLineEdit(self._color)
        self.hex_edit.setMaxLength(7)
        self.hex_edit.setFixedWidth(96)
        self.hex_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.hex_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hex_edit.textChanged.connect(self._on_hex_typed)
        lay.addWidget(self.hex_edit)

        self.swatch_btn = QPushButton()
        self.swatch_btn.setFixedSize(46, 30)
        self.swatch_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.swatch_btn.setToolTip("انتخاب رنگ از پالت")
        self.swatch_btn.clicked.connect(self._open_picker)
        self._paint_swatch()
        lay.addWidget(self.swatch_btn)

        lay.addStretch(1)

    def color(self) -> str:
        return self._color

    def set_color(self, hex_value: str, *, emit: bool = False) -> None:
        norm = normalize_hex(hex_value)
        if not norm:
            return
        self._color = norm
        self.hex_edit.blockSignals(True)
        self.hex_edit.setText(norm)
        self.hex_edit.blockSignals(False)
        self._paint_swatch()
        if emit:
            self.colorChanged.emit(norm)

    def _paint_swatch(self) -> None:
        self.swatch_btn.setStyleSheet(
            f"background-color: {self._color}; border: 1.5px solid rgba(255,255,255,0.45); border-radius: 7px;"
        )

    def _on_hex_typed(self, text: str) -> None:
        if is_valid_hex(text):
            norm = normalize_hex(text)
            if norm and norm != self._color:
                self._color = norm
                self._paint_swatch()
                self.colorChanged.emit(norm)

    def _open_picker(self) -> None:
        chosen = QColorDialog.getColor(QColor(self._color), self, "انتخاب رنگ")
        if chosen.isValid():
            self.set_color(chosen.name().upper(), emit=True)


class PreviewTableWidget(QWidget):
    """Shared preview table with checkboxes, LTR-isolated names, semantic status, search & filters."""

    selectionChanged = Signal(int, int)  # (checked_count, visible_count)

    def __init__(self, parent: QWidget | None = None, *, empty_text: str = "هنوز پیش‌نمایشی ساخته نشده است.") -> None:
        super().__init__(parent)
        self._rows: list[PreviewRow] = []
        self._visible_indices: list[int] = []
        self._status_filter = "all"
        self._updating = False
        self._empty_text = empty_text
        self._is_dark = True

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(10)

        # Toolbar: search + filter chips + select all/none
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("جست‌وجو در نام قدیم، نام جدید یا توضیحات...")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.textChanged.connect(self.refresh_view)
        bar.addWidget(self.search_edit, 1)

        self._filter_btns: dict[str, QPushButton] = {}
        filters = [
            ("all", "همه"),
            ("changed", "تغییریافته"),
            ("unchanged", "بدون تغییر"),
            ("warning", "هشدار"),
            ("error", "خطا"),
        ]
        for key, label in filters:
            b = QPushButton(label)
            b.setObjectName("FilterChip")
            b.setCheckable(True)
            b.setChecked(key == "all")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _c=False, k=key: self._set_filter(k))
            self._filter_btns[key] = b
            bar.addWidget(b)

        root.addLayout(bar)

        # Sub-bar: selection controls + live summary counter
        meta = QHBoxLayout()
        meta.setSpacing(8)
        btn_all = QPushButton("انتخاب همه تغییریافته‌ها")
        btn_all.setObjectName("GhostButton")
        btn_all.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_all.clicked.connect(lambda: self.set_all_checked(True))
        meta.addWidget(btn_all)

        btn_none = QPushButton("لغو انتخاب همه")
        btn_none.setObjectName("GhostButton")
        btn_none.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_none.clicked.connect(lambda: self.set_all_checked(False))
        meta.addWidget(btn_none)

        meta.addStretch(1)
        self.count_lbl = QLabel("۰ مورد")
        self.count_lbl.setObjectName("MutedText")
        meta.addWidget(self.count_lbl)
        root.addLayout(meta)

        # Table widget
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["✓", "نام قدیم", "نام جدید", "وضعیت"])
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._open_context_menu)
        self.table.itemChanged.connect(self._on_item_changed)

        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setColumnWidth(0, 44)
        self.table.setMinimumHeight(230)
        root.addWidget(self.table, 1)

        self.empty_lbl = QLabel(self._empty_text)
        self.empty_lbl.setObjectName("MutedText")
        self.empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.empty_lbl)

    def set_theme_mode(self, is_dark: bool) -> None:
        self._is_dark = is_dark
        self.refresh_view()

    def set_rows(self, rows: list[PreviewRow]) -> None:
        self._rows = list(rows)
        self.refresh_view()

    def rows(self) -> list[PreviewRow]:
        return list(self._rows)

    def checked_rows(self) -> list[PreviewRow]:
        return [r for r in self._rows if r.checked and r.status not in ("error", "unchanged")]

    def checked_indices(self) -> list[int]:
        return [i for i, r in enumerate(self._rows) if r.checked and r.status not in ("error", "unchanged")]

    def set_all_checked(self, state: bool) -> None:
        for i in self._visible_indices:
            r = self._rows[i]
            if r.status in ("error", "unchanged"):
                r.checked = False
            else:
                r.checked = state
        self.refresh_view()

    def _set_filter(self, key: str) -> None:
        self._status_filter = key
        for k, b in self._filter_btns.items():
            b.setChecked(k == key)
        self.refresh_view()

    def _status_color(self, status: str) -> str:
        if status == "ready":
            return "#22C55E" if self._is_dark else "#15803D"
        if status == "warning":
            return "#F59E0B" if self._is_dark else "#B45309"
        if status == "error":
            return "#EF4444" if self._is_dark else "#B91C1C"
        return "#94A3B8" if self._is_dark else "#475569"

    def refresh_view(self) -> None:
        self._updating = True
        try:
            self._visible_indices = filter_preview_rows(
                self._rows, self.search_edit.text(), self._status_filter
            )
            self.table.setRowCount(len(self._visible_indices))
            self.empty_lbl.setVisible(len(self._visible_indices) == 0)
            self.table.setVisible(len(self._visible_indices) > 0 or len(self._rows) > 0)

            mono = QFont("Cascadia Mono", 9)
            mono.setFamilies(["Cascadia Mono", "JetBrains Mono", "Consolas", "Segoe UI"])

            for v_row, real_idx in enumerate(self._visible_indices):
                row = self._rows[real_idx]

                # Checkbox cell
                chk_item = QTableWidgetItem()
                chk_item.setData(Qt.ItemDataRole.UserRole, real_idx)
                flags = Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
                if row.status not in ("error", "unchanged"):
                    flags |= Qt.ItemFlag.ItemIsUserCheckable
                    chk_item.setCheckState(Qt.CheckState.Checked if row.checked else Qt.CheckState.Unchecked)
                else:
                    chk_item.setCheckState(Qt.CheckState.Unchecked)
                chk_item.setFlags(flags)
                chk_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(v_row, 0, chk_item)

                # Old name (LTR isolated so English filenames never reorder in RTL)
                old_item = QTableWidgetItem(ltr_isolate(row.old_name))
                old_item.setFont(mono)
                old_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                old_item.setToolTip(f"{row.folder}\n{row.old_name}" if row.folder else row.old_name)
                self.table.setItem(v_row, 1, old_item)

                # New name (LTR isolated)
                new_item = QTableWidgetItem(ltr_isolate(row.new_name))
                new_item.setFont(mono)
                new_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                new_item.setToolTip(row.detail or row.new_name)
                if row.status == "ready":
                    new_item.setForeground(QColor(self._status_color("ready")))
                self.table.setItem(v_row, 2, new_item)

                # Status badge cell with icon + semantic color
                st_color = self._status_color(row.status)
                st_item = QTableWidgetItem(svg_icon(row.status, st_color, 16), row.status_label)
                st_item.setForeground(QColor(st_color))
                st_item.setToolTip(row.detail or row.status_label)
                st_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(v_row, 3, st_item)

            checked_count = len(self.checked_rows())
            total = len(self._rows)
            shown = len(self._visible_indices)
            self.count_lbl.setText(f"انتخاب‌شده: {checked_count}  |  نمایش: {shown} از {total}")
            self.selectionChanged.emit(checked_count, shown)
        finally:
            self._updating = False

    def _on_item_changed(self, item: QTableWidgetItem) -> None:
        if self._updating or item.column() != 0:
            return
        real_idx = item.data(Qt.ItemDataRole.UserRole)
        if isinstance(real_idx, int) and 0 <= real_idx < len(self._rows):
            row = self._rows[real_idx]
            if row.status in ("error", "unchanged"):
                row.checked = False
            else:
                row.checked = item.checkState() == Qt.CheckState.Checked
            checked_count = len(self.checked_rows())
            self.count_lbl.setText(f"انتخاب‌شده: {checked_count}  |  نمایش: {len(self._visible_indices)} از {len(self._rows)}")
            self.selectionChanged.emit(checked_count, len(self._visible_indices))

    def _open_context_menu(self, pos) -> None:
        item = self.table.itemAt(pos)
        if item is None:
            return
        v_row = item.row()
        if v_row < 0 or v_row >= len(self._visible_indices):
            return
        row = self._rows[self._visible_indices[v_row]]
        menu = QMenu(self)
        act_old = menu.addAction("کپی نام قدیم")
        act_new = menu.addAction("کپی نام جدید")
        act_path = menu.addAction("کپی مسیر پوشه") if row.folder else None
        chosen = menu.exec(self.table.viewport().mapToGlobal(pos))
        cb = QGuiApplication.clipboard()
        if chosen == act_old:
            cb.setText(row.old_name)
        elif chosen == act_new:
            cb.setText(row.new_name)
        elif act_path is not None and chosen == act_path:
            cb.setText(row.folder)


class ConfirmActionDialog(QDialog):
    """Explicit confirmation dialog shown before ANY real file modification or deletion."""

    def __init__(
        self,
        title: str,
        summary_text: str,
        *,
        danger: bool = False,
        extra_warning: str = "",
        confirm_label: str = "تأیید و اعمال",
        theme: ThemeConfig | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setModal(True)
        self.setMinimumWidth(460)
        self._theme = (theme or default_theme()).clamped()

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setObjectName("GlassCard")
        card.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        card.setStyleSheet(
            f"QFrame#GlassCard {{ background-color: {self._theme.card_color}; "
            f"border: 1px solid {'#EF4444' if danger else self._theme.accent_color}; "
            f"border-radius: {self._theme.corner_radius}px; }}"
        )
        root.addWidget(card)

        lay = QVBoxLayout(card)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)

        head = QHBoxLayout()
        icon_name = "error" if danger else "warning"
        icon_col = "#EF4444" if danger else "#F59E0B"
        ic = QLabel()
        ic.setPixmap(svg_icon(icon_name, icon_col, 26).pixmap(QSize(26, 26)))
        head.addWidget(ic)
        t_lbl = QLabel(title)
        t_lbl.setObjectName("PageTitle")
        head.addWidget(t_lbl, 1)
        lay.addLayout(head)

        body_lbl = QLabel(summary_text)
        body_lbl.setWordWrap(True)
        lay.addWidget(body_lbl)

        self._ack_box: QCheckBox | None = None
        if extra_warning:
            warn_box = QFrame()
            warn_box.setObjectName("WarningBanner")
            wl = QVBoxLayout(warn_box)
            wl.setContentsMargins(12, 10, 12, 10)
            wlbl = QLabel(extra_warning)
            wlbl.setWordWrap(True)
            wlbl.setObjectName("StatusError" if danger else "StatusWarning")
            wl.addWidget(wlbl)
            lay.addWidget(warn_box)

        if danger:
            self._ack_box = QCheckBox("متوجه هستم که این عملیات ممکن است فایل‌ها را دائمی حذف کند.")
            self._ack_box.toggled.connect(self._update_ok)
            lay.addWidget(self._ack_box)

        btns = QHBoxLayout()
        btns.setSpacing(10)
        btns.addStretch(1)
        cancel_btn = QPushButton("انصراف")
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(cancel_btn)

        self.ok_btn = QPushButton(confirm_label)
        self.ok_btn.setObjectName("DangerButton" if danger else "SuccessButton")
        self.ok_btn.clicked.connect(self.accept)
        self.ok_btn.setEnabled(not danger)
        btns.addWidget(self.ok_btn)
        lay.addLayout(btns)

    def _update_ok(self, checked: bool) -> None:
        self.ok_btn.setEnabled(checked)

    @staticmethod
    def ask(
        parent: QWidget,
        title: str,
        summary_text: str,
        *,
        danger: bool = False,
        extra_warning: str = "",
        confirm_label: str = "تأیید و اعمال",
        theme: ThemeConfig | None = None,
    ) -> bool:
        dlg = ConfirmActionDialog(
            title,
            summary_text,
            danger=danger,
            extra_warning=extra_warning,
            confirm_label=confirm_label,
            theme=theme,
            parent=parent,
        )
        return dlg.exec() == QDialog.DialogCode.Accepted


class LogDrawer(QFrame):
    """Collapsible live UTF-8 log viewer anchored in the bottom action bar."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("GlassSubtle")
        self.setVisible(False)
        self.setMaximumHeight(200)
        self.setMinimumHeight(130)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(6)

        head = QHBoxLayout()
        lbl = QLabel("گزارش زنده عملیات")
        lbl.setObjectName("SectionTitle")
        head.addWidget(lbl)
        head.addStretch(1)

        btn_copy = QPushButton("کپی گزارش")
        btn_copy.setObjectName("GhostButton")
        btn_copy.clicked.connect(self._copy_all)
        head.addWidget(btn_copy)

        btn_clear = QPushButton("پاک کردن")
        btn_clear.setObjectName("GhostButton")
        btn_clear.clicked.connect(self.clear)
        head.addWidget(btn_clear)
        lay.addLayout(head)

        self.console = QPlainTextEdit()
        self.console.setObjectName("LogConsole")
        self.console.setReadOnly(True)
        self.console.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.console.setMaximumBlockCount(2500)
        lay.addWidget(self.console, 1)

    def append_line(self, line: str) -> None:
        self.console.appendPlainText(line)
        sb = self.console.verticalScrollBar()
        sb.setValue(sb.maximum())

    def clear(self) -> None:
        self.console.clear()

    def _copy_all(self) -> None:
        QGuiApplication.clipboard().setText(self.console.toPlainText())
