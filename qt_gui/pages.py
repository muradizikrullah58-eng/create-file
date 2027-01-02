"""All 8 Glassmorphism RTL pages for the PySide6 desktop application."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from qt_gui.core_logic import (
    APP_SETTINGS_DIR,
    AUTOPILOT_CONFIG_PATH,
    TG_CONFIG_PATH,
    PreviewRow,
    build_anime_command_args,
    export_rows_csv,
    load_autopilot_settings,
    load_channels_safe,
    save_autopilot_settings,
    save_channels_preserve_secrets,
    validate_channel,
)
from qt_gui.icons import icon_size, svg_icon
from qt_gui.theme_engine import (
    PRESET_THEMES,
    ThemeConfig,
    default_theme,
    evaluate_readability,
    theme_from_preset,
)
from qt_gui.widgets import (
    ColorPickerRow,
    DropFolderCard,
    GlassCard,
    PreviewTableWidget,
    PrimaryGlowButton,
    ThemeSwatchCard,
)


def _scroll_wrap(inner: QWidget) -> QScrollArea:
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.Shape.NoFrame)
    sa.setWidget(inner)
    return sa


def _open_path_in_os(path: Path) -> None:
    try:
        path.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception:
        pass


class BasePage(QWidget):
    """Common interface implemented by each sidebar page."""

    requestCommand = Signal(str, str, list, bool, bool, str)
    # (page_id, tool, args, is_go, is_danger, confirm_summary)
    requestUnifyPreview = Signal(str, dict)
    requestUnifyApply = Signal()
    requestUnifyUndo = Signal()
    navigateTo = Signal(str)
    folderSynced = Signal(str)
    statusToast = Signal(str, str)  # (message, level: info|success|warning|error)

    page_id: str = "base"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._cards: list[GlassCard] = []
        self._glow_btns: list[PrimaryGlowButton] = []
        self.preview_table: PreviewTableWidget | None = None

    def register_card(self, card: GlassCard) -> GlassCard:
        self._cards.append(card)
        return card

    def register_glow(self, btn: PrimaryGlowButton) -> PrimaryGlowButton:
        self._glow_btns.append(btn)
        return btn

    def apply_theme(self, theme: ThemeConfig) -> None:
        for card in self._cards:
            card.update_shadow(theme.shadow_intensity, theme.is_dark)
        for btn in self._glow_btns:
            btn.set_accent(theme.accent_color)
        if self.preview_table is not None:
            self.preview_table.set_theme_mode(theme.is_dark)

    def set_folder(self, path: str) -> None:
        pass

    def trigger_confirm_apply(self) -> None:
        pass

    def set_preview_rows(self, rows: list[PreviewRow]) -> None:
        if self.preview_table is not None:
            self.preview_table.set_rows(rows)


class HomePage(BasePage):
    page_id = "home"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(6, 4, 6, 14)
        lay.setSpacing(14)

        # Hero Card
        hero = self.register_card(GlassCard())
        hl = QVBoxLayout(hero)
        hl.setContentsMargins(24, 22, 24, 22)
        hl.setSpacing(14)

        title = QLabel("مدیریت هوشمند آرشیو انیمه و مانهوا")
        title.setObjectName("PageTitle")
        sub = QLabel(
            "ابتدا پوشه را انتخاب کنید تا پیش‌نمایش دقیق ساخته شود؛ هیچ فایلی بدون تأیید شما تغییر نمی‌کند."
        )
        sub.setObjectName("MutedText")
        sub.setWordWrap(True)
        hl.addWidget(title)
        hl.addWidget(sub)

        self.folder_card = DropFolderCard("پوشه اصلی آرشیو انیمه / مانهوا")
        self.folder_card.folderChanged.connect(self.folderSynced.emit)
        hl.addWidget(self.folder_card)

        self.hero_btn = self.register_glow(PrimaryGlowButton("انجام خودکار همه (ابتدا پیش‌نمایش)", hero=True))
        self.hero_btn.setIcon(svg_icon("play", "#0F172A", 22))
        self.hero_btn.setIconSize(icon_size(22))
        self.hero_btn.clicked.connect(self._run_preview)
        hl.addWidget(self.hero_btn)

        # Quick step toggles (synced with autopilot.json)
        self.step_checks: dict[str, QCheckBox] = {}
        opts_card = GlassCard(subtle=True)
        og = QGridLayout(opts_card)
        og.setContentsMargins(14, 12, 14, 12)
        og.setSpacing(10)
        steps = [
            ("auto", "انتقال و مرتب‌سازی خودکار"),
            ("fixnames", "اصلاح نام پوشه‌ها"),
            ("dupes", "ادغام تکراری‌ها"),
            ("covers", "دانلود کاور و آیکن"),
            ("episodes", "بررسی قسمت‌های جاافتاده"),
            ("fetch", "دریافت از تلگرام"),
            ("clean", "پاکسازی با SHA-256"),
            ("include_rename", "یکسان‌سازی نام قسمت‌ها"),
        ]
        cfg = load_autopilot_settings()
        for idx, (key, label) in enumerate(steps):
            cb = QCheckBox(label)
            cb.setChecked(bool(cfg.get(key, False)))
            cb.toggled.connect(self._save_steps)
            self.step_checks[key] = cb
            og.addWidget(cb, idx // 4, idx % 4)
        hl.addWidget(opts_card)
        lay.addWidget(hero)

        # KPI Summary Strip
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.kpi_ready = self._kpi_box("آماده اعمال", "0", "#22C55E")
        self.kpi_warn = self._kpi_box("نیاز به بررسی", "0", "#F59E0B")
        self.kpi_err = self._kpi_box("خطا / فایل خراب", "0", "#EF4444")
        self.kpi_same = self._kpi_box("بدون تغییر", "0", "#94A3B8")
        for box in (self.kpi_ready[0], self.kpi_warn[0], self.kpi_err[0], self.kpi_same[0]):
            kpi_row.addWidget(box, 1)
        lay.addLayout(kpi_row)

        # Preview Card
        prev_card = self.register_card(GlassCard())
        pl = QVBoxLayout(prev_card)
        pl.setContentsMargins(18, 16, 18, 16)
        pl.setSpacing(10)
        ph = QLabel("پیش‌نمایش تغییرات خودکار")
        ph.setObjectName("SectionTitle")
        pl.addWidget(ph)
        self.preview_table = PreviewTableWidget(empty_text="دکمه «انجام خودکار همه» را بزنید تا پیش‌نمایش ساخته شود.")
        pl.addWidget(self.preview_table)
        lay.addWidget(prev_card, 1)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(_scroll_wrap(content))

    def _kpi_box(self, label: str, value: str, color: str) -> tuple[GlassCard, QLabel]:
        card = self.register_card(GlassCard())
        cl = QVBoxLayout(card)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(4)
        v = QLabel(value)
        v.setStyleSheet(f"font-size: 18pt; font-weight: 700; color: {color};")
        l = QLabel(label)
        l.setObjectName("MutedText")
        cl.addWidget(v)
        cl.addWidget(l)
        return card, v

    def reload_autopilot_checks(self) -> None:
        cfg = load_autopilot_settings()
        for key, cb in self.step_checks.items():
            cb.blockSignals(True)
            cb.setChecked(bool(cfg.get(key, False)))
            cb.blockSignals(False)

    def _save_steps(self) -> None:
        cfg = load_autopilot_settings()
        for key, cb in self.step_checks.items():
            cfg[key] = cb.isChecked()
        save_autopilot_settings(cfg)

    def _current_opts(self) -> dict[str, Any]:
        cfg = load_autopilot_settings()
        for key, cb in self.step_checks.items():
            cfg[key] = cb.isChecked()
        return cfg

    def _run_preview(self) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا یک پوشه معتبر انتخاب کنید.", "warning")
            return
        args = build_anime_command_args("autopilot", folder, go=False, options=self._current_opts())
        self.requestCommand.emit(self.page_id, "anime_all", args, False, False, "")

    def trigger_confirm_apply(self) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("پوشه معتبر انتخاب نشده است.", "warning")
            return
        opts = self._current_opts()
        args = build_anime_command_args("autopilot", folder, go=True, options=opts)
        cnt = len(self.preview_table.checked_rows()) if self.preview_table else 0
        summary = f"عملیات خودکار روی پوشه انتخاب‌شده اجرا می‌شود ({cnt} مورد آماده در پیش‌نمایش فعلی)."
        self.requestCommand.emit(self.page_id, "anime_all", args, True, False, summary)

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)

    def set_preview_rows(self, rows: list[PreviewRow]) -> None:
        super().set_preview_rows(rows)
        self.kpi_ready[1].setText(str(sum(1 for r in rows if r.status == "ready")))
        self.kpi_warn[1].setText(str(sum(1 for r in rows if r.status == "warning")))
        self.kpi_err[1].setText(str(sum(1 for r in rows if r.status == "error")))
        self.kpi_same[1].setText(str(sum(1 for r in rows if r.status == "unchanged")))


class UnifyPage(BasePage):
    page_id = "unify"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(6, 4, 6, 14)
        lay.setSpacing(14)

        head = self.register_card(GlassCard())
        hl = QVBoxLayout(head)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        t = QLabel("یکسان‌سازی نام قسمت‌ها و چپترها")
        t.setObjectName("PageTitle")
        hl.addWidget(t)

        # Naming format info banner
        info = QFrame()
        info.setObjectName("InfoBanner")
        il = QVBoxLayout(info)
        il.setContentsMargins(14, 10, 14, 10)
        il.setSpacing(4)
        fmt1 = QLabel("ویدیو:  \u2066@AniPlus_Name_Quality_SubType_EpXX.mkv\u2069")
        fmt1.setObjectName("MonoText")
        fmt2 = QLabel("مانهوا:  \u2066@AniPlus_Name_Ch05.zip\u2069")
        fmt2.setObjectName("MonoText")
        il.addWidget(fmt1)
        il.addWidget(fmt2)
        hl.addWidget(info)

        self.folder_card = DropFolderCard("پوشه قسمت‌ها یا مانهوا")
        self.folder_card.folderChanged.connect(self.folderSynced.emit)
        hl.addWidget(self.folder_card)

        opts = QHBoxLayout()
        opts.setSpacing(10)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("نام دلخواه اثر (اختیاری)")
        self.name_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        opts.addWidget(QLabel("نام:"))
        opts.addWidget(self.name_edit, 1)

        self.sub_combo = QComboBox()
        self.sub_combo.addItem("خودکار", "")
        self.sub_combo.addItem("SoftSub", "SoftSub")
        self.sub_combo.addItem("HardSub", "HardSub")
        self.sub_combo.addItem("Sub", "Sub")
        opts.addWidget(QLabel("زیرنویس:"))
        opts.addWidget(self.sub_combo)

        self.pad_spin = QSpinBox()
        self.pad_spin.setRange(0, 5)
        self.pad_spin.setSpecialValueText("خودکار")
        opts.addWidget(QLabel("تعداد رقم:"))
        opts.addWidget(self.pad_spin)

        self.probe_chk = QCheckBox("تشخیص واقعی کیفیت (ffprobe)")
        self.probe_chk.setChecked(True)
        opts.addWidget(self.probe_chk)
        hl.addLayout(opts)

        btn_row = QHBoxLayout()
        self.prev_btn = self.register_glow(PrimaryGlowButton("ساخت پیش‌نمایش تغییر نام"))
        self.prev_btn.setIcon(svg_icon("search", "#0F172A", 18))
        self.prev_btn.setIconSize(icon_size(18))
        self.prev_btn.clicked.connect(self._on_preview)
        btn_row.addWidget(self.prev_btn)
        btn_row.addStretch(1)
        hl.addLayout(btn_row)
        lay.addWidget(head)

        table_card = self.register_card(GlassCard())
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(18, 16, 18, 16)
        self.preview_table = PreviewTableWidget(empty_text="پوشه را انتخاب کنید و «ساخت پیش‌نمایش» را بزنید.")
        tl.addWidget(self.preview_table)
        lay.addWidget(table_card, 1)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(_scroll_wrap(content))

    def _on_preview(self) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا پوشه قسمت‌ها را انتخاب کنید.", "warning")
            return
        options = {
            "name": self.name_edit.text().strip(),
            "sub": str(self.sub_combo.currentData() or ""),
            "pad": int(self.pad_spin.value()),
            "probe": self.probe_chk.isChecked(),
        }
        self.requestUnifyPreview.emit(folder, options)

    def trigger_confirm_apply(self) -> None:
        self.requestUnifyApply.emit()

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)


class MovePage(BasePage):
    page_id = "move"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._last_cmd = "auto"
        self._last_opts: dict[str, Any] = {}

        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(6, 4, 6, 14)
        lay.setSpacing(14)

        head = self.register_card(GlassCard())
        hl = QVBoxLayout(head)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        t = QLabel("انتقال، مرتب‌سازی و اصلاح نام پوشه‌ها")
        t.setObjectName("PageTitle")
        hl.addWidget(t)

        self.folder_card = DropFolderCard("پوشه مقصد آرشیو")
        self.folder_card.folderChanged.connect(self.folderSynced.emit)
        hl.addWidget(self.folder_card)

        self.new_in_card = DropFolderCard(
            "پوشه دانلودهای جدید (--new-in، اختیاری)",
            "اگر خالی باشد، فایل‌های جدید داخل همان پوشه مقصد بررسی می‌شوند",
        )
        hl.addWidget(self.new_in_card)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._tab_auto(), "AUTO (هوشمند)")
        self.tabs.addTab(self._tab_move(), "MOVE")
        self.tabs.addTab(self._tab_sort(), "SORT")
        self.tabs.addTab(self._tab_newfolders(), "NEW FOLDERS")
        self.tabs.addTab(self._tab_fixnames(), "FIXNAMES")
        hl.addWidget(self.tabs)
        lay.addWidget(head)

        table_card = self.register_card(GlassCard())
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(18, 16, 18, 16)
        self.preview_table = PreviewTableWidget(empty_text="یکی از عملیات‌های بالا را برای پیش‌نمایش اجرا کنید.")
        tl.addWidget(self.preview_table)
        lay.addWidget(table_card, 1)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(_scroll_wrap(content))

    def _make_prev_btn(self, text: str, cb) -> PrimaryGlowButton:
        b = self.register_glow(PrimaryGlowButton(text))
        b.setIcon(svg_icon("search", "#0F172A", 16))
        b.setIconSize(icon_size(16))
        b.clicked.connect(cb)
        return b

    def _tab_auto(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        self.auto_official = QCheckBox("استفاده از نام رسمی (--official-name)")
        self.auto_no_tg = QCheckBox("بدون اتصال به تلگرام (--no-telegram)")
        l.addWidget(self.auto_official)
        l.addWidget(self.auto_no_tg)
        l.addWidget(self._make_prev_btn("پیش‌نمایش AUTO", lambda: self._launch("auto", False)))
        l.addStretch(1)
        return w

    def _tab_move(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        self.move_online = QCheckBox("جست‌وجوی آنلاین (--online)")
        self.move_online.setChecked(True)
        l.addWidget(self.move_online)
        l.addWidget(self._make_prev_btn("پیش‌نمایش MOVE", lambda: self._launch("move", False)))
        l.addStretch(1)
        return w

    def _tab_sort(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        self.sort_online = QCheckBox("جست‌وجوی آنلاین (--online)")
        self.sort_online.setChecked(True)
        l.addWidget(self.sort_online)
        l.addWidget(self._make_prev_btn("پیش‌نمایش SORT", lambda: self._launch("sort", False)))
        l.addStretch(1)
        return w

    def _tab_newfolders(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        self.nf_create = QCheckBox("ساخت پوشه جدید (--create)")
        self.nf_create.setChecked(True)
        self.nf_keep = QCheckBox("حفظ نام اصلی (--keep-name)")
        l.addWidget(self.nf_create)
        l.addWidget(self.nf_keep)
        l.addWidget(self._make_prev_btn("پیش‌نمایش NEW FOLDERS", lambda: self._launch("newfolders", False)))
        l.addStretch(1)
        return w

    def _tab_fixnames(self) -> QWidget:
        w = QWidget()
        l = QVBoxLayout(w)
        self.fx_offline = QCheckBox("حالت آفلاین (--offline)")
        l.addWidget(self.fx_offline)
        l.addWidget(self._make_prev_btn("پیش‌نمایش FIXNAMES", lambda: self._launch("fixnames", False)))
        l.addStretch(1)
        return w

    def _gather_opts(self, cmd: str) -> dict[str, Any]:
        if cmd == "auto":
            return {
                "new_in": self.new_in_card.path(),
                "official_name": self.auto_official.isChecked(),
                "no_online": self.auto_no_tg.isChecked(),
            }
        if cmd == "move":
            return {"online": self.move_online.isChecked()}
        if cmd == "sort":
            return {"online": self.sort_online.isChecked()}
        if cmd == "newfolders":
            return {"create": self.nf_create.isChecked(), "keep_name": self.nf_keep.isChecked()}
        if cmd == "fixnames":
            return {"offline": self.fx_offline.isChecked()}
        return {}

    def _launch(self, cmd: str, go: bool) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا پوشه آرشیو را انتخاب کنید.", "warning")
            return
        self._last_cmd = cmd
        self._last_opts = self._gather_opts(cmd)
        args = build_anime_command_args(cmd, folder, go=go, options=self._last_opts)
        summary = f"عملیات {cmd.upper()} روی پوشه انتخاب‌شده اجرا می‌شود."
        self.requestCommand.emit(self.page_id, "anime_all", args, go, False, summary)

    def trigger_confirm_apply(self) -> None:
        self._launch(self._last_cmd, True)

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)


class CoversPage(BasePage):
    page_id = "covers"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._last_cmd = "covers"

        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(6, 4, 6, 14)
        lay.setSpacing(14)

        head = self.register_card(GlassCard())
        hl = QVBoxLayout(head)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        t = QLabel("کاور و آیکن پوشه‌ها")
        t.setObjectName("PageTitle")
        hl.addWidget(t)

        self.folder_card = DropFolderCard("پوشه آرشیو برای کاور و آیکن")
        self.folder_card.folderChanged.connect(self._on_folder_changed)
        hl.addWidget(self.folder_card)

        row = QHBoxLayout()
        row.setSpacing(12)
        row.addWidget(QLabel("منبع کاور:"))
        self.source_combo = QComboBox()
        self.source_combo.addItem("همه منابع (پیشنهادی)", "all")
        self.source_combo.addItem("فقط تلگرام", "telegram_only")
        self.source_combo.addItem("فقط سایت‌ها", "site_only")
        row.addWidget(self.source_combo)

        self.refresh_chk = QCheckBox("دریافت مجدد (--refresh)")
        self.icons_chk = QCheckBox("ساخت آیکن پوشه (--icons)")
        self.icons_chk.setChecked(True)
        row.addWidget(self.refresh_chk)
        row.addWidget(self.icons_chk)
        row.addStretch(1)
        hl.addLayout(row)

        btns = QHBoxLayout()
        btn_cov = self.register_glow(PrimaryGlowButton("پیش‌نمایش کاورها (COVERS)"))
        btn_cov.clicked.connect(lambda: self._run("covers", False))
        btns.addWidget(btn_cov)

        btn_ico = QPushButton("پیش‌نمایش آیکن‌ها (ICONS)")
        btn_ico.clicked.connect(lambda: self._run("icons", False))
        btns.addWidget(btn_ico)

        btn_scan = QPushButton("بازخوانی کاورهای موجود")
        btn_scan.setIcon(svg_icon("refresh", "#FFFFFF", 16))
        btn_scan.setIconSize(icon_size(16))
        btn_scan.clicked.connect(self.scan_local_covers)
        btns.addWidget(btn_scan)
        btns.addStretch(1)
        hl.addLayout(btns)
        lay.addWidget(head)

        # Thumbnail Gallery Card
        gal_card = self.register_card(GlassCard())
        gl = QVBoxLayout(gal_card)
        gl.setContentsMargins(18, 16, 18, 16)
        self.gal_title = QLabel("پیش‌نمایش کاورهای فعلی پوشه")
        self.gal_title.setObjectName("SectionTitle")
        gl.addWidget(self.gal_title)

        self.gal_grid_host = QWidget()
        self.gal_grid = QGridLayout(self.gal_grid_host)
        self.gal_grid.setSpacing(10)
        gl.addWidget(self.gal_grid_host)
        lay.addWidget(gal_card)

        table_card = self.register_card(GlassCard())
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(18, 16, 18, 16)
        self.preview_table = PreviewTableWidget(empty_text="پیش‌نمایش دریافت کاور یا آیکن اینجا نمایش داده می‌شود.")
        tl.addWidget(self.preview_table)
        lay.addWidget(table_card, 1)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(_scroll_wrap(content))

    def _on_folder_changed(self, path: str) -> None:
        self.folderSynced.emit(path)
        self.scan_local_covers()

    def scan_local_covers(self) -> None:
        while self.gal_grid.count():
            item = self.gal_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        folder = Path(self.folder_card.path()) if self.folder_card.path() else None
        if not folder or not folder.is_dir():
            self.gal_title.setText("پیش‌نمایش کاورهای فعلی پوشه")
            return

        found: list[tuple[str, Path]] = []
        cover_names = ("cover.jpg", "cover.png", "poster.jpg", "poster.png", "folder.jpg", "folder.png")
        try:
            for sub in sorted(p for p in folder.iterdir() if p.is_dir())[:40]:
                for cname in cover_names:
                    img = sub / cname
                    if img.is_file():
                        found.append((sub.name, img))
                        break
                if len(found) >= 12:
                    break
        except Exception:
            pass

        self.gal_title.setText(f"پیش‌نمایش کاورهای فعلی پوشه ({len(found)} نمونه)")
        if not found:
            lbl = QLabel("هنوز کاوری در زیرپوشه‌های سطح اول پیدا نشد.")
            lbl.setObjectName("MutedText")
            self.gal_grid.addWidget(lbl, 0, 0)
            return

        for idx, (name, img_path) in enumerate(found):
            box = GlassCard(subtle=True)
            bl = QVBoxLayout(box)
            bl.setContentsMargins(6, 6, 6, 6)
            bl.setSpacing(4)
            pic = QLabel()
            pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pm = QPixmap(str(img_path))
            if not pm.isNull():
                pic.setPixmap(pm.scaled(110, 148, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            else:
                pic.setText("—")
            cap = QLabel(name[:18] + ("…" if len(name) > 18 else ""))
            cap.setObjectName("MutedText")
            cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cap.setToolTip(name)
            bl.addWidget(pic)
            bl.addWidget(cap)
            self.gal_grid.addWidget(box, idx // 4, idx % 4)

    def _run(self, cmd: str, go: bool) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا پوشه آرشیو را انتخاب کنید.", "warning")
            return
        self._last_cmd = cmd
        mode = str(self.source_combo.currentData())
        opts = {
            "telegram_only": mode == "telegram_only",
            "site_only": mode == "site_only",
            "refresh": self.refresh_chk.isChecked(),
            "with_icons": self.icons_chk.isChecked(),
            "force": self.refresh_chk.isChecked(),
        }
        args = build_anime_command_args(cmd, folder, go=go, options=opts)
        summary = f"دانلود و اعمال {'کاورها' if cmd == 'covers' else 'آیکن‌ها'} روی پوشه انتخاب‌شده."
        self.requestCommand.emit(self.page_id, "anime_all", args, go, False, summary)

    def trigger_confirm_apply(self) -> None:
        self._run(self._last_cmd, True)

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)


class MissingPage(BasePage):
    page_id = "missing"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(6, 4, 6, 14)
        lay.setSpacing(14)

        head = self.register_card(GlassCard())
        hl = QVBoxLayout(head)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        t = QLabel("قسمت‌ها و چپترهای جاافتاده")
        t.setObjectName("PageTitle")
        hl.addWidget(t)

        self.folder_card = DropFolderCard("پوشه آرشیو برای بررسی کمبودها")
        self.folder_card.folderChanged.connect(self.folderSynced.emit)
        hl.addWidget(self.folder_card)

        opts = QHBoxLayout()
        self.only_airing = QCheckBox("فقط در حال پخش (--only-airing)")
        self.offline_chk = QCheckBox("بررسی آفلاین (--offline)")
        opts.addWidget(self.only_airing)
        opts.addWidget(self.offline_chk)
        opts.addStretch(1)
        hl.addLayout(opts)

        btns = QHBoxLayout()
        b_ep = self.register_glow(PrimaryGlowButton("بررسی قسمت‌ها (EPISODES)"))
        b_ep.clicked.connect(lambda: self._run("episodes"))
        btns.addWidget(b_ep)

        b_air = QPushButton("در حال پخش (AIRING)")
        b_air.clicked.connect(lambda: self._run("airing"))
        btns.addWidget(b_air)

        b_mis = QPushButton("آثار جاافتاده (MISSING)")
        b_mis.clicked.connect(lambda: self._run("missing"))
        btns.addWidget(b_mis)

        b_mdc = QPushButton("MARVEL / DC")
        b_mdc.clicked.connect(lambda: self._run("marveldc"))
        btns.addWidget(b_mdc)
        hl.addLayout(btns)

        act_row = QHBoxLayout()
        btn_csv = QPushButton("خروجی CSV")
        btn_csv.setIcon(svg_icon("download", "#FFFFFF", 16))
        btn_csv.setIconSize(icon_size(16))
        btn_csv.clicked.connect(self._export_csv)
        act_row.addWidget(btn_csv)

        btn_tg = QPushButton("رفتن به دریافت از تلگرام")
        btn_tg.setIcon(svg_icon("telegram", "#29B6F6", 16))
        btn_tg.setIconSize(icon_size(16))
        btn_tg.clicked.connect(lambda: self.navigateTo.emit("telegram"))
        act_row.addWidget(btn_tg)
        act_row.addStretch(1)
        hl.addLayout(act_row)
        lay.addWidget(head)

        table_card = self.register_card(GlassCard())
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(18, 16, 18, 16)
        self.preview_table = PreviewTableWidget(empty_text="برای دیدن گزارش قسمت‌های جاافتاده یکی از دکمه‌ها را بزنید.")
        tl.addWidget(self.preview_table)
        lay.addWidget(table_card, 1)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(_scroll_wrap(content))

    def _run(self, cmd: str) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا پوشه آرشیو را انتخاب کنید.", "warning")
            return
        args = build_anime_command_args(
            cmd,
            folder,
            go=False,
            options={"only_airing": self.only_airing.isChecked(), "offline": self.offline_chk.isChecked()},
        )
        self.requestCommand.emit(self.page_id, "anime_all", args, False, False, "")

    def _export_csv(self) -> None:
        if not self.preview_table or not self.preview_table.rows():
            self.statusToast.emit("هیچ ردیفی برای خروجی CSV وجود ندارد.", "warning")
            return
        path, _ = QFileDialog.getSaveFileName(self, "ذخیره گزارش CSV", "missing_report.csv", "CSV (*.csv)")
        if path:
            cnt = export_rows_csv(self.preview_table.rows(), Path(path))
            self.statusToast.emit(f"گزارش CSV ذخیره شد ({cnt} ردیف).", "success")

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)


class DuplicatesPage(BasePage):
    page_id = "dupes"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._last_cmd = "dupes"

        content = QWidget()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(6, 4, 6, 14)
        lay.setSpacing(14)

        head = self.register_card(GlassCard())
        hl = QVBoxLayout(head)
        hl.setContentsMargins(20, 18, 20, 18)
        hl.setSpacing(12)

        t = QLabel("یافتن و ادغام تکراری‌ها")
        t.setObjectName("PageTitle")
        hl.addWidget(t)

        self.folder_card = DropFolderCard("پوشه آرشیو برای بررسی تکراری‌ها")
        self.folder_card.folderChanged.connect(self.folderSynced.emit)
        hl.addWidget(self.folder_card)

        warn = QFrame()
        warn.setObjectName("WarningBanner")
        wl = QVBoxLayout(warn)
        wl.setContentsMargins(12, 10, 12, 10)
        self.delete_dups_chk = QCheckBox("حذف دائمی فایل‌های تکراری (--delete-dups) — به‌صورت پیش‌فرض خاموش و ایمن است")
        self.delete_dups_chk.setChecked(False)
        wl.addWidget(self.delete_dups_chk)
        hl.addWidget(warn)

        btns = QHBoxLayout()
        b_dupes = self.register_glow(PrimaryGlowButton("پیش‌نمایش ادغام پوشه‌های تکراری (DUPES)"))
        b_dupes.clicked.connect(lambda: self._run("dupes", False))
        btns.addWidget(b_dupes)

        b_clean = QPushButton("پیش‌نمایش پاکسازی با SHA-256 (CLEAN)")
        b_clean.clicked.connect(lambda: self._run("clean", False))
        btns.addWidget(b_clean)
        btns.addStretch(1)
        hl.addLayout(btns)
        lay.addWidget(head)

        table_card = self.register_card(GlassCard())
        tl = QVBoxLayout(table_card)
        tl.setContentsMargins(18, 16, 18, 16)
        self.preview_table = PreviewTableWidget(empty_text="پیش‌نمایش تکراری‌ها اینجا نمایش داده می‌شود.")
        tl.addWidget(self.preview_table)
        lay.addWidget(table_card, 1)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(_scroll_wrap(content))

    def _run(self, cmd: str, go: bool) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا پوشه آرشیو را انتخاب کنید.", "warning")
            return
        self._last_cmd = cmd
        danger = go and self.delete_dups_chk.isChecked()
        args = build_anime_command_args(cmd, folder, go=go, options={"delete_dups": self.delete_dups_chk.isChecked()})
        summary = (
            "ادغام پوشه‌های تکراری یا پاکسازی فایل‌های هم‌محتوا (SHA-256) اجرا می‌شود."
            if not danger
            else "گزینه حذف دائمی فایل‌های تکراری فعال است! پیش از ادامه مطمئن شوید."
        )
        self.requestCommand.emit(self.page_id, "anime_all", args, go, danger, summary)

    def trigger_confirm_apply(self) -> None:
        self._run(self._last_cmd, True)

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)


class TelegramPage(BasePage):
    page_id = "telegram"

    def __init__(self, default_channels: list[str], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._default_channels = list(default_channels)
        self._channels: list[dict[str, Any]] = []
        self._has_auth = False
        self._loading_list = False

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 10)
        root.setSpacing(12)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_channels_tab(), "مدیریت کانال‌ها")
        self.tabs.addTab(self._build_fetch_tab(), "دریافت از تلگرام (FETCH)")
        root.addWidget(self.tabs, 1)

        self.reload_channels()

    def _build_channels_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 10, 4, 4)
        lay.setSpacing(12)

        top = self.register_card(GlassCard())
        tl = QVBoxLayout(top)
        tl.setContentsMargins(18, 16, 18, 16)
        tl.setSpacing(10)

        head = QHBoxLayout()
        t = QLabel("مدیریت مستقیم کانال‌های تلگرام")
        t.setObjectName("PageTitle")
        head.addWidget(t)
        head.addStretch(1)
        self.auth_lbl = QLabel("وضعیت احراز هویت: نامشخص")
        self.auth_lbl.setObjectName("MutedText")
        head.addWidget(self.auth_lbl)
        tl.addLayout(head)

        note = QLabel("اطلاعات محرمانه (api_id، api_hash، proxy) هرگز نمایش داده یا بازنویسی نمی‌شوند.")
        note.setObjectName("MutedText")
        tl.addWidget(note)

        # Single add
        add_row = QHBoxLayout()
        self.add_edit = QLineEdit()
        self.add_edit.setPlaceholderText("@ChannelName یا لینک t.me/... یا شناسه عددی")
        self.add_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.add_edit.returnPressed.connect(self._add_single)
        add_row.addWidget(self.add_edit, 1)

        btn_add = self.register_glow(PrimaryGlowButton("افزودن کانال"))
        btn_add.clicked.connect(self._add_single)
        add_row.addWidget(btn_add)
        tl.addLayout(add_row)

        # Bulk paste
        self.bulk_edit = QPlainTextEdit()
        self.bulk_edit.setPlaceholderText("افزودن گروهی: هر کانال در یک خط یا جداشده با ویرگول")
        self.bulk_edit.setMaximumHeight(68)
        self.bulk_edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        tl.addWidget(self.bulk_edit)

        bulk_btns = QHBoxLayout()
        b_bulk = QPushButton("افزودن گروهی")
        b_bulk.clicked.connect(self._add_bulk)
        bulk_btns.addWidget(b_bulk)

        b_restore = QPushButton("بازگردانی پیش‌فرض‌ها")
        b_restore.setObjectName("GhostButton")
        b_restore.clicked.connect(self._restore_defaults)
        bulk_btns.addWidget(b_restore)

        bulk_btns.addStretch(1)
        b_save = QPushButton("ذخیره در telegram_config.json")
        b_save.setObjectName("SuccessButton")
        b_save.clicked.connect(self._save_channels)
        bulk_btns.addWidget(b_save)
        tl.addLayout(bulk_btns)
        lay.addWidget(top)

        list_card = self.register_card(GlassCard())
        ll = QVBoxLayout(list_card)
        ll.setContentsMargins(18, 14, 18, 14)
        ll.setSpacing(8)

        search_row = QHBoxLayout()
        self.ch_search = QLineEdit()
        self.ch_search.setPlaceholderText("جست‌وجو در کانال‌ها...")
        self.ch_search.setClearButtonEnabled(True)
        self.ch_search.textChanged.connect(self._render_channels)
        search_row.addWidget(self.ch_search, 1)

        self.ch_count_lbl = QLabel("۰ فعال")
        self.ch_count_lbl.setObjectName("MutedText")
        search_row.addWidget(self.ch_count_lbl)
        ll.addLayout(search_row)

        self.ch_list = QListWidget()
        self.ch_list.setAlternatingRowColors(True)
        self.ch_list.itemChanged.connect(self._on_ch_toggled)
        ll.addWidget(self.ch_list, 1)

        ctrl_row = QHBoxLayout()
        b_up = QPushButton("انتقال به بالا")
        b_up.clicked.connect(lambda: self._move_selected(-1))
        b_down = QPushButton("انتقال به پایین")
        b_down.clicked.connect(lambda: self._move_selected(1))
        b_del = QPushButton("حذف مورد انتخاب‌شده")
        b_del.setObjectName("DangerButton")
        b_del.clicked.connect(self._delete_selected)
        ctrl_row.addWidget(b_up)
        ctrl_row.addWidget(b_down)
        ctrl_row.addStretch(1)
        ctrl_row.addWidget(b_del)
        ll.addLayout(ctrl_row)

        lay.addWidget(list_card, 1)
        return w

    def _build_fetch_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 10, 4, 4)
        lay.setSpacing(12)

        card = self.register_card(GlassCard())
        cl = QVBoxLayout(card)
        cl.setContentsMargins(18, 16, 18, 16)
        cl.setSpacing(10)

        self.folder_card = DropFolderCard("پوشه آرشیو برای دریافت از تلگرام")
        self.folder_card.folderChanged.connect(self.folderSynced.emit)
        cl.addWidget(self.folder_card)

        opts = QHBoxLayout()
        self.from_start_chk = QCheckBox("از ابتدای کانال (--from-start)")
        self.deep_chk = QCheckBox("اسکن عمیق (--deep)")
        opts.addWidget(self.from_start_chk)
        opts.addWidget(self.deep_chk)
        opts.addStretch(1)
        cl.addLayout(opts)

        b_prev = self.register_glow(PrimaryGlowButton("پیش‌نمایش دریافت (FETCH)"))
        b_prev.clicked.connect(lambda: self._run_fetch(False))
        cl.addWidget(b_prev)
        lay.addWidget(card)

        tcard = self.register_card(GlassCard())
        tl = QVBoxLayout(tcard)
        tl.setContentsMargins(16, 14, 16, 14)
        self.preview_table = PreviewTableWidget(empty_text="برای پیش‌نمایش دریافت قسمت‌ها از تلگرام کلیک کنید.")
        tl.addWidget(self.preview_table)
        lay.addWidget(tcard, 1)
        return w

    def reload_channels(self) -> None:
        self._channels, self._has_auth = load_channels_safe(TG_CONFIG_PATH, self._default_channels)
        if self._has_auth:
            self.auth_lbl.setText("وضعیت احراز هویت: تنظیم‌شده (مخفی)")
            self.auth_lbl.setObjectName("StatusSuccess")
        else:
            self.auth_lbl.setText("وضعیت احراز هویت: در فایل telegram_config.json تنظیم نشده")
            self.auth_lbl.setObjectName("StatusWarning")
        self.auth_lbl.style().unpolish(self.auth_lbl)
        self.auth_lbl.style().polish(self.auth_lbl)
        self._render_channels()

    def _render_channels(self) -> None:
        self._loading_list = True
        try:
            self.ch_list.clear()
            q = self.ch_search.text().strip().lower()
            for idx, item in enumerate(self._channels):
                cid = str(item["id"])
                if q and q not in cid.lower():
                    continue
                badge = "پیش‌فرض" if item.get("source") == "default" else "کاربر"
                lw_item = QListWidgetItem(f"\u2066{cid}\u2069   ({badge})")
                lw_item.setFlags(lw_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                lw_item.setCheckState(Qt.CheckState.Checked if item.get("enabled", True) else Qt.CheckState.Unchecked)
                lw_item.setData(Qt.ItemDataRole.UserRole, idx)
                self.ch_list.addItem(lw_item)
            active = sum(1 for c in self._channels if c.get("enabled", True))
            disabled = len(self._channels) - active
            self.ch_count_lbl.setText(f"{active} فعال  |  {disabled} غیرفعال")
        finally:
            self._loading_list = False

    def _on_ch_toggled(self, lw_item: QListWidgetItem) -> None:
        if self._loading_list:
            return
        idx = lw_item.data(Qt.ItemDataRole.UserRole)
        if isinstance(idx, int) and 0 <= idx < len(self._channels):
            self._channels[idx]["enabled"] = lw_item.checkState() == Qt.CheckState.Checked
            active = sum(1 for c in self._channels if c.get("enabled", True))
            disabled = len(self._channels) - active
            self.ch_count_lbl.setText(f"{active} فعال  |  {disabled} غیرفعال")

    def _add_single(self) -> None:
        existing = [str(c["id"]) for c in self._channels]
        ok, val, _ = validate_channel(self.add_edit.text(), existing)
        if not ok:
            self.statusToast.emit(val, "warning")
            return
        self._channels.append({"id": val, "enabled": True, "source": "user", "is_numeric": val.lstrip("-").isdigit()})
        self.add_edit.clear()
        self._render_channels()
        self.statusToast.emit(f"کانال {val} اضافه شد (برای اعمال دکمه ذخیره را بزنید).", "success")

    def _add_bulk(self) -> None:
        raw = self.bulk_edit.toPlainText().replace(",", "\n").replace(";", "\n")
        added = 0
        existing = {str(c["id"]).lower() for c in self._channels}
        for line in raw.splitlines():
            if not line.strip():
                continue
            ok, val, _ = validate_channel(line, existing)
            if ok:
                self._channels.append({"id": val, "enabled": True, "source": "user", "is_numeric": val.lstrip("-").isdigit()})
                existing.add(val.lower())
                added += 1
        self.bulk_edit.clear()
        self._render_channels()
        self.statusToast.emit(f"{added} کانال جدید اضافه شد.", "success" if added else "warning")

    def _move_selected(self, delta: int) -> None:
        cur = self.ch_list.currentItem()
        if not cur:
            return
        idx = cur.data(Qt.ItemDataRole.UserRole)
        if not isinstance(idx, int):
            return
        new_idx = idx + delta
        if 0 <= new_idx < len(self._channels):
            self._channels[idx], self._channels[new_idx] = self._channels[new_idx], self._channels[idx]
            self._render_channels()
            self.ch_list.setCurrentRow(new_idx)

    def _delete_selected(self) -> None:
        cur = self.ch_list.currentItem()
        if not cur:
            return
        idx = cur.data(Qt.ItemDataRole.UserRole)
        if isinstance(idx, int) and 0 <= idx < len(self._channels):
            removed = self._channels.pop(idx)
            self._render_channels()
            self.statusToast.emit(f"کانال {removed['id']} حذف شد.", "info")

    def _restore_defaults(self) -> None:
        existing = {str(c["id"]).lower() for c in self._channels}
        for d in self._default_channels:
            if d.lower() not in existing:
                self._channels.append({"id": d, "enabled": True, "source": "default", "is_numeric": d.lstrip("-").isdigit()})
        self._render_channels()
        self.statusToast.emit("کانال‌های پیش‌فرض بازیابی شدند.", "success")

    def _save_channels(self) -> None:
        active, disabled = save_channels_preserve_secrets(self._channels, TG_CONFIG_PATH)
        self.statusToast.emit(
            f"ذخیره شد: {active} فعال، {disabled} غیرفعال (فیلدهای محرمانه دست‌نخورده ماند).", "success"
        )

    def _run_fetch(self, go: bool) -> None:
        folder = self.folder_card.path()
        if not folder or not Path(folder).is_dir():
            self.statusToast.emit("لطفاً ابتدا پوشه آرشیو را انتخاب کنید.", "warning")
            return
        args = build_anime_command_args(
            "fetch",
            folder,
            go=go,
            options={"from_start": self.from_start_chk.isChecked(), "deep": self.deep_chk.isChecked()},
        )
        summary = "دریافت خودکار قسمت‌های جاافتاده از کانال‌های فعال تلگرام اجرا می‌شود."
        self.requestCommand.emit(self.page_id, "anime_all", args, go, False, summary)

    def trigger_confirm_apply(self) -> None:
        self._run_fetch(True)

    def set_folder(self, path: str) -> None:
        self.folder_card.set_path(path)


class SettingsPage(BasePage):
    page_id = "settings"
    themeChanged = Signal(object)  # ThemeConfig
    autopilotSaved = Signal()

    def __init__(self, initial_theme: ThemeConfig, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._theme = initial_theme.clamped()
        self._swatches: dict[str, ThemeSwatchCard] = {}
        self._pickers: dict[str, ColorPickerRow] = {}
        self._syncing = False

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 4, 6, 10)

        self.tabs = QTabWidget()
        self.tabs.addTab(_scroll_wrap(self._build_appearance_tab()), "رنگ و ظاهر")
        self.tabs.addTab(_scroll_wrap(self._build_autopilot_tab()), "اجرای خودکار")
        self.tabs.addTab(_scroll_wrap(self._build_about_tab()), "مسیرها و راهنما")
        root.addWidget(self.tabs, 1)

        self._sync_controls_from_theme()

    def _build_appearance_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 10, 6, 14)
        lay.setSpacing(14)

        # Preset Swatches
        preset_card = self.register_card(GlassCard())
        pl = QVBoxLayout(preset_card)
        pl.setContentsMargins(20, 18, 20, 18)
        pl.setSpacing(12)
        ph = QLabel("تم‌های آماده (کلیک برای تغییر آنی)")
        ph.setObjectName("PageTitle")
        pl.addWidget(ph)

        grid = QGridLayout()
        grid.setSpacing(12)
        for idx, preset in enumerate(PRESET_THEMES):
            sw = ThemeSwatchCard(preset)
            sw.selected.connect(self._on_preset_selected)
            self._swatches[preset.id] = sw
            grid.addWidget(sw, idx // 3, idx % 3)
        pl.addLayout(grid)
        lay.addWidget(preset_card)

        # Readability / WCAG AA Banner
        self.readability_banner = QFrame()
        self.readability_banner.setObjectName("WarningBanner")
        rbl = QHBoxLayout(self.readability_banner)
        rbl.setContentsMargins(14, 10, 14, 10)
        rbl.setSpacing(10)
        self.readability_lbl = QLabel()
        self.readability_lbl.setWordWrap(True)
        rbl.addWidget(self.readability_lbl, 1)
        self.autofix_btn = QPushButton("اصلاح خودکار رنگ متن")
        self.autofix_btn.setObjectName("SuccessButton")
        self.autofix_btn.clicked.connect(self._autofix_text_color)
        rbl.addWidget(self.autofix_btn)
        lay.addWidget(self.readability_banner)

        # Custom Color Pickers
        col_card = self.register_card(GlassCard())
        cl = QVBoxLayout(col_card)
        cl.setContentsMargins(20, 18, 20, 18)
        cl.setSpacing(10)
        ch = QLabel("انتخاب رنگ دلخواه (پالت یا کد HEX)")
        ch.setObjectName("SectionTitle")
        cl.addWidget(ch)

        cgrid = QGridLayout()
        cgrid.setSpacing(10)
        fields = [
            ("bg_start", "پس‌زمینه شروع گرادیان"),
            ("bg_end", "پس‌زمینه پایان گرادیان"),
            ("card_color", "رنگ کارت‌ها"),
            ("button_color", "رنگ دکمه‌ها"),
            ("text_color", "رنگ متن"),
            ("accent_color", "رنگ تأکید (Accent)"),
        ]
        for idx, (attr, label) in enumerate(fields):
            picker = ColorPickerRow(label, getattr(self._theme, attr))
            picker.colorChanged.connect(lambda val, a=attr: self._on_color_changed(a, val))
            self._pickers[attr] = picker
            cgrid.addWidget(picker, idx // 2, idx % 2)
        cl.addLayout(cgrid)
        lay.addWidget(col_card)

        # Glass Sliders & Win10 Acrylic
        sl_card = self.register_card(GlassCard())
        sll = QVBoxLayout(sl_card)
        sll.setContentsMargins(20, 18, 20, 18)
        sll.setSpacing(12)
        sh = QLabel("تنظیمات شیشه‌ای")
        sh.setObjectName("SectionTitle")
        sll.addWidget(sh)

        self.opacity_slider, self.opacity_val = self._make_slider("شفافیت کارت‌ها:", 40, 95, "%", sll)
        self.opacity_slider.valueChanged.connect(lambda v: self._on_slider_changed("card_opacity", v, self.opacity_val, "%"))

        self.radius_slider, self.radius_val = self._make_slider("گردی گوشه‌ها:", 6, 24, " px", sll)
        self.radius_slider.valueChanged.connect(lambda v: self._on_slider_changed("corner_radius", v, self.radius_val, " px"))

        self.shadow_slider, self.shadow_val = self._make_slider("شدت سایه:", 0, 100, "%", sll)
        self.shadow_slider.valueChanged.connect(lambda v: self._on_slider_changed("shadow_intensity", v, self.shadow_val, "%"))

        self.acrylic_chk = QCheckBox("فعال‌سازی محو شدن واقعی ویندوز ۱۰ (Acrylic / BlurBehind با fallback خودکار)")
        self.acrylic_chk.toggled.connect(self._on_acrylic_toggled)
        sll.addWidget(self.acrylic_chk)

        foot = QHBoxLayout()
        self.contrast_info = QLabel()
        self.contrast_info.setObjectName("MutedText")
        foot.addWidget(self.contrast_info, 1)

        btn_reset = QPushButton("برگشت به پیش‌فرض")
        btn_reset.setObjectName("DangerButton")
        btn_reset.clicked.connect(self._reset_default)
        foot.addWidget(btn_reset)
        sll.addLayout(foot)

        lay.addWidget(sl_card)
        lay.addStretch(1)
        return w

    def _make_slider(self, label: str, lo: int, hi: int, unit: str, parent_lay: QVBoxLayout) -> tuple[QSlider, QLabel]:
        row = QHBoxLayout()
        lbl = QLabel(label)
        lbl.setMinimumWidth(145)
        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(lo, hi)
        val_lbl = QLabel(f"{lo}{unit}")
        val_lbl.setMinimumWidth(58)
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        row.addWidget(lbl)
        row.addWidget(sl, 1)
        row.addWidget(val_lbl)
        parent_lay.addLayout(row)
        return sl, val_lbl

    def _build_autopilot_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 10, 6, 14)

        card = self.register_card(GlassCard())
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 18, 20, 18)
        cl.setSpacing(12)

        t = QLabel("تنظیمات پیش‌فرض اجرای خودکار (autopilot.json)")
        t.setObjectName("SectionTitle")
        cl.addWidget(t)

        cfg = load_autopilot_settings()
        self.ap_new_in = DropFolderCard("پوشه پیش‌فرض دانلودهای جدید (--new-in)")
        self.ap_new_in.set_path(str(cfg.get("new_in", "")))
        cl.addWidget(self.ap_new_in)

        self.ap_checks: dict[str, QCheckBox] = {}
        labels = [
            ("auto", "انتقال و مرتب‌سازی خودکار"),
            ("fixnames", "اصلاح نام پوشه‌ها"),
            ("dupes", "ادغام تکراری‌ها"),
            ("covers", "دانلود کاور و آیکن"),
            ("episodes", "بررسی قسمت‌های جاافتاده"),
            ("fetch", "دریافت از تلگرام"),
            ("clean", "پاکسازی با SHA-256"),
            ("include_rename", "یکسان‌سازی نام قسمت‌ها"),
        ]
        for key, text in labels:
            cb = QCheckBox(text)
            cb.setChecked(bool(cfg.get(key, False)))
            self.ap_checks[key] = cb
            cl.addWidget(cb)

        btn_save = self.register_glow(PrimaryGlowButton("ذخیره تنظیمات اجرای خودکار"))
        btn_save.clicked.connect(self._save_autopilot)
        cl.addWidget(btn_save)
        lay.addWidget(card)
        lay.addStretch(1)
        return w

    def _build_about_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 10, 6, 14)
        lay.setSpacing(14)

        card = self.register_card(GlassCard())
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 18, 20, 18)
        cl.setSpacing(10)

        t = QLabel("مسیر تنظیمات و راهنمای نصب ساده")
        t.setObjectName("SectionTitle")
        cl.addWidget(t)

        path_lbl = QLabel(f"پوشه تنظیمات:\n\u2066{APP_SETTINGS_DIR}\u2069")
        path_lbl.setObjectName("MonoText")
        cl.addWidget(path_lbl)

        btn_open = QPushButton("باز کردن پوشه تنظیمات")
        btn_open.setIcon(svg_icon("folder", "#FFFFFF", 16))
        btn_open.setIconSize(icon_size(16))
        btn_open.clicked.connect(lambda: _open_path_in_os(APP_SETTINGS_DIR))
        cl.addWidget(btn_open)

        guide = QLabel(
            "دستور نصب در ویندوز ۱۰:\n"
            "  \u2066pip install PySide6\u2069\n"
            "بسته‌های اختیاری تلگرام و کاور:\n"
            "  \u2066pip install telethon Pillow PySocks\u2069\n"
            "اجرای برنامه:\n"
            "  \u2066python desktop_app_qt.py\u2069  یا بدون پنجره ترمینال:  \u2066pythonw desktop_app_qt.py\u2069\n\n"
            "نکته ایمنی: هیچ تغییری بدون نمایش پیش‌نمایش و تأیید شما اعمال نمی‌شود و "
            "فایل بازگردانی (Undo) قبل از هر تغییر نام ساخته می‌شود."
        )
        guide.setWordWrap(True)
        cl.addWidget(guide)

        lay.addWidget(card)
        lay.addStretch(1)
        return w

    def _save_autopilot(self) -> None:
        data: dict[str, Any] = {"new_in": self.ap_new_in.path()}
        for k, cb in self.ap_checks.items():
            data[k] = cb.isChecked()
        save_autopilot_settings(data, AUTOPILOT_CONFIG_PATH)
        self.autopilotSaved.emit()
        self.statusToast.emit("تنظیمات اجرای خودکار ذخیره شد.", "success")

    def set_theme_external(self, theme: ThemeConfig) -> None:
        self._theme = theme.clamped()
        self._sync_controls_from_theme()

    def _sync_controls_from_theme(self) -> None:
        self._syncing = True
        try:
            for pid, sw in self._swatches.items():
                sw.set_active(pid == self._theme.preset_id)
            for attr, picker in self._pickers.items():
                picker.set_color(getattr(self._theme, attr), emit=False)
            self.opacity_slider.setValue(self._theme.card_opacity)
            self.opacity_val.setText(f"{self._theme.card_opacity}%")
            self.radius_slider.setValue(self._theme.corner_radius)
            self.radius_val.setText(f"{self._theme.corner_radius} px")
            self.shadow_slider.setValue(self._theme.shadow_intensity)
            self.shadow_val.setText(f"{self._theme.shadow_intensity}%")
            self.acrylic_chk.setChecked(self._theme.enable_acrylic)
            self._update_readability_ui()
        finally:
            self._syncing = False

    def _update_readability_ui(self) -> None:
        rep = evaluate_readability(self._theme)
        self.contrast_info.setText(
            f"کنتراست کارت: {rep.card_contrast:.1f}:1  |  دکمه: {rep.button_contrast:.1f}:1  (حداقل استاندارد WCAG: ۴.۵:۱)"
        )
        if rep.ok:
            self.readability_banner.setVisible(False)
        else:
            self.readability_lbl.setText("هشدار خوانایی: " + "  ".join(rep.warnings))
            self.readability_banner.setVisible(True)

    def _emit_theme(self) -> None:
        self._theme = self._theme.clamped()
        self._update_readability_ui()
        for pid, sw in self._swatches.items():
            sw.set_active(pid == self._theme.preset_id)
        self.themeChanged.emit(self._theme)

    def _on_preset_selected(self, preset_id: str) -> None:
        self._theme = theme_from_preset(
            preset_id,
            enable_acrylic=self._theme.enable_acrylic,
            last_dark=self._theme.last_dark_preset_id,
        )
        self._sync_controls_from_theme()
        self._emit_theme()

    def _on_color_changed(self, attr: str, value: str) -> None:
        if self._syncing:
            return
        setattr(self._theme, attr, value)
        self._theme.preset_id = "custom"
        self._emit_theme()

    def _on_slider_changed(self, attr: str, val: int, lbl: QLabel, unit: str) -> None:
        lbl.setText(f"{val}{unit}")
        if self._syncing:
            return
        setattr(self._theme, attr, int(val))
        self._emit_theme()

    def _on_acrylic_toggled(self, checked: bool) -> None:
        if self._syncing:
            return
        self._theme.enable_acrylic = bool(checked)
        self._emit_theme()

    def _autofix_text_color(self) -> None:
        rep = evaluate_readability(self._theme)
        self._theme.text_color = rep.suggested_text_color
        self._theme.preset_id = "custom"
        self._sync_controls_from_theme()
        self._emit_theme()

    def _reset_default(self) -> None:
        ans = QMessageBox.question(
            self,
            "برگشت به پیش‌فرض",
            "تمام تنظیمات رنگ و ظاهر به تم پیش‌فرض «شب کهکشانی» برگردد؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ans == QMessageBox.StandardButton.Yes:
            self._theme = default_theme()
            self._sync_controls_from_theme()
            self._emit_theme()
