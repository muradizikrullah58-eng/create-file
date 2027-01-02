"""Pure-Python business helpers for the PySide6 desktop app.

Handles BiDi isolation, structured preview rows, search/filtering, safe
telegram_config.json / autopilot.json I/O (never exposing auth keys),
channel validation/normalization, and stdout parsing from anime_all.py.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Bidirectional isolate characters so English filenames stay intact inside Persian text
LRI = "\u2066"
PDI = "\u2069"

PERSIAN_DIGIT_TRANS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
USERNAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{3,31}$")
NUMERIC_ID_RE = re.compile(r"^-?\d{6,18}$")
TME_RE = re.compile(r"(?:https?://)?(?:www\.)?(?:t\.me|telegram\.me)/(?:s/)?([A-Za-z0-9_]+)/?", re.IGNORECASE)

APP_SETTINGS_DIR = Path.home() / "anime_all_settings"
TG_CONFIG_PATH = APP_SETTINGS_DIR / "telegram_config.json"
AUTOPILOT_CONFIG_PATH = APP_SETTINGS_DIR / "autopilot.json"
APPEARANCE_CONFIG_PATH = APP_SETTINGS_DIR / "appearance.json"

DEFAULT_AUTOPILOT: dict[str, Any] = {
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

SECRET_KEYS = {"api_id", "api_hash", "proxy", "phone", "session", "session_string", "bot_token"}

STATUS_LABELS_FA = {
    "ready": "آماده",
    "unchanged": "بدون تغییر",
    "warning": "هشدار",
    "error": "خطا",
}


def ltr_isolate(text: str) -> str:
    """Wrap English filenames/paths so they never reorder inside RTL Persian sentences."""
    if not text:
        return ""
    return f"{LRI}{text}{PDI}"


@dataclass
class PreviewRow:
    old_name: str
    new_name: str
    status: str = "ready"          # ready | unchanged | warning | error
    status_label: str = "آماده"
    detail: str = ""
    folder: str = ""
    kind: str = "generic"          # unify | move | fix | dupe | clean | cover | episode | fetch | generic
    checked: bool = True
    extra: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.status not in STATUS_LABELS_FA:
            self.status = "warning"
        if not self.status_label:
            self.status_label = STATUS_LABELS_FA[self.status]
        # Never pre-check error or unchanged rows
        if self.status in ("error", "unchanged"):
            self.checked = False


def filter_preview_rows(
    rows: list[PreviewRow],
    query: str = "",
    status_filter: str = "all",
) -> list[int]:
    """Return indices of rows matching live search query and status filter."""
    q = (query or "").strip().lower()
    indices: list[int] = []
    for i, row in enumerate(rows):
        if status_filter == "changed" and row.status != "ready":
            continue
        elif status_filter in ("ready", "unchanged", "warning", "error") and row.status != status_filter:
            continue
        if q:
            hay = f"{row.old_name} {row.new_name} {row.detail} {row.status_label} {row.folder}".lower()
            if q not in hay:
                continue
        indices.append(i)
    return indices


def normalize_channel_input(raw: str) -> str:
    """Normalize @name, t.me/s/name, or numeric channel ID (supports Persian digits)."""
    s = (raw or "").strip().translate(PERSIAN_DIGIT_TRANS)
    if not s:
        return ""
    m = TME_RE.search(s)
    if m:
        return m.group(1)
    s = s.lstrip("@").strip()
    return s


def validate_channel(raw: str, existing_ids: list[str] | set[str]) -> tuple[bool, str, str]:
    """Validate channel ID; returns (ok, normalized_or_error, kind_or_code)."""
    norm = normalize_channel_input(raw)
    if not norm:
        return False, "لطفاً نام کاربری، لینک t.me یا شناسه عددی وارد کنید.", "empty"
    if NUMERIC_ID_RE.match(norm):
        if norm.lower() in {x.lower() for x in existing_ids}:
            return False, "این کانال قبلاً در لیست وجود دارد.", "duplicate"
        return True, norm, "numeric"
    if not USERNAME_RE.match(norm):
        return False, "فرمت نامعتبر است (۴ تا ۳۲ کاراکتر انگلیسی یا شناسه عددی).", "invalid"
    if norm.lower().endswith("bot"):
        return False, "نام کاربری ربات (bot) مجاز نیست.", "bot"
    if norm.lower() in {x.lower() for x in existing_ids}:
        return False, "این کانال قبلاً در لیست وجود دارد.", "duplicate"
    return True, norm, "username"


def read_json_dict(path: Path) -> dict[str, Any]:
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def load_channels_safe(path: Path = TG_CONFIG_PATH, defaults: list[str] | None = None) -> tuple[list[dict[str, Any]], bool]:
    """Load channels list without ever exposing api_id/api_hash/proxy."""
    cfg = read_json_dict(path)
    default_list = defaults or ["AnimotionArt"]
    default_lower = {c.lower() for c in default_list}
    has_auth = bool(cfg.get("api_id") and cfg.get("api_hash"))

    raw_active = cfg.get("channels") if isinstance(cfg.get("channels"), list) else default_list
    raw_disabled = cfg.get("disabled_channels") if isinstance(cfg.get("disabled_channels"), list) else []

    seen: set[str] = set()
    items: list[dict[str, Any]] = []
    for entry, enabled in [(x, True) for x in raw_active] + [(x, False) for x in raw_disabled]:
        cid = str(entry).strip().lstrip("@")
        if not cid or cid.lower().endswith("bot") or cid.lower() in seen:
            continue
        seen.add(cid.lower())
        items.append({
            "id": cid,
            "enabled": enabled,
            "source": "default" if cid.lower() in default_lower else "user",
            "is_numeric": cid.lstrip("-").isdigit(),
        })
    return items, has_auth


def save_channels_preserve_secrets(items: list[dict[str, Any]], path: Path = TG_CONFIG_PATH) -> tuple[int, int]:
    """Save active/disabled channels while silently preserving auth & unknown config fields."""
    cfg = read_json_dict(path)
    active: list[str] = []
    disabled: list[str] = []
    seen: set[str] = set()

    for item in items:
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

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(active), len(disabled)


def load_autopilot_settings(path: Path = AUTOPILOT_CONFIG_PATH) -> dict[str, Any]:
    cfg = dict(DEFAULT_AUTOPILOT)
    loaded = read_json_dict(path)
    for key in DEFAULT_AUTOPILOT:
        if key in loaded:
            if key == "new_in":
                cfg[key] = str(loaded[key] or "")
            else:
                cfg[key] = bool(loaded[key])
    return cfg


def save_autopilot_settings(settings: dict[str, Any], path: Path = AUTOPILOT_CONFIG_PATH) -> None:
    cfg = {
        "new_in": str(settings.get("new_in", "")).strip(),
        "auto": bool(settings.get("auto", True)),
        "fixnames": bool(settings.get("fixnames", True)),
        "dupes": bool(settings.get("dupes", True)),
        "covers": bool(settings.get("covers", True)),
        "episodes": bool(settings.get("episodes", True)),
        "fetch": bool(settings.get("fetch", True)),
        "clean": bool(settings.get("clean", False)),
        "include_rename": bool(settings.get("include_rename", False)),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def redact_sensitive_line(line: str) -> str:
    """Ensure accidental credential fields never appear inside the live GUI log."""
    lower = line.lower()
    for key in ("api_hash", "api_id", "session_string", "bot_token"):
        if key in lower and (":" in line or "=" in line):
            return f"[اطلاعات محرمانه {key} مخفی شد]"
    return line


ARROW_RE = re.compile(r"^(.*?)\s*(?:->|→|=>)\s*(.+)$")
ZERO_BYTE_RE = re.compile(r"(0\s*byte|صفر بایت|خالی|broken|خراب|ناقص|incomplete)", re.IGNORECASE)
WARN_LINE_RE = re.compile(r"(هشدار|توجه|warning|skip|رد شد|نامشخص|conflict|collision|تکراری)", re.IGNORECASE)
ERR_LINE_RE = re.compile(r"(\[error\]|خطا|error|failed|ناموفق|permissionerror|filenotfound)", re.IGNORECASE)


def parse_script_output_to_rows(lines: list[str], kind: str = "generic") -> list[PreviewRow]:
    """Best-effort parser transforming anime_all / rename_episodes stdout into preview rows."""
    rows: list[PreviewRow] = []
    pending_src: str | None = None

    for raw in lines:
        line = redact_sensitive_line(raw).replace("\u200e", "").replace("\u200f", "").strip()
        if not line or line.startswith((">>>", "===", "---")):
            continue

        # Two-line format from un_show: "old_name" then "-> new_name"
        if line.startswith(("->", "→")) and pending_src:
            new_part = line.lstrip("->→ ").strip()
            unchanged = "(بدون تغییر)" in new_part or new_part == pending_src
            new_clean = new_part.replace("(بدون تغییر)", "").strip()
            rows.append(
                PreviewRow(
                    old_name=pending_src,
                    new_name=new_clean or pending_src,
                    status="unchanged" if unchanged else "ready",
                    status_label="بدون تغییر" if unchanged else "آماده",
                    kind=kind,
                    checked=not unchanged,
                )
            )
            pending_src = None
            continue

        m = ARROW_RE.match(line)
        if m and len(m.group(1).strip()) >= 2 and len(m.group(2).strip()) >= 2:
            src = m.group(1).strip(" •-*[]")
            dst = m.group(2).strip(" •-*")
            # Ignore generic progress phrases
            if not src.lower().startswith(("http", "api", "step", "done")):
                is_same = src == dst or "(بدون تغییر)" in dst
                is_err = bool(ERR_LINE_RE.search(line))
                is_warn = bool(WARN_LINE_RE.search(line)) and not is_err
                st = "error" if is_err else ("unchanged" if is_same else ("warning" if is_warn else "ready"))
                rows.append(
                    PreviewRow(
                        old_name=src,
                        new_name=dst.replace("(بدون تغییر)", "").strip(),
                        status=st,
                        status_label=STATUS_LABELS_FA[st],
                        detail=line,
                        kind=kind,
                        checked=(st == "ready"),
                    )
                )
                pending_src = None
                continue

        if ERR_LINE_RE.search(line) or ZERO_BYTE_RE.search(line):
            rows.append(
                PreviewRow(
                    old_name=line[:140],
                    new_name="—",
                    status="error",
                    status_label="خطا",
                    detail=line,
                    kind=kind,
                    checked=False,
                )
            )
            pending_src = None
        elif WARN_LINE_RE.search(line):
            rows.append(
                PreviewRow(
                    old_name=line[:140],
                    new_name="—",
                    status="warning",
                    status_label="هشدار",
                    detail=line,
                    kind=kind,
                    checked=False,
                )
            )
            pending_src = None
        else:
            pending_src = line if "." in line and len(line) < 160 else None

    return rows


def build_anime_command_args(
    cmd: str,
    folder: str,
    *,
    go: bool = False,
    options: dict[str, Any] | None = None,
) -> list[str]:
    """Build safe CLI argument list for anime_all.py worker execution."""
    opts = options or {}
    args: list[str] = [cmd]
    if folder.strip():
        args.append(folder.strip())
    if go:
        args.append("--go")

    if cmd == "autopilot":
        if str(opts.get("new_in", "")).strip():
            args.extend(["--new-in", str(opts["new_in"]).strip()])
        flag_pairs = [
            ("auto", "--auto", "--no-auto"),
            ("fixnames", "--fixnames", "--no-fixnames"),
            ("dupes", "--dupes", "--no-dupes"),
            ("covers", "--covers", "--no-covers"),
            ("episodes", "--episodes", "--no-episodes"),
            ("fetch", "--fetch", "--no-fetch"),
            ("clean", "--clean", "--no-clean"),
            ("include_rename", "--include-rename", "--no-rename"),
        ]
        for key, on_flag, off_flag in flag_pairs:
            if key in opts:
                args.append(on_flag if opts[key] else off_flag)
    elif cmd == "auto":
        if str(opts.get("new_in", "")).strip():
            args.extend(["--new-in", str(opts["new_in"]).strip()])
        if opts.get("official_name"):
            args.append("--official-name")
        if opts.get("no_online"):
            args.append("--no-telegram")
        args.append("--no-ask")
    elif cmd in ("move", "sort"):
        if opts.get("online"):
            args.append("--online")
        if cmd == "move" and opts.get("delete_dups"):
            args.append("--delete-dups")
    elif cmd == "newfolders":
        if opts.get("create"):
            args.append("--create")
        if opts.get("keep_name"):
            args.append("--keep-name")
    elif cmd == "fixnames":
        if opts.get("offline"):
            args.append("--offline")
    elif cmd == "covers":
        if opts.get("telegram_only"):
            args.append("--telegram-only")
        elif opts.get("site_only"):
            args.append("--site-only")
        if opts.get("refresh"):
            args.append("--refresh")
        if opts.get("with_icons"):
            args.append("--icons")
    elif cmd == "icons":
        if opts.get("force"):
            args.append("--force")
    elif cmd == "clean":
        if opts.get("delete_dups"):
            args.append("--delete-dups")
    elif cmd == "episodes":
        if opts.get("only_airing"):
            args.append("--only-airing")
        if opts.get("offline"):
            args.append("--offline")
    elif cmd == "airing":
        if opts.get("only_airing"):
            args.append("--only-airing")
    elif cmd == "fetch":
        if opts.get("from_start"):
            args.append("--from-start")
        if opts.get("deep"):
            args.append("--deep")

    return args


def export_rows_csv(rows: list[PreviewRow], output_path: Path) -> int:
    """Export structured preview/report rows as UTF-8 BOM CSV for Excel compatibility."""
    import csv

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["نام قدیم", "نام جدید", "وضعیت", "جزئیات", "پوشه"])
        for row in rows:
            writer.writerow([row.old_name, row.new_name, row.status_label, row.detail, row.folder])
    return len(rows)
