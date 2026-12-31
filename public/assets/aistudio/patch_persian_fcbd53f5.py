#!/usr/bin/env python3
"""خودکار: بلوک تشخیص نام فارسی anime_all.py را سخت‌گیرانه می‌کند.
اجرا:  python patch_persian.py   (کنار anime_all.py)
بکاپ: anime_all.py.bak  |  اگر تست‌ها رد نشوند فایل تغییر نمی‌کند."""
import re, sys, unicodedata
from pathlib import Path

TARGET = Path(__file__).resolve().parent / "anime_all.py"
MARK = "# PERSIAN-TITLE-HARDENED-v2"

NEW_BLOCK = r'''# PERSIAN-TITLE-HARDENED-v2  (channel / tutorial / label / announcement never becomes a title)
_FA = "\u0600-\u06FF\u200c"
_FA_LABELS = ("ژانر|ژانرها|سال|کیفیت|زیرنویس|دوبله|کانال|قسمت|فصل|امتیاز|خلاصه|داستان|محصول|کشور|زبان|مدت|حجم|لینک|"
              "دانلود|پخش|وضعیت|سازنده|کارگردان|بازیگران|ستارگان|استودیو|منبع|مشخصات|تعداد|مترجم|ترجمه|تیم|نوع|سبک|دسته|دسته‌بندی|تاریخ|نویسنده|چپتر")
_FA_LABEL = re.compile(rf"^(?:{_FA_LABELS})(?=\s|[:：]|$)")
_FA_NAME_LABEL = re.compile(
    r"^\s*[•·▪▸►\-*]*\s*"
    r"(?:نام|اسم|عنوان)"
    r"(?:[\s\u200c]+(?:انیمه|انیمیشن|سریال|فیلم|دونگهوا|مانهوا|مانهوای|مانگا|مانهای|مانها|وبتون|کمیک|کارتون|داستان|اثر|کار|کامل|فارسی|انگلیسی|اصلی|ژاپنی|کره[\s\u200c]*ای|چینی|دیگر)){0,3}"
    r"\s*[:：\-–—=]+\s*"
)
_FA_FIX = str.maketrans({"ي": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه", "ـ": None})

def fa_word(w):
    """One comparable spelling: NFC, digits, no ZWNJ/tatweel/marks; ي->ی ك->ک."""
    w = unicodedata.normalize("NFC", w or "").translate(_DIGITS).translate(_FA_FIX)
    return re.sub(r"[\u200c\u200d\u064B-\u065F\u0670]", "", w)

def _norm_chan(s):
    return re.sub(r"[^a-z0-9\u0600-\u06FF]", "", fa_word(s).lower())

def _has_subseq(ws, seq):
    n = len(seq)
    return n <= len(ws) and any(tuple(ws[i:i + n]) == seq for i in range(len(ws) - n + 1))

_FA_GENERIC = {"انیمه", "سریال", "فیلم", "دونگهوا", "مانهوا", "مانگا", "کارتون", "انیمیشن", "جدید", "کامل", "فصل",
               "قسمت", "دانلود", "با", "و", "از", "در", "هاردساب", "هارد", "ساب", "سافت", "سافتساب", "فارسی",
               "دوبله", "زیرنویس", "چسبیده", "اضافه", "شده", "اختصاصی", "کیفیت", "نسخه", "بدون", "سانسور"}
_FA_GENERIC_N = {fa_word(w) for w in _FA_GENERIC}
_FA_PROSE_START = {fa_word(w) for w in ("یکی", "این", "آن", "یک", "برای", "همچنین", "امروز", "به‌تازگی", "تازه")}
_FA_PROSE_WORDS = {fa_word(w) for w in ("تغییر", "تغییرات", "معرفی", "محصول", "اقتباس", "داستان", "مربوط", "درباره",
                                        "منتشر", "انتشار", "ساخته", "ساخت", "کارگردانی", "شخصیت", "شخصیت‌های")}
_FA_PROSE_START_N = _FA_PROSE_START
_FA_PROSE_WORDS_N = _FA_PROSE_WORDS
_EMOJI = re.compile("[\U00010000-\U0010ffff\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200d]")

def _caption_lines(text, n=8):
    """The first lines of a post, without links, #tags, emoji and [bracket] parts."""
    out = []
    for line in (text or "").splitlines():
        line = re.sub(r"https?://\S+|@\w+|#\S+", " ", line)
        line = _EMOJI.sub(" ", line)
        while re.search(r"\[[^\[\]]*\]|\([^()]*\)", line):
            line = re.sub(r"\[[^\[\]]*\]|\([^()]*\)", " ", line)
        line = re.sub(r"^[^\w\u0600-\u06FF]+", "", line.strip()).strip()
        if line:
            out.append(line)
        if len(out) >= n:
            break
    return out

_FA_NOTICE = {fa_word(w) for w in (
    "زیرنویس زیرنویس‌ها هاردساب هارد ساب سافت سافت‌ساب چسبیده دوبله اضافه شد شده شدند شود می‌شود است هست "
    "منتشر آپلود ارسال بروزرسانی به‌روزرسانی بروز آپدیت اپدیت عضو عضویت جوین بپیوندید کانال چنل لینک پیوند دانلود تماشا "
    "مشاهده کلیک لطفا رایگان ببینید کنید کنین شوید بزنید بفرستید پایان ادامه کیفیت نسخه حجم فایل ویدیو ویدئو "
    "پست پیج اینستاگرام تلگرام گروه ربات پشتیبانی تبلیغات حمایت لایک کامنت نظر نظرات امتیاز اپیزود چپتر چاپتر پارت "
    "اطلاعات حذفیات جزئیات توضیحات مدت دقیقه لوگو آرت انیموشن ورود صفحه صفحه‌ی تقدیم میکند میکنند").split()}

_FA_LABEL_PHRASES = {(fa_word(a), fa_word(b)) for a, b in (
    ("مدت", "زمان"), ("سال", "ساخت"), ("سال", "انتشار"), ("سال", "تولید"),
    ("کشور", "سازنده"), ("زبان", "اصلی"), ("حجم", "فایل"), ("تعداد", "قسمت"),
    ("تعداد", "فصل"), ("کیفیت", "تصویر"), ("امتیاز", "imdb"),
    ("داستان", "این"), ("داستان", "آن"), ("داستان", "فیلم"), ("داستان", "انیمیشن"),
    ("داستان", "انیمه"), ("داستان", "سریال"), ("داستان", "کارتون"), ("داستان", "یک"),
    ("خلاصه", "داستان"), ("خلاصه", "فیلم"), ("معرفی", "فیلم"), ("معرفی", "انیمیشن"),
    ("عنوان", "فارسی"), ("عنوان", "انگلیسی"), ("عنوان", "اصلی"),
    ("نام", "فارسی"), ("نام", "اثر"), ("نام", "مانهوا"), ("نام", "انیمه"),
    ("نام", "سریال"), ("نام", "فیلم"), ("اسم", "فارسی"), ("اسم", "اثر"),
    ("ترجمه", "تیم"), ("منبع", "وبتون"), ("راهنمای", "دانلود"), ("راهنمای", "خواندن"),
    ("آموزش", "خواندن"), ("آموزش", "خوندن"), ("آموزش", "دانلود"),
    ("نحوه", "دانلود"), ("نحوه", "خواندن"), ("اضافه", "شد"), ("اضافه", "شده"),
    ("منتشر", "شد"), ("منتشر", "شده"), ("آپدیت", "شد"), ("بروزرسانی", "شد"),
    ("قرار", "گرفت"), ("آپلود", "شد"), ("قسمت", "جدید"), ("چپتر", "جدید"),
    ("فصل", "جدید"), ("کانال", "تلگرام"), ("عضو", "کانال"),
)}

_FA_BAD_SINGLE = {fa_word(w) for w in (
    "اطلاعات حذفیات جزئیات توضیحات مشخصات خلاصه داستان لوگو پوستر آرت ارت انیموشن انیمیشن "
    "مدت زمان دقیقه ساعت ثانیه امتیاز نمره رتبه ژانر ژانرها کیفیت دوبله زیرنویس کانال چنل "
    "عنوان عنوانها عناوین نام اسم اثر فارسی انگلیسی ژاپنی کره‌ای چینی دیگر "
    "آموزش اموزش آموزشی راهنما راهنمای خواندن خوندن نحوه چگونه چطور "
    "چپتر چپترا چاپتر پارت اپیزود قسمت فصل مانهوا مانگا مانها وبتون دونگهوا کمیک انیمه سریال فیلم کارتون "
    "اسکن ترجمه مترجم تیم منبع نویسنده طراح استودیو کارگردان سازنده بازیگران ستارگان "
    "تلگرام لینک دانلود پخش وضعیت تعداد حجم سال تاریخ محصول کشور زبان نوع سبک دسته دسته‌بندی "
    "تقدیم میکند میکنند منتشر اضافه بروزرسانی آپدیت اپدیت خبر اطلاعیه اعلام توجه نکته هشدار مهم فوری "
    "انیپلاس آنیپلاس سنتر کورای فیلیمکام فیلیمکم مانسکی منسکی اونیکس رگامووی نماگروپ فولادی"
).split()}

_FA_CHANNEL_WORDS = (
    {_norm_chan(ch) for ch in DEFAULT_CHANNELS}
    | {fa_word(w) for w in (
        "آرت ارت انیمیشن انیموشن آرتانیموشن ارتانیموشن انیموشنارت "
        "انیپلاس آنیپلاس فیلیمکام فیلیمکم فیلیمکانیم انیمهسیتی آرمیمانهوا ارمیمانهوا "
        "وبتونفارسیفولادی فیلمسریالنماگروپ نماگروپ آرشیوکورایاسکن کورایاسکن "
        "فرقهسایهروشن رگامووی مانهواسنتر انیمهسنتر انیمیشناونیکس اونیکس "
        "امپراطورانیمه مانسکی منسکی انیمهلند انیملند مانگاآپ مانگااپ "
        "مانهوادایمنشن دایمنشن مایانیمهلیست انیمهسینما سوللند کرهجم کوریانجم "
        "کینگافشوجو شوجو"
    ).split()}
)

_FA_CHANNEL_PHRASES = {tuple(fa_word(w) for w in p) for p in (
    ("آرت", "انیموشن"), ("ارت", "انیموشن"), ("آرت", "انیمیشن"), ("ارت", "انیمیشن"),
    ("انی", "پلاس"), ("آنی", "پلاس"), ("فیلیم", "کام"), ("فیلیم", "کم"),
    ("انیمه", "سیتی"), ("آرمی", "مانهوا"), ("ارمی", "مانهوا"),
    ("وبتون", "فارسی"), ("نما", "گروپ"), ("کورای", "اسکن"),
    ("فرقه", "سایه", "روشن"), ("رگا", "مووی"),
    ("مانهوا", "سنتر"), ("انیمه", "سنتر"), ("انیمیشن", "اونیکس"),
    ("امپراطور", "انیمه"), ("انیمه", "لند"), ("انیم", "لند"),
    ("مانگا", "آپ"), ("مانگا", "اپ"), ("مانهوا", "دایمنشن"),
    ("مای", "انیمه", "لیست"), ("انیمه", "سینما"), ("سول", "لند"),
    ("کینگ", "اف", "شوجو"), ("کینگ", "آف", "شوجو"),
)}

_FA_INSTANT_BAD = {fa_word(w) for w in (
    "آموزش اموزش آموزشی راهنما راهنمای کانال چنل تلگرام تقدیم"
).split()}

_FA_COMPOUND_BAD = {tuple(fa_word(w) for w in p) for p in (
    ("تقدیم", "میکند"), ("تقدیم", "می", "کند"),
    ("اضافه", "شد"), ("اضافه", "شده"), ("اضافه", "میشود"),
    ("منتشر", "شد"), ("منتشر", "شده"),
    ("زیرنویس", "اضافه"), ("زیرنویس", "فارسی"),
    ("ترجمه", "تیم"), ("منبع", "وبتون"),
    ("قسمت", "جدید"), ("چپتر", "جدید"), ("فصل", "جدید"),
    ("به", "صورت"), ("در", "حال", "پخش"),
)}

_FA_VERB = {fa_word(w) for w in "تونید توانید میتونید می‌توانید تونم توانم میتونم می‌توانم میکند میکنند میکنه میکنیم میتونن".split()}
_FA_DANGLING_END = {fa_word(w) for w in "به از در با برای صورت که را و یا".split()}
_FA_TIME_UNITS = {fa_word(w) for w in "دقیقه ساعت ثانیه".split()}
_FA_LABELS_N = {fa_word(w) for w in _FA_LABELS.split("|")}

_FA_JUNK_WORDS = {fa_word(w) for w in (
    "عنوان عنوان‌ها عنوانها عناوین دیگر اسم نام اثر فارسی "
    "آموزش اموزش آموزشی راهنما راهنمای خوندن خواندن نحوه چگونه چطور "
    "چپترا چپتر چاپتر اسکن ترجمه مترجم تیم منبع "
    "تقدیم میکند میکنند منتشر اضافه آپدیت اپدیت بروزرسانی "
    "اینجاست اینجا کیفیت باکیفیت با‌کیفیت "
    "مانهوا مانگا مانها وبتون دونگهوا دانلود کانال چنل تلگرام لینک "
    "زیرنویس هاردساب سافتساب دوبله قسمت فصل جدید "
    "بخوانید بخون ببینید عضو عضویت جوین"
).split()}

def _fa_bad_phrase(words):
    """True when a Persian phrase is a label / channel / tutorial / announcement, NOT a title."""
    ws = [fa_word(w).strip(".,:؛،!؟-–—«»\"'()") for w in (words or [])]
    ws = [w for w in ws if w]
    if not ws:
        return True
    if any(w in _FA_INSTANT_BAD for w in ws):
        return True
    if _norm_chan("".join(ws)) in _FA_CHANNEL_WORDS:
        return True
    if any(_has_subseq(ws, p) for p in _FA_CHANNEL_PHRASES):
        return True
    if any(_has_subseq(ws, p) for p in _FA_COMPOUND_BAD):
        return True
    if len(ws) >= 2 and (ws[0], ws[1]) in _FA_LABEL_PHRASES:
        return True
    if ws[0] in _FA_BAD_SINGLE and len(ws) <= 2:
        return True
    if any(w in _FA_VERB for w in ws):
        return True
    if len(ws) >= 2 and ws[-1] in _FA_DANGLING_END:
        return True
    if all(w in _FA_CHANNEL_WORDS or w in _FA_GENERIC_N or w in _FA_BAD_SINGLE for w in ws):
        return True
    if any(w in _FA_TIME_UNITS for w in ws) and any(w.isdigit() for w in ws):
        return True
    return False

def junk_persian(title):
    words = [fa_word(w).strip(".,:؛،!؟-–—«»\"'()") for w in
             unicodedata.normalize("NFC", title or "").replace("\u200c", " ").split()]
    words = [w for w in words if w]
    if len(re.findall(r"[\u0621-\u06CC]", "".join(words))) < 2:
        return True
    return any(w in _FA_JUNK_WORDS for w in words) or words[-1].endswith("اینجاست")

PERSIAN_TITLE_OVERRIDES = {
    "hexed": "افسون‌شده",
}
_FA_ALLOWED_OVERRIDES = {
    unicodedata.normalize("NFC", v).replace("ي", "ی").replace("ك", "ک").strip()
    for v in PERSIAN_TITLE_OVERRIDES.values()
}

def persian_ok(title):
    title = unicodedata.normalize("NFC", title or "").replace("ي", "ی").replace("ك", "ک").strip()
    if title in _FA_ALLOWED_OVERRIDES:
        return True
    words = title.replace("\u200c", " ").split()
    normalized = [fa_word(w).strip(".,:؛،!؟-–—«»\"'()") for w in words]
    normalized = [w for w in normalized if w]
    if not normalized or len(normalized) > 8 or junk_persian(title):
        return False
    if not re.search(r"[\u0600-\u06FF]", title):
        return False
    if _fa_bad_phrase(normalized):
        return False
    if normalized[0] in _FA_PROSE_START_N or (len(normalized) >= 4 and any(w in _FA_PROSE_WORDS_N for w in normalized)):
        return False
    return not any(w in _FA_NOTICE or w in _FA_CHANNEL_WORDS for w in normalized)

def preferred_persian_title(english, candidate):
    """Return a trusted Persian title, correcting known bad channel translations."""
    override = PERSIAN_TITLE_OVERRIDES.get(key(english or ""))
    if override:
        return override
    return candidate if candidate and persian_ok(candidate) else None

_FA_HARD_LABELS = {fa_word(w) for w in (
    "نوع ژانر ژانرها کیفیت زیرنویس دوبله کانال چنل امتیاز حجم لینک دانلود پخش وضعیت سازنده "
    "کارگردان بازیگران استودیو منبع مشخصات تعداد مترجم ترجمه تیم سبک دسته دسته‌بندی تاریخ "
    "نویسنده چپتر آموزش اموزش راهنما راهنمای عنوان اسم نام"
).split()}

def persian_clean(text):
    words = _FA_NAME_LABEL.sub("", unicodedata.normalize("NFC", text or "").strip()).replace("\u200c", " ").split()
    if words and fa_word(words[0]) in _FA_HARD_LABELS:
        return ""
    cut = next((i for i, w in enumerate(words) if fa_word(w) in _FA_NOTICE), len(words))
    words = words[:cut]
    if _fa_bad_phrase(words):
        return ""
    normalized = [fa_word(w) for w in words]
    if (normalized and normalized[0] in _FA_PROSE_START_N) or \
            (len(words) >= 4 and any(w in _FA_PROSE_WORDS_N for w in normalized)):
        return ""
    while words and fa_word(words[0]) in _FA_GENERIC_N:
        words.pop(0)
    while words and fa_word(words[-1]) in _FA_GENERIC_N:
        words.pop()
    if _fa_bad_phrase(words):
        return ""
    phrase = " ".join(words).strip(" :：-–—.،؛")
    if phrase.count("«") != phrase.count("»"):
        phrase = phrase.replace("«", "").replace("»", "")
    n_words = len([w for w in words if re.search(r"[\u0600-\u06FFA-Za-z0-9]", w)])
    if len(phrase.replace(" ", "")) < 3 or n_words > 8:
        return ""
    return phrase.replace("ي", "ی").replace("ك", "ک")[:90]
'''

BAD = ["آموزش خواندن مانهوا کره ای", "آرت انیموشن تقدیم می کند", "عنوان فارسی داستان",
       "زیرنویس فارسی اضافه شد قسمت", "کانال تلگرام ما", "نام مانهوا",
       "راهنمای دانلود", "نام کانال", "ترجمه تیم", "منبع وبتون",
       "کینگ اف شوجو", "مانهوا سنتر", "انی پلاس", "فیلیم کام", "انیمه لند"]
GOOD = ["تناسخ مزدور بازگشته", "بتمن در برابر دوچهره", "دفترچه خاطرات یک بچه چلمن",
        "افسون‌شده", "شوالیه تاریکی"]

def main():
    if not TARGET.is_file():
        print("anime_all.py کنار این اسکریپت پیدا نشد."); return
    src = TARGET.read_text(encoding="utf-8-sig")
    if MARK in src:
        print("قبلاً پچ شده - کاری لازم نیست."); return
    m1 = re.search(r"^_FA\s*=", src, re.M)
    m2 = re.search(r"^def persian_title\(", src, re.M)
    if not m1 or not m2 or m2.start() <= m1.start():
        print("بلوک فارسی پیدا نشد (ساختار فایل فرق دارد) - فایل تغییر نکرد."); return
    new_src = src[:m1.start()] + NEW_BLOCK + "\n\n" + src[m2.start():]
    try:
        compile(new_src, str(TARGET), "exec")
    except SyntaxError as e:
        print(f"چک سینتکس رد شد (خط {e.lineno}: {e.msg}) - فایل تغییر نکرد."); return
    ns = {"re": re, "unicodedata": unicodedata,
          "_DIGITS": str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"),
          "DEFAULT_CHANNELS": [
              "AnimotionArt", "aniplus", "FilimokamAnim", "Anime0city1", "ArmyManhwa",
              "WebtoonFarsifoladi", "FilmSerial2026NamaGroup", "ArchiveKuraiScans",
              "farghehsayehroshen", "RegaMovie", "Manhwa_Center_1", "Anime_Center_1",
              "Animation_onyx", "EmperorAnime", "manskee", "AnimeLand_a", "mangaup",
              "KuraiScans", "ManhwaDimension", "myanimelist", "AnimeLand_7", "AnimeLand_5",
              "AnimeCinema17", "soullandsh27", "Filiimokam", "KoreanGemdrama",
          ],
          "key": lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())}
    exec(NEW_BLOCK, ns)
    fails = [t for t in BAD if ns["persian_ok"](t)] + [t for t in GOOD if not ns["persian_ok"](t)]
    if ns["persian_clean"]("نام مانهوا: تناسخ مزدور بازگشته") != "تناسخ مزدور بازگشته":
        fails.append("persian_clean label test")
    if ns["preferred_persian_title"]("Hexed", "افسون‌شده") != "افسون‌شده":
        fails.append("preferred_persian_title override test")
    if ns["_caption_lines"]("[nested (inner)] Title") != ["Title"]:
        fails.append("_caption_lines nested bracket test")
    if fails:
        print("تست‌ها رد شدند - فایل تغییر نکرد:", *fails, sep="\n  "); return
    (TARGET.parent / (TARGET.name + ".bak")).write_bytes(TARGET.read_bytes())
    TARGET.write_text(new_src, encoding="utf-8")
    print("OK - anime_all.py پچ شد (بکاپ: anime_all.py.bak). همه تست‌ها پاس شدند.")
    print("حالا پیش‌نمایش بگیر:  python anime_all.py fixnames   و   python anime_all.py auto")

if __name__ == "__main__":
    main()
