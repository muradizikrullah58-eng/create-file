"""
Native-window graphical desktop launcher for anime_all & rename_episodes.

- Zero CMD window when built with PyInstaller --noconsole.
- Opens the Persian RTL React Web UI inside a dedicated app window (Edge/Chrome --app mode).
- Directly reads & writes %USERPROFILE%\\anime_all_settings\\telegram_config.json
  and autopilot.json while NEVER exposing api_id / api_hash / proxy to the UI or API.
- Opens a real native folder picker dialog (tkinter.filedialog.askdirectory).
- Runs ALL anime_all.py and rename_episodes.py modules in an isolated --worker subprocess
  with live UTF-8 log streaming inside the GUI (no terminal needed).
"""
from __future__ import annotations

import importlib.util
import json
import mimetypes
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

APP_DIR = Path.home() / "anime_all_settings"
TG_CFG = APP_DIR / "telegram_config.json"
AUTOPILOT_CFG = APP_DIR / "autopilot.json"

ALLOWED_ANIME_COMMANDS = {
    "autopilot", "auto", "sort", "move", "newfolders", "fixnames",
    "dupes", "clean", "covers", "icons", "episodes", "fetch",
    "airing", "missing", "marveldc", "sites", "unify", "rename",
}

CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _pyinstaller_runtime_imports() -> None:
    """Never called; keeps PyInstaller from dropping modules loaded dynamically via importlib."""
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
    import re  # noqa: F401
    import unicodedata  # noqa: F401
    import urllib.error  # noqa: F401
    import urllib.parse  # noqa: F401
    import urllib.request  # noqa: F401
    import uuid  # noqa: F401
    import tkinter  # noqa: F401
    from tkinter import filedialog, messagebox, ttk  # noqa: F401
    import PIL  # noqa: F401
    from PIL import Image  # noqa: F401
    import socks  # noqa: F401
    import telethon  # noqa: F401
    import telethon.sync  # noqa: F401
    import telethon.errors  # noqa: F401
    import telethon.tl.types  # noqa: F401
    import telethon.tl.functions.channels  # noqa: F401


def resource_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def app_home_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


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
    raise FileNotFoundError(f"Script not found: {filename}")


def run_worker_mode(tool: str, args: list[str]) -> int:
    """Execute anime_all.py or rename_episodes.py directly inside a clean worker subprocess."""
    if sys.stdout:
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except Exception:
            pass
    if sys.stderr:
        try:
            sys.stderr.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except Exception:
            pass

    if tool == "anime_all":
        script = find_script("anime_all.py")
        spec = importlib.util.spec_from_file_location("anime_all_worker", str(script))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.prepare_settings()
        mod.run(args)
        return 0

    if tool == "rename_episodes":
        script = find_script("rename_episodes.py")
        sys.argv = [str(script)] + args
        spec = importlib.util.spec_from_file_location("rename_episodes_worker", str(script))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.main()
        return 0

    print(f"Unknown tool: {tool}", flush=True)
    return 1


class JobManager:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.proc: subprocess.Popen | None = None
        self.running = False
        self.tool = ""
        self.args: list[str] = []
        self.lines: list[str] = []
        self.exit_code: int | None = None
        self.started_at = 0.0
        self.finished_at: float | None = None

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "running": self.running,
                "tool": self.tool,
                "args": self.args,
                "lines": self.lines[-800:],
                "exitCode": self.exit_code,
                "startedAt": self.started_at,
                "finishedAt": self.finished_at,
            }

    def start(self, tool: str, args: list[str]) -> tuple[bool, str]:
        with self.lock:
            if self.running:
                return False, "یک عملیات در حال اجرا است. ابتدا آن را متوقف کنید یا صبر کنید تمام شود."
            if tool not in ("anime_all", "rename_episodes"):
                return False, "ابزار انتخاب‌شده نامعتبر است."
            if tool == "anime_all" and (not args or args[0] not in ALLOWED_ANIME_COMMANDS):
                return False, "دستور انتخاب‌شده مجاز نیست."

            self.running = True
            self.tool = tool
            self.args = list(args)
            self.lines = [f">>> شروع {tool} {' '.join(args)}"]
            self.exit_code = None
            self.started_at = time.time()
            self.finished_at = None

        t = threading.Thread(target=self._run_thread, args=(tool, list(args)), daemon=True)
        t.start()
        return True, "ok"

    def _run_thread(self, tool: str, args: list[str]) -> None:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUNBUFFERED"] = "1"
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--worker", tool, *args]
        else:
            cmd = [sys.executable, str(Path(__file__).resolve()), "--worker", tool, *args]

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
            with self.lock:
                self.proc = proc

            # Auto-answer stdin EOF safely for any unexpected interactive fallback
            if proc.stdin:
                try:
                    proc.stdin.close()
                except Exception:
                    pass

            assert proc.stdout is not None
            for line in proc.stdout:
                cleaned = line.rstrip("\r\n")
                with self.lock:
                    self.lines.append(cleaned)
            rc = proc.wait()
            with self.lock:
                self.exit_code = rc
                self.running = False
                self.finished_at = time.time()
                self.proc = None
                self.lines.append(
                    f">>> پایان کار (کد خروج: {rc})"
                )
        except Exception as e:
            with self.lock:
                self.lines.append(f"[ERROR] {type(e).__name__}: {e}")
                self.exit_code = 1
                self.running = False
                self.finished_at = time.time()
                self.proc = None

    def stop(self) -> bool:
        with self.lock:
            if self.proc and self.running:
                try:
                    self.proc.terminate()
                    self.lines.append(">>> عملیات به درخواست کاربر متوقف شد.")
                    return True
                except Exception:
                    return False
        return False


JOBS = JobManager()


def read_tg_config_raw() -> dict:
    try:
        if TG_CFG.exists():
            data = json.loads(TG_CFG.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def load_default_channels() -> list[str]:
    import ast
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


def pick_folder_native(initial_dir: str = "") -> str:
    """Open a real OS folder picker dialog and return the full path."""
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    try:
        root.attributes("-topmost", True)
    except Exception:
        pass
    kwargs = {"title": "انتخاب پوشه انیمه / مانهوا"}
    if initial_dir and Path(initial_dir).is_dir():
        kwargs["initialdir"] = initial_dir
    selected = filedialog.askdirectory(**kwargs)
    root.destroy()
    return str(Path(selected)) if selected else ""


class DesktopHandler(BaseHTTPRequestHandler):
    dist_dir = resource_root() / "dist"

    def log_message(self, format: str, *args) -> None:
        return  # Keep silent without a console

    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0 or length > 2 * 1024 * 1024:
            return {}
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/status":
            cfg = read_tg_config_raw()
            has_auth = bool(cfg.get("api_id") and cfg.get("api_hash"))
            self._send_json({
                "desktop": True,
                "telegramConfigured": has_auth,
                "hasAuthFields": has_auth,
                "settingsDir": str(APP_DIR),
                "appDir": str(app_home_dir()),
                "hasConfigFile": TG_CFG.exists(),
            })
            return

        if path == "/api/channels":
            cfg = read_tg_config_raw()
            defaults = load_default_channels()
            default_lower = {c.lower() for c in defaults}
            raw_active = cfg.get("channels") if isinstance(cfg.get("channels"), list) else defaults
            raw_disabled = cfg.get("disabled_channels") if isinstance(cfg.get("disabled_channels"), list) else []
            seen: set[str] = set()
            items = []
            for entry, enabled in [(x, True) for x in raw_active] + [(x, False) for x in raw_disabled]:
                s = str(entry).strip().lstrip("@")
                if not s or s.lower().endswith("bot") or s.lower() in seen:
                    continue
                seen.add(s.lower())
                items.append({
                    "id": s,
                    "enabled": enabled,
                    "source": "default" if s.lower() in default_lower else "user",
                    "isNumeric": s.lstrip("-").isdigit(),
                })
            # NEVER return api_id, api_hash, or proxy!
            self._send_json({"channels": items, "hasAuthFields": bool(cfg.get("api_id") and cfg.get("api_hash"))})
            return

        if path == "/api/autopilot":
            cfg = {
                "new_in": "",
                "auto": True,
                "fixnames": True,
                "dupes": True,
                "covers": True,
                "episodes": True,
                "fetch": True,
                "clean": False,
                "include_rename": False,
            }
            try:
                if AUTOPILOT_CFG.exists():
                    loaded = json.loads(AUTOPILOT_CFG.read_text(encoding="utf-8"))
                    if isinstance(loaded, dict):
                        cfg.update(loaded)
            except Exception:
                pass
            self._send_json(cfg)
            return

        if path == "/api/job":
            self._send_json(JOBS.snapshot())
            return

        # Serve bundled React dist/ static files (confined to dist_dir)
        dist_root = self.dist_dir.resolve()
        rel = "index.html" if path == "/" else path.lstrip("/")
        target = (dist_root / rel).resolve()
        if not target.is_relative_to(dist_root) or not target.is_file():
            target = dist_root / "index.html"
        if not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Web UI build missing")
            return

        mime, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}" + ("; charset=utf-8" if (mime or "").startswith("text/") else ""))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        if path == "/api/channels":
            body = self._read_json()
            incoming = body.get("channels")
            if not isinstance(incoming, list):
                self._send_json({"ok": False, "error": "لیست کانال‌ها نامعتبر است."}, 400)
                return

            # Preserve existing secret/unknown fields (api_id, api_hash, proxy, etc.)
            cfg = read_tg_config_raw()
            active: list[str] = []
            disabled: list[str] = []
            seen: set[str] = set()
            for item in incoming:
                if not isinstance(item, dict):
                    continue
                cid = str(item.get("id", "")).strip().lstrip("@")
                if not cid or cid.lower().endswith("bot") or cid.lower() in seen:
                    continue
                seen.add(cid.lower())
                if item.get("enabled", True):
                    active.append(cid)
                else:
                    disabled.append(cid)

            cfg["channels"] = active
            cfg["max_channels"] = max(12, len(active))
            if disabled:
                cfg["disabled_channels"] = disabled
            else:
                cfg.pop("disabled_channels", None)

            APP_DIR.mkdir(parents=True, exist_ok=True)
            TG_CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json({"ok": True, "activeCount": len(active), "disabledCount": len(disabled)})
            return

        if path == "/api/autopilot":
            body = self._read_json()
            cfg = {
                "new_in": str(body.get("new_in", "")).strip(),
                "auto": bool(body.get("auto", True)),
                "fixnames": bool(body.get("fixnames", True)),
                "dupes": bool(body.get("dupes", True)),
                "covers": bool(body.get("covers", True)),
                "episodes": bool(body.get("episodes", True)),
                "fetch": bool(body.get("fetch", True)),
                "clean": bool(body.get("clean", False)),
                "include_rename": bool(body.get("include_rename", False)),
            }
            APP_DIR.mkdir(parents=True, exist_ok=True)
            AUTOPILOT_CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json({"ok": True})
            return

        if path == "/api/pick-folder":
            body = self._read_json()
            initial = str(body.get("initialDir", "")).strip()
            try:
                folder = pick_folder_native(initial)
                self._send_json({"ok": True, "folder": folder})
            except Exception as e:
                self._send_json({"ok": False, "error": f"خطا در باز کردن انتخابگر پوشه: {e}"}, 500)
            return

        if path == "/api/run":
            body = self._read_json()
            tool = str(body.get("tool", "anime_all"))
            args = body.get("args", [])
            if not isinstance(args, list) or not all(isinstance(x, str) for x in args):
                self._send_json({"ok": False, "error": "آرگومان‌های ارسالی نامعتبر هستند."}, 400)
                return
            ok, msg = JOBS.start(tool, args)
            self._send_json({"ok": ok, "message": msg}, 200 if ok else 409)
            return

        if path == "/api/stop":
            stopped = JOBS.stop()
            self._send_json({"ok": stopped})
            return

        self.send_error(HTTPStatus.NOT_FOUND)


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def open_app_window(url: str) -> tuple[subprocess.Popen | None, Path | None]:
    """Open URL in a dedicated Edge/Chrome app window (no terminal, no tabs)."""
    import tempfile

    candidates = [
        shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for exe in candidates:
        if exe and Path(exe).is_file():
            profile_dir = Path(tempfile.mkdtemp(prefix="anime_all_gui_"))
            try:
                proc = subprocess.Popen(
                    [
                        str(exe),
                        f"--app={url}",
                        f"--user-data-dir={profile_dir}",
                        "--window-size=1280,820",
                        "--no-first-run",
                        "--no-default-browser-check",
                    ],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return proc, profile_dir
            except Exception:
                shutil.rmtree(profile_dir, ignore_errors=True)
                continue
    webbrowser.open(url)
    return None, None


def main() -> None:
    if len(sys.argv) >= 3 and sys.argv[1] == "--worker":
        raise SystemExit(run_worker_mode(sys.argv[2], sys.argv[3:]))

    port = find_free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), DesktopHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    url = f"http://127.0.0.1:{port}/"
    proc, profile_dir = open_app_window(url)

    try:
        if proc is not None:
            proc.wait()
        else:
            while True:
                time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        JOBS.stop()
        server.shutdown()
        if profile_dir is not None:
            shutil.rmtree(profile_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
