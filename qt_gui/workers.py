"""Background QThread workers and isolated --worker subprocess bridge.

Keeps the PySide6 UI responsive during long scans, ffprobe checks, Telegram
fetches, and file operations. All script output is UTF-8 streamed and redacted.
"""
from __future__ import annotations

import ast
import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import QThread, Signal

from qt_gui.core_logic import PreviewRow, redact_sensitive_line

CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0

ALLOWED_ANIME_COMMANDS = {
    "autopilot", "auto", "sort", "move", "newfolders", "fixnames",
    "dupes", "clean", "covers", "icons", "episodes", "fetch",
    "airing", "missing", "marveldc", "sites", "unify", "rename",
}


def resource_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def app_home_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def find_logo_path() -> Path | None:
    candidates = [
        resource_root() / "public" / "assets" / "aistudio" / "logo_cb2f2fc5.png",
        app_home_dir() / "public" / "assets" / "aistudio" / "logo_cb2f2fc5.png",
        resource_root() / "logo_cb2f2fc5.png",
        app_home_dir() / "logo_cb2f2fc5.png",
    ]
    for p in candidates:
        if p.is_file():
            return p
    return None


def find_script(filename: str) -> Path:
    alt_names = [filename]
    if filename == "anime_all.py":
        alt_names.extend(["anime_all__1__222d4e06.py", "anime_all_f531dc81.py", "anime_all_4cd1b0bc.py"])
    elif filename == "rename_episodes.py":
        alt_names.append("rename_episodes_45d13645.py")

    roots = [
        resource_root() / "scripts_src",
        resource_root() / "scripts",
        resource_root(),
        app_home_dir() / "scripts",
        app_home_dir(),
        resource_root() / "public" / "assets" / "aistudio",
        app_home_dir() / "public" / "assets" / "aistudio",
    ]
    for base in roots:
        for name in alt_names:
            p = base / name
            if p.is_file():
                return p
    raise FileNotFoundError(f"فایل اسکریپت پیدا نشد: {filename}")


def load_anime_module():
    """Dynamically load scripts/anime_all.py without modifying it."""
    script = find_script("anime_all.py")
    spec = importlib.util.spec_from_file_location("anime_all_qt_mod", str(script))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"بارگذاری اسکریپت ممکن نشد: {script}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_default_channels() -> list[str]:
    try:
        script = find_script("anime_all.py")
        text = script.read_text(encoding="utf-8", errors="ignore")
        marker = "DEFAULT_CHANNELS = ["
        start = text.find(marker)
        end = text.find("]", start)
        if start != -1 and end != -1:
            parsed = ast.literal_eval(text[start + len("DEFAULT_CHANNELS = ") : end + 1])
            if isinstance(parsed, list):
                return [str(x) for x in parsed if isinstance(x, str)]
    except Exception:
        pass
    return ["AnimotionArt"]


def run_worker_mode(tool: str, args: list[str]) -> int:
    """Entry point invoked by `--worker <tool> <args...>` in isolated subprocess."""
    for stream in (sys.stdout, sys.stderr):
        if stream is not None:
            try:
                stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
            except Exception:
                pass

    if tool == "anime_all":
        mod = load_anime_module()
        mod.prepare_settings()
        mod.run(args)
        return 0

    if tool == "rename_episodes":
        script = find_script("rename_episodes.py")
        sys.argv = [str(script), *args]
        spec = importlib.util.spec_from_file_location("rename_episodes_qt_worker", str(script))
        if spec is None or spec.loader is None:
            raise RuntimeError("بارگذاری rename_episodes.py ممکن نشد.")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.main()
        return 0

    print(f"Unknown tool: {tool}", flush=True)
    return 1


class UnifyPreviewWorker(QThread):
    """Build structured preview rows from anime_all.un_build_tree without touching files."""

    logLine = Signal(str)
    finishedPreview = Signal(list, list, str)  # (rows, raw_results, error_msg)

    def __init__(self, folder: str, options: dict[str, Any], parent=None) -> None:
        super().__init__(parent)
        self.folder = folder
        self.options = dict(options)

    def run(self) -> None:
        try:
            root = Path(self.folder)
            if not root.is_dir():
                self.finishedPreview.emit([], [], "پوشه انتخاب‌شده وجود ندارد.")
                return

            self.logLine.emit(f">>> اسکن یکسان‌سازی نام در: {root}")
            mod = load_anime_module()
            opts = {
                "sub": str(self.options.get("sub", "")).strip(),
                "name": str(self.options.get("name", "")).strip(),
                "pad": int(self.options.get("pad", 0) or 0),
                "probe": bool(self.options.get("probe", True)),
            }
            results = mod.un_build_tree(root, **opts)
            rows: list[PreviewRow] = []
            for folder_path, eps in results:
                for ep in eps:
                    old_name = ep.path.name
                    problems = list(getattr(ep, "problems", []) or [])
                    notes = list(getattr(ep, "notes", []) or [])
                    new_name = str(getattr(ep, "new_name", "") or "")
                    if problems:
                        status = "error" if any("تکراری" in p or "مقصد" in p for p in problems) else "warning"
                        label = "خطا" if status == "error" else "نیاز به بررسی"
                        rows.append(
                            PreviewRow(
                                old_name=old_name,
                                new_name=new_name or "—",
                                status=status,
                                status_label=label,
                                detail="؛ ".join(problems),
                                folder=str(folder_path),
                                kind="unify",
                                checked=False,
                            )
                        )
                    elif not new_name or new_name == old_name:
                        rows.append(
                            PreviewRow(
                                old_name=old_name,
                                new_name=new_name or old_name,
                                status="unchanged",
                                status_label="بدون تغییر",
                                detail="؛ ".join(notes) if notes else "مطابق استاندارد است.",
                                folder=str(folder_path),
                                kind="unify",
                                checked=False,
                            )
                        )
                    else:
                        rows.append(
                            PreviewRow(
                                old_name=old_name,
                                new_name=new_name,
                                status="ready",
                                status_label="آماده",
                                detail="؛ ".join(notes) if notes else "آماده تغییر نام ایمن",
                                folder=str(folder_path),
                                kind="unify",
                                checked=True,
                            )
                        )

            ready_cnt = sum(1 for r in rows if r.status == "ready")
            self.logLine.emit(f">>> پایان پیش‌نمایش یکسان‌سازی: {ready_cnt} تغییر آماده از {len(rows)} فایل.")
            self.finishedPreview.emit(rows, results, "")
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
            self.logLine.emit(f"[ERROR] {err}")
            self.finishedPreview.emit([], [], err)


class UnifyApplyWorker(QThread):
    """Apply ONLY user-checked rows via anime_all.un_apply_tree (creates undo JSON logs)."""

    logLine = Signal(str)
    finishedApply = Signal(int, list)  # (renamed_count, errors)

    def __init__(self, raw_results: list[Any], selected_keys: set[tuple[str, str]], parent=None) -> None:
        super().__init__(parent)
        self.raw_results = raw_results
        self.selected_keys = selected_keys

    def run(self) -> None:
        try:
            mod = load_anime_module()
            filtered: list[tuple[Path, list[Any]]] = []
            for folder_path, eps in self.raw_results:
                kept = [
                    ep for ep in eps
                    if (str(folder_path), ep.path.name) in self.selected_keys
                    and getattr(ep, "new_name", "")
                    and ep.new_name != ep.path.name
                ]
                if kept:
                    filtered.append((Path(folder_path), kept))

            if not filtered:
                self.logLine.emit(">>> هیچ فایل انتخاب‌شده‌ای برای تغییر نام وجود نداشت.")
                self.finishedApply.emit(0, [])
                return

            self.logLine.emit(f">>> اعمال تغییر نام ایمن روی {sum(len(e) for _, e in filtered)} فایل...")
            count, errors = mod.un_apply_tree(filtered)
            self.logLine.emit(f">>> انجام شد: {count} فایل تغییر نام یافت (گزارش بازگردانی ذخیره شد).")
            for err in errors:
                self.logLine.emit(f"[ERROR] {err}")
            self.finishedApply.emit(int(count), list(errors))
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
            self.logLine.emit(f"[ERROR] {err}")
            self.finishedApply.emit(0, [err])


class UnifyUndoWorker(QThread):
    """Undo latest rename batch across a folder tree using anime_all.un_undo."""

    logLine = Signal(str)
    finishedUndo = Signal(int, list)

    def __init__(self, folder: str, parent=None) -> None:
        super().__init__(parent)
        self.folder = folder

    def run(self) -> None:
        try:
            root = Path(self.folder)
            if not root.is_dir():
                self.finishedUndo.emit(0, ["پوشه معتبر انتخاب نشده است."])
                return
            self.logLine.emit(f">>> بازگردانی آخرین تغییر نام در: {root}")
            mod = load_anime_module()
            count, errors = mod.un_undo(root)
            self.logLine.emit(f">>> بازگردانی انجام شد: {count} فایل به نام قبلی برگشت.")
            for err in errors:
                self.logLine.emit(f"[ERROR] {err}")
            self.finishedUndo.emit(int(count), list(errors))
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}"
            self.logLine.emit(f"[ERROR] {err}")
            self.finishedUndo.emit(0, [err])


class CommandWorker(QThread):
    """Runs anime_all.py or rename_episodes.py inside an isolated --worker subprocess."""

    logLine = Signal(str)
    finishedJob = Signal(int, list, bool)  # (exit_code, all_lines, was_stopped)

    def __init__(self, tool: str, args: list[str], launcher_script: Path, parent=None) -> None:
        super().__init__(parent)
        self.tool = tool
        self.args = list(args)
        self.launcher_script = launcher_script
        self._proc: subprocess.Popen[str] | None = None
        self._stopped = False

    def stop(self) -> None:
        self._stopped = True
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except Exception:
                pass

    def run(self) -> None:
        lines: list[str] = []
        if self.tool == "anime_all" and (not self.args or self.args[0] not in ALLOWED_ANIME_COMMANDS):
            msg = "[ERROR] دستور انتخاب‌شده مجاز نیست."
            self.logLine.emit(msg)
            self.finishedJob.emit(1, [msg], False)
            return

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUNBUFFERED"] = "1"
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--worker", self.tool, *self.args]
        else:
            cmd = [sys.executable, str(self.launcher_script), "--worker", self.tool, *self.args]

        header = f">>> شروع {self.tool} {' '.join(self.args)}"
        self.logLine.emit(header)
        lines.append(header)

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                cwd=str(app_home_dir()),
                creationflags=CREATE_NO_WINDOW,
            )
            self._proc = proc
            if proc.stdin:
                try:
                    proc.stdin.close()
                except Exception:
                    pass

            assert proc.stdout is not None
            for raw in proc.stdout:
                cleaned = redact_sensitive_line(raw.rstrip("\r\n"))
                lines.append(cleaned)
                self.logLine.emit(cleaned)
            rc = proc.wait()
            if self._stopped:
                stop_msg = ">>> عملیات به درخواست کاربر متوقف شد."
                lines.append(stop_msg)
                self.logLine.emit(stop_msg)
            else:
                end_msg = f">>> پایان عملیات (کد خروج: {rc})"
                lines.append(end_msg)
                self.logLine.emit(end_msg)
            self.finishedJob.emit(int(rc), lines, self._stopped)
        except Exception as exc:
            err = f"[ERROR] {type(exc).__name__}: {exc}"
            lines.append(err)
            self.logLine.emit(err)
            self.finishedJob.emit(1, lines, self._stopped)
        finally:
            self._proc = None
