#!/usr/bin/env python3
"""تست anime_all.py: سینتکس + ساختار + منطق فارسی. کنار فایل بگذار و اجرا کن."""
import sys, py_compile
from pathlib import Path

TARGET = Path(__file__).resolve().parent / "anime_all.py"

try:
    py_compile.compile(str(TARGET), doraise=True)
except py_compile.PyCompileError as e:
    print("SYNTAX ERROR — فایل خراب است (احتمالاً کپی از چت/markdown):")
    print(e)
    print("راه‌حل: anime_all.py.bak را روی anime_all.py کپی کن و دوباره python patch_persian.py")
    sys.exit(1)
print("1) syntax: OK")

src = TARGET.read_text(encoding="utf-8-sig")
problems = []
if "PERSIAN-TITLE-HARDENED-v2" not in src:
    problems.append("بلوک v2 نیست — patch_persian.py را اجرا کن")
for t in ("__file__", "__name__", "__init__"):
    if t not in src:
        problems.append(f"{t} missing — خرابی markdown (زیرخط‌ها خورده شده)")
if problems:
    print("2) structural problems:")
    for p in problems:
        print("   -", p)
    sys.exit(1)
print("2) structure: OK (v2 + dunders)")

sys.path.insert(0, str(TARGET.parent))
try:
    import anime_all as a
except Exception as e:
    print(f"3) import FAILED: {type(e).__name__}: {e}")
    sys.exit(1)

BAD = ["آموزش خواندن مانهوا کره ای", "آرت انیموشن تقدیم می کند", "عنوان فارسی داستان",
       "زیرنویس فارسی اضافه شد قسمت", "کانال تلگرام ما", "نام مانهوا",
       "راهنمای دانلود", "نام کانال", "ترجمه تیم", "منبع وبتون",
       "کینگ اف شوجو", "مانهوا سنتر", "انی پلاس", "فیلیم کام", "انیمه لند"]
GOOD = ["تناسخ مزدور بازگشته", "بتمن در برابر دوچهره", "دفترچه خاطرات یک بچه چلمن",
        "افسون‌شده", "شوالیه تاریکی"]

fails = [f"BAD accepted: {t}" for t in BAD if a.persian_ok(t)]
fails += [f"GOOD rejected: {t}" for t in GOOD if not a.persian_ok(t)]
c = a.persian_clean("نام مانهوا: تناسخ مزدور بازگشته")
if c != "تناسخ مزدور بازگشته":
    fails.append(f"persian_clean label: got '{c}'")
if a.preferred_persian_title("Hexed", "افسون‌شده") != "افسون‌شده":
    fails.append("preferred_persian_title override failed for Hexed")
if a._caption_lines("[nested (inner)] Title") != ["Title"]:
    fails.append(f"_caption_lines nested bracket failed: {a._caption_lines('[nested (inner)] Title')}")

if fails:
    print("3) TESTS FAILED:")
    for f in fails:
        print("   -", f)
    sys.exit(1)
print("3) ALL TESTS PASSED")
print("حالا preview بگیر: python anime_all.py fixnames  /  python anime_all.py auto  (بدون --go)")