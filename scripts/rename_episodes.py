#!/usr/bin/env python3
"""یکسان‌سازی نام قسمت‌ها: @AniPlus_Name_Quality_هاردساب_Ep05.mkv

فایل را در هر پوشه‌ای بگذارید و اجرا کنید (دوبار کلیک یا python rename_episodes.py).
همان پوشه و همه‌ی زیرپوشه‌ها یکی‌یکی بررسی می‌شوند، پیش‌نمایش در یک پنجره می‌آید
و تا تأیید نکنید چیزی تغییر نمی‌کند. فایل‌هایی که نامشان درست است دست نمی‌خورند.

    python rename_episodes.py "مسیر پوشه"    بررسی یک پوشه‌ی دیگر
    python rename_episodes.py --console      بدون پنجره
    python rename_episodes.py --undo         برگرداندن آخرین تغییر

هر فایلی که اطلاعاتش قطعی نباشد تغییر نمی‌کند و فقط گزارش می‌شود.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import uuid
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

PREFIX = "@AniPlus"
VIDEO_EXT = {".mkv", ".mp4", ".avi"}
LOG_GLOB = ".rename_log_*.json"
STANDARD = re.compile(rf"{PREFIX}_.+_\d{{3,4}}p_(?:هاردساب|سافت‌ساب|دوبله)_Ep\d+(?:\.5)?(?:v\d)?")
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
DEC = "\x00"  # جای‌نگهدار ممیز در قسمت‌هایی مثل 12.5
NUM = rf"\d{{1,4}}(?:{DEC}5)?(?:v\d)?"

SUB_TYPES = {
    "هاردساب": r"هارد\s*-?\s*ساب|hard\s*-?\s*sub(?:bed)?|\bh-?sub\b",
    "سافت‌ساب": r"سافت\s*-?\s*ساب|soft\s*-?\s*sub(?:bed)?",
    "دوبله": r"دوبله(?:\s*فارسی)?|\bdubbed\b",
}
JUNK = (r"web[\s-]?dl|web[\s-]?rip|blu[\s-]?ray|bd[\s-]?rip|\bbd\b|hdtv|"
        r"\b[xh][\s]?26[45]\b|\bhevc\b|\bavc\b|\b(?:8|10)[\s-]?bit\b|"
        r"\b(?:aac|flac|opus|ac3)\b")


@dataclass
class Episode:
    path: Path
    title: str = ""
    season: int = 1
    number: str = ""
    quality: str = ""
    sub: str = ""
    problems: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    new_name: str = ""

    @property
    def key(self):
        """کلید اثر: فقط تفاوت فاصله، خط تیره و حروف بزرگ و کوچک نادیده گرفته می‌شود."""
        return (re.sub(r"[\W_]+", "", self.title.casefold()), self.season)

    @property
    def value(self):
        return float(re.sub(r"v\d$", "", self.number))


def probe_quality(path):
    """کیفیت واقعی تصویر با ffprobe (اگر نصب باشد)."""
    if not shutil.which("ffprobe"):
        return ""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height", "-of", "csv=p=0", str(path.resolve())],
            capture_output=True, text=True, timeout=30).stdout
        w, h = map(int, out.strip().split(",")[:2])
    except (ValueError, OSError, subprocess.TimeoutExpired):
        return ""
    # عرض هم بررسی می‌شود چون ویدیوهای برش‌خورده (مثل 1920x800) ارتفاع کمتری دارند
    for label, min_w, min_h in (("2160p", 3000, 1800), ("1080p", 1700, 1000),
                                ("720p", 1200, 700), ("480p", 600, 400)):
        if w >= min_w or h >= min_h:
            return label
    return ""


def parse(path, default_sub="", default_name="", probe=True):
    ep = Episode(path)
    s = unicodedata.normalize("NFC", path.stem).translate(DIGITS)
    s = s.replace("ي", "ی").replace("ك", "ک")
    s = re.sub(r"[_\u200c\u200e\u200f]+", " ", s)
    s = re.sub(r"@[A-Za-z0-9]+", " ", s)
    s = re.sub(r"(?i)\b(?:aac|ddp?\+?|dts|ac3)\s?\d\.\d\b", " ", s)
    s = re.sub(r"(?<=\d)\.(?=5(?![0-9A-Za-z]))", DEC, s).replace(".", " ")

    # کیفیت
    found = {f"{m}p" for m in re.findall(r"(?i)(?<!\d)(2160|1080|720|480)p(?![a-z])", s)}
    found |= {f"{m}p" for m in re.findall(r"(?i)(?<!\d)\d{3,4}\s?[x×]\s?(2160|1080|720|480)(?!\d)", s)}
    s = re.sub(r"(?i)(?<!\d)(?:\d{3,4}\s?[x×]\s?)?(?:2160|1080|720|480)p(?![a-z])", " ", s)
    s = re.sub(r"(?i)(?<!\d)\d{3,4}\s?[x×]\s?(?:2160|1080|720|480)(?!\d)", " ", s)
    real = probe_quality(path) if probe else ""
    if len(found) > 1:
        ep.problems.append("چند کیفیت متفاوت در نام فایل است")
    elif found:
        ep.quality = found.pop()
        if real and real != ep.quality:
            ep.problems.append(f"نام فایل {ep.quality} است ولی تصویر واقعی {real} است")
    elif real:
        ep.quality = real
        ep.notes.append("کیفیت از خود ویدیو خوانده شد")
    else:
        ep.problems.append("کیفیت مشخص نیست")

    # نوع زیرنویس
    subs = []
    for label, pattern in SUB_TYPES.items():
        s, count = re.subn(f"(?i)(?:{pattern})", " ", s)
        if count:
            subs.append(label)
    if len(subs) == 1:
        ep.sub = subs[0]
    elif subs:
        ep.problems.append("چند نوع زیرنویس در نام فایل است")
    elif default_sub:
        ep.sub = default_sub
        ep.notes.append(f"نوع زیرنویس از تنظیم شما: {default_sub}")
    else:
        ep.problems.append("نوع زیرنویس مشخص نیست (گزینه --sub)")

    # سال داخل پرانتز بخشی از نام است: دو نسخه‌ی یک اثر نباید ترکیب شوند
    years = []

    def keep_year(m):
        years.append(m.group(1))
        return f" \ue000{chr(0xE100 + len(years) - 1)} "

    s = re.sub(r"\(\s*((?:19|20)\d\d)\s*\)", keep_year, s)
    # براکت عددی (شماره قسمت) می‌ماند؛ بقیه (گروه، CRC و ...) حذف می‌شود
    s = re.sub(r"[\[\(\{]([^\]\)\}]*)[\]\)\}]",
               lambda m: f" {m[1].strip()} " if re.fullmatch(rf"\s*{NUM}\s*", m[1]) else " ", s)
    s = re.sub(f"(?i){JUNK}", " ", s)
    s = re.sub(r"(?i)(?<=\d)[\s-]+(?:END|FINAL)[\s-]*$", "", s)

    # فصل
    season_patterns = (r"(?i)\bS(\d{1,2})(?=[\s-]*E(?:P)?\s*\d)",
                       r"(?i)\b(\d{1,2})(?:st|nd|rd|th)[\s-]*season\b",
                       r"(?i)\bseason\s*(\d{1,2})\b",
                       r"فصل\s*(\d{1,2})",
                       r"(?i)\bS(\d{1,2})\b")
    for pattern in season_patterns:
        m = re.search(pattern, s)
        if m:
            ep.season = int(m[1])
            s = s[:m.start()] + " " + s[m.end():]
            break

    # شماره قسمت
    if re.search(r"(?i)\bE?(\d{2,4})\s?-\s?E(\d{2,4})\b", s):
        ep.problems.append("فایل چندقسمتی است؛ دستی بررسی شود")
    m = re.search(rf"(?i)(?:(?<![A-Za-z])(?:episode|ep|e)|قسمت|#)[\s-]*({NUM})(?![A-Za-z0-9])", s)
    if not m:
        # «Name - 05 - عنوان قسمت»
        m = re.search(rf"\s-\s*({NUM})\s*-\s", s)
    if not m:
        numbers = list(re.finditer(rf"(?<![A-Za-z0-9])({NUM})(?![A-Za-z0-9])", s))
        if numbers and not s[numbers[-1].end():].strip(" -"):
            m = numbers[-1]
    if not m:
        ep.problems.append("شماره قسمت با اطمینان پیدا نشد")
        title = s
    else:
        ep.number = m[1].replace(DEC, ".")  # دقیقاً همان رقم‌ها، با همان صفرها
        title = s[:m.start()]
        extra = s[m.end():].strip(" -")
        if extra:
            ep.notes.append(f"از نام حذف می‌شود: {extra}")

    for i, year in enumerate(years):
        title = title.replace(f"\ue000{chr(0xE100 + i)}", f"({year})")
    title = re.sub(r'[<>:"/\\|?*]', " ", title)
    ep.title = "_".join(w for w in re.split(r"[\s\-]+", title) if w)
    if not ep.title and default_name:
        ep.title = "_".join(default_name.split())
    if not ep.title:
        ep.problems.append("نام اثر در نام فایل نیست (گزینه --name)")
    return ep


def build_plan(folder, sub="", name="", aliases=None, pad=0, probe=True):
    folder = Path(folder)
    files = sorted(p for p in folder.iterdir()
                   if p.is_file() and not p.is_symlink() and p.suffix.lower() in VIDEO_EXT)
    eps = [parse(p, sub, name, probe) for p in files]

    norm = lambda t: re.sub(r"[\W_]+", "", t.casefold())
    aliases = {norm(a): "_".join(b.split()) for a, b in (aliases or {}).items()}
    forced = {}
    for e in eps:
        if norm(e.title) in aliases:
            e.title = aliases[norm(e.title)]
            forced[e.key] = e.title

    # یک املای ثابت برای هر اثر: پرتکرارترین؛ در تساوی، شکل تفکیک‌شده و دارای حروف بزرگ
    variants = {}
    for e in eps:
        if e.title:
            variants.setdefault(e.key, Counter())[e.title] += 1
    good = Counter((e.key, e.title) for e in eps if STANDARD.fullmatch(e.path.stem))
    canonical = {k: max(c, key=lambda t: (good[k, t], c[t], t.count("_"),
                                          sum(map(str.isupper, t)), t))
                 for k, c in variants.items()}
    canonical.update(forced)

    for e in eps:
        if e.problems:
            continue
        number = e.number
        if pad:  # فقط صفر اضافه می‌شود و هرگز حذف نمی‌شود
            whole = re.match(r"\d+", number)[0]
            number = whole.zfill(pad) + number[len(whole):]
        season = f"_S{e.season}" if e.season != 1 else ""
        e.new_name = (f"{PREFIX}_{canonical[e.key]}{season}_{e.quality}_"
                      f"{e.sub}_Ep{number}{e.path.suffix}")

    # دو فایل برای یک قسمت (مثلاً 5 و 05) هرگز روی هم نوشته نمی‌شوند
    ident = lambda e: (e.key, e.quality, e.sub, e.value, e.path.suffix.lower())
    counts = Counter(ident(e) for e in eps if e.new_name)
    for e in eps:
        if e.new_name and counts[ident(e)] > 1:
            e.problems.append(f"قسمت {e.number} تکراری است")
            e.new_name = ""

    # مقصد نباید فایلی باشد که سر جایش می‌ماند
    while True:
        moving = {e.path.name for e in eps if e.new_name and e.new_name != e.path.name}
        staying = {p.name.casefold() for p in folder.iterdir() if p.name not in moving}
        blocked = [e for e in eps if e.path.name in moving and e.new_name.casefold() in staying]
        if not blocked:
            return eps
        for e in blocked:
            e.problems.append("فایلی با نام مقصد وجود دارد")
            e.new_name = ""


def order_warnings(eps):
    groups = {}
    for e in eps:
        if e.new_name:
            groups.setdefault((e.key, e.quality, e.sub), []).append(e)
    out = []
    for group in groups.values():
        if sorted(group, key=lambda e: e.new_name) != sorted(group, key=lambda e: e.value):
            width = max(len(str(int(e.value))) for e in group)
            out.append(f"{group[0].title}: مرتب‌سازی الفبایی ترتیب قسمت‌ها را به‌هم می‌زند "
                       f"(مثلاً 10 قبل از 2). برای رفع آن: --pad {width}")
    return out


def rename_all(folder, pairs):
    """تغییر نام دومرحله‌ای؛ در صورت خطا همه‌چیز برمی‌گردد."""
    done = []

    def move(a, b):
        if b.exists():
            raise FileExistsError(f"مقصد وجود دارد: {b.name}")
        a.rename(b)
        done.append((a, b))

    try:
        temps = []
        for old, new in pairs:
            tmp = folder / f".tmp_{uuid.uuid4().hex}"
            move(folder / old, tmp)
            temps.append((tmp, folder / new))
        for tmp, new in temps:
            move(tmp, new)
    except OSError:
        for a, b in reversed(done):
            b.rename(a)
        raise


def changes(eps):
    return [(e.path.name, e.new_name) for e in eps if e.new_name and e.new_name != e.path.name]


def build_tree(root, **options):
    """هر پوشه جداگانه بررسی می‌شود؛ فایل‌های دو پوشه هرگز با هم ترکیب نمی‌شوند."""
    results = []
    for current, dirs, _ in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith((".", "$")))
        try:
            eps = build_plan(current, **options)
        except OSError as error:
            print(f"پوشه خوانده نشد: {current} ({error})")
            continue
        if eps:
            results.append((Path(current), eps))
    return results


def new_stamp():
    return f"{datetime.now():%Y%m%d_%H%M%S_%f}"


def apply_plan(folder, eps, stamp=""):
    folder = Path(folder)
    pairs = changes(eps)
    if pairs:
        log = folder / f".rename_log_{stamp or new_stamp()}.json"
        log.write_text(json.dumps(pairs, ensure_ascii=False, indent=1), encoding="utf-8")
        try:
            rename_all(folder, pairs)
        except OSError:
            log.unlink()
            raise
    return len(pairs)


def apply_tree(results):
    stamp, count, errors = new_stamp(), 0, []
    for folder, eps in results:
        try:
            count += apply_plan(folder, eps, stamp)
        except OSError as error:
            errors.append(f"{folder}: {error}")
    return count, errors


def undo_log(log):
    pairs = json.loads(log.read_text(encoding="utf-8"))
    if any(Path(n).name != n for pair in pairs for n in pair):
        raise ValueError("فایل گزارش معتبر نیست")
    missing = [new for _, new in pairs if not (log.parent / new).exists()]
    if missing:
        raise FileNotFoundError("این فایل‌ها دیگر وجود ندارند: " + "، ".join(missing))
    rename_all(log.parent, [(new, old) for old, new in pairs])
    log.unlink()
    return len(pairs)


def undo(root):
    """آخرین اجرا را در همه‌ی پوشه‌ها برمی‌گرداند."""
    logs = list(Path(root).rglob(LOG_GLOB))
    if not logs:
        return 0, []
    latest = max(log.name for log in logs)
    count, errors = 0, []
    for log in logs:
        if log.name == latest:
            try:
                count += undo_log(log)
            except (OSError, ValueError) as error:
                errors.append(f"{log.parent}: {error}")
    return count, errors


def show(eps):
    ltr = "\u200e"  # فقط برای نمایش درست متن فارسی و انگلیسی کنار هم
    ready = sorted((e for e in eps if e.new_name), key=lambda e: (e.key, e.quality, e.value))
    current = None
    for e in ready:
        if e.key != current:
            current = e.key
            print(f"\n=== {e.title} (فصل {e.season}) ===")
        same = "  (بدون تغییر)" if e.new_name == e.path.name else ""
        print(f"  {ltr}{e.path.name}{ltr}\n    -> {ltr}{e.new_name}{ltr}{same}")
        for note in e.notes:
            print(f"       توجه: {note}")
    skipped = [e for e in eps if e.problems]
    if skipped:
        print("\n=== دست‌نخورده می‌مانند ===")
        for e in skipped:
            print(f"  {ltr}{e.path.name}{ltr}\n       {'؛ '.join(e.problems)}")
    for warning in order_warnings(eps):
        print(f"\nهشدار: {warning}")


def window(root_folder, options):
    """پنجره‌ی پیش‌نمایش؛ متن فارسی برخلاف cmd درست نمایش داده می‌شود."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    root = tk.Tk()
    root.title("یکسان‌سازی نام قسمت‌ها")
    root.geometry("1150x600")
    summary = tk.StringVar()
    sub = tk.StringVar(value=options.get("sub") or "—")
    place = tk.StringVar(value=str(root_folder))

    def choose():
        nonlocal root_folder
        path = filedialog.askdirectory(title="پوشه‌ی قسمت‌ها", initialdir=str(root_folder))
        if path:
            root_folder = Path(path)
            place.set(path)
            refresh()

    top = ttk.Frame(root, padding=8)
    top.pack(fill="x")
    ttk.Button(top, text="انتخاب پوشه", command=choose).pack(side="right")
    ttk.Entry(top, textvariable=place, state="readonly").pack(side="right", fill="x",
                                                            expand=True, padx=8)
    combo = ttk.Combobox(top, textvariable=sub, values=["—", *SUB_TYPES], state="readonly",
                         width=10)
    combo.pack(side="left")
    combo.bind("<<ComboboxSelected>>", lambda _: refresh())
    ttk.Label(top, text="زیرنویسِ فایل‌های بدون برچسب").pack(side="left", padx=6)
    ttk.Label(root, textvariable=summary, padding=8).pack(fill="x")
    bar = ttk.Frame(root, padding=8)
    bar.pack(side="bottom", fill="x")
    box = ttk.Frame(root)
    box.pack(fill="both", expand=True)
    tree = ttk.Treeview(box, columns=("new",))
    tree.heading("#0", text="نام فعلی")
    tree.heading("new", text="نام جدید")
    tree.column("#0", width=540)
    tree.column("new", width=580)
    scroll = ttk.Scrollbar(box, command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True)
    tree.tag_configure("skip", foreground="#b00020")
    results = []

    def refresh():
        options["sub"] = "" if sub.get() == "—" else sub.get()
        results[:] = build_tree(root_folder, **options)
        tree.delete(*tree.get_children())
        total = correct = skipped = 0
        for folder, eps in results:
            todo = sorted((e for e in eps if e.new_name != e.path.name),
                          key=lambda e: (e.key, e.quality, e.value if e.number else 0))
            correct += len(eps) - len(todo)
            if not todo:
                continue
            node = tree.insert("", "end", text=str(folder.relative_to(root_folder)), open=True)
            for e in todo:
                if e.new_name:
                    total += 1
                    tree.insert(node, "end", text=e.path.name, values=(e.new_name,))
                else:
                    skipped += 1
                    tree.insert(node, "end", text=e.path.name, tags=("skip",),
                                values=("دست نمی‌خورد: " + "؛ ".join(e.problems),))
            for warning in order_warnings(eps):
                tree.insert(node, "end", text="هشدار", values=(warning,), tags=("skip",))
        summary.set(f"تغییر می‌کنند: {total}    از قبل مرتب: {correct}    "
                    f"نامشخص و دست‌نخورده: {skipped}")
        confirm.configure(state="normal" if total else "disabled")

    def report(text, errors):
        messagebox.showinfo("نتیجه", "\n".join([text, *errors]))
        refresh()

    def on_confirm():
        count, errors = apply_tree(results)
        report(f"{count} فایل تغییر کرد.", errors)

    def on_undo():
        if messagebox.askyesno("برگرداندن", "آخرین تغییر نام برگردانده شود؟"):
            count, errors = undo(root_folder)
            report(f"{count} فایل برگردانده شد.", errors)

    confirm = ttk.Button(bar, text="تأیید و تغییر نام", command=on_confirm)
    confirm.pack(side="right")
    ttk.Button(bar, text="لغو و خروج", command=root.destroy).pack(side="right", padx=8)
    ttk.Button(bar, text="برگرداندن آخرین تغییر", command=on_undo).pack(side="left")
    refresh()
    root.mainloop()


def main():
    for stream in (sys.stdout, sys.stderr):
        if stream:
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="یکسان‌سازی نام قسمت‌ها")
    ap.add_argument("folder", nargs="?", default=str(Path(__file__).resolve().parent),
                    help="پیش‌فرض: پوشه‌ای که برنامه در آن است")
    ap.add_argument("--sub", choices=list(SUB_TYPES), default="",
                    help="برای فایل‌هایی که نوع زیرنویس در نامشان نیست")
    ap.add_argument("--name", default="", help="برای فایل‌هایی که نام اثر ندارند")
    ap.add_argument("--alias", action="append", default=[], metavar="OLD=NEW",
                    help="یکی‌کردن دو نام یک اثر؛ قابل تکرار")
    ap.add_argument("--pad", type=int, default=0, help="حداقل تعداد رقم شماره قسمت")
    ap.add_argument("--console", action="store_true", help="بدون پنجره")
    ap.add_argument("--yes", "--go", dest="yes", action="store_true", help="تأیید خودکار تغییر نام")
    ap.add_argument("--preview", action="store_true", help="فقط پیش‌نمایش بدون تغییر فایل")
    ap.add_argument("--undo", action="store_true")
    args = ap.parse_args()
    folder = Path(args.folder)
    if not folder.is_dir():
        ap.error("پوشه پیدا نشد")
    if any("=" not in a for a in args.alias):
        ap.error("--alias باید به شکل OLD=NEW باشد")
    if args.undo:
        count, errors = undo(folder)
        print(f"{count} فایل برگردانده شد.", *errors, sep="\n")
        return
    options = dict(sub=args.sub, name=args.name, pad=args.pad,
                   aliases=dict(a.split("=", 1) for a in args.alias))
    if not (args.console or args.yes or args.preview):
        try:
            window(folder, options)
            return
        except ImportError:
            print("tkinter نصب نیست؛ ادامه در همین صفحه.")

    results = build_tree(folder, **options)
    for current, eps in results:
        if any(e.new_name != e.path.name for e in eps):
            print(f"\n######## {current}")
            show([e for e in eps if e.new_name != e.path.name])
    count = sum(len(changes(eps)) for _, eps in results)
    if not count:
        print("\nتغییری برای انجام نیست.")
    elif args.preview and not args.yes:
        print(f"\nپیش‌نمایش فقط. {count} فایل آماده تغییر نام است. برای اعمال واقعی --go یا --yes بدهید.")
    elif args.yes:
        done, errors = apply_tree(results)
        print(f"{done} فایل تغییر کرد.", *errors, sep="\n")
    else:
        try:
            ans = input(f"\n{count} فایل تغییر نام داده شود؟ [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            ans = ""
        if ans in ("y", "yes", "بله"):
            done, errors = apply_tree(results)
            print(f"{done} فایل تغییر کرد.", *errors, sep="\n")
        else:
            print("لغو شد؛ هیچ فایلی تغییر نکرد.")


if __name__ == "__main__":
    main()
