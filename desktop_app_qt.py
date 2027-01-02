"""PySide6 (Qt 6) Glassmorphism desktop entry point for Smart Media Archive Manager.

Supports:
- Isolated `--worker <tool> <args...>` mode (no console popup on Windows 10).
- Full RTL Persian UI with Vazirmatn font (fallback Segoe UI).
- HiDPI PassThrough scaling for Windows 10 zoom levels (100%–200%).
- Optional DWM Acrylic/BlurBehind fallback to painted gradient + translucent glass cards.
"""
from __future__ import annotations

import sys
from pathlib import Path


def _pyinstaller_runtime_imports() -> None:
    """Never called; prevents PyInstaller from omitting dynamic imports inside anime_all.py."""
    import argparse  # noqa: F401
    import collections  # noqa: F401
    import csv  # noqa: F401
    import ctypes  # noqa: F401
    import dataclasses  # noqa: F401
    import datetime  # noqa: F401
    import difflib  # noqa: F401
    import filecmp  # noqa: F401
    import hashlib  # noqa: F401
    import html  # noqa: F401
    import io  # noqa: F401
    import json  # noqa: F401
    import re  # noqa: F401
    import unicodedata  # noqa: F401
    import urllib.error  # noqa: F401
    import urllib.parse  # noqa: F401
    import urllib.request  # noqa: F401
    import uuid  # noqa: F401


def _run_worker_early() -> int | None:
    """Handle `--worker` before importing Qt so background subprocesses stay fast and lightweight."""
    if len(sys.argv) >= 3 and sys.argv[1] == "--worker":
        from qt_gui.workers import run_worker_mode

        return run_worker_mode(sys.argv[2], sys.argv[3:])
    return None


def main() -> int:
    worker_rc = _run_worker_early()
    if worker_rc is not None:
        return worker_rc

    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QFont, QFontDatabase, QIcon
        from PySide6.QtWidgets import QApplication
    except ImportError:
        print(
            "بسته PySide6 نصب نیست.\n"
            "برای نصب روی ویندوز ۱۰ این دستور را اجرا کنید:\n"
            "  pip install PySide6\n"
            "سپس برنامه را با دستور زیر باز کنید:\n"
            "  python desktop_app_qt.py",
            file=sys.stderr,
        )
        return 1

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Smart Media Archive Manager")
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    # Prefer Vazirmatn for crisp Persian typography, cleanly falling back to Segoe UI on Windows 10
    available = set(QFontDatabase.families())
    chosen_family = "Vazirmatn" if "Vazirmatn" in available else "Segoe UI"
    base_font = QFont(chosen_family, 10)
    base_font.setFamilies(["Vazirmatn", "Segoe UI", "Tahoma"])
    app.setFont(base_font)

    from qt_gui.main_window import MainWindow
    from qt_gui.workers import find_logo_path

    logo = find_logo_path()
    if logo is not None:
        app.setWindowIcon(QIcon(str(logo)))

    launcher_script = Path(__file__).resolve()
    win = MainWindow(launcher_script)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
