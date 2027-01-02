"""Main Glassmorphism RTL Window assembling chrome, sidebar, pages, and bottom bar."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt, QTimer
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from qt_gui.core_logic import APPEARANCE_CONFIG_PATH, ltr_isolate, parse_script_output_to_rows
from qt_gui.icons import NAV_ICON_COLORS, icon_size, svg_icon
from qt_gui.pages import (
    BasePage,
    CoversPage,
    DuplicatesPage,
    HomePage,
    MissingPage,
    MovePage,
    SettingsPage,
    TelegramPage,
    UnifyPage,
)
from qt_gui.theme_engine import (
    DEFAULT_LIGHT_PRESET_ID,
    ThemeConfig,
    build_stylesheet,
    load_theme,
    save_theme,
    theme_from_preset,
)
from qt_gui.widgets import ConfirmActionDialog, GlassCanvas, LogDrawer
from qt_gui.win_blur import apply_windows_blur, argb_to_abgr_tint, clear_windows_blur
from qt_gui.workers import (
    CommandWorker,
    UnifyApplyWorker,
    UnifyPreviewWorker,
    UnifyUndoWorker,
    find_logo_path,
    load_default_channels,
)

NAV_ITEMS: list[tuple[str, str]] = [
    ("home", "خانه"),
    ("unify", "یکسان‌سازی نام"),
    ("move", "انتقال فایل‌ها"),
    ("covers", "کاور و آیکن"),
    ("missing", "قسمت‌ها و چپترهای جاافتاده"),
    ("dupes", "تکراری‌ها"),
    ("telegram", "تلگرام"),
    ("settings", "تنظیمات"),
]


class MainWindow(QMainWindow):
    def __init__(self, launcher_script: Path) -> None:
        super().__init__()
        self._launcher_script = launcher_script
        self._theme: ThemeConfig = load_theme(APPEARANCE_CONFIG_PATH)
        self._active_folder = ""
        self._current_page_id = "home"
        self._acrylic_active = False

        # Active background worker references
        self._cmd_worker: CommandWorker | None = None
        self._unify_prev_worker: UnifyPreviewWorker | None = None
        self._unify_apply_worker: UnifyApplyWorker | None = None
        self._unify_undo_worker: UnifyUndoWorker | None = None
        self._unify_raw_results: list[Any] = []
        self._active_job_page_id = "home"

        self.setWindowTitle("مدیریت هوشمند آرشیو انیمه و مانهوا")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.resize(1320, 860)
        self.setMinimumSize(980, 660)

        logo = find_logo_path()
        if logo is not None:
            self.setWindowIcon(QIcon(str(logo)))

        # Debounce timer for live QSS updates while dragging sliders
        self._theme_timer = QTimer(self)
        self._theme_timer.setSingleShot(True)
        self._theme_timer.setInterval(40)
        self._theme_timer.timeout.connect(self._commit_theme_apply)

        self._toast_timer = QTimer(self)
        self._toast_timer.setSingleShot(True)
        self._toast_timer.setInterval(4200)
        self._toast_timer.timeout.connect(self._clear_toast)

        self._build_ui(logo)
        self._apply_theme_now(save=False)

    def _build_ui(self, logo_path: Path | None) -> None:
        self.canvas = GlassCanvas(self._theme)
        self.setCentralWidget(self.canvas)

        root = QVBoxLayout(self.canvas)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ---- Top Bar ----
        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        top_bar.setFixedHeight(60)
        tbl = QHBoxLayout(top_bar)
        tbl.setContentsMargins(18, 8, 18, 8)
        tbl.setSpacing(12)

        logo_lbl = QLabel()
        logo_lbl.setFixedSize(36, 36)
        if logo_path is not None:
            pm = QPixmap(str(logo_path))
            if not pm.isNull():
                logo_lbl.setPixmap(
                    pm.scaled(36, 36, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                )
        else:
            logo_lbl.setPixmap(svg_icon("home", "#22D3EE", 28).pixmap(QSize(28, 28)))
        tbl.addWidget(logo_lbl)

        brand_col = QVBoxLayout()
        brand_col.setSpacing(0)
        app_title = QLabel("مدیریت هوشمند آرشیو انیمه و مانهوا")
        app_title.setStyleSheet("font-size: 11.5pt; font-weight: 700;")
        self.folder_badge = QLabel("پوشه‌ای انتخاب نشده است")
        self.folder_badge.setObjectName("MutedText")
        brand_col.addWidget(app_title)
        brand_col.addWidget(self.folder_badge)
        tbl.addLayout(brand_col)

        tbl.addStretch(1)

        self.toast_lbl = QLabel("")
        self.toast_lbl.setObjectName("MutedText")
        tbl.addWidget(self.toast_lbl)

        self.theme_toggle_btn = QPushButton()
        self.theme_toggle_btn.setObjectName("GhostButton")
        self.theme_toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_toggle_btn.setToolTip("تغییر سریع بین تم تیره و روشن")
        self.theme_toggle_btn.clicked.connect(self._quick_toggle_dark_light)
        tbl.addWidget(self.theme_toggle_btn)

        root.addWidget(top_bar)

        # ---- Middle Body (Sidebar + Stacked Pages) ----
        mid = QHBoxLayout()
        mid.setContentsMargins(14, 14, 14, 12)
        mid.setSpacing(14)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(238)
        sbl = QVBoxLayout(sidebar)
        sbl.setContentsMargins(10, 12, 10, 12)
        sbl.setSpacing(6)

        nav_hdr = QLabel("بخش‌های برنامه")
        nav_hdr.setObjectName("MutedText")
        nav_hdr.setContentsMargins(10, 2, 10, 6)
        sbl.addWidget(nav_hdr)

        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        self._nav_buttons: dict[str, QPushButton] = {}

        for pid, label in NAV_ITEMS:
            btn = QPushButton(f"  {label}")
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setIcon(svg_icon(pid, NAV_ICON_COLORS[pid], 20))
            btn.setIconSize(icon_size(20))
            btn.clicked.connect(lambda _c=False, k=pid: self.navigate(k))
            self._nav_group.addButton(btn)
            self._nav_buttons[pid] = btn
            sbl.addWidget(btn)

        sbl.addStretch(1)

        safety_lbl = QLabel("حالت ایمن فعال:\nتغییر فقط بعد از پیش‌نمایش و تأیید")
        safety_lbl.setObjectName("MutedText")
        safety_lbl.setWordWrap(True)
        safety_lbl.setContentsMargins(8, 8, 8, 2)
        sbl.addWidget(safety_lbl)

        mid.addWidget(sidebar)

        # Pages container with gentle fade transition
        self.stack_host = QWidget()
        shl = QVBoxLayout(self.stack_host)
        shl.setContentsMargins(0, 0, 0, 0)

        self.stack = QStackedWidget()
        self._fade_eff = QGraphicsOpacityEffect(self.stack)
        self._fade_eff.setOpacity(1.0)
        self.stack.setGraphicsEffect(self._fade_eff)
        self._fade_anim = QPropertyAnimation(self._fade_eff, b"opacity", self)
        self._fade_anim.setDuration(160)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        shl.addWidget(self.stack, 1)

        self.pages: dict[str, BasePage] = {}
        defaults = load_default_channels()
        page_instances: list[BasePage] = [
            HomePage(),
            UnifyPage(),
            MovePage(),
            CoversPage(),
            MissingPage(),
            DuplicatesPage(),
            TelegramPage(defaults),
            SettingsPage(self._theme),
        ]
        for page in page_instances:
            self.pages[page.page_id] = page
            self.stack.addWidget(page)
            page.requestCommand.connect(self._handle_command_request)
            page.requestUnifyPreview.connect(self._start_unify_preview)
            page.requestUnifyApply.connect(self._confirm_unify_apply)
            page.requestUnifyUndo.connect(self._confirm_unify_undo)
            page.navigateTo.connect(self.navigate)
            page.folderSynced.connect(self._sync_folder)
            page.statusToast.connect(self.show_toast)
            if isinstance(page, SettingsPage):
                page.themeChanged.connect(self._on_theme_changed)
                page.autopilotSaved.connect(self._on_autopilot_saved)

        mid.addWidget(self.stack_host, 1)
        root.addLayout(mid, 1)

        # ---- Bottom Always-Accessible Action Bar ----
        action_bar = QFrame()
        action_bar.setObjectName("ActionBar")
        abl = QVBoxLayout(action_bar)
        abl.setContentsMargins(16, 8, 16, 10)
        abl.setSpacing(8)

        self.log_drawer = LogDrawer()
        abl.addWidget(self.log_drawer)

        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(10)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFixedWidth(210)
        self.progress.setFormat("آماده")
        ctrl_row.addWidget(self.progress)

        self.stop_btn = QPushButton("توقف")
        self.stop_btn.setObjectName("DangerButton")
        self.stop_btn.setIcon(svg_icon("stop", "#FFFFFF", 14))
        self.stop_btn.setIconSize(icon_size(14))
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop_active_job)
        ctrl_row.addWidget(self.stop_btn)

        self.log_btn = QPushButton("گزارش")
        self.log_btn.setObjectName("GhostButton")
        self.log_btn.setCheckable(True)
        self.log_btn.setIcon(svg_icon("log", "#FFFFFF", 15))
        self.log_btn.setIconSize(icon_size(15))
        self.log_btn.toggled.connect(self.log_drawer.setVisible)
        ctrl_row.addWidget(self.log_btn)

        ctrl_row.addStretch(1)

        self.undo_btn = QPushButton("برگرداندن")
        self.undo_btn.setIcon(svg_icon("undo", "#FFFFFF", 15))
        self.undo_btn.setIconSize(icon_size(15))
        self.undo_btn.clicked.connect(self._confirm_unify_undo)
        ctrl_row.addWidget(self.undo_btn)

        self.cancel_btn = QPushButton("لغو")
        self.cancel_btn.setObjectName("GhostButton")
        self.cancel_btn.clicked.connect(self._clear_current_preview)
        ctrl_row.addWidget(self.cancel_btn)

        self.apply_btn = QPushButton("تأیید و اعمال")
        self.apply_btn.setObjectName("SuccessButton")
        self.apply_btn.setIcon(svg_icon("check", "#FFFFFF", 15))
        self.apply_btn.setIconSize(icon_size(15))
        self.apply_btn.clicked.connect(self._on_apply_clicked)
        ctrl_row.addWidget(self.apply_btn)

        abl.addLayout(ctrl_row)
        root.addWidget(action_bar)

        self._nav_buttons["home"].setChecked(True)

    # ---- Navigation & Toast ----
    def navigate(self, page_id: str) -> None:
        if page_id not in self.pages:
            return
        self._current_page_id = page_id
        if page_id in self._nav_buttons:
            self._nav_buttons[page_id].setChecked(True)
        self.stack.setCurrentWidget(self.pages[page_id])
        self._fade_anim.stop()
        self._fade_anim.setStartValue(0.35)
        self._fade_anim.setEndValue(1.0)
        self._fade_anim.start()
        can_apply = page_id not in ("settings", "missing")
        self.apply_btn.setEnabled(can_apply and not self._is_busy())

    def show_toast(self, message: str, level: str = "info") -> None:
        color = "#22C55E" if level == "success" else ("#F59E0B" if level == "warning" else ("#EF4444" if level == "error" else self._theme.accent_color))
        if not self._theme.is_dark:
            color = "#15803D" if level == "success" else ("#B45309" if level == "warning" else ("#B91C1C" if level == "error" else self._theme.accent_color))
        self.toast_lbl.setStyleSheet(f"color: {color}; font-weight: 600;")
        self.toast_lbl.setText(message)
        self._toast_timer.start()

    def _clear_toast(self) -> None:
        self.toast_lbl.clear()

    # ---- Folder sync across all pages ----
    def _sync_folder(self, path: str) -> None:
        cleaned = (path or "").strip()
        if cleaned == self._active_folder:
            return
        self._active_folder = cleaned
        if cleaned:
            self.folder_badge.setText(f"پوشه فعال: {ltr_isolate(cleaned)}")
        else:
            self.folder_badge.setText("پوشه‌ای انتخاب نشده است")
        for page in self.pages.values():
            if page.page_id != self._current_page_id:
                page.set_folder(cleaned)

    # ---- Theme engine integration ----
    def _quick_toggle_dark_light(self) -> None:
        if self._theme.is_dark:
            self._theme = theme_from_preset(
                DEFAULT_LIGHT_PRESET_ID,
                enable_acrylic=self._theme.enable_acrylic,
                last_dark=self._theme.preset_id if self._theme.preset_id != "custom" else self._theme.last_dark_preset_id,
            )
        else:
            self._theme = theme_from_preset(
                self._theme.last_dark_preset_id or "galaxy",
                enable_acrylic=self._theme.enable_acrylic,
                last_dark=self._theme.last_dark_preset_id or "galaxy",
            )
        settings_page = self.pages.get("settings")
        if isinstance(settings_page, SettingsPage):
            settings_page.set_theme_external(self._theme)
        self._apply_theme_now(save=True)

    def _on_theme_changed(self, new_theme: ThemeConfig) -> None:
        self._theme = new_theme.clamped()
        self._theme_timer.start()

    def _commit_theme_apply(self) -> None:
        self._apply_theme_now(save=True)

    def _apply_theme_now(self, *, save: bool) -> None:
        qss = build_stylesheet(self._theme)
        self.setStyleSheet(qss)
        self.canvas.set_theme(self._theme, acrylic_active=self._acrylic_active)
        for page in self.pages.values():
            page.apply_theme(self._theme)

        if self._theme.is_dark:
            self.theme_toggle_btn.setText(" تم روشن")
            self.theme_toggle_btn.setIcon(svg_icon("sun", "#FBBF24", 16))
        else:
            self.theme_toggle_btn.setText(" تم تیره")
            self.theme_toggle_btn.setIcon(svg_icon("moon", "#4F46E5", 16))
        self.theme_toggle_btn.setIconSize(icon_size(16))

        self.apply_windows_effect()
        if save:
            save_theme(self._theme, APPEARANCE_CONFIG_PATH)

    def apply_windows_effect(self) -> None:
        hwnd = int(self.winId())
        if self._theme.enable_acrylic:
            tint = argb_to_abgr_tint(self._theme.bg_start, 0.58 if self._theme.is_dark else 0.72)
            self._acrylic_active = apply_windows_blur(hwnd, acrylic=True, tint_argb=tint)
        else:
            clear_windows_blur(hwnd)
            self._acrylic_active = False
        self.canvas.set_theme(self._theme, acrylic_active=self._acrylic_active)

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self.apply_windows_effect()

    def _on_autopilot_saved(self) -> None:
        home = self.pages.get("home")
        if isinstance(home, HomePage):
            home.reload_autopilot_checks()

    # ---- Worker & Safety Execution ----
    def _is_busy(self) -> bool:
        for w in (self._cmd_worker, self._unify_prev_worker, self._unify_apply_worker, self._unify_undo_worker):
            if w is not None and w.isRunning():
                return True
        return False

    def _set_busy(self, busy: bool, label: str = "") -> None:
        if busy:
            self.progress.setRange(0, 0)  # indeterminate pulse
            self.progress.setFormat(label or "در حال اجرا...")
            self.stop_btn.setEnabled(True)
            self.apply_btn.setEnabled(False)
            self.undo_btn.setEnabled(False)
        else:
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
            self.progress.setFormat(label or "آماده")
            self.stop_btn.setEnabled(False)
            can_apply = self._current_page_id not in ("settings", "missing")
            self.apply_btn.setEnabled(can_apply)
            self.undo_btn.setEnabled(True)

    def _stop_active_job(self) -> None:
        if self._cmd_worker is not None and self._cmd_worker.isRunning():
            self._cmd_worker.stop()
            self.show_toast("درخواست توقف ارسال شد...", "warning")

    def _clear_current_preview(self) -> None:
        page = self.pages.get(self._current_page_id)
        if page and page.preview_table is not None:
            page.preview_table.set_rows([])
            if self._current_page_id == "unify":
                self._unify_raw_results = []
            self.show_toast("پیش‌نمایش پاک شد.", "info")

    def _on_apply_clicked(self) -> None:
        if self._is_busy():
            return
        page = self.pages.get(self._current_page_id)
        if page is not None:
            page.trigger_confirm_apply()

    def _handle_command_request(
        self,
        page_id: str,
        tool: str,
        args: list[str],
        is_go: bool,
        is_danger: bool,
        confirm_summary: str,
    ) -> None:
        if self._is_busy():
            self.show_toast("یک عملیات دیگر در حال اجرا است.", "warning")
            return

        if is_go:
            extra = (
                "این عملیات ممکن است برخی فایل‌ها را به‌صورت دائمی حذف کند و قابل بازگشت نباشد."
                if is_danger
                else "قبل از اجرا مطمئن شوید پیش‌نمایش را بررسی کرده‌اید."
            )
            ok = ConfirmActionDialog.ask(
                self,
                "تأیید نهایی اعمال تغییرات",
                confirm_summary or "آیا از اجرای واقعی این عملیات مطمئن هستید؟",
                danger=is_danger,
                extra_warning=extra,
                confirm_label="بله، حذف و اعمال" if is_danger else "تأیید و اعمال",
                theme=self._theme,
            )
            if not ok:
                return

        self._active_job_page_id = page_id
        self.log_drawer.setVisible(True)
        self.log_btn.setChecked(True)
        self._set_busy(True, "اجرای واقعی..." if is_go else "ساخت پیش‌نمایش...")

        worker = CommandWorker(tool, args, self._launcher_script, self)
        worker.logLine.connect(self.log_drawer.append_line)
        worker.finishedJob.connect(self._on_command_finished)
        self._cmd_worker = worker
        worker.start()

    def _on_command_finished(self, exit_code: int, lines: list[str], was_stopped: bool) -> None:
        self._set_busy(False, "متوقف شد" if was_stopped else ("انجام شد" if exit_code == 0 else "خطا"))
        page = self.pages.get(self._active_job_page_id)
        if page is not None and page.preview_table is not None:
            parsed = parse_script_output_to_rows(lines, kind=self._active_job_page_id)
            if parsed:
                page.set_preview_rows(parsed)
        if was_stopped:
            self.show_toast("عملیات متوقف شد.", "warning")
        elif exit_code == 0:
            self.show_toast("عملیات با موفقیت به پایان رسید.", "success")
        else:
            self.show_toast(f"عملیات با خطا تمام شد (کد خروج: {exit_code}).", "error")

    # ---- Native structured Unify flow ----
    def _start_unify_preview(self, folder: str, options: dict[str, Any]) -> None:
        if self._is_busy():
            self.show_toast("یک عملیات دیگر در حال اجرا است.", "warning")
            return
        self._set_busy(True, "در حال اسکن فایل‌ها...")
        worker = UnifyPreviewWorker(folder, options, self)
        worker.logLine.connect(self.log_drawer.append_line)
        worker.finishedPreview.connect(self._on_unify_preview_done)
        self._unify_prev_worker = worker
        worker.start()

    def _on_unify_preview_done(self, rows: list[Any], raw_results: list[Any], err: str) -> None:
        self._set_busy(False, "آماده")
        if err:
            self.show_toast(f"خطا در پیش‌نمایش: {err}", "error")
            return
        self._unify_raw_results = raw_results
        unify_page = self.pages.get("unify")
        if unify_page is not None:
            unify_page.set_preview_rows(rows)
        ready_cnt = sum(1 for r in rows if r.status == "ready")
        self.show_toast(f"پیش‌نمایش آماده شد: {ready_cnt} فایل تغییر می‌کند.", "success" if ready_cnt else "info")

    def _confirm_unify_apply(self) -> None:
        if self._is_busy():
            return
        unify_page = self.pages.get("unify")
        if not unify_page or not unify_page.preview_table or not self._unify_raw_results:
            self.show_toast("ابتدا «ساخت پیش‌نمایش تغییر نام» را بزنید.", "warning")
            return
        checked = unify_page.preview_table.checked_rows()
        if not checked:
            self.show_toast("هیچ فایلی برای تغییر نام تیک نخورده است.", "warning")
            return

        ok = ConfirmActionDialog.ask(
            self,
            "تأیید یکسان‌سازی نام فایل‌ها",
            f"تعداد {len(checked)} فایل انتخاب‌شده تغییر نام داده می‌شوند.\n"
            "قبل از اجرا فایل بازگردانی (JSON Undo) ساخته می‌شود.",
            danger=False,
            theme=self._theme,
        )
        if not ok:
            return

        keys = {(r.folder, r.old_name) for r in checked}
        self._set_busy(True, "در حال تغییر نام...")
        worker = UnifyApplyWorker(self._unify_raw_results, keys, self)
        worker.logLine.connect(self.log_drawer.append_line)
        worker.finishedApply.connect(self._on_unify_apply_done)
        self._unify_apply_worker = worker
        worker.start()

    def _on_unify_apply_done(self, count: int, errors: list[str]) -> None:
        self._set_busy(False, "انجام شد" if not errors else "خطا")
        self.log_drawer.setVisible(bool(errors))
        self.log_btn.setChecked(bool(errors))
        if errors:
            self.show_toast(f"{count} فایل تغییر یافت، اما {len(errors)} خطا رخ داد.", "warning")
        else:
            self.show_toast(f"{count} فایل با موفقیت یکسان‌سازی شد (امکان برگرداندن فعال است).", "success")
            self._unify_raw_results = []

    def _confirm_unify_undo(self) -> None:
        if self._is_busy():
            return
        folder = self._active_folder
        if not folder or not Path(folder).is_dir():
            self.show_toast("ابتدا پوشه‌ای را که می‌خواهید برگردانید انتخاب کنید.", "warning")
            return
        ok = ConfirmActionDialog.ask(
            self,
            "برگرداندن آخرین تغییر نام (Undo)",
            f"آخرین گروه تغییر نام در پوشه زیر به نام قبلی برگردانده می‌شود:\n{ltr_isolate(folder)}",
            danger=False,
            confirm_label="بله، برگردان",
            theme=self._theme,
        )
        if not ok:
            return
        self._set_busy(True, "در حال بازگردانی...")
        worker = UnifyUndoWorker(folder, self)
        worker.logLine.connect(self.log_drawer.append_line)
        worker.finishedUndo.connect(self._on_undo_done)
        self._unify_undo_worker = worker
        worker.start()

    def _on_undo_done(self, count: int, errors: list[str]) -> None:
        self._set_busy(False, "آماده")
        if errors:
            self.show_toast(f"بازگردانی با خطا روبه‌رو شد ({len(errors)} خطا).", "error")
        elif count == 0:
            self.show_toast("هیچ گزارش بازگردانی (rename log) در این پوشه پیدا نشد.", "warning")
        else:
            self.show_toast(f"{count} فایل با موفقیت به نام قبلی برگشت.", "success")

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._cmd_worker is not None and self._cmd_worker.isRunning():
            self._cmd_worker.stop()
            self._cmd_worker.wait(1500)
        super().closeEvent(event)
