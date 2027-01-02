"""
ANIME ALL-IN-ONE  -  one file, every job.
Put this file in ANY folder, open cmd there (type cmd in the address bar) and run a command.
It works on the folder where the file is (add another folder at the end to work elsewhere).
Double-click the file (no command) = a menu with numbers.

 ONE: SORT anime folders into [year] folders  (folder names are never changed)
   python anime_all.py sort                 preview only
   python anime_all.py sort --go            really move
   python anime_all.py sort --online --go   also find the year on the internet for folders without a year

 TWO: LIST what you are missing
   python anime_all.py missing 2026         anime of 2026 you do not have   (internet)
   python anime_all.py missing 2020-2026 --min-pop 3000
   python anime_all.py marveldc             Marvel / DC animation you do not have   (no internet)
   python anime_all.py marveldc --only dc --type movies

 THREE: MOVE loose files into their series folders (anime episodes, donghua, manhwa chapters, PDFs)
   python anime_all.py move                 preview only: reads the name in each FILE, matches it
   python anime_all.py move --go            with a folder name; moves only if they match.
                                            Nothing is renamed, no folder is created, no internet.
   python anime_all.py move --lib "D:\\Manhwa" --go     series folders are somewhere else

   python anime_all.py move --online --go   same, but if a name does not match, it asks the internet for the other
                                            names of that series (Japanese / English) and tries the folders again.
                                            (still never creates folders)
                                            Or write your own pairs in a file aliases.txt next to the files:
                                                Meitantei Precure = Star Detective Precure

   python anime_all.py telegram-channels   shows the channels you joined; pick numbers = the channels to search
   python anime_all.py telegram-channels list.txt   reads t.me links / @names from a text file instead
   python anime_all.py telegram-setup       (once, optional) connect your Telegram account. After that, when the
                                            websites do not know a series, newfolders / move --online ask the
                                            Telegram channels (@names in the file names) for the year.
                                            Needs:  pip install telethon     (add --no-telegram to skip it)

   python anime_all.py newfolders           (optional) for files WITHOUT a folder: search the internet,
   python anime_all.py newfolders --go      create a folder like "Solo Leveling [2018]" and move them

 FOUR: COVER pictures (so every series folder shows its MAIN poster, like the Hexed folder)
   python anime_all.py covers               list the series folders that have no main poster (cover.jpg)
   python anime_all.py covers --go          main posters for those folders (TMDB / Wikipedia / AniList
                                            official posters first, then AnimotionArt, then the other channels;
                                            a logo, a screenshot or a wide picture is never accepted)
   python anime_all.py covers --go --refresh       also REPLACE the existing pictures
   python anime_all.py covers --go --telegram-only      (skip the website)
   python anime_all.py newfolders --go --covers         make new folders AND download their pictures
   Telegram needs once:  pip install telethon   and a free api_id / api_hash from https://my.telegram.org
   The script asks for them (and your phone number + code) the first time and remembers them.

 FIVE: CLEAN a download folder (Telegram downloads: broken / good / duplicates)
   python anime_all.py clean                preview: size 0 or unfinished (.part ...) = broken,
   python anime_all.py clean --go           one copy of each file = good, same content again = duplicates.
   python anime_all.py clean --go --delete-dups     delete the duplicates instead of moving them (no way back)

 SIX: ICONS (the picture inside each series folder becomes the folder icon, Windows)
   python anime_all.py icons                preview
   python anime_all.py icons --go           needs once:  pip install pillow
   python anime_all.py covers --go --icons          download pictures AND set the icons
   python anime_all.py newfolders --go --covers --icons     new folders + pictures + icons

 EIGHT: AIRING (is each series finished or still airing? weekly day of the next episode? how many you miss?)
   python anime_all.py airing               every series folder, from AniList (internet)
   python anime_all.py airing --only-airing only the ones that are airing now

 NINE: EPISODES (which episode is missing inside each series folder: "you have 1-4, 6-7 -> MISSING 5")
   python anime_all.py episodes             every series folder (counts the episodes from the file names)
   python anime_all.py episodes --only-airing      only the series that are airing now
   python anime_all.py episodes "D:\\Anime\\One Show" --series      one single series folder
   python anime_all.py episodes --offline   no internet: only holes between the episodes you have

 TEN: FIXNAMES (repair folder names made earlier with a wrong Persian part, e.g. "Name&زیرنویس اضافه شد [2021]")
   python anime_all.py fixnames             preview: shows old name -> new name
   python anime_all.py fixnames --go        rename (if the right name already exists the files are merged into it)
   A wrong '&...' part (channel name, "running time", a rating ...) is dropped, and the real
   Persian title is added when one exists online; when none exists the name stays English only.
   Add --offline to repair without the online Persian-title search.

 SEVEN: AUTO (everything in one command, for the folder with your downloaded files)
   python anime_all.py auto                 preview
   python anime_all.py auto --go            1) files that already have a series folder -> moved into it
                                            2) the others -> new folder "English&Persian [year]", the picture is taken
                                               from your Telegram channels (or AniList), then made the folder icon
   python anime_all.py auto --lib "D:\\Anime" --go     the series folders are somewhere else
   (the English name is the one your Telegram channel / file name uses; add --official-name for the AniList name)
   (needs Telegram set up once for the Persian name + picture: telegram-setup, channels)

   THE ASSISTANT (auto, step 2) - when no folder has the name of the files:
      1) it asks your Telegram channels with 1 word of the name, then 2 words, then 3, then the whole name
      2) from the posts it learns the English / Latin / Persian names + the year + the picture
      3) it looks in your folders again with EVERY name (also the Persian one)
      4) if a similar folder exists (other spelling, "Season 2" ...) it ASKS you which one - and remembers
         your answer in aliases.txt, so the next episodes go there alone (--no-ask = never ask)
      5) only when nothing fits: new folder "English&Persian [year]" + picture + icon
   --site-cover-first   take the picture from the websites first and AnimotionArt second
   --delete-dups        a file that is ALREADY in its folder (same name, same content) is deleted instead of being
                        moved to a folder  _duplicates   (works for move and auto)
   --new-in "NAME"      new folders are made inside  <library>/NAME  (for example the "در حال پخش" folder)

   SOURCES, in this order:  AnimotionArt (name + picture of animation) -> other Telegram channels -> TMDB -> AniList -> MyAnimeList -> your other sites
   (manhwa: Telegram -> KingOfShojo -> Webtoons -> AniList -> MyAnimeList). The sites and your TMDB key are read from
   link_webs.txt (put it next to this file). Test them with one name:
   python anime_all.py sites "Haunted Heist"          (add --book for manhwa)

 THIRTEEN: UNIFY (same name style for all episodes: @AniPlus_Name_Quality_هاردساب_Ep05.mkv)
   python anime_all.py unify                window: old name -> new name, renames only after you confirm
   python anime_all.py unify "D:\\Anime"     another folder (all sub-folders are checked too)
   python anime_all.py unify --console      the same without the window
   python anime_all.py unify --undo         restore the names of the last run
   options: --sub هاردساب (files with no subtitle tag)  --name "X" (files with no title)  --pad 2

 ELEVEN: DUPES (the same series exists in two folders: show them / merge them)
   python anime_all.py dupes                 preview: which folders are the same series (names + names of the files inside)
   python anime_all.py dupes --go            merge: the folder with most files is kept, nothing is overwritten
 TEN: FETCH (find the missing episodes / chapters in your Telegram channels and send them to Saved Messages)
   python anime_all.py fetch                 preview: for every series folder (in the folder of this file) it lists
   python anime_all.py fetch --go            what you miss; with --go it forwards those files to your Saved Messages.
   python anime_all.py fetch "D:\\Anime\\Airing" --go      series folders are somewhere else (one or more folders)
   python anime_all.py fetch --from-start    also the episodes before your first one (default: only from your first one on)
   python anime_all.py fetch --deep          also search the channels the files came from when ALL chats already answered
   python anime_all.py fetch --history 15000   read more posts around the series post (default 3000; slower)
   The series name is learned from the file names inside each folder, so the folder name can be different.
   Already forwarded ones are remembered (fetched.json in the settings folder), nothing is sent twice.
   Needs Telegram set up once (telegram-setup).

 TWELVE: AUTOPILOT (the WHOLE job with one number: menu 24 = for real, 23 = preview, 35 = settings)
   python anime_all.py autopilot             preview of every step (nothing is changed)
   python anime_all.py autopilot --go        1) AUTO      downloaded files -> their folder (or a new folder + Persian name + picture)
                                             2) FIXNAMES  repair wrong folder names
                                             3) DUPES     merge folders of the same series            (can be switched off)
                                             4) COVERS    missing pictures + folder icons
                                             5) EPISODES  list of the missing episodes (missing_episodes.csv)
                                             6) FETCH     forward the missing episodes to Saved Messages (can be switched off)
                                          A step that fails or that you stop with Ctrl+C does not stop the others.
                                          It asks you only when it is NOT sure (a similar folder exists) - and remembers the answer.
   python anime_all.py autopilot-settings    change: folder for NEW series (for example  در حال پخش ), DUPES yes/no, FETCH yes/no
   (the menu also takes SEVERAL numbers at once:  24 27   and comes back to the menu after each job.
    AUTO alone (without the other steps) is menu 36 = preview, 37 = for real)

 (auto, move and newfolders first check that the files are finished; still-downloading ones are skipped.
  Files with S01E01 / Season 2 / فصل ۳ in their names are placed in a "Season N" subfolder inside the series folder.
  Covers and folder icons stay in the main series folder; files without an explicit season stay there too.
  A user-provided poster override such as Hexed_cover.jpg beside this script is always used for that title.
  --no-check turns this off.)

 Options: --noproxy (ignore Windows proxy)  --upcoming  --all-formats  --keep-name  --create  --force
 Always look at the preview first, then add --go.
"""
import re, sys, os, json, csv, time, shutil, hashlib, filecmp, subprocess, unicodedata, uuid
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
import html as htmllib
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.parse import quote, urlencode, urlparse, urljoin, quote_plus
from urllib.error import URLError
from urllib.error import HTTPError

try:
    sys.stdout.reconfigure(errors="replace", line_buffering=True)  # Persian names in CMD
except Exception:
    pass

HERE = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
OPENER = build_opener()
UA = {"User-Agent": "anime-tools"}
VIDEO = {".mkv", ".mp4", ".avi", ".m4v", ".mov", ".wmv", ".ts", ".webm"}
YEAR = re.compile(r"(?<!\d)((?:19|20)\d{2})(?!\d)")

# User-provided poster overrides.  The image file is kept beside this script
# so the exact same poster is used even when Telegram/site search returns a
# different picture.
FIXED_COVERS = {"hexed": HERE / "Hexed_cover.jpg"}


def _fold(s):
    """Latin letters without accents: 'superhjältar' -> 'superhjaltar', 'för' -> 'for'.
    (Dropping the accented letter instead would split the word: 'superhj ltar',
    and a Swedish title would never match its folder name.)"""
    return unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()


def norm(s):
    return re.sub(r"[^a-z0-9]", "", _fold(s).lower())


def set_noproxy():
    global OPENER
    OPENER = build_opener(ProxyHandler({}))  # ignore Windows proxy settings


# =====================================================================
#  JOB 1: SORT folders into [year] folders
# =====================================================================
YEAR_FOLDER = re.compile(r"^\[\d{4}\]$")
BRACKETS = re.compile(r"[\[\(]([^\]\)]*)[\]\)]")
TRAILING = re.compile(r"(?<!\d)((?:19|20)\d{2}(?:\s*[-~_]\s*(?:19|20)\d{2})*)\s*$")
MIN_SCORE = 0.75
SKIP_SUFFIX = {".py", ".csv", ".json", ".txt", ".md"}


def last_year(name):
    limit = time.localtime().tm_year + 1                     # "Blade Runner 2049" is not a release year
    for group in reversed(BRACKETS.findall(name)):
        years = [int(y) for y in YEAR.findall(group) if int(y) <= limit]
        if years:
            return max(years)  # [2007~2009] -> 2009
    m = TRAILING.search(name)  # "Name 2025" / "Name 2007-2009"
    if m:
        years = [int(y) for y in YEAR.findall(m.group(1)) if int(y) <= limit]
        if years:
            return max(years)
    for m in YEAR.finditer(name):  # a raw release name: "DAVID.2025.720p..." / "..._2025_1080p..."
        before = name[m.start() - 1] if m.start() else " "
        after = name[m.end()] if m.end() < len(name) else " "
        if before in "._" and after in "._" and int(m.group(1)) <= limit:
            return int(m.group(1))
    return None


def clean_title(name):
    t = re.sub(r"[\[\(].*?[\]\)]", " ", name)
    t = re.sub(r"[^\x00-\x7F]", " ", t)
    t = re.sub(r"IMDb\s*[\d.]+.*$", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t)
    return t.strip(" -_.")


def pick_best(title, items):
    want = norm(title)
    best = (None, "", 0.0)
    for it in items:
        names = [it.get("title")] + list(it.get("titles", []))
        score = max((SequenceMatcher(None, want, norm(n)).ratio() for n in names if n),
                    default=0.0)
        year = it.get("year")
        if not year:
            continue
        better = score > best[2] + 1e-9 or (
            abs(score - best[2]) < 1e-9 and best[0] and year < best[0])
        if better:
            best = (int(year), it.get("title") or "", score)
    return best


def fetch_jikan(title):
    url = "https://api.jikan.moe/v4/anime?limit=8&q=" + quote(title)
    data = json.load(OPENER.open(Request(url, headers=UA), timeout=15))
    out = []
    for it in data.get("data", []):
        y = it.get("year") or (((it.get("aired") or {}).get("prop") or {}).get("from") or {}).get("year")
        titles = [it.get("title_english")] + [t.get("title") for t in it.get("titles", [])]
        out.append({"title": it.get("title"), "titles": titles, "year": y})
    return out


def fetch_anilist(title):
    q = ("query($s:String){Page(perPage:8){media(search:$s,type:ANIME)"
         "{title{romaji english} synonyms startDate{year}}}}")
    body = json.dumps({"query": q, "variables": {"s": title}}).encode()
    req = Request("https://graphql.anilist.co", data=body,
                  headers={**UA, "Content-Type": "application/json"})
    data = json.load(OPENER.open(req, timeout=15))
    out = []
    for it in data["data"]["Page"]["media"]:
        t = it["title"]
        out.append({"title": t.get("romaji") or t.get("english"),
                    "titles": [t.get("english")] + (it.get("synonyms") or []),
                    "year": (it.get("startDate") or {}).get("year")})
    return out


def fetch_kitsu(title):
    url = "https://kitsu.io/api/edge/anime?" + urlencode({"filter[text]": title, "page[limit]": 8})
    req = Request(url, headers={**UA, "Accept": "application/vnd.api+json"})
    data = json.load(OPENER.open(req, timeout=15))
    out = []
    for it in data.get("data", []):
        a = it["attributes"]
        y = (a.get("startDate") or "")[:4]
        out.append({"title": a.get("canonicalTitle"),
                    "titles": list((a.get("titles") or {}).values()) + (a.get("abbreviatedTitles") or []),
                    "year": int(y) if y.isdigit() else None})
    return out


SOURCES = [("Jikan", fetch_jikan, 1.1), ("AniList", fetch_anilist, 0.8), ("Kitsu", fetch_kitsu, 0.4)]
DEAD = set()


def check_sources():
    print("Checking online sources ...")
    for name, fn, _ in SOURCES:
        try:
            fn("naruto")
            print(f"   {name}: OK")
        except Exception as e:
            DEAD.add(name)
            print(f"   {name}: NOT reachable ({type(e).__name__})")
    return len(DEAD) < len(SOURCES)


def lookup(title):
    result, reached = None, False
    for name, fn, delay in SOURCES:
        if name in DEAD:
            continue
        items = None
        for attempt in range(2):
            try:
                items = fn(title)
                time.sleep(delay)
                break
            except HTTPError as e:
                time.sleep(6 if e.code == 429 else 2)
            except Exception:
                time.sleep(2)
        if items is None:
            DEAD.add(name)
            print(f"   {name} stopped answering, switching source", flush=True)
            continue
        reached = True
        year, matched, score = pick_best(title, items)
        result = {"year": year if score >= MIN_SCORE else None,
                  "match": matched, "score": round(score, 2), "src": name}
        if result["year"]:
            return result
    return result if reached else None


def cmd_sort(root, online, go):
    root = Path(root)
    me = {Path(sys.executable).name if getattr(sys, "frozen", False) else Path(__file__).name, "year_cache.json", "report.csv"}
    use_tg = online and USE_TG and TG_CFG.exists() and tg_client() is not None
    if online and not check_sources() and not use_tg:
        print("\nNo online source reachable. Continuing WITHOUT online search.")
        print("Try again with --noproxy, or turn on a working VPN.\n")
        online = False
    cache_file = root / "year_cache.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}

    plan, skipped, looked = [], 0, 0
    try:
        for p in sorted(root.iterdir()):
            if YEAR_FOLDER.match(p.name) or p.name in me:
                continue
            if p.is_file() and p.suffix.lower() in SKIP_SUFFIX:
                continue
            base = p.stem if p.is_file() else p.name
            y, how = last_year(base), "name"
            if y is None and online:
                if p.name not in cache:
                    print(f"Searching online: {clean_title(base)} ...", flush=True)
                    t = clean_title(base)
                    r = telegram_lookup(t, []) if use_tg and len(t) >= 3 else None
                    if r and "approximate" not in r["src"]:
                        r = {"year": r["year"], "match": r["title"], "score": r["score"], "src": r["src"]}
                    else:
                        r = lookup(t)
                        if not (r and r["year"]):
                            w = site_lookup(t, "video")
                            if w and w.get("year"):
                                r = {"year": w["year"], "match": w["title"], "score": 1.0, "src": w["src"]}
                    if r is not None:
                        cache[p.name] = r
                        looked += 1
                        if looked % 10 == 0:
                            cache_file.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
                    elif len(DEAD) == len(SOURCES):
                        print("   All sources stopped. Continuing without online.")
                        online = False
                r = cache.get(p.name)
                if r and r["year"]:
                    y, how = r["year"], f'{r.get("src", "online")}: {r["match"]} ({r["score"]})'
            if y is None:
                skipped += 1
                continue
            plan.append((p, y, how))
            print(f"{p.name}  ->  [{y}]   <{how}>")
    finally:
        cache_file.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    with open(root / "report.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["folder", "year", "source"])
        for p, y, how in plan:
            w.writerow([p.name, y, how])
    print(f"\nWill move: {len(plan)} | Untouched (no year found): {skipped}")
    print("Report: report.csv")
    if not go:
        print("PREVIEW ONLY. Nothing moved. Add --go to move.")
        return
    for p, y, _ in plan:
        dest = root / f"[{y}]"
        dest.mkdir(exist_ok=True)
        if (dest / p.name).exists():
            print("SKIP (already exists):", p.name)
            continue
        shutil.move(str(p), str(dest / p.name))
    print("Done.")


# =====================================================================
#  JOB 2: MISSING anime of a year (AniList)
# =====================================================================
AL_QUERY = """
query($page:Int,$gt:FuzzyDateInt,$lt:FuzzyDateInt,$fmt:[MediaFormat],$pop:Int){
  Page(page:$page,perPage:50){
    pageInfo{hasNextPage}
    media(type:ANIME,isAdult:false,startDate_greater:$gt,startDate_lesser:$lt,
          format_in:$fmt,popularity_greater:$pop,sort:POPULARITY_DESC){
      id title{romaji english} synonyms format episodes status averageScore
      popularity startDate{year month day} siteUrl
    }
  }
}"""


def clean_name(name):
    t = re.sub(r"[\[\(].*?[\]\)]", " ", name)
    t = re.sub(r"[^\x00-\x7F]", " ", t)
    t = re.sub(r"IMDb\s*[\d.]+.*$", "", t, flags=re.I)
    t = re.sub(r"(?<!\d)(?:19|20)\d{2}(?!\d)", " ", t)
    return norm(t)


def scan_collection(root):
    names, root = set(), Path(root)
    for dirpath, dirnames, filenames in os.walk(root):
        depth = len(Path(dirpath).relative_to(root).parts)
        for d in dirnames:
            n = clean_name(d)
            if len(n) >= 3:
                names.add(n)
        if depth == 0:
            for f in filenames:
                n = clean_name(Path(f).stem)
                if len(n) >= 3:
                    names.add(n)
        if depth >= 1:
            dirnames[:] = []
    return sorted(names)


def fetch_year(y1, y2, min_pop, formats):
    out, page = [], 1
    while page <= 60:
        body = json.dumps({"query": AL_QUERY, "variables": {
            "page": page, "gt": (y1 - 1) * 10000 + 1231, "lt": (y2 + 1) * 10000 + 101,
            "fmt": formats, "pop": max(min_pop - 1, 0)}}).encode()
        data = None
        for attempt in range(4):
            try:
                req = Request("https://graphql.anilist.co", data=body,
                              headers={**UA, "Content-Type": "application/json"})
                data = json.load(OPENER.open(req, timeout=20))
                break
            except HTTPError as e:
                time.sleep(10 if e.code == 429 else 3)
            except Exception:
                time.sleep(3)
        if data is None:
            raise RuntimeError("Cannot reach AniList (try --noproxy or a VPN)")
        pg = data["data"]["Page"]
        out += pg["media"]
        print(f"   page {page}: {len(out)} anime so far", flush=True)
        if not pg["pageInfo"]["hasNextPage"]:
            break
        page += 1
        time.sleep(0.8)
    return out


def titles_of(item):
    t = item["title"]
    ts = [t.get("romaji"), t.get("english")] + (item.get("synonyms") or [])
    return [norm(x) for x in ts if x and len(norm(x)) >= 4]


# what may follow a title in your folder / file name and still mean the same anime
OWNED_TAIL = re.compile(r"(?:season\d+|s\d{1,2}(?:e\d+)?|(?:episode|ep|e)\d+|0\d+|complete|\d{3,4}p)*")


def al_owned(item, names):
    ts, nameset = titles_of(item), set(names)
    if any(t in nameset for t in ts):
        return True
    if any(len(t) >= 6 and any(n.startswith(t) and OWNED_TAIL.fullmatch(n[len(t):]) for n in names) for t in ts):
        return True
    return any(len(t) >= 6 and get_close_matches(t, names, n=1, cutoff=0.88) for t in ts[:2])


def fmt_date(d):
    d = d or {}
    return "-".join(f"{v:02d}" if i else str(v) for i, v in
                    enumerate([d.get("year"), d.get("month"), d.get("day")]) if v)


def cmd_missing(root, years, min_pop, upcoming, all_formats):
    m = re.fullmatch(r"(\d{4})(?:-(\d{4}))?", years or "")
    if not m:
        print("Year must look like 2026 or 2020-2026")
        return
    y1, y2 = int(m.group(1)), int(m.group(2) or m.group(1))
    formats = (["TV", "TV_SHORT", "MOVIE", "OVA", "ONA", "SPECIAL", "MUSIC"]
               if all_formats else ["TV", "MOVIE", "OVA", "ONA"])
    print("Reading your collection ...")
    names = scan_collection(root)
    print(f"   {len(names)} names found")
    print(f"Asking AniList for anime of {years} ...")
    items = fetch_year(y1, y2, min_pop, formats)
    if not upcoming:
        items = [i for i in items if i.get("status") != "NOT_YET_RELEASED"]
    print("Comparing ...")
    missing = [i for i in items if not al_owned(i, names)]
    print(f"\nAniList: {len(items)} anime | You have: {len(items) - len(missing)} | Missing: {len(missing)}\n")
    out = Path(root) / f"missing_{years}.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["#", "title", "english", "format", "episodes", "score", "popularity",
                    "start", "status", "url"])
        for n, i in enumerate(missing, 1):
            t = i["title"]
            w.writerow([n, t.get("romaji"), t.get("english") or "", i["format"],
                        i.get("episodes") or "", i.get("averageScore") or "", i["popularity"],
                        fmt_date(i.get("startDate")), i["status"], i["siteUrl"]])
    for n, i in enumerate(missing[:40], 1):
        t = i["title"]
        eng = f" ({t['english']})" if t.get("english") and t["english"] != t.get("romaji") else ""
        print(f"{n:>3}. {t.get('romaji')}{eng}  [{i['format']}, {i.get('episodes') or '?'} ep, "
              f"score {i.get('averageScore') or '-'}]")
    if len(missing) > 40:
        print(f"   ... and {len(missing) - 40} more")
    print(f"\nFull list saved: {out}")


# =====================================================================
#  JOB 3: MISSING Marvel / DC animation
# =====================================================================
DATA = """
DC|S|1973|Super Friends
DC|S|1992|Batman: The Animated Series|Batman TAS
DC|S|1996|Superman: The Animated Series
DC|S|1997|The New Batman Adventures
DC|S|1999|Batman Beyond
DC|S|2000|Static Shock
DC|S|2001|Justice League
DC|S|2003|Teen Titans
DC|S|2004|Justice League Unlimited
DC|S|2004|The Batman
DC|S|2006|Legion of Super Heroes
DC|S|2008|Batman: The Brave and the Bold
DC|S|2010|Young Justice
DC|S|2011|Green Lantern: The Animated Series
DC|S|2013|Beware the Batman
DC|S|2013|Teen Titans Go!
DC|S|2016|Justice League Action
DC|S|2019|Harley Quinn
DC|S|2019|DC Super Hero Girls
DC|S|2021|Aquaman: King of Atlantis
DC|S|2022|Batwheels
DC|S|2023|My Adventures with Superman
DC|S|2024|Batman: Caped Crusader
DC|S|2024|Creature Commandos
DC|S|2024|Kite Man: Hell Yeah!
DC|M|1993|Batman: Mask of the Phantasm
DC|M|1998|Batman & Mr. Freeze: SubZero
DC|M|2000|Batman Beyond: Return of the Joker
DC|M|2003|Batman: Mystery of the Batwoman
DC|M|2007|Superman: Doomsday
DC|M|2008|Justice League: The New Frontier
DC|M|2008|Batman: Gotham Knight
DC|M|2009|Wonder Woman
DC|M|2009|Green Lantern: First Flight
DC|M|2009|Superman/Batman: Public Enemies
DC|M|2010|Justice League: Crisis on Two Earths
DC|M|2010|Batman: Under the Red Hood
DC|M|2010|Superman/Batman: Apocalypse
DC|M|2010|All-Star Superman
DC|M|2011|Green Lantern: Emerald Knights
DC|M|2011|Batman: Year One
DC|M|2012|Justice League: Doom
DC|M|2012|Batman: The Dark Knight Returns, Part 1
DC|M|2012|Superman vs. The Elite
DC|M|2013|Batman: The Dark Knight Returns, Part 2
DC|M|2013|Superman: Unbound
DC|M|2013|Justice League: The Flashpoint Paradox
DC|M|2013|Lego Batman: The Movie - DC Super Heroes Unite
DC|M|2014|Son of Batman
DC|M|2014|Justice League: War
DC|M|2014|Batman: Assault on Arkham
DC|M|2015|Justice League: Throne of Atlantis
DC|M|2015|Batman vs. Robin
DC|M|2015|Batman: Bad Blood
DC|M|2016|Justice League vs. Teen Titans
DC|M|2016|Justice League: Gods and Monsters
DC|M|2016|Batman: The Killing Joke
DC|M|2016|Batman: Return of the Caped Crusaders
DC|M|2017|Teen Titans: The Judas Contract
DC|M|2017|Batman and Harley Quinn
DC|M|2017|Batman vs. Two-Face
DC|M|2017|Justice League Dark
DC|M|2017|The Lego Batman Movie
DC|M|2018|Batman: Gotham by Gaslight
DC|M|2018|The Death of Superman
DC|M|2018|Suicide Squad: Hell to Pay
DC|M|2018|Batman Ninja
DC|M|2018|Constantine: City of Demons
DC|M|2018|Teen Titans Go! To the Movies
DC|M|2019|Reign of the Supermen
DC|M|2019|Justice League vs. the Fatal Five
DC|M|2019|Batman: Hush
DC|M|2019|Wonder Woman: Bloodlines
DC|M|2019|Batman vs. Teenage Mutant Ninja Turtles
DC|M|2020|Justice League Dark: Apokolips War
DC|M|2020|Superman: Man of Tomorrow
DC|M|2020|Batman: Death in the Family
DC|M|2020|Superman: Red Son
DC|M|2021|Batman: Soul of the Dragon
DC|M|2021|Justice Society: World War II
DC|M|2021|Batman: The Long Halloween, Part One
DC|M|2021|Batman: The Long Halloween, Part Two
DC|M|2021|Injustice
DC|M|2022|Catwoman: Hunted
DC|M|2022|Green Lantern: Beware My Power
DC|M|2022|Batman and Superman: Battle of the Super Sons
DC|M|2022|DC League of Super-Pets
DC|M|2022|Teen Titans Go! & DC Super Hero Girls: Mayhem in the Multiverse
DC|M|2023|Legion of Super-Heroes
DC|M|2023|Justice League: Warworld
DC|M|2023|Batman: The Doom That Came to Gotham
DC|M|2023|Justice League x RWBY: Super Heroes & Huntsmen, Part One
DC|M|2023|Justice League x RWBY: Super Heroes & Huntsmen, Part Two
DC|M|2024|Justice League: Crisis on Infinite Earths, Part One
DC|M|2024|Justice League: Crisis on Infinite Earths, Part Two
DC|M|2024|Justice League: Crisis on Infinite Earths, Part Three
DC|M|2024|Watchmen: Chapter I
DC|M|2024|Watchmen: Chapter II
DC|M|2025|Batman Ninja vs. Yakuza League
Marvel|S|1981|Spider-Man and His Amazing Friends
Marvel|S|1992|X-Men: The Animated Series|X-Men 1992;X-Men TAS
Marvel|S|1994|Spider-Man: The Animated Series|Spider-Man 1994
Marvel|S|1994|Iron Man: The Animated Series|Iron Man 1994
Marvel|S|1994|Fantastic Four: The Animated Series|Fantastic Four 1994
Marvel|S|1996|The Incredible Hulk
Marvel|S|1998|Silver Surfer
Marvel|S|1999|The Avengers: United They Stand
Marvel|S|1999|Spider-Man Unlimited
Marvel|S|2000|X-Men: Evolution
Marvel|S|2003|Spider-Man: The New Animated Series
Marvel|S|2006|Fantastic Four: World's Greatest Heroes
Marvel|S|2008|The Spectacular Spider-Man
Marvel|S|2008|Iron Man: Armored Adventures
Marvel|S|2009|The Super Hero Squad Show
Marvel|S|2009|Wolverine and the X-Men
Marvel|S|2010|The Avengers: Earth's Mightiest Heroes
Marvel|S|2010|Marvel Anime: Iron Man|Iron Man (Anime)
Marvel|S|2011|Marvel Anime: Wolverine|Wolverine (Anime)
Marvel|S|2011|Marvel Anime: X-Men|X-Men (Anime)
Marvel|S|2011|Marvel Anime: Blade|Blade (Anime)
Marvel|S|2012|Ultimate Spider-Man
Marvel|S|2013|Avengers Assemble
Marvel|S|2013|Hulk and the Agents of S.M.A.S.H.
Marvel|S|2014|Marvel Disk Wars: The Avengers
Marvel|S|2015|Guardians of the Galaxy
Marvel|S|2017|Marvel's Spider-Man
Marvel|S|2017|Marvel Future Avengers
Marvel|S|2017|Big Hero 6: The Series
Marvel|S|2021|What If...?
Marvel|S|2021|M.O.D.O.K.
Marvel|S|2021|Marvel's Hit-Monkey
Marvel|S|2021|Spidey and His Amazing Friends
Marvel|S|2022|I Am Groot
Marvel|S|2022|Baymax!
Marvel|S|2023|Moon Girl and Devil Dinosaur
Marvel|S|2024|X-Men '97
Marvel|S|2025|Your Friendly Neighborhood Spider-Man
Marvel|S|2025|Marvel Zombies
Marvel|S|2025|Eyes of Wakanda
Marvel|M|2006|Ultimate Avengers
Marvel|M|2006|Ultimate Avengers 2
Marvel|M|2007|The Invincible Iron Man
Marvel|M|2007|Doctor Strange: The Sorcerer Supreme
Marvel|M|2008|Next Avengers: Heroes of Tomorrow
Marvel|M|2009|Hulk Vs.
Marvel|M|2010|Planet Hulk
Marvel|M|2011|Thor: Tales of Asgard
Marvel|M|2013|Iron Man: Rise of Technovore
Marvel|M|2013|Iron Man & Hulk: Heroes United
Marvel|M|2014|Avengers Confidential: Black Widow & Punisher
Marvel|M|2014|Big Hero 6
Marvel|M|2018|Spider-Man: Into the Spider-Verse
Marvel|M|2018|Marvel Rising: Secret Warriors
Marvel|M|2019|Marvel Rising: Heart of Iron
Marvel|M|2023|Spider-Man: Across the Spider-Verse
"""
# To add a title, add a line above:  Company|S or M|year|Title|alt name 1;alt name 2

JUNK = set("""1080p 720p 480p 360p 2160p 4k uhd bluray blu ray brrip bdrip webrip web dl hdtv
dvdrip dvd x264 x265 h264 h265 hevc 10bit aac ac3 dts dual audio multi sub subs subtitle
english persian farsi complete collection season seasons hardsub softsub mkv mp4 remux""".split())
NUM = {"one": "1", "two": "2", "three": "3"}


def mkeys(name):
    """(full, without_year) comparable strings for a name."""
    s = name.lower().replace("&", " and ")
    s = re.sub(r"[^\x00-\x7F]", " ", s)
    s = re.sub(r"season\s*\d+(\s*[-~]\s*\d+)?", " ", s)
    s = re.sub(r"[\[\(]([^\]\)]*)[\]\)]",
               lambda m: " " + " ".join(YEAR.findall(m.group(1))) + " ", s)
    s = s.replace("'", "").replace("\u2019", "")
    toks = re.findall(r"[a-z0-9]+", s)
    toks = [NUM.get(t, t) for t in toks
            if t not in JUNK and not re.fullmatch(r"[se]\d{1,3}(e\d{1,3})?", t)]
    return "".join(toks), "".join(t for t in toks if not YEAR.fullmatch(t))


def scan_videos(root):
    found, root = set(), Path(root)
    for dirpath, dirnames, filenames in os.walk(root):
        depth = len(Path(dirpath).relative_to(root).parts)
        if depth <= 2:
            for d in dirnames:
                found.update(mkeys(d))
            for f in filenames:
                if Path(f).suffix.lower() in VIDEO:
                    found.update(mkeys(Path(f).stem))
        if depth >= 2:
            dirnames[:] = []
    return {k for k in found if len(k) >= 4}


def load_marvel_dc():
    items = []
    for line in DATA.strip().splitlines():
        p = [x.strip() for x in line.split("|")]
        if len(p) < 4:
            continue
        variants = [p[3]] + (p[4].split(";") if len(p) > 4 else [])
        items.append({"company": p[0], "kind": p[1].upper(), "year": int(p[2]),
                      "title": p[3], "variants": [v.strip() for v in variants]})
    return items


def md_owned(item, have, have_list):
    for v in item["variants"]:
        k = mkeys(v)[0]
        if len(k) >= 4 and k in have:
            return True
        if len(k) >= 12:  # tiny spelling differences, but same numbers (Part 1 != Part 2)
            for c in get_close_matches(k, have_list, n=3, cutoff=0.93):
                if re.findall(r"\d+", c) == re.findall(r"\d+", k):
                    return True
    return False


def cmd_marveldc(root, only, typ):
    items = load_marvel_dc()
    if only:
        items = [i for i in items if i["company"].lower() == only.lower()]
    if typ:
        items = [i for i in items if i["kind"] == ("S" if typ.lower().startswith("s") else "M")]
    print("Reading your collection ...")
    have = scan_videos(root)
    have_list = sorted(have)
    print(f"   {len(have_list)} names read\n")
    rows, total_have = [], 0
    for company in ("DC", "Marvel"):
        for kind, label in (("S", "Series"), ("M", "Movies")):
            group = sorted([i for i in items if i["company"] == company and i["kind"] == kind],
                           key=lambda i: (i["year"], i["title"]))
            if not group:
                continue
            miss = [i for i in group if not md_owned(i, have, have_list)]
            total_have += len(group) - len(miss)
            print(f"=== {company} - {label}: you have {len(group) - len(miss)} of {len(group)} ===")
            for i in miss:
                print(f"  {i['year']}  {i['title']}")
                rows.append([company, label, i["year"], i["title"]])
            print()
    print(f"Total missing: {len(rows)} | You have: {total_have}")
    out = Path(root) / "missing_marvel_dc.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["company", "type", "year", "title"])
        w.writerows(rows)
    print(f"Full list saved: {out}")


SUBS = {".srt", ".ass", ".ssa", ".vtt", ".sub"}
BOOKS = {".zip", ".cbz", ".rar", ".cbr", ".7z", ".pdf", ".epub"}
WANTED = VIDEO | SUBS | BOOKS

# =====================================================================
#  JOB 4: MOVE loose files into their series folders
# =====================================================================
CHAPTER = re.compile(r"(?<![A-Za-z])(?:[Cc]hapter|[Cc]h)\.?[\s._-]*\d{1,4}(?:\.\d)?(?![A-Za-z\d])")
# quality words (1080p, WEB-DL ...) that come after the title in file names
QUALITY = re.compile(r"(?<![A-Za-z0-9])(?:\d{3,4}p|4k|x26[45]|h26[45]|hevc|web[\s._-]?dl|webrip|bluray|bdrip|brrip|hdtv|hdrip|dvdrip)(?![A-Za-z0-9])", re.I)
EP_PATTERNS = [
    r"[Ss]\d{1,2}[\s._-]*[Ee][Pp]?[\s._-]*\d{1,4}(?!\d)",                 # S01E05, S5 EP 100
    r"(?<![A-Za-z])(?:[Ee]pisode|[Ee][Pp]?)[\s._-]*\d{1,4}(?![A-Za-z\d])",  # E05, EP 05, Episode 5
    r"\s-\s*\d{1,4}(?:v\d)?(?![A-Za-z\d])",                                # " - 05"
    r"(?<!\d)\d{1,2}x\d{1,3}(?!\d)",                                       # 1x05
    r"\s\d{1,4}\s*[-–~]\s*\d{1,4}(?![A-Za-z\d])",                           # " 141-148" (a range of chapters)
]
COPY_SUFFIX = re.compile(r"\s*\(\d{1,2}\)\s*$")                                # "Solo124 (1)" = a copy marker

# If a file explicitly says which season it belongs to, keep it in a subfolder
# of the series folder (Season 1, Season 2, ...).  Files without an explicit
# season stay directly in the series folder; this is important for movies and
# for old episode names such as "Show - 01".
EXPLICIT_SEASON = re.compile(
    r"(?<![A-Za-z0-9])(?:s(?:eason)?|فصل)[\s._-]*(\d{1,2})(?![A-Za-z0-9])",
    re.I,
)


def season_number(stem):
    """Return an explicitly written season number in a file name, or None."""
    text = str(stem).translate(_DIGITS).replace("_", " ")
    # S01E03 has the season immediately followed by E, so handle it first.
    m = re.search(r"(?<![A-Za-z0-9])s(\d{1,2})[\s._-]*e\d{1,4}(?!\d)", text, re.I)
    if m:
        return int(m.group(1))
    m = EXPLICIT_SEASON.search(text)
    return int(m.group(1)) if m else None


def season_destination(dest, file_path):
    """Destination for a file, creating a Season N child only when needed."""
    n = season_number(Path(file_path).stem)
    return Path(dest) / f"Season {n}" if n is not None else Path(dest)


def is_season_folder_name(name):
    """True for folders created by season_destination (also accepts S01)."""
    return bool(re.fullmatch(r"(?:season\s*\d{1,2}|s\d{1,2})", str(name).strip(), re.I))


# ---------------- names ----------------
# Channel / scanlation names to throw away. ADD YOUR OWN here (lower case, no spaces).
IGNORE_WORDS = {"kuraiscans", "asurascans", "flamescans", "reaperscans", "luminousscans"}
# Extra words at the END of a name that are not part of the title
NOISE_WORDS = {"manhwa", "manhua", "manga", "webtoon", "donghua", "english", "eng", "raw",
               "translated", "official", "hd", "scan", "scans", "complete", "full"}


def tidy(name):
    name = re.sub(r"https?://\S+|www\.\S+|@\w+|(?<!\w)\S+\.(?:com|net|org|ir|io|co|me)(?!\w)", " ", name)
    name = re.sub(r"[\[\(][^\]\)]*[\]\)]", " ", name)
    words = [w for w in name.split() if re.sub(r"[^a-z0-9]", "", w.lower()) not in IGNORE_WORDS
             and not re.search(r"[\u0600-\u06FF]", w)]                 # Persian words (هاردساب ...) are not the title
    while words and re.sub(r"[^a-z0-9]", "", words[-1].lower()) in NOISE_WORDS:
        words.pop()
    while len(words) > 1 and re.fullmatch(r"[a-z]", words[-1]):         # a stray letter: "Yasei no Last Boss g"
        words.pop()
    name = re.sub(r"\s+(?:[Ss]\d{1,2}|[Ss]eason\s*\d+)\s*$", "", " ".join(words))
    return re.sub(r"\s+", " ", name).strip(" -_.")


def latin_folder_title(name):
    """Keep only the Latin/English part for animation searches and folder titles."""
    text = re.sub(r"[\u0600-\u06FF\u200c]+", " ", str(name or ""))
    text = re.sub(r"[«»“”\"'`]+", " ", text)
    # Telegram captions often wrap a title in the episode number, e.g. "80 Hexed 98".
    # Do not let those numbers become part of the folder name.
    if re.search(r"[A-Za-z]", text):
        text = re.sub(r"^\s*\d{1,4}\s+", "", text)
        text = re.sub(r"\s+\d{1,4}\s*$", "", text)
    text = re.sub(r"\s+", " ", text).strip(" -_.&")
    return text


def series_name(stem):
    """Series name from a file name, or None if no episode/chapter number is found."""
    stem = COPY_SUFFIX.sub("", stem)
    m = re.match(r"\s*\[@\w+\]\s*\d{1,4}\s+(?=[A-Za-z])", stem)    # "[@KuraiScans] 17 Title"
    if m:
        return tidy(stem[m.end():].replace("_", " ")) or None
    s = re.sub(r"^\s*[\[\(][^\]\)]*[\]\)]\s*", "", stem)   # [Group] at the start
    if " " not in s.strip() or s.count(".") >= 2:
        s = s.replace(".", " ")
    s = s.replace("_", " ")
    m = CHAPTER.search(s)                                   # "Ch012 Beast Saga" / "Beast Saga Ch 12"
    if m:
        return tidy(s[:m.start()]) or tidy(s[m.end():]) or None
    cut = None
    for pat in EP_PATTERNS:
        for m in re.finditer(pat, s):
            pair = re.fullmatch(r"\s(\d{1,4})\s*[-–~]\s*(\d{1,4})", m.group(0))
            if pair and int(pair.group(2)) <= int(pair.group(1)):
                continue                                     # "Mob Psycho 100 - 05" is not a range
            if cut is None or m.start() < cut:
                cut = m.start()
            break
    q = QUALITY.search(s)                                   # "Show Name - 1080p ... - Ep8"
    if q and (cut is None or q.start() < cut):
        cut = q.start()
    if cut is None:                                         # "Show Name 12"
        m = re.search(r"\s(\d{1,3})\s*(?:[\[\(].*)?$", s)
        if not m:
            m = re.search(r"(?<=[A-Za-z])(\d{1,4})\s*$", s)    # "Solo122": the number is glued to the name
        if not m:
            m = re.search(r"(?<=\S)\s+[\(\[]?((?:19|20)\d{2})[\)\]]?\s*$", s)    # a film: "Toy Story 4 2019"
            if not m or int(m.group(1)) > time.localtime().tm_year + 1:
                return None
        cut = m.start()
    return tidy(s[:cut]) or None


def key(name):
    s = _fold(name).lower()
    s = re.sub(r"[^\x00-\x7F]", " ", s)                      # drop Persian letters (Latin accents are folded)
    s = re.sub(r"[\[\(]([^\]\)]*)[\]\)]", " ", s)
    s = s.replace("'", "")
    toks = [t for t in re.findall(r"[a-z0-9]+", s.replace("&", " and "))
            if t != "the" and not YEAR.fullmatch(t)]
    while toks and toks[-1] == "and":                        # "Name & <Persian>" -> "Name"
        toks.pop()
    return "".join(toks)


def tokstr(name, folder=False):
    t = re.sub(r"[^\x00-\x7F]", " ", _fold(name).lower()).replace("'", "").replace("&", " and ")
    toks = [x for x in re.findall(r"[a-z0-9]+", t) if x != "the" and not YEAR.fullmatch(x)]
    while folder and toks and toks[-1] == "and":
        toks.pop()
    return " " + " ".join(toks) + " "


def harmless(word):
    """An extra word that does not make it a different series."""
    return word in NOISE_WORDS or word in JUNK or word == "and"


def other_series(stem, folder_tok):
    """True if more title words follow the folder name: "Solo Leveling Ragnarok" is not "Solo Leveling"."""
    part = tokstr(series_name(stem) or tidy(stem))
    if folder_tok not in part:
        return False
    return not all(harmless(w) for w in part.split(folder_tok, 1)[1].split())


def contain_match(stem, lib_tok):
    """Library folder whose whole name appears inside the file name (extra words allowed)."""
    ft, bestk = tokstr(stem), None
    for k, t in lib_tok.items():
        if t in ft and not other_series(stem, t) and (bestk is None or len(k) > len(bestk)):
            bestk = k
    return bestk


def safe(name):
    name = name.replace(":", " -").replace("/", "-")
    name = re.sub(r'[<>"\\|?*]', "", name)
    return re.sub(r"\s+", " ", name).strip(" .")


# ---------------- library ----------------
class Library(dict):
    """key -> series folder. One folder can have SEVERAL keys (all the names it goes by).
    .texts : key -> the name that key came from (for 'folder name inside the file name')."""

    def __init__(self):
        super().__init__()
        self.texts = {}

    def folders(self):
        seen, out = set(), []
        for p in self.values():
            if p not in seen:
                seen.add(p)
                out.append(p)
        return out


SKIP_DIRS = ("good", "broken", "duplicates", "_duplicates", "__pycache__", "anime_all_settings")
_RANGE_TAIL = re.compile(r"\s*\d{1,4}\s*[-–~]\s*\d{1,4}\s*$")


def folder_aliases(name):
    """The other names a folder goes by:
       'Gollyune Yongi Sanda&Dragon of Kunlun&فارسی [2026]' -> 'Gollyune Yongi Sanda', 'Dragon of Kunlun'
       'MookHyang Dark Lady 001-032'                       -> 'MookHyang Dark Lady'"""
    out = []
    plain = re.sub(r"\s*[\[\(][^\]\)]*[\]\)]\s*$", "", name)
    no_range = _RANGE_TAIL.sub("", plain).strip()
    if no_range and no_range != plain.strip():
        out.append(no_range)
    latin = re.sub(r"[\u0600-\u06FF\u200c]+", " ", name)
    for part in re.split(r"\s*(?:&|\||/|\s[-–—]\s|[\[\]()])\s*", latin):
        part = _RANGE_TAIL.sub("", part).strip()
        k = key(part)
        if len(k) < 6 or not re.search(r"[A-Za-z]{3}", part):
            continue
        if all(t.isdigit() or harmless(t) for t in re.findall(r"[a-z0-9]+", part.lower())):
            continue
        out.append(part)
    return out


def _entries(path):
    try:
        return sum(1 for _ in os.scandir(path))
    except OSError:
        return 0


def scan_library(lib):
    """Every series folder (up to three levels deep; [year] and category folders are looked into).
    Primary key = the whole folder name; extra keys = the other names inside it."""
    lib, primary, extra = Path(lib), {}, []
    for dirpath, dirnames, _ in os.walk(lib):
        depth = len(Path(dirpath).relative_to(lib).parts)
        if depth <= 2:
            for d in sorted(dirnames):
                if YEAR_FOLDER.match(d) or d.lower() in SKIP_DIRS or is_season_folder_name(d):
                    continue
                path = Path(dirpath) / d
                k = key(d)
                if len(k) >= 3:
                    cur = primary.get(k)
                    if cur is None or _entries(path) > _entries(cur):    # same series twice: the fuller folder
                        primary[k] = path
                for alias in folder_aliases(d):
                    extra.append((alias, path))
        if depth >= 2:
            dirnames[:] = []
    out = Library()
    for k, p in primary.items():
        out[k] = p
        out.texts[k] = p.name
    pending = {}
    for alias, path in extra:
        k = key(alias)
        if k in primary or len(k) < 3:
            continue
        pending.setdefault(k, (alias, set()))[1].add(path)
    for k, (alias, paths) in pending.items():
        if len(paths) == 1:                                      # a name two folders share is not safe
            out[k] = next(iter(paths))
            out.texts[k] = alias
    return out


def find_folder(k, library):
    if not k:
        return None
    if k in library:
        return library[k]
    near = []                                                # same name plus a harmless word
    for c in library:
        short, long_ = sorted((k, c), key=len)
        if len(short) >= 8 and long_.startswith(short) and harmless(long_[len(short):]):
            near.append(c)
    if len(near) == 1:
        return library[near[0]]
    if len(k) >= 8:                                          # tiny spelling differences
        for c in get_close_matches(k, list(library), n=3, cutoff=0.9):
            short, long_ = sorted((k, c), key=len)
            if long_.startswith(short) and len(long_) - len(short) >= 3:
                continue                                     # an extra WORD ("... san"): another season, not a typo
            if re.findall(r"\d+", c) == re.findall(r"\d+", k):
                return library[c]
    return None


# ---------------- which folder does a file belong to? ----------------
def file_ident(stem):
    """What a file is called inside its folder: the series key, or @channel for files with no title ('[@GladiatorManhwa] Ch149')."""
    name = series_name(stem)
    if name and len(key(name)) >= 2:
        return key(name)
    h = re.search(r"@([A-Za-z][A-Za-z0-9_]{3,})", stem)
    return "@" + h.group(1).lower() if h else None


class Siblings:
    """Folders that already contain files with the same name pattern: 'Solo 117.zip' inside a folder
    tells that 'Solo 119.zip' belongs there too (the file name is shorter than the folder name)."""

    def __init__(self, library):
        self.library, self.idx = library, None

    def _build(self):
        self.idx = {}
        for folder in self.library.folders():
            try:
                with os.scandir(folder) as it:
                    for n, e in enumerate(it):
                        if n >= 400:
                            break
                        if e.is_file() and Path(e.name).suffix.lower() in WANTED:
                            ident = file_ident(Path(e.name).stem)
                            if ident and len(ident) >= 2:
                                self.idx.setdefault(ident, set()).add(folder)
            except OSError:
                pass

    def lookup(self, ident):
        if not ident:
            return None
        if self.idx is None:
            self._build()
        c = self.idx.get(ident)
        return next(iter(c)) if c and len(c) == 1 else None


class Ctx:
    """Everything needed to match a file with a folder."""

    def __init__(self, lib, src):
        self.library = scan_library(lib)
        self.all_folders = series_folders(lib)
        self.lib_tok = {k: tokstr(t, True) for k, t in self.library.texts.items() if len(k) >= 8}
        self.aliases = load_aliases(src)
        self.siblings = Siblings(self.library)
        self.fa_index = {}
        for p in self.library.folders():
            for part in re.split(r"\s*[&|/]\s*|[\[\]()]", p.name):
                fk = fa_key(part)
                if len(fk) >= 3 and persian_ok(part):
                    self.fa_index.setdefault(fk, p)


def make_ctx(lib, src):
    return Ctx(lib, src)


def year_clash(file_path, folder):
    """True when the file says one year and the folder another one (a remake). Season files are not checked."""
    stem = Path(file_path).stem
    fy, dy = file_year(stem), last_year(Path(folder).name)
    return bool(fy and dy and abs(fy - dy) > 1 and season_number(stem) is None)


def choose_version(p, dest, ctx):
    """Several folders with the same name but different years: pick by the year in the file, never guess.
    -> (folder or None, ambiguous)"""
    k = key(dest.name)
    same = [f for f in ctx.all_folders if key(f.name) == k]
    if len({last_year(f.name) for f in same} - {None}) > 1:
        fy = file_year(p.stem)
        fit = [f for f in same if fy and last_year(f.name) == fy]
        return (fit[0], False) if len(fit) == 1 else (None, True)
    return (None if year_clash(p, dest) else dest), False


def locate_file(p, ctx):
    """-> like _locate_file, but it respects the year of remakes (how = "ambiguous": leave the file alone)."""
    name, dest, how = _locate_file(p, ctx)
    if dest is None:
        return name, dest, how
    chosen, ambiguous = choose_version(p, dest, ctx)
    if ambiguous:
        return name, None, "ambiguous"
    return name, chosen, how if chosen else ""


def _locate_file(p, ctx):
    """-> (title or None, folder or None, how). Tries, in this order: the name in the file, aliases.txt,
    the folder name inside the file name, and the folder that already holds files named the same way."""
    stem = p.stem
    name = series_name(stem)
    lib = ctx.library
    if name:
        k = key(name)
        dest = find_folder(k, lib)
        if dest:
            return name, dest, "found"
        if k in ctx.aliases:
            b = ctx.aliases[k]
            dest = find_folder(key(b), lib)
            if not dest:
                ck = contain_match(b, ctx.lib_tok)
                dest = lib[ck] if ck else None
            if dest:
                return name, dest, "from aliases.txt"
    ck = contain_match(stem, ctx.lib_tok)
    if ck:
        return name, lib[ck], "found (folder name inside the file name)"
    ident = file_ident(stem)
    if not name and ident and ident.startswith("@") and key(ident[1:]) in ctx.aliases:   # "@Channel = Folder" in aliases.txt
        b = ctx.aliases[key(ident[1:])]
        dest = find_folder(key(b), lib)
        if dest:
            return name, dest, "from aliases.txt"
    dest = ctx.siblings.lookup(ident)
    if dest:
        return name, dest, "found (same kind of files already inside)"
    return name, None, ""


# ---------------- moving a file: duplicates and name clashes ----------------
def same_file(a, b):
    """Same size AND same content (big files: three 1 MB samples + size)."""
    try:
        sa, sb = Path(a).stat().st_size, Path(b).stat().st_size
        if sa != sb:
            return False
        if sa <= 64 * 1024 * 1024:
            return filecmp.cmp(str(a), str(b), shallow=False)
        with open(a, "rb") as fa, open(b, "rb") as fb:
            for pos in (0, sa // 2, max(0, sa - 1024 * 1024)):
                fa.seek(pos)
                fb.seek(pos)
                if fa.read(1024 * 1024) != fb.read(1024 * 1024):
                    return False
        return True
    except OSError:
        return False


def unique_path(path):
    path = Path(path)
    n = 2
    while True:
        cand = path.with_name(f"{path.stem} ({n}){path.suffix}")
        if not cand.exists():
            return cand
        n += 1


def _long_path(p):
    """Windows: a path of 260+ characters fails with 'WinError 3'. The \\\\?\\ form works."""
    sp = str(p)
    if os.name != "nt" or sp.startswith("\\\\?\\"):
        return sp
    a = os.path.abspath(sp)
    if len(a) < 240:
        return sp
    return "\\\\?\\UNC\\" + a[2:] if a.startswith("\\\\") else "\\\\?\\" + a


_orig_move = shutil.move


def _move(src, dst, *a, **k):
    return _orig_move(_long_path(src), _long_path(dst), *a, **k)


shutil.move = _move


def shorten_name(name, dest, limit=250):
    """A file name that fits Windows' path limit: release words (1080P WEB-DL Dubbed ...) are cut off first.
    -> the same name when it fits, a shorter one, or None when even that is not possible."""
    if os.name != "nt":
        return name
    p = Path(name)
    stem, ext = p.stem, p.suffix
    room = limit - len(os.path.abspath(str(dest))) - 1 - len(ext)
    if len(stem) <= room:
        return name
    q = QUALITY.search(stem)
    if q and q.start() >= 8:
        stem = stem[:q.start()].rstrip(" ._-[(")
    if len(stem) > room:
        stem = stem[:max(room, 0)].rstrip(" ._-[(")
    return (stem + ext) if len(stem) >= 12 else None


def place_file(f, dest, src, delete_dups=False):
    """Put a file in its folder. -> 'moved' | 'dup-moved' | 'dup-deleted' | 'renamed'.
    Same name + same content = a copy you already have: it goes to  _duplicates  (or is deleted).
    Same name + different size = a different file: it is kept with ' (2)' in the name."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    name = shorten_name(f.name, dest)
    if name is None:
        raise OSError(f"the path of '{f.name}' would be longer than Windows allows - make the folder name shorter")
    if name != f.name:
        print(f"   (file name shortened, the full path was longer than Windows allows: {f.name} -> {name})")
    target = dest / name
    if not os.path.exists(_long_path(target)):
        shutil.move(str(f), str(target))
        return "moved", target
    if same_file(f, target):
        if delete_dups:
            f.unlink()
            return "dup-deleted", target
        d = Path(src) / "_duplicates"
        d.mkdir(exist_ok=True)
        t = d / f.name
        if t.exists():
            t = unique_path(t)
        shutil.move(str(f), str(t))
        return "dup-moved", t
    t = unique_path(target)
    shutil.move(str(f), str(t))
    return "renamed", t


def report_places(results):
    """results: list of (status, path). Short summary after moving."""
    n = {}
    for s, _ in results:
        n[s] = n.get(s, 0) + 1
    print(f"\nDone. Moved: {n.get('moved', 0)}")
    if n.get("failed"):
        print(f"   {n['failed']} file(s) could NOT be moved (see FAILED above) - they stay where they are.")
    if n.get("dup-moved"):
        print(f"   Already in the folder with the SAME content: {n['dup-moved']} files -> moved to the "
              f"'_duplicates' folder (check it, then delete it).")
    if n.get("dup-deleted"):
        print(f"   Already in the folder with the SAME content: {n['dup-deleted']} files deleted.")
    if n.get("renamed"):
        print(f"   Same name but a DIFFERENT file (other size): {n['renamed']} files kept with ' (2)' in the name:")
        for s, p in results:
            if s == "renamed":
                print("      ", p.name)


# ---------------- internet: official name + year ----------------
def al_search(name, mtype):
    q = ("query($s:String,$t:MediaType){Page(perPage:8){media(search:$s,type:$t)"
         "{title{romaji english} synonyms startDate{year} seasonYear}}}")
    body = json.dumps({"query": q, "variables": {"s": name, "t": mtype}}).encode()
    req = Request("https://graphql.anilist.co", data=body,
                  headers={**UA, "Content-Type": "application/json"})
    data = json.load(OPENER.open(req, timeout=15))
    return [{"romaji": it["title"].get("romaji"), "english": it["title"].get("english"),
             "syn": it.get("synonyms") or [],
             "year": (it.get("startDate") or {}).get("year") or it.get("seasonYear")}
            for it in data["data"]["Page"]["media"]]


def kitsu_search(name, mtype):
    url = "https://kitsu.io/api/edge/%s?%s" % (
        "anime" if mtype == "ANIME" else "manga",
        urlencode({"filter[text]": name, "page[limit]": 8}))
    req = Request(url, headers={**UA, "Accept": "application/vnd.api+json"})
    data = json.load(OPENER.open(req, timeout=15))
    out = []
    for it in data.get("data", []):
        a, t = it["attributes"], it["attributes"].get("titles") or {}
        y = (a.get("startDate") or "")[:4]
        out.append({"romaji": t.get("en_jp") or a.get("canonicalTitle"), "english": t.get("en"),
                    "syn": a.get("abbreviatedTitles") or [], "year": int(y) if y.isdigit() else None})
    return out


def openlib_search(name):
    url = "https://openlibrary.org/search.json?limit=8&fields=title,first_publish_year&q=" + quote(name)
    data = json.load(OPENER.open(Request(url, headers=UA), timeout=15))
    return [{"romaji": d.get("title"), "english": None, "syn": [],
             "year": d.get("first_publish_year")} for d in data.get("docs", [])]


ORDINALS = {"first": "1st", "second": "2nd", "third": "3rd", "fourth": "4th", "fifth": "5th",
            "sixth": "6th", "seventh": "7th", "eighth": "8th", "ninth": "9th", "tenth": "10th"}
GUESS = {"title": "", "score": 0.0}


def skey(name):
    t = re.sub(r"[^\x00-\x7F]", " ", _fold(name).lower()).replace("'", "").replace("\u2019", "")
    toks = [ORDINALS.get(x, x) for x in re.findall(r"[a-z0-9]+", t.replace("&", " and ")) if x != "the"]
    return "".join(toks)


def best(name, items, src):
    want, top = skey(name), None
    for it in items:
        titles = [t for t in [it["romaji"], it["english"]] + it["syn"] if t]
        score, loose = 0.0, False
        for t in titles:
            k = skey(t)
            sc, lo = SequenceMatcher(None, want, k).ratio(), False
            if len(k) >= 6 and k != want and k in want:           # the FILE has extra words: "... San" may be another season
                sc, lo = min(sc, 0.78), True
            elif len(want) >= 12 and k.startswith(want):          # name cut short in the file
                sc = max(sc, 0.8)
            if sc > score + 1e-9 or (abs(sc - score) < 1e-9 and loose and not lo):
                score, loose = sc, lo
        it["_loose"] = loose
        if score > GUESS["score"]:
            GUESS["score"] = score
            GUESS["title"] = it["english"] or it["romaji"] or ""
        if score < MIN_SCORE:
            continue
        yr = it["year"] or 9999
        if top is None or score > top[0] + 1e-9 or (abs(score - top[0]) < 1e-9 and yr < (top[1]["year"] or 9999)):
            top = (score, it)
    if not top:
        return None
    score, it = top
    cands = [t for t in (it["english"], it["romaji"]) if t]   # use the one closest to the file's name
    title = max(cands, key=lambda t: SequenceMatcher(None, want, skey(t)).ratio())
    alts = [t for t in [it["romaji"], it["english"]] + it["syn"] if t and len(key(t)) >= 3]
    return {"title": title, "year": int(it["year"]) if it["year"] else None,
            "score": round(score, 2), "src": src, "alts": alts, "loose": bool(it.get("_loose"))}


def query_variants(name):
    """Different spellings to ask the internet: Murims -> Murim's, without numbers, first words."""
    words = name.split()
    apos = " ".join((w[:-1] + "'s") if len(w) >= 4 and w.lower().endswith("s") and not w.lower().endswith("ss")
                    else w for w in words)
    nonum = " ".join(w for w in words if not re.search(r"\d", w))
    out = [name, apos, nonum, " ".join(apos.split()[:3]) if len(words) > 3 else "",
           " ".join(words[:-1]) if len(words) >= 3 else ""]       # the last word may be cut: "... Tense"
    seen, res = set(), []
    for v in out:
        if v.strip() and v.lower() not in seen:
            seen.add(v.lower())
            res.append(v)
    return res


def lookup_series(name, kind, is_book_file):
    """-> (result or None, reached_internet)"""
    reached = False
    GUESS.update(title="", score=0.0)
    for mtype in (["ANIME", "MANGA"] if kind == "video" else ["MANGA", "ANIME"]):
        for q in query_variants(name):
            for fn, src in ((al_search, "AniList"), (kitsu_search, "Kitsu")):
                try:
                    items = fn(q, mtype)
                    time.sleep(0.8)
                    reached = True
                    res = best(name, items, src)
                    if res:
                        return res, True
                    break
                except Exception:
                    continue
    if is_book_file:
        try:
            res = best(name, openlib_search(name), "OpenLibrary")
            reached = True
            if res:
                return res, True
        except Exception:
            pass
    return None, reached


# ---------------- Telegram (optional fallback) ----------------
# Used when the websites do not know a series. It looks in the Telegram channels that the files
# came from (the @name in the file name) and reads the year from the posts.
# Setup once:  python anime_all.py telegram-setup
# Saved ONCE per Windows user, so a new version of this file or another folder never asks again.
APP_DIR = Path.home() / "anime_all_settings"
TG_CFG = APP_DIR / "telegram_config.json"
TG_SESSION = APP_DIR / "anime_tg"


def prepare_settings():
    """Create the settings folder; copy an older login that is still next to this file."""
    try:
        APP_DIR.mkdir(exist_ok=True)
        if not TG_CFG.exists():                              # never mix with a newer saved login
            for name in ("telegram_config.json", "anime_tg.session"):
                old = HERE / name
                if old.is_file() and not (APP_DIR / name).exists():
                    shutil.copy2(old, APP_DIR / name)
                    print(f"Saved {name} to {APP_DIR}")
    except OSError as e:
        print(f"Cannot prepare the settings folder: {e}")


USE_TG = True
_TG = {"client": None, "failed": False}
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")   # Persian / Arabic digits
# Your channels: always searched, FIRST, before any website.  Add new ones here.
DEFAULT_CHANNELS = [
    "AnimotionArt",
    "aniplus",
    "FilimokamAnim",
    "Anime0city1",
    "ArmyManhwa",
    "WebtoonFarsifoladi",
    "FilmSerial2026NamaGroup",
    "ArchiveKuraiScans",
    "farghehsayehroshen",
    "RegaMovie",
    "Manhwa_Center_1",
    "Anime_Center_1",
    "Animation_onyx",
    "EmperorAnime",
    "manskee",
    "AnimeLand_a",
    "mangaup", "KuraiScans", "ManhwaDimension", "myanimelist", "AnimeLand_7", "AnimeLand_5",
    "AnimeCinema17", "soullandsh27", "Filiimokam", "KoreanGemdrama",
]


def _norm_channel_list(items):
    """Strip whitespace/@, drop bots and empty entries, keep order, dedupe case-insensitively."""
    out = {}
    for h in items:
        h = str(h).strip().lstrip("@")
        if h and not h.lower().endswith("bot"):
            out.setdefault(h.lower(), h)
    return list(out.values())


def configured_channels():
    """Live channel list from telegram_config.json.
    DEFAULT_CHANNELS is ONLY the initial seed when telegram_config.json or its 'channels' key is missing."""
    try:
        if TG_CFG.exists():
            cfg = json.loads(TG_CFG.read_text(encoding="utf-8"))
            if isinstance(cfg, dict) and "channels" in cfg and isinstance(cfg["channels"], list):
                return _norm_channel_list(cfg["channels"])
    except Exception:
        pass
    return _norm_channel_list(DEFAULT_CHANNELS)


def all_channels(handles=(), extra=None):
    """@names found in the files + live channels from telegram_config.json (no repeats).
    Falls back to DEFAULT_CHANNELS only when 'channels' is not defined in telegram_config.json."""
    live = configured_channels() if extra is None else extra
    return _norm_channel_list(list(handles) + list(live))


_YEAR_WORDS = re.compile(r"year|releas|aired|premiere|date|سال|انتشار|پخش", re.I)


def _tg_kwargs(cfg):
    pr = cfg.get("proxy")
    if not pr:
        return {}
    if isinstance(pr, (list, tuple)):                       # ["socks5", "127.0.0.1", 1080]
        return {"proxy": (pr[0], pr[1], int(pr[2]))}
    return {"proxy": (pr.get("type", "socks5"), pr["host"], int(pr["port"]))}


def tg_client():
    if _TG["failed"] or not TG_CFG.exists():
        return None
    if _TG["client"]:
        return _TG["client"]
    try:
        from telethon.sync import TelegramClient
        cfg = json.loads(TG_CFG.read_text(encoding="utf-8"))
        c = TelegramClient(str(TG_SESSION), int(cfg["api_id"]), cfg["api_hash"], **_tg_kwargs(cfg))
        c.connect()
        if not c.is_user_authorized():
            print("   Telegram: not logged in yet. Run once:  python anime_all.py telegram-setup")
            _TG["failed"] = True
            return None
        _TG["client"] = c
        return c
    except ImportError:
        print("   Telegram: the 'telethon' package is missing. Run:  pip install telethon")
    except Exception as e:
        print(f"   Telegram: cannot connect ({type(e).__name__}). Check VPN/proxy in telegram_config.json")
    _TG["failed"] = True
    return None


def telegram_lookup(name, handles):
    """Search the channels for the series name; read the year from captions. -> result or None"""
    c = tg_client()
    if c is None:
        return None
    channels = all_channels(handles)
    want, years, dates, hits = skey(name), {}, [], 0
    this_year = time.localtime().tm_year
    for h in channels:
        try:
            for m in c.iter_messages(_tg_target(h), search=name, limit=25):
                fname = getattr(getattr(m, "file", None), "name", "") or ""
                text = ((m.message or "") + " " + fname).translate(_DIGITS)
                if want not in skey(text):
                    continue
                hits += 1
                if getattr(m, "date", None):
                    dates.append(m.date.year)
                for ym in YEAR.finditer(text):
                    y = int(ym.group(0))
                    if y <= this_year + 1:
                        near = text[max(0, ym.start() - 25):ym.start()]
                        years[y] = years.get(y, 0) + (3 if _YEAR_WORDS.search(near) else 1)
            time.sleep(1.5)
        except Exception as e:
            print(f"   Telegram: channel @{h} skipped ({type(e).__name__})")
    if not hits:
        return None
    if years:
        year, src = sorted(years.items(), key=lambda kv: (-kv[1], kv[0]))[0][0], "Telegram"
    elif dates:
        year, src = min(dates), "Telegram (upload date, approximate)"
    else:
        return None
    return {"title": name, "year": year, "score": 0.8, "src": src, "alts": []}


def _tg_target(h):
    """A channel from the config: username (with or without @) or a numeric id."""
    t = str(h).strip()
    return int(t) if re.fullmatch(r"-?\d+", t) else t.lstrip("@")


def _parse_choice(text, n):
    """'1,3,5-8'  ->  {1,3,5,6,7,8}   ('all' = every number)"""
    text = text.strip().lower()
    if text in ("all", "a"):
        return set(range(1, n + 1))
    out = set()
    for part in re.split(r"[,\s]+", text):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            out.update(i for i in range(min(a, b), max(a, b) + 1) if 1 <= i <= n)
    return out


def tg_channels():
    """Show the channels you joined, let you pick numbers, save them in telegram_config.json."""
    if not TG_CFG.exists():
        print("Run first:   python anime_all.py telegram-setup")
        return
    c = tg_client()
    if c is None:
        return
    rows = []
    for d in c.iter_dialogs():
        if getattr(d, "is_channel", False):                   # channels and big groups (not people / bots)
            rows.append((d.title or "", getattr(d.entity, "username", None), d.id))
    if not rows:
        print("No channels found in your Telegram account.")
        return
    cfg = json.loads(TG_CFG.read_text(encoding="utf-8"))
    saved = {str(x).lstrip("@").lower() for x in cfg.get("channels", [])}
    print(f"\nYour channels ({len(rows)}).  * = already saved.  Persian titles may look like ??? in this window,\n"
          "use the @username to recognise them.\n")
    for i, (title, user, cid) in enumerate(rows, 1):
        mark = "*" if (user or str(cid)).lower() in saved else " "
        print(f"{mark}{i:3}) {('@' + user) if user else '(no username, id ' + str(cid) + ')':32} {title[:40]}")
    print("\nWrite the numbers to search, like  1,4,7-12   (or  all ).  Enter = keep the saved list.")
    print("Tip: 8-12 channels is best; every channel makes the search slower.")
    pick = _parse_choice(input("numbers: "), len(rows))
    if not pick:
        print("Nothing changed.")
        return
    chosen = [rows[i - 1][1] or str(rows[i - 1][2]) for i in sorted(pick)]
    cfg["channels"] = chosen
    cfg["max_channels"] = max(8, len(chosen))
    TG_CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(chosen)} channels in {TG_CFG.name}.")


def tg_channels_from_file(path):
    """Read t.me links / @names (one per line) from a text file and add them to the channels to search."""
    p = Path(path)
    if not p.is_file():
        print(f"File not found: {path}")
        return
    if not TG_CFG.exists():
        print("Run first:   python anime_all.py telegram-setup")
        return
    names, skipped = [], 0
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip().translate(_DIGITS)
        if not s or s.startswith("#"):
            continue
        m = re.search(r"(?:t\.me/(?:s/)?|^@)([A-Za-z][A-Za-z0-9_]{3,31})", s)
        if m and not m.group(1).lower().endswith("bot"):
            names.append(m.group(1))
        elif re.fullmatch(r"-?\d{6,20}", s):
            names.append(s)
        elif re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", s) and not s.lower().endswith("bot"):
            names.append(s)
        else:
            skipped += 1
    cfg = json.loads(TG_CFG.read_text(encoding="utf-8"))
    base = cfg["channels"] if isinstance(cfg.get("channels"), list) else DEFAULT_CHANNELS
    merged = _norm_channel_list(list(base) + names)
    cfg["channels"] = merged
    cfg["max_channels"] = max(8, len(merged))
    TG_CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Found {len(names)} channels in the file ({skipped} lines skipped: bots or no link).")
    print(f"Now {len(merged)} channels are saved in {TG_CFG.name}:")
    for n in merged:
        print("   @" + n)


def tg_setup():
    try:
        from telethon.sync import TelegramClient
    except ImportError:
        print("First run:   pip install telethon\nthen run this command again.")
        return
    print("1) Open https://my.telegram.org  ->  log in  ->  'API development tools'  ->  create an app (any name).")
    print("2) Copy api_id and api_hash here. They stay on THIS computer only - never send them to anyone.\n")
    api_id = input("api_id: ").strip()
    api_hash = input("api_hash: ").strip()
    chans = input("Channels to search, comma separated, e.g. AniPlus,KuraiScans (Enter = only the @names in file names): ")
    prx = input("Proxy for Telegram as host:port (socks5), Enter = none: ").strip()
    cfg = {"api_id": int(api_id), "api_hash": api_hash,
           "channels": [x.strip().lstrip("@") for x in chans.split(",") if x.strip()]}
    if prx and ":" in prx:
        host, port = prx.rsplit(":", 1)
        cfg["proxy"] = {"type": "socks5", "host": host, "port": int(port)}
    TG_CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    c = TelegramClient(str(TG_SESSION), cfg["api_id"], cfg["api_hash"], **_tg_kwargs(cfg))
    c.start()          # asks for your phone number, the code Telegram sends you, and the 2-step password
    me = c.get_me()
    print(f"\nLogged in as: {getattr(me, 'first_name', '')}. Done - Telegram will now be used automatically")
    print("when the websites do not know a series. Keep the file anime_tg.session private.")
    c.disconnect()


def site_lookup(name, kind):
    """First result of the configured sources (one with a year wins)."""
    first = None
    for _, fn in build_sources(kind):
        try:
            r = fn(name)
        except Exception:
            continue
        if r and r.get("year"):
            return r
        first = first or r
    return first


def find_info(name, handles, kind, is_book_file):
    """Telegram FIRST, then the websites (they add other-language names and fill what Telegram lacks).
    -> (result or None, reached)"""
    tg = None
    if USE_TG and TG_CFG.exists() and kind == "video":
        post = primary_post(tg_client(), name)
        if post and post["year"]:
            title = english_title(post["text"], key(name)) or name
            return {"title": title, "year": post["year"], "score": 1.0, "src": PRIMARY_CHANNEL, "alts": []}, True
    if USE_TG and TG_CFG.exists():
        print("   asking Telegram ...")
        tg = telegram_lookup(name, handles)
    web = site_lookup(name, kind)
    reached = web is not None
    if web is None:
        web, reached = lookup_series(name, kind, is_book_file)
    if tg is None:
        return web, reached
    if web:
        approx = "approximate" in tg["src"]                  # only an upload date: the website year is better
        tg = {**tg, "year": web["year"] if approx and web["year"] else tg["year"] or web["year"],
              "alts": [web["title"]] + web.get("alts", [])}
    return tg, True


# ---------------- main job ----------------
def file_handles(files):
    """Channel @names in file names. "_" often separates the title: @AniPlus_Name_Ep1 -> AniPlus"""
    out = set()
    for f in files:
        for full in re.findall(r"@([A-Za-z][A-Za-z0-9_]{3,})", f.name):
            known = [c for c in DEFAULT_CHANNELS
                     if full.lower() == c.lower() or full.lower().startswith(c.lower() + "_")]
            h = max(known, key=len) if known else full.split("_")[0]
            if len(h) >= 4:
                out.add(h)
    return sorted(out)

def load_aliases(folder):
    """aliases.txt lines:   name in the file = name of the folder   (# = comment)"""
    out = {}
    for f in (APP_DIR / "aliases.txt", Path(folder) / "aliases.txt"):    # for all folders, then this folder
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                a, b = line.split("=", 1)
                if key(a) and key(b):
                    out[key(a)] = b.strip()
    return out


BUSY = set()          # files that are still downloading: every job leaves them alone


def check_downloads(src, wait=6):
    """Which files are finished and which are still downloading / being written?
    Still downloading = unfinished extension (.part ...), size 0, size or time changes during
    the wait, or another program (Telegram, browser) is holding the file open."""
    src = Path(src)
    files = [f for f in sorted(src.iterdir()) if f.is_file() and f.suffix.lower() in WANTED | INCOMPLETE]

    def snap(f):
        try:
            st = f.stat()
            return st.st_size, st.st_mtime
        except OSError:
            return None
    before = {f: snap(f) for f in files}
    print(f"Checking {len(files)} files: are they finished downloading? (waiting {wait} seconds) ...")
    time.sleep(wait)
    BUSY.clear()
    for f in files:
        why = None
        now = snap(f)
        if f.suffix.lower() in INCOMPLETE:
            why = "unfinished file type"
        elif now is None:
            why = "cannot be read"
        elif now[0] == 0:
            why = "size 0"
        elif now != before[f]:
            why = f"still growing ({before[f][0] if before[f] else 0:,} -> {now[0]:,} bytes)"
        else:
            try:
                with open(f, "ab"):                          # Windows: fails if a program still holds it
                    pass
            except PermissionError:
                why = "in use by another program"
            except OSError:
                pass
        if why:
            BUSY.add(f)
            print(f"   WAIT   {f.name}   ({why})")
    print(f"   finished: {len(files) - len(BUSY)} | still downloading, skipped: {len(BUSY)}\n")


def move_run(src, lib, go, create, online, keep_name, create_new=True, delete_dups=False):
    src, lib = Path(src), Path(lib)
    ctx = make_ctx(lib, src)
    library, lib_tok, aliases = ctx.library, ctx.lib_tok, ctx.aliases
    cache_file = src / "series_cache.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    print(f"Files folder   : {src}\nLibrary folder : {lib}  ({len(library.folders())} series folders)\n")

    groups, no_ep = {}, []
    for p in sorted(src.iterdir()):
        if not p.is_file() or p.suffix.lower() not in WANTED or p in BUSY:
            continue
        name, dest0, how0 = locate_file(p, ctx)
        if how0 == "ambiguous":
            print(f"   left alone: {p.name}   (several folders with this name and different years - "
                  f"put the year in the file name)")
            continue
        if dest0 is not None and how0 != "found":
            name = dest0.name                                # found through aliases / folder name / same files inside
        if not name and online:                              # no number: treat file name as the title
            name = tidy(p.stem)
        if not name or len(key(name)) < 2:
            no_ep.append(p.name)
            continue
        g0 = groups.setdefault(key(name), {"name": name, "files": [], "dest": None, "how": ""})
        g0["files"].append(p)
        if dest0 is not None and g0["dest"] is None:
            g0["dest"], g0["how"] = dest0, how0

    moves, unmatched, offline = [], [], False
    try:
        for k, g in groups.items():
            dest, tag = g.get("dest"), g.get("how") or "found"
            if dest is None:
                dest = find_folder(k, library)
                if dest is not None and any(year_clash(f, dest) for f in g["files"]):
                    dest = None
            if dest is None and k in aliases:                       # your own pairs from aliases.txt
                b = aliases[k]
                dest, tag = find_folder(key(b), library), "from aliases.txt"
                if dest is None:
                    ck = contain_match(b, lib_tok)
                    dest = library[ck] if ck else None
            if dest is None and online and k in cache and (create_new or Path(cache[k]["path"]).is_dir()):
                dest, tag = Path(cache[k]["path"]), "from earlier search"
            if dest is None and online and not offline:
                exts = {f.suffix.lower() for f in g["files"]}
                kind = "video" if exts & (VIDEO | SUBS) else "book"
                print(f"Searching online: {g['name']} ...")
                handles = file_handles(g["files"])
                res, reached = find_info(g["name"], handles, kind, bool(exts & {".pdf", ".epub"}))
                if not reached:
                    offline = True
                    print("   cannot reach the internet sources - search skipped "
                          "(try --noproxy or a VPN)")
                elif res:
                    title = g["name"] if keep_name else res["title"]
                    existing = None
                    for t in [title, res["title"]] + res.get("alts", []):
                        existing = find_folder(key(t), library)
                        if not existing:
                            ck = contain_match(t, lib_tok)
                            existing = library[ck] if ck else None
                        if existing:
                            break
                    if existing:
                        dest, tag = existing, f"found as '{existing.name}' via {res['src']}"
                    elif create_new:
                        year_txt = f" [{res['year']}]" if res.get("year") else ""
                        dest = lib / f"{safe(title)}{year_txt}"
                        tag = f"NEW folder, {res['src']} {res.get('score', '')}" + ("" if year_txt else ", year unknown")
                    if dest is not None:
                        library[k] = dest
                        cache[k] = {"path": str(dest), "title": res["title"], "year": res["year"]}
                else:
                    near = f" (closest was '{GUESS['title']}', similarity {GUESS['score']:.2f})" if GUESS["title"] else ""
                    print("   not found online" + near)
            if dest is None and create:
                dest, tag = lib / safe(g["name"]), "NEW plain folder"
            if dest is None:
                unmatched.append((g["name"], len(g["files"])))
                continue
            season_names = sorted({f"Season {n}" for n in (season_number(x.stem) for x in g["files"]) if n is not None})
            where = dest.name + (" / " + ", ".join(season_names) if season_names else "")
            print(f"{g['name']}  ->  {where}   ({len(g['files'])} files, {tag})")
            moves += [(f, dest) for f in g["files"]]
    finally:
        if online:
            cache_file.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")

    print(f"\nWill move: {len(moves)} files | Left alone (no folder): {len(unmatched)} "
          f"| No name / no number: {len(no_ep)}")
    for n, c in unmatched[:30]:
        print(f"   no folder for: {n} ({c} files)   " +
              ("(not found online - use --create to make a plain folder)" if online
               else "(use --online or --create)"))
    for n in no_ep[:10]:
        print(f"   no series name or no number: {n}   (auto asks Telegram / you; or write  @channel = folder  in aliases.txt)")
    if not go:
        print("\nPREVIEW ONLY. Nothing moved. Add --go to move.")
        return
    results = []
    for f, dest in moves:
        try:
            results.append(place_file(f, season_destination(dest, f), src, delete_dups))
        except OSError as e:                                 # one file that cannot be moved never stops the others
            print(f"   FAILED  {f.name}: {why(e)} {e}")
            results.append(("failed", f))
    report_places(results)


# =====================================================================
#  JOB 5: COVER pictures for series folders that have no picture inside
# =====================================================================
IMAGES = {".jpg", ".jpeg", ".png", ".webp"}
TG_CONFIG = TG_CFG


def search_name(folder_name):
    if "&" in folder_name:     # (no '&': clean_folder_name's raw-release repair calls search_name, so do not call it back)
        try:
            folder_name = clean_folder_name(folder_name) or folder_name   # a wrong '&...' part ('&6.5', a channel name) is not searched
        except NameError:
            pass
    if re.search(r"[\u0600-\u06FF]", folder_name):            # "English&Persian [year]": only the first name
        folder_name = next((x for x in re.split(r"(?<! )&(?! )", folder_name) if re.search(r"[A-Za-z0-9]", x)),
                           folder_name)
    if QUALITY.search(folder_name) or "@" in folder_name or folder_name.count("_") >= 2:
        # a raw release name ('Handbok_For_Superhjaltar_2025_1080p_WEB_DL_Farsi_Dubbed@Filiimokam',
        # 'DAVID.2025.720p.WEB-DL.x264...'): the title is what stands before the release words
        s = re.sub(r"@\w+", " ", folder_name).replace("_", " ")
        if s.count(".") >= 2:
            s = s.replace(".", " ")
        q = QUALITY.search(s)
        if q:
            s = s[:q.start()]
        words = []
        for w in s.split():
            if re.sub(r"[^a-z0-9]", "", w.lower()) in ("farsi", "persian", "dubbed", "subbed", "hardsub", "softsub"):
                break
            words.append(w)
        folder_name = " ".join(words)
    t = re.sub(r"[\[\(][^\]\)]*[\]\)]", " ", folder_name)
    t = re.sub(r"[^\x00-\x7F]", " ", t)
    t = YEAR.sub(" ", t)
    return re.sub(r"\s+[!?]+$", "", re.sub(r"\s+", " ", t).strip(" -_.&|"))


def folders_without_cover(lib):
    out = []
    for path in scan_library(lib).folders():
        try:
            if not any(f.suffix.lower() in IMAGES for f in path.iterdir() if f.is_file()):
                out.append(path)
        except OSError:
            pass
    return sorted(out, key=lambda x: x.name.lower())


def al_cover(name, mtype):
    q = ("query($s:String,$t:MediaType){Page(perPage:5){media(search:$s,type:$t)"
         "{title{romaji english} synonyms coverImage{extraLarge large}}}}")
    body = json.dumps({"query": q, "variables": {"s": name, "t": mtype}}).encode()
    req = Request("https://graphql.anilist.co", data=body,
                  headers={**UA, "Content-Type": "application/json"})
    data = json.load(OPENER.open(req, timeout=15))
    out = []
    for it in data["data"]["Page"]["media"]:
        c = it.get("coverImage") or {}
        out.append({"titles": [it["title"].get("romaji"), it["title"].get("english")] + (it.get("synonyms") or []),
                    "url": c.get("extraLarge") or c.get("large")})
    return out


def curl_get(url, timeout):
    """Windows has curl.exe built in. It connects differently (Windows certificates, socks proxy of Telegram)."""
    exe = shutil.which("curl")
    if not exe or not url.startswith(("http://", "https://")):
        return None
    ways = [["--noproxy", "*"], []]                              # direct, then the system settings
    try:
        cfg = json.loads(TG_CFG.read_text(encoding="utf-8")).get("proxy")
        if cfg:
            kw = _tg_kwargs({"proxy": cfg})["proxy"]
            ways.append(["--proxy", f"socks5h://{kw[1]}:{kw[2]}"])
    except (OSError, ValueError, KeyError, AttributeError):
        pass
    for way in ways:
        try:
            r = subprocess.run([exe, "-sS", "-L", "--fail", "--max-time", str(int(timeout)), "-A",
                                BROWSER_UA["User-Agent"], *way, "--", url], capture_output=True, timeout=timeout + 5)
        except (OSError, subprocess.SubprocessError):
            continue
        if r.returncode == 0 and r.stdout:
            return r.stdout
        site_note(f"curl: {r.stderr.decode('utf-8', 'replace').strip()[:120]}")
    return None


def why(e):
    """Error name + the real reason ("URLError" alone says nothing)."""
    return f"{type(e).__name__} {getattr(e, 'code', '') or getattr(e, 'reason', '') or ''}".strip()


def open_url(req, timeout):
    """Read a page or picture."""
    iranian = False
    try:
        return OPENER.open(req, timeout=timeout).read()
    except HTTPError as e:
        if e.code != 403 or not iranian:
            raise
        first = e
    except (URLError, OSError) as e:
        if not iranian:
            raise
        first = e
    try:
        return build_opener(ProxyHandler({})).open(req, timeout=timeout).read()
    except (URLError, OSError):
        data = curl_get(req.full_url, timeout)
        if data is None:
            raise first
        return data


def image_size(data):
    """(width, height) of a JPEG / PNG / GIF / WEBP picture, or None."""
    n = lambda b: int.from_bytes(b, "big")
    le = lambda b: int.from_bytes(b, "little")
    if data.startswith(b"\x89PNG"):
        return n(data[16:20]), n(data[20:24])
    if data.startswith(b"GIF8"):
        return le(data[6:8]), le(data[8:10])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return le(data[24:27]) + 1, le(data[27:30]) + 1
        if kind == b"VP8 ":
            return le(data[26:28]) & 0x3FFF, le(data[28:30]) & 0x3FFF
        if kind == b"VP8L":
            v = le(data[21:25])
            return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    if data.startswith(b"\xff\xd8"):
        i = 2
        while i + 9 < len(data) and data[i] == 0xFF:
            mark = data[i + 1]
            if mark == 0xFF:
                i += 1
                continue
            if 0xC0 <= mark <= 0xCF and mark not in (0xC4, 0xC8, 0xCC):
                return n(data[i + 7:i + 9]), n(data[i + 5:i + 7])
            i += 2 + n(data[i + 2:i + 4])
    return None


def is_poster(data):
    """A cover is a VERTICAL poster, not a wide scene from the film. Unknown size = accepted."""
    size = image_size(data)
    return not size or size[1] >= size[0] * 1.15


def poster_score(data):
    """How much a picture looks like the MAIN poster of the work (higher = better),
    or -1 when it must not be used as the cover: a wide scene, a tiny picture, or a
    logo / blank picture (a site or channel logo on a mostly white background with
    almost no colours - the 'ARFILM' and 'he.ir' pictures). The main poster wins
    over every other picture of the same post / album / page."""
    size = image_size(data)
    if not size:
        return 1.0                                          # unknown size: neither trusted nor rejected
    w, h = size
    if h < w * 1.15 or w < 120 or h < 180:
        return -1.0
    score = 10.0 - abs(h / w - 1.5) * 4.0 + min(w, 1000) / 500.0
    try:
        from io import BytesIO
        from PIL import Image
    except Exception:
        return score                                        # no Pillow: size + poster shape only
    try:
        img = Image.open(BytesIO(data)).convert("RGB")
        img.thumbnail((72, 108))
        pixels = list(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata())
    except Exception:
        return -1.0                                         # a broken picture is not a cover
    if not pixels:
        return -1.0
    white = sum(1 for r, g, b in pixels if r > 240 and g > 240 and b > 240) / len(pixels)
    colors = len({(r // 32, g // 32, b // 32) for r, g, b in pixels})
    if (white > 0.60 and colors < 40) or colors < 12:
        return -1.0                                         # a logo / blank picture, not the poster
    return score + min(colors, 120) / 30.0 - white * 3.0


def wide_cover(folder):
    """True when cover.jpg of the folder is not the main poster (wide, a logo, too
    small or broken), so it should be replaced."""
    try:
        return poster_score((Path(folder) / "cover.jpg").read_bytes()) < 0
    except OSError:
        return False


def tg_save_poster(client, msg, folder):
    """Save the MAIN poster of a post as cover.jpg. An album is looked through and
    the best poster wins (not the first picture: albums often start with a logo
    or a screenshot, the poster comes after it)."""
    posts = [msg]
    if getattr(msg, "grouped_id", None):
        try:
            near = client.get_messages(msg.peer_id, ids=list(range(max(1, msg.id - 9), msg.id + 10)))
            posts += [m for m in near if m and m.id != msg.id and getattr(m, "grouped_id", None) == msg.grouped_id]
        except Exception:
            pass
    best = None
    for m in posts:
        if not getattr(m, "photo", None):
            continue                                        # album videos / files are not posters
        try:
            data = client.download_media(m, file=bytes)
        except Exception as e:
            print(f"   picture from Telegram failed ({type(e).__name__})")
            continue
        if data:
            score = poster_score(data)
            if score >= 0 and (best is None or score > best[0]):
                best = (score, data)
    if best is None:
        return False
    try:
        save_picture(best[1], Path(folder) / "cover.jpg")
        return True
    except ValueError:
        return False


def save_picture(data, path):
    if len(data) < 2000:
        raise ValueError("too small to be a picture")
    if not data.startswith((b"\xff\xd8", b"\x89PNG", b"RIFF", b"GIF8")):
        raise ValueError("not a picture")
    if poster_score(data) < 0:
        raise ValueError("not the main poster (wide, a logo, or too small)")
    Path(path).write_bytes(data)


def download_file(url, path):
    save_picture(open_url(Request(url, headers=BROWSER_UA), 30), path)


def site_cover(name, folder):
    """Picture from AniList. True = saved, False = not found, None = internet not reachable."""
    for mtype in ("ANIME", "MANGA"):
        for q in query_variants(name)[:2]:
            try:
                items = al_cover(q, mtype)
                time.sleep(0.8)
            except Exception:
                return None
            for it in items:
                score = max((SequenceMatcher(None, skey(name), skey(t)).ratio() for t in it["titles"] if t), default=0)
                if score < MIN_SCORE and len(skey(name)) >= 6 and \
                        any(tokstr(name, True) in tokstr(t) for t in it["titles"] if t):
                    score = MIN_SCORE            # "Frieren" is a whole word inside "Sousou no Frieren"
                if score >= MIN_SCORE and it["url"]:
                    try:
                        download_file(it["url"], Path(folder) / "cover.jpg")
                        return True
                    except Exception:
                        pass
    return False


def tg_close():
    """Close the search connection, so a second one does not lock the session file."""
    if _TG["client"]:
        _TG["client"].disconnect()
        _TG["client"] = None


def tg_client_for_covers():
    """Connect to Telegram for pictures (asks for the phone number + code the first time)."""
    tg_close()
    try:
        from telethon.sync import TelegramClient
    except ImportError:
        print("\nTelegram needs one extra program. Close this window and type in cmd:\n"
              "     pip install telethon\nthen run this command again.")
        return None, []
    cfg = json.loads(TG_CONFIG.read_text(encoding="utf-8")) if TG_CONFIG.exists() else {}
    if not cfg.get("api_id") or not cfg.get("api_hash"):
        print("\nOne-time setup. Get your free api_id and api_hash from https://my.telegram.org\n"
              "(log in with your phone, open 'API development tools', create an app).")
        cfg["api_id"] = input("api_id   : ").strip()
        cfg["api_hash"] = input("api_hash : ").strip()
    if not str(cfg["api_id"]).isdigit() or not cfg["api_hash"]:
        print("No valid api_id / api_hash - Telegram skipped.")
        return None, []
    TG_CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    client = TelegramClient(str(TG_SESSION), int(cfg["api_id"]), cfg["api_hash"], **_tg_kwargs(cfg))
    client.start()                                              # first time: phone number, code, (password)
    refresh_site_addresses(client)
    return client, all_channels()


PRIMARY_CHANNEL = "AnimotionArt"        # name + picture of ANIMATION come from this channel first


def primary_channel_enabled():
    """True when PRIMARY_CHANNEL is present in the live configured channel list."""
    return PRIMARY_CHANNEL.lower() in {c.lower() for c in configured_channels()}


def primary_post(client, name):
    """The AnimotionArt post about an animation, or None (skipped if user removed/disabled it)."""
    if client is None or not primary_channel_enabled():
        return None
    return tg_post_info(client, [PRIMARY_CHANNEL], name, "video")


def primary_picture(client, name, folder):
    """A vertical poster from any AnimotionArt post about the animation (skipped if removed/disabled)."""
    if client is None or not primary_channel_enabled() or len(tokstr(name, True).strip()) < 4:
        return False
    from telethon.tl.types import InputMessagesFilterPhotos
    seen = set()
    for q in query_variants(name):
        try:
            posts = list(client.iter_messages(_tg_target(PRIMARY_CHANNEL), search=q,
                                              filter=InputMessagesFilterPhotos, limit=15))
        except Exception as e:
            print(f"   cannot search {PRIMARY_CHANNEL}: {type(e).__name__}")
            return False
        for m in posts:
            if m.id in seen or not post_is_about((m.message or "").translate(_DIGITS), name):
                continue
            seen.add(m.id)
            if tg_save_poster(client, m, folder):
                return True
        time.sleep(1.2)
    return False


def tg_cover(client, channels, name, folder):
    """Search the channels for a PHOTO post whose caption has the series name; save it as cover.jpg."""
    from telethon.tl.types import InputMessagesFilterPhotos
    from telethon.errors import FloodWaitError
    toks = tokstr(name, True).split()
    head = " ".join(toks[:3])
    if len(head) < 4:
        return None
    for q in query_variants(name) + [" ".join(name.split()[:4])]:
        for ch in channels:
            try:
                for msg in client.iter_messages(_tg_target(ch), search=q, filter=InputMessagesFilterPhotos, limit=10):
                    if post_is_about((msg.message or "").translate(_DIGITS), name):
                        if tg_save_poster(client, msg, folder):
                            return ch
            except FloodWaitError as e:
                print(f"   Telegram asks to wait {e.seconds}s ...")
                time.sleep(e.seconds + 1)
            except Exception as e:
                print(f"   cannot search {ch}: {type(e).__name__}")
            time.sleep(1.5)
    return None


def configured_site_cover(name, folder, kind="video"):
    """Poster from the configured sites. For the PICTURE, TMDB's official poster
    comes first; a site page picture (og:image) is used only when no official
    poster was found, and never when it is a logo / screenshot (save_picture
    rejects those, so the next source is tried)."""
    sources = build_sources(kind)
    sources.sort(key=lambda lf: 0 if lf[0] == "TMDB" else 1)
    for label, fn in sources:
        try:
            result = fn(name)
        except Exception:
            continue
        if not result or not result.get("cover_url"):
            continue
        try:
            download_file(result["cover_url"], Path(folder) / "cover.jpg")
            return label
        except Exception:
            continue
    return None


def wikipedia_cover(name, folder):
    """The poster of the English Wikipedia article of a film / series with exactly this title."""
    q = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{name} animated", "gsrlimit": 8,
         "prop": "pageimages|description", "piprop": "original", "pilicense": "any"}
    try:
        data = json.loads(http_text("https://en.wikipedia.org/w/api.php?" + urlencode(q), UA))
        pages = sorted(data["query"]["pages"].values(), key=lambda p: p.get("index", 99))
    except Exception:
        return False
    year = last_year(Path(folder).name)
    for p in pages:
        title = re.sub(r"\s*\([^)]*\)\s*$", "", p.get("title", ""))
        about = p.get("description", "")
        url = (p.get("original") or {}).get("source")
        if not url or not re.search(r"(?i)film|series|anime|animat", about):
            continue
        said = YEAR.search(about)
        if year and said and abs(int(said.group(1)) - year) > 1:
            continue
        if key(title) != key(name):
            # The same film under its English title ('Handbook for Superheroes' for the
            # Swedish 'Handbok For Superhjaltar'): accept a close title only when the
            # year in the description matches the folder year exactly.
            close = SequenceMatcher(None, key(name), key(title)).ratio() >= 0.75
            if not (close and year and said and int(said.group(1)) == year):
                continue
        try:
            download_file(url, Path(folder) / "cover.jpg")
            return True
        except Exception:
            continue
    return False


def imdb_cover(name, folder):
    """The main poster from IMDb (its search suggestion list, no key needed).
    IMDb knows a film under its English title too, so a Swedish folder name
    ('Handbok For Superhjaltar') still finds the poster of 'Handbook for Superheroes'."""
    q = (name or "").strip()
    if len(q) < 3:
        return False
    year = last_year(Path(folder).name)
    url = f"https://v3.sg.media-imdb.com/suggestion/{q[0].lower()}/{quote(q)}.json"
    try:
        data = json.loads(http_text(url, BROWSER_UA))
    except Exception:
        return False
    need = set(sig_tokens(name))
    for it in data.get("d") or []:
        title = it.get("l") or ""
        img = (it.get("i") or {}).get("imageUrl")
        if not img or not str(it.get("id", "")).startswith("tt"):
            continue
        y = it.get("y")
        if year and y and abs(int(y) - year) > 1:
            continue
        exact = key(title) == key(name)
        close = SequenceMatcher(None, key(name), key(title)).ratio() >= 0.75 and bool(year and y and int(y) == year)
        if not (exact or close or covers(need, title)):
            continue
        img = re.sub(r"(_V1_)[^/]*(\.jpg)$", r"\1\2", img)     # the full-size poster, not the small thumbnail
        try:
            download_file(img, Path(folder) / "cover.jpg")
            return True
        except Exception:
            continue
    return False


def cmd_covers(lib, go, telegram_only=False, site_only=False, refresh=False):
    """Pictures for the folders that have no main poster (refresh=True: replace the existing ones too).
    The main poster first: TMDB / Wikipedia / AniList official posters -> AnimotionArt -> other Telegram channels.
    A logo, a screenshot or a wide picture is never accepted as the cover."""
    all_folders = scan_library(lib).folders()
    todo = (sorted(all_folders, key=lambda x: x.name.lower())
            if refresh else sorted(set(folders_without_cover(lib))
                                  | {f for f in all_folders if wide_cover(f) or not (f / "cover.jpg").exists()},
                                  key=lambda x: x.name.lower()))
    todo = [f for f in todo if not fixed_cover_for(search_name(f.name))]   # Hexed: the user's own poster stays
    print(f"{len(todo)} series folders {'will be refreshed' if refresh else 'have no main poster (cover.jpg)'}.\n")
    for p in todo[:60]:
        print("   ", p.name)
    if len(todo) > 60:
        print(f"    ... and {len(todo) - 60} more")
    if not go:
        print("\nPREVIEW ONLY. Nothing downloaded. Add --go to download the pictures.")
        return
    install_fixed_covers(lib)
    client, channels, found = None, [], 0
    use_tg = USE_TG and not site_only
    try:
        for p in todo:
            name = search_name(p.name)
            if len(name) < 3 or fixed_cover_for(name):
                continue
            if use_tg and client is None:
                client, channels = tg_client_for_covers()
                use_tg = client is not None
            kind = "book" if folder_profile(p)["kind"] == "book" else "video"
            source = None
            # The MAIN poster first: TMDB / Wikipedia / AniList official posters,
            # then the AnimotionArt poster post, then the other channels.
            if not telegram_only:
                source = configured_site_cover(name, p, kind)
                if not source and kind == "video" and wikipedia_cover(name, p):
                    source = "Wikipedia (official poster)"
                if not source and site_cover(name, p):
                    source = "AniList"
                if not source and kind == "video" and imdb_cover(name, p):
                    source = "IMDb (main poster)"
            if not source and use_tg and kind == "video" and primary_picture(client, name, p):
                source = "Telegram " + PRIMARY_CHANNEL
            if not source and use_tg:
                ch = tg_cover(client, channels, name, p)
                source = f"Telegram {ch}" if ch else None
            if source:
                print(f"{p.name}   <-  picture from {source}")
                found += 1
            else:
                print(f"{p.name}   no picture found")
    finally:
        if client is not None:
            client.disconnect()
    print(f"\nDone. Pictures saved: {found} of {len(todo)}  (file name: cover.jpg inside each folder)")


# =====================================================================
#  JOB 5: CLEAN  loose files -> good / broken / duplicates
# =====================================================================
INCOMPLETE = {".part", ".tmp", ".crdownload", ".unconfirmed", ".download"}


def _md5(path, chunk=1024 * 1024):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for data in iter(lambda: f.read(chunk), b""):
            h.update(data)
    return h.hexdigest()


def _unique_target(folder, name):
    target = Path(folder) / name
    stem, suffix, i = target.stem, target.suffix, 1
    while target.exists():
        target = Path(folder) / f"{stem} ({i}){suffix}"
        i += 1
    return target


def cmd_clean(src, go, delete_dups=False):
    """Zero-size / unfinished files -> broken, one copy of each file -> good, same content again -> duplicates."""
    src = Path(src)
    good_d, bad_d, dup_d = src / "good", src / "broken", src / "duplicates"
    seen = {}                       # size -> [[path, md5 or None], ...]   (md5 only when two files have the same size)
    if good_d.is_dir():
        for f in good_d.iterdir():
            if f.is_file() and f.stat().st_size > 0:
                seen.setdefault(f.stat().st_size, []).append([f, None])

    def put(f, folder):
        if not go:
            return f
        folder.mkdir(exist_ok=True)
        target = _unique_target(folder, f.name)
        shutil.move(str(f), str(target))
        return target

    files = [f for f in sorted(src.iterdir())
             if f.is_file() and not f.name.startswith(".") and f.suffix.lower() in WANTED | INCOMPLETE]
    n_good = n_bad = n_dup = 0
    for f in files:
        try:
            size = f.stat().st_size
            if size == 0 or f.suffix.lower() in INCOMPLETE:
                print(f"BROKEN      {f.name}")
                put(f, bad_d)
                n_bad += 1
                continue
            entries, h, dup = seen.setdefault(size, []), None, False
            if entries:                                  # same size as another file -> compare the content
                h = _md5(f)
                for e in entries:
                    if e[1] is None:
                        e[1] = _md5(e[0])
                    if e[1] == h:
                        dup = True
                        break
            if dup:
                if delete_dups:
                    print(f"DELETE      {f.name}   (same as a file already kept)")
                    if go:
                        f.unlink()
                else:
                    print(f"DUPLICATE   {f.name}")
                    put(f, dup_d)
                n_dup += 1
                continue
            print(f"GOOD        {f.name}")
            entries.append([put(f, good_d), h])
            n_good += 1
        except OSError as e:
            print(f"cannot read {f.name}: {e}")
    print(f"\ngood: {n_good} | broken: {n_bad} | duplicates: {n_dup}")
    if not go:
        print("PREVIEW ONLY. Nothing moved. Add --go to do it.")
    elif delete_dups and n_dup:
        print("Duplicates were deleted (no way back).")


# =====================================================================
#  JOB 6: ICONS  the picture inside each series folder becomes the folder icon (Windows)
# =====================================================================
ICON_NAME = "folder_icon.ico"
ICON_PREFER = ("poster", "cover", "folder", "thumb")


def _pick_image(folder):
    """The picture the folder icon is made from: the MAIN poster. cover.jpg (the
    poster the covers job downloaded) wins; a logo / screenshot picture in the
    folder never wins over a real poster."""
    imgs = sorted((f for f in Path(folder).iterdir() if f.is_file() and f.suffix.lower() in IMAGES),
                  key=lambda f: f.name.lower())
    if not imgs:
        return None
    scored = []
    for img in imgs:
        try:
            score = poster_score(img.read_bytes())
        except OSError:
            continue
        if score < 0:
            continue
        bonus = 5.0 if img.name.lower() == "cover.jpg" else (3.0 if "poster" in img.stem.lower() else 0.0)
        scored.append((score + bonus, img))
    if scored:
        return sorted(scored, key=lambda si: (-si[0], si[1].name.lower()))[0][1]
    for key_ in ICON_PREFER:                                # no main-poster-like picture: best available
        for img in imgs:
            if key_ in img.stem.lower():
                return img
    return imgs[0]


def _get_attr(path):
    import ctypes
    k32 = ctypes.windll.kernel32
    k32.GetFileAttributesW.argtypes = [ctypes.c_wchar_p]
    k32.GetFileAttributesW.restype = ctypes.c_uint32
    v = k32.GetFileAttributesW(str(path))
    return None if v == 0xFFFFFFFF else v


def _put_attr(path, value):
    import ctypes
    k32 = ctypes.windll.kernel32
    k32.SetFileAttributesW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32]
    return bool(k32.SetFileAttributesW(str(path), value))


def _change_attr(path, add=0, remove=0):
    """READONLY=1 HIDDEN=2 SYSTEM=4  (done with the Windows API, so Persian / & in names are no problem)"""
    cur = _get_attr(path)
    if cur is None:
        return False
    new = (cur | add) & ~remove
    return _put_attr(path, new if new else 0x80)


def _set_icon(folder, img_path):
    """Make the picture the icon of the folder. -> True only when Windows will really use it."""
    from PIL import Image
    folder = Path(folder)
    ico, ini = folder / ICON_NAME, folder / "desktop.ini"
    for p in (ico, ini):
        if p.exists():
            _change_attr(p, remove=7)                       # writable again
    img = Image.open(img_path).convert("RGBA")
    img.thumbnail((256, 256), Image.LANCZOS)                # keep the poster shape, no stretching
    canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    canvas.paste(img, ((256 - img.width) // 2, (256 - img.height) // 2), img)
    canvas.save(ico, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    ini.write_text("[.ShellClassInfo]\n"
                   f"IconResource={ICON_NAME},0\nIconFile={ICON_NAME}\nIconIndex=0\n", encoding="utf-16")   # like Explorer writes it
    _change_attr(ini, add=6)                                # hidden + system
    _change_attr(ico, add=2)                                # hidden
    _change_attr(folder, add=1)                             # Windows ignores desktop.ini without this
    a_folder, a_ini = _get_attr(folder), _get_attr(ini)
    ok = bool(a_folder is not None and a_folder & 1 and a_ini is not None and a_ini & 6 == 6 and ico.exists())
    if not ok:                                              # one more try: Explorer needs all three flags
        _change_attr(ini, add=6)
        _change_attr(folder, add=1)
        a_folder, a_ini = _get_attr(folder), _get_attr(ini)
        ok = bool(a_folder is not None and a_folder & 1 and a_ini is not None and a_ini & 6 == 6
                  and ico.exists() and ico.stat().st_size > 0)
    try:                                                    # tell Explorer to redraw this folder now
        import ctypes
        ctypes.windll.shell32.SHChangeNotify(0x00002000, 0x0005, ctypes.c_wchar_p(str(folder)), None)
    except Exception:
        pass
    return ok


def _icon_ok(folder, img):
    """True only when Explorer will really show the poster as the folder icon:
    folder_icon.ico is newer than the picture, desktop.ini points to it, and the
    folder / desktop.ini flags Windows needs are still set. (Copying a folder can
    lose desktop.ini or the flags while folder_icon.ico stays - then the folder
    falls back to the yellow folder with the video thumbnail in front.)"""
    folder = Path(folder)
    ico, ini = folder / ICON_NAME, folder / "desktop.ini"
    try:
        if not ico.exists() or not ini.exists() or ico.stat().st_mtime < img.stat().st_mtime:
            return False
        raw = ini.read_bytes()
        try:
            text = raw.decode("utf-16")
        except Exception:
            text = raw.decode("utf-8", "replace")
        if ICON_NAME not in text:
            return False
    except OSError:
        return False
    if sys.platform == "win32":
        a_folder, a_ini = _get_attr(folder), _get_attr(ini)
        if not (a_folder is not None and a_folder & 1 and a_ini is not None and a_ini & 6 == 6):
            return False
    return True


def cmd_icons(lib, go, force=False):
    if sys.platform != "win32":
        print("Folder icons work on Windows only.")
        return
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("Pillow is missing. Run once:   pip install pillow")
        return
    folders = sorted((p for p in scan_library(lib).folders() if p.name not in ("good", "broken", "duplicates")),
                     key=lambda x: x.name.lower())
    todo, no_img, up_to_date = [], [], 0
    for p in folders:
        try:
            img = _pick_image(p)
            if img is None:
                no_img.append(p)
            elif not force and _icon_ok(p, img):
                up_to_date += 1
            else:
                todo.append((p, img))
        except OSError:
            pass
    print(f"{len(todo)} folders will get an icon, {up_to_date} already show their main poster, "
          f"{len(no_img)} have no picture (run  covers --go  first).\n")
    for p, img in todo[:60]:
        print(f"    {p.name}   <-  {img.name}")
    if len(todo) > 60:
        print(f"    ... and {len(todo) - 60} more")
    if not go:
        print("\nPREVIEW ONLY. Nothing changed. Add --go to set the icons.")
        return
    done = 0
    for p, img in todo:
        try:
            if _set_icon(p, img):
                done += 1
            else:
                print(f"{p.name}: WARNING - the icon files were written but Windows did not accept the folder flags")
        except Exception as e:
            print(f"{p.name}: ICON FAILED  {type(e).__name__}: {e}")
    try:
        import ctypes
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)   # refresh Explorer
    except Exception:
        pass
    print(f"\nDone. Icons set: {done}.  If nothing changed, press F5 in the folder or reopen Explorer.")


# =====================================================================
#  JOB 7: AUTO  downloaded files -> folder (existing, or new with Persian name + picture + icon)
# =====================================================================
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


def persian_title(text):
    """The Persian title of a post - ONLY when the post marks it: « title » near the top, or a line
    'نام / اسم / عنوان: title'. A random Persian phrase of the caption (other titles, advert, sentence) is never
    taken. No marked title = None = the folder name stays English only."""
    head = [x for x in (text or "").splitlines() if x.strip()][:8]
    for line in head:                                       # raw lines: caption cleaning would eat the « »
        for m in re.finditer(r"«([^«»]{2,80})»", line):
            cand = re.sub(r"\s+", " ", m.group(1)).strip(" :：-–—.،؛")
            if len(re.findall(r"[\u0600-\u06FF]", cand)) >= 3 and persian_ok(cand):
                return cand.replace("ي", "ی").replace("ك", "ک")
    for line in _caption_lines("\n".join(head)):
        if not _FA_NAME_LABEL.match(line):
            continue
        cand = _FA_NAME_LABEL.sub("", line).strip(" :：-–—.،؛")
        for part in re.split(r"\s*[|/&]\s*", cand):
            if re.search(r"[A-Za-z]{3}", part):
                continue
            part = persian_clean(part) or ""
            if part and persian_ok(part):
                return part
    return None


def english_title(text, want_key):
    """The English title line of a post, if it is the same series as the file name (same words)."""
    for line in _caption_lines(text):
        for cand in re.split(r"\s*[|/&]\s*", line) + [line]:
            cand = re.sub(r"\s+[!?.]+$", "", cand.strip(" :：-–—."))
            if len(cand) >= 3 and key(cand) == want_key:
                return cand
    return None


def caption_year(text):
    this_year, years = time.localtime().tm_year, {}
    text = (text or "").translate(_DIGITS)
    for ym in YEAR.finditer(text):
        y = int(ym.group(0))
        if y <= this_year + 1:
            near = text[max(0, ym.start() - 25):ym.start()]
            years[y] = years.get(y, 0) + (3 if _YEAR_WORDS.search(near) else 1)
    return sorted(years.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if years else None


def tg_post_info(client, channels, name, kind="video", max_queries=None):
    """A PHOTO post about the series -> {'persian', 'year', 'msg', 'channel'} or None.  Prefers a post with a Persian title."""
    from telethon.tl.types import InputMessagesFilterPhotos
    from telethon.errors import FloodWaitError
    head = " ".join(tokstr(name, True).split()[:3])
    if len(head) < 4:
        return None
    comics = re.compile(r"manhwa|manhua|manga|manskee|kurai|webtoon|scan|comic|toon|donghua", re.I)
    channels = sorted(channels, key=lambda c: bool(comics.search(str(c))) != (kind == "book"))   # fitting channels first
    for q in (query_variants(name) + [" ".join(name.split()[:4])])[:max_queries]:
        first = None
        for ch in channels:
            try:
                for msg in client.iter_messages(_tg_target(ch), search=q, filter=InputMessagesFilterPhotos, limit=10):
                    text = (msg.message or "").translate(_DIGITS)
                    if (" " + head + " ") not in tokstr(text):
                        continue
                    if not post_is_about(text, name):
                        continue
                    info = {"persian": persian_title(text), "year": caption_year(text), "msg": msg, "channel": ch, "text": text}
                    if info["persian"]:
                        return info
                    first = first or info
            except FloodWaitError as e:
                print(f"   Telegram asks to wait {e.seconds}s ...")
                time.sleep(e.seconds + 1)
            except Exception as e:
                print(f"   cannot search {ch}: {type(e).__name__}")
            time.sleep(1.5)
        if first:
            return first
    return None


# ---------------- the assistant: search Telegram 1 word -> 2 -> 3 -> whole name, then ask your folders ----------------
STOP_TOK = {"a", "an", "the", "of", "no", "wa", "ga", "wo", "to", "ni", "de", "na", "and", "in", "on", "for", "is", "at", "as"}
SEASON_TOK = {"season", "part", "cour", "final", "arc", "movie", "ova", "oad", "tv", "special",
              "1st", "2nd", "3rd", "4th", "5th", "s1", "s2", "s3", "s4"}


def sig_tokens(s, drop_season=False):
    """The words of a title that carry meaning (no 'the', 'no', 'wa' ... and no single letters)."""
    out = []
    for t in tokstr(s, True).split():
        if t in STOP_TOK or (drop_season and t in SEASON_TOK):
            continue
        if len(t) == 1 and not t.isdigit():
            continue
        out.append(t)
    return out


def unique(seq):
    seen, out = set(), []
    for x in seq:
        x = (x or "").strip()
        if x and x.lower() not in seen:
            seen.add(x.lower())
            out.append(x)
    return out


def progressive_queries(name):
    """First word, first 2 words, first 3 words, then the whole name."""
    words, out = name.split(), []
    for n in (1, 2, 3, len(words)):
        q = " ".join(words[:n]).strip()
        if len(q) >= 3 and sig_tokens(q) and q.lower() not in [x.lower() for x in out]:
            out.append(q)
    return out


def fa_key(s):
    """Persian letters only, so 'انیمه&نام فارسی [2026]' can be compared with a Persian title."""
    s = (s or "").translate(_DIGITS).replace("ي", "ی").replace("ك", "ک")
    return "".join(re.findall(r"[\u0600-\u06FF]+", s))


def latin_candidates(text, need):
    """English / Latin title lines of a post that share the title words with the series name."""
    out = []
    for line in _caption_lines(text):
        for part in re.split(r"\s*[|/&]\s*", line):
            part = re.sub(r"[\u0600-\u06FF\u200c]+", " ", part)
            part = re.split(r"(?i)\b(?:episode|ep\s*\d+|\d{3,4}p|hard\s*sub|soft\s*sub)\b", part)[0]
            part = latin_folder_title(part)
            part = re.sub(r"\s+", " ", part).strip(" :：-–—.!?")
            if len(re.findall(r"[A-Za-z]", part)) < 3 or len(part) > 90:
                continue
            if len(set(sig_tokens(part)) & need) >= min(2, len(need)):
                out.append(part)
    return out


def telegram_title_match(text, name):
    """True only when a caption/file line contains the actual Latin title, not a random mention."""
    want = key(name)
    if len(want) < 3:
        return False
    for line in _caption_lines(text, n=12):
        for part in re.split(r"\s*[|/&]\s*|\s+[-–—]\s+", line):
            fa_words = [fa_word(w) for w in re.findall(r"[\u0600-\u06FF\u200c]+", part)]
            if fa_words and (fa_words[0] in _FA_PROSE_START or any(w in _FA_PROSE_WORDS for w in fa_words)):
                continue
            clean = latin_folder_title(part)
            got = key(clean)
            if got == want:
                return True
            # Allow a studio/distributor prefix such as "Disney's Hexed",
            # but never accept a long sentence that merely mentions the title.
            if got.endswith(want) and len(re.findall(r"[a-z0-9]+", clean.lower())) <= 4:
                return True
    return False


def post_is_about(text, name):
    """The FIRST title written in the post is this title. A poster of another film that only mentions it
    (a Lilo & Stitch short "shown with Hexed") is rejected."""
    for line in _caption_lines(text, n=12):
        latin = latin_folder_title(line)
        if len(re.findall(r"[A-Za-z]", latin)) < 3 or latin.lower().startswith("imdb"):
            continue
        persian = re.findall(r"[\u0600-\u06FF]+", line.replace("\u200c", ""))
        if len(persian) > 3 and not _FA_NAME_LABEL.match(line):
            continue                                        # a Persian sentence with an English word in it
        return telegram_title_match(line, name)
    return False


def tg_progressive(client, channels, name):
    """Search the channels with 1 word, then 2, then 3, then the whole name. A post counts only when its text
    (caption + file name) has ALL the title words. Stops at the first search that finds something.
    -> {'query','hits','names','persian','year','date_year','photo'} or None"""
    from telethon.errors import FloodWaitError
    need = set(sig_tokens(name))
    if not need:
        return None
    for q in progressive_queries(name):
        hits = []
        for ch in channels:
            try:
                for m in client.iter_messages(_tg_target(ch), search=q, limit=20):
                    fname = getattr(getattr(m, "file", None), "name", "") or ""
                    text = ((m.message or "") + " " + fname).translate(_DIGITS)
                    if need <= set(tokstr(text).split()):
                        hits.append((ch, m))
            except FloodWaitError as e:
                print(f"   Telegram asks to wait {e.seconds}s ...")
                time.sleep(e.seconds + 1)
            except Exception as e:
                print(f"   cannot search {ch}: {type(e).__name__}")
            time.sleep(1.2)
            if len(hits) >= 8:
                break
        if not hits:
            continue
        names, persians, persians_other, years, dates, photo = {}, {}, {}, {}, [], None
        for ch, m in hits:
            text = (m.message or "").translate(_DIGITS)
            for c in latin_candidates(text, need):
                names[c] = names.get(c, 0) + 1
            p = persian_title(text)
            if p:                                           # a poster (photo) post is trusted more than an episode post
                d = persians if getattr(m, "photo", None) else persians_other
                d[p] = d.get(p, 0) + 1
            y = caption_year(text)
            if y:
                years[y] = years.get(y, 0) + 1
            if getattr(m, "date", None):
                dates.append(m.date.year)
            if photo is None and getattr(m, "photo", None) and post_is_about(text, name):
                photo = (ch, m)
        rank = lambda d: [k for k, _ in sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))]
        return {"query": q, "hits": len(hits), "names": rank(names),
                "persian": (rank(persians) or rank(persians_other) or [None])[0],
                "year": (rank(years) or [None])[0], "date_year": min(dates) if dates else None, "photo": photo}
    return None


def file_year(stem):
    """A year written in a file name (Rons.Gone.Wrong.2021-480p -> 2021). Not 2160p, not Ep2020."""
    now = time.localtime().tm_year
    for m in re.finditer(r"(?<![\dEeSsxX])((?:19|20)\d{2})(?!\d)", stem):
        if 1900 <= int(m.group(1)) <= now + 1:
            return int(m.group(1))
    return None


def similar_folders(names, library, limit=4):
    """Existing folders that share the main title words with any of the names (to ask the user, never to move silently)."""
    found = []
    for path in (library.folders() if hasattr(library, "folders") else library.values()):
        B = set(sig_tokens(path.name, True))
        if not B:
            continue
        top = 0.0
        for n in names:
            A = set(sig_tokens(n, True))
            inter = A & B
            if not A or not inter:
                continue
            sc = len(inter) / min(len(A), len(B))
            if (len(inter) >= 2 or (min(len(A), len(B)) == 1 and len(next(iter(inter))) >= 5)) and sc >= 0.6:
                top = max(top, sc)
        if top:
            found.append((top, path))
    found.sort(key=lambda x: (-x[0], x[1].name.lower()))
    return [p for _, p in found[:limit]]


def ask_folder(name, sims, new_name):
    """-> a folder Path, None (= make a NEW folder) or 'skip'"""
    print(f"   Folders that look like '{name}' already exist:")
    for i, p in enumerate(sims, 1):
        print(f"      {i}) {p.name}")
    print(f"      n) NEW folder:  {new_name}")
    print("      s) skip these files for now")
    while True:
        try:
            c = input(f"   Choose {'1' if len(sims) == 1 else '1-' + str(len(sims))} / n / s   (Enter = skip): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return "skip"
        if c in ("", "s"):
            return "skip"
        if c == "n":
            return None
        if c.isdigit() and 1 <= int(c) <= len(sims):
            return sims[int(c) - 1]


def add_alias(a, b):
    """Remember 'name in the file = folder' in aliases.txt (for all folders), so the next episodes go there alone."""
    try:
        APP_DIR.mkdir(exist_ok=True)
        f = APP_DIR / "aliases.txt"
        lead = "\n" if f.exists() and f.read_bytes()[-1:] not in (b"", b"\n") else ""
        with open(f, "a", encoding="utf-8") as fh:
            fh.write(f"{lead}{a} = {b}\n")
        print(f"   remembered for next time:  {a} = {b}")
    except OSError as e:
        print(f"   could not save aliases.txt ({e})")


# =====================================================================
#  SOURCES for names / year / Persian name / picture, in YOUR order:
#  Telegram -> TMDB -> AniList -> MyAnimeList -> other sites of link_webs.txt
# =====================================================================
BROWSER_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                            "Chrome/124.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.8,fa;q=0.6"}
_WEBS = {}
SITE_LOG = []                                   # short notes about failed requests (shown by the 'sites' command)


def site_note(msg):
    SITE_LOG.append(msg)


def read_text_any(path):
    """UTF-8, UTF-8 with BOM, or the Windows 'Unicode' (UTF-16) that Notepad can save."""
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16")
    if raw[:3] == b"\xef\xbb\xbf":
        return raw[3:].decode("utf-8")
    for enc in ("utf-8", "cp1256", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("latin-1")


DEFAULT_SITES = ()


# These sites often move to a new address. Their own Telegram channels announce it.
SITE_CHANNELS = {}
SITE_CACHE = APP_DIR / "site_addresses.json"
_ADDRESS = re.compile(r"https?://(?!(?:www\.)?(?:t\.me|telegram\.|instagram\.|youtube\.|x\.com|twitter\.))"
                      r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
_REFRESHED = set()


def saved_addresses():
    try:
        d = json.loads(SITE_CACHE.read_text(encoding="utf-8"))
        return {k: v for k, v in d.items() if k in SITE_CHANNELS and _ADDRESS.fullmatch(v)}
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


def address_in_channel(client, channel):
    """The newest site address: from the channel description, else from its latest posts that say 'address'."""
    try:
        from telethon.tl.functions.channels import GetFullChannelRequest
        m = _ADDRESS.search(client(GetFullChannelRequest(channel)).full_chat.about or "")
        if m:
            return m.group(0)
    except Exception:
        pass
    try:
        for post in client.iter_messages(channel, limit=40):
            for line in (post.message or "").splitlines():
                if "آدرس" in line or "ادرس" in line:
                    m = _ADDRESS.search(line)
                    if m:
                        return m.group(0)
    except Exception as e:
        print(f"   cannot read the address channel @{channel}: {type(e).__name__}")
    return None


def refresh_site_addresses(client):
    """Once per run: ask the channels where the sites are now, and remember it."""
    if client is None or "done" in _REFRESHED:
        return
    _REFRESHED.add("done")
    found = saved_addresses()
    for kind, channel in SITE_CHANNELS.items():
        url = address_in_channel(client, channel)
        if url:
            found[kind] = url
            print(f"   address of {channel}: {url}")
    try:
        APP_DIR.mkdir(exist_ok=True)
        SITE_CACHE.write_text(json.dumps(found), encoding="utf-8")
    except OSError:
        pass
    _WEBS.clear()
    _DEAD_HOSTS.clear()


def load_link_webs():
    """link_webs.txt (next to this file, in the settings folder, or in the current folder):
         https://site...      one site per line (the order does not matter here, the script has its own order)
         eyJ....              your TMDB 'API Read Access Token'   and / or
         0123abcd...(32)      your TMDB 'API key'
       The keys are only read from this file (or from TMDB_TOKEN / TMDB_KEY) - they are never printed or saved elsewhere."""
    if _WEBS.get("loaded"):
        return _WEBS
    cfg = {"loaded": True, "sites": [], "tmdb_token": os.environ.get("TMDB_TOKEN"),
           "tmdb_key": os.environ.get("TMDB_KEY"), "file": None}
    for d in (HERE, APP_DIR, Path.cwd()):
        f = Path(d) / "link_webs.txt"
        if f.is_file():
            try:
                text = read_text_any(f).lstrip("\ufeff")
            except OSError:
                continue
            cfg["file"] = f
            for line in text.splitlines():
                line = line.strip()
                if line.lower().startswith("http"):
                    if re.search(r"valamovie|mmv10|mymoviz", line, re.I):
                        continue                              # these sites were removed
                    cfg["sites"].append(line)
                elif re.fullmatch(r"eyJ[\w-]+\.[\w-]+\.[\w-]+", line):
                    cfg["tmdb_token"] = cfg["tmdb_token"] or line
                elif re.fullmatch(r"[0-9a-fA-F]{32}", line):
                    cfg["tmdb_key"] = cfg["tmdb_key"] or line
            break
    cfg["sites"] = list(saved_addresses().values()) + cfg["sites"]     # the newest addresses are tried first
    have = {site_kind(u)[1] for u in cfg["sites"]}
    for u in DEFAULT_SITES:                       # these two are always searched, with or without link_webs.txt
        if site_kind(u)[1] not in have:
            cfg["sites"].append(u)
    _WEBS.update(cfg)
    return _WEBS


def site_kind(url):
    host = urlparse(url).netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    for k, url in saved_addresses().items():
        if urlparse(url).netloc.lower() in (host, "www." + host):
            return k, host
    for tag, k in (("myanimelist", "mal"), ("anilist", "anilist"),
                   ("webtoons", "webtoons"), ("kingofshojo", "kingofshojo"), ("donghualist", "donghua"),
                   ("themoviedb", "tmdb")):
        if tag in host:
            return k, host
    return "generic", host


def http_text(url, headers=None, timeout=15):
    req = Request(url, headers={**BROWSER_UA, **(headers or {})})
    raw = open_url(req, timeout)
    for enc in ("utf-8", "cp1256", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", "replace")


# ---------------- reading a web page without any extra program ----------------
def strip_tags(s):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def html_meta(html, name):
    for pat in (r'<meta[^>]+(?:property|name)\s*=\s*["\']%s["\'][^>]*?content\s*=\s*["\']([^"\']*)["\']',
                r'<meta[^>]+content\s*=\s*["\']([^"\']*)["\'][^>]*?(?:property|name)\s*=\s*["\']%s["\']'):
        m = re.search(pat % re.escape(name), html, re.I)
        if m:
            return htmllib.unescape(m.group(1)).strip()
    return ""


def html_tag_text(html, tag):
    m = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", html, re.I | re.S)
    return strip_tags(m.group(1)) if m else ""


def parse_links(html, base_url):
    """[(absolute url, text)] of every link on a page (the text includes title= and the picture alt)."""
    out = []
    for m in re.finditer(r"<a\b([^>]*)>(.*?)</a>", html, re.I | re.S):
        attrs, inner = m.group(1), m.group(2)
        h = re.search(r'href\s*=\s*["\']([^"\']+)["\']', attrs, re.I)
        if not h:
            continue
        href = h.group(1).strip()
        if href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        t = re.search(r'title\s*=\s*["\']([^"\']*)["\']', attrs, re.I)
        alt = re.findall(r'alt\s*=\s*["\']([^"\']*)["\']', inner, re.I)
        text = strip_tags(inner) + " " + (htmllib.unescape(t.group(1)) if t else "") + " " + " ".join(alt)
        out.append((urljoin(base_url, href), text.strip()))
    return out


BAD_PATH = re.compile(r"/(?:tag|tags|category|categories|genre|genres|page|author|login|register|wp-[a-z]+|feed|contact|"
                      r"about|dmca|privacy|search|cart|my-account|usercp|user|users)(?:/|$|\?)", re.I)


def covers(need, text):
    """True when ALL the title words of the file are in the text (a missing word = another season / series)."""
    return bool(need) and need <= set(tokstr(text or "").split())


def best_link(links, need, host):
    """The link of a search page that is about the series: all title words are in its address or text."""
    best = None
    for url, text in links:
        u = urlparse(url)
        h = u.netloc.lower()
        h = h[4:] if h.startswith("www.") else h
        if h != host or u.path in ("", "/") or BAD_PATH.search(u.path):
            continue
        sets = [s for s in (set(tokstr(re.sub(r"[-_/.]+", " ", u.path)).split()),
                            set(tokstr(text).split())) if need <= s]
        if not sets:
            continue
        extra = min(len(s - need) for s in sets)
        if best is None or extra < best[0]:
            best = (extra, url)
    return best[1] if best else None


_SITE_WORDS = re.compile(r"(?i)\b(?:download|watch|free|full|movie|film|series|online|streaming|subtitles?|dubbed|"
                         r"hd|1080p|720p|480p|bluray|web-?dl|dvdrip|season\s*\d+)\b")


def latin_title(text, need):
    """The Latin title inside a page title ('Haunted Heist (2026) | Download ... | Site'), or None."""
    for part in re.split(r"\s*[|•·]\s*|\s+[-–—]\s+", htmllib.unescape(text or "")):
        lat = re.sub(r"[\u0600-\u06FF\u200c]+", " ", part)
        lat = _SITE_WORDS.sub(" ", lat)
        lat = re.sub(r"[\(\[]\s*(?:19|20)\d{2}\s*[\)\]]|(?<!\d)(?:19|20)\d{2}(?!\d)", " ", lat)
        lat = re.sub(r"\s+", " ", lat).strip(" :：-–—.!?|")
        if len(re.findall(r"[A-Za-z]", lat)) >= 3 and covers(need, lat):
            return lat
    return None


_SITE_JUNK_FA = {fa_word(w) for w in ("دانلود فیلم سریال انیمیشن انیمه کارتون زیرنویس فارسی دوبله چسبیده کامل رایگان با و از "
                                      "در کیفیت اصلی نسخه سانسور بدون محصول سال قسمت فصل مشاهده آنلاین تماشای تماشا مجموعه "
                                      "کانال لینک مستقیم آرت انیموشن اطلاعات حذفیات جزئیات توضیحات لوگو").split()}


def persian_from_site(texts):
    """The Persian title in a page title, without 'دانلود فیلم ... با زیرنویس فارسی'.
    A title in «...» wins; a label / channel name / running time never counts."""
    for t in texts:
        for m in re.finditer(r"«([^»]{2,80})»", t or ""):
            cand = m.group(1).strip()
            if len(re.findall(r"[\u0600-\u06FF]", cand)) >= 3 and persian_ok(cand):
                return re.sub(r"\s+", " ", cand).replace("ي", "ی").replace("ك", "ک")
    # Junk words are stripped from the START and END of the title only, so a real
    # title keeps its middle words: 'دانلود انیمیشن بتمن در برابر دوچهره با دوبله فارسی'
    # -> 'بتمن در برابر دوچهره' (not 'بتمن برابر دوچهره'). Strong junk (دانلود، دوبله ...)
    # is removed anywhere.
    junk_mid = {fa_word(w) for w in ("دانلود زیرنویس دوبله چسبیده رایگان آنلاین مشاهده تماشای تماشا کانال لینک "
                                     "مستقیم آرت انیموشن اطلاعات حذفیات جزئیات توضیحات لوگو سانسور").split()}
    for t in texts:
        words = [w for tok in re.findall(r"[\u0600-\u06FF\u200c]+", t or "")
                 for w in tok.replace("\u200c", " ").split()]
        while words and fa_word(words[0]) in _SITE_JUNK_FA:
            words.pop(0)
        while words and fa_word(words[-1]) in _SITE_JUNK_FA:
            words.pop()
        words = [w for w in words if fa_word(w) not in junk_mid]
        phrase = " ".join(words).strip()
        if len(phrase.replace(" ", "")) >= 3 and persian_ok(phrase):
            return phrase.replace("ي", "ی").replace("ك", "ک")
    return None


def _page_year(texts):
    now = time.localtime().tm_year
    for t in texts:
        m = re.search(r"(?<![\d])((?:19|20)\d{2})(?!\d)", t or "")
        if m and 1900 <= int(m.group(1)) <= now + 1:
            return int(m.group(1))
    return None


def site_page_info(url, need):
    html = http_text(url)
    texts = [t for t in (html_meta(html, "og:title"), html_tag_text(html, "title"), html_tag_text(html, "h1")) if t]
    title = next((x for x in (latin_title(t, need) for t in texts) if x), None)
    if not title:
        site_note(f"{url}: the page title does not contain all the words of the name")
        return None
    cover = html_meta(html, "og:image") or html_meta(html, "twitter:image")
    if cover and re.search(r"(?i)(logo|banner|header|screenshot|wallpaper|backdrop|fanart|favicon)",
                           urlparse(cover).path):
        cover = None                                        # the site's own picture, not the poster
    return {"title": title, "alts": [], "year": _page_year(texts + [urlparse(url).path]),
            "persian": persian_from_site(texts), "cover_url": urljoin(url, cover) if cover else None, "loose": False}


TEMPLATES = {
    "kingofshojo": ["/?s={q}&post_type=wp-manga", "/?s={q}"],
    "webtoons": ["/en/search?keyword={q}"],
    "donghua": ["/?s={q}", "/search?q={q}"],
    "generic": ["/?s={q}", "/search?q={q}", "/search/{q}", "/?search={q}", "/search?keyword={q}"],
}


_SEARCH_FORMS = {}      # base -> [(action url, hidden fields, name of the search box)]
_DEAD_HOSTS = set()     # hosts that could not be reached at all (no internet / blocked): not tried again in this run


def discover_search_urls(base, name):
    """The site's OWN search address, read from the search form on its home page (works for any theme / script)."""
    if base not in _SEARCH_FORMS:
        forms, host = [], urlparse(base).netloc.lower()
        try:
            html = http_text(base + "/")
        except Exception as e:
            site_note(f"{base}/ -> {why(e)}")
            html = ""                                       # no form found: the other addresses are tried
        for m in re.finditer(r"<form\b([^>]*)>(.*?)</form>", html, re.I | re.S):
            attrs, inner = m.group(1), m.group(2)
            meth = re.search(r'method\s*=\s*["\']?(\w+)', attrs, re.I)
            if meth and meth.group(1).lower() != "get":
                continue
            act = re.search(r'action\s*=\s*["\']([^"\']*)["\']', attrs, re.I)
            action = urljoin(base + "/", htmllib.unescape(act.group(1)) if act else "/")
            if urlparse(action).netloc.lower() != host:
                continue                                    # a search of another site (Google ...)
            hidden, qname = [], None
            for ia in re.findall(r"<input\b([^>]*)>", inner, re.I):
                nm = re.search(r'name\s*=\s*["\']([^"\']+)["\']', ia, re.I)
                if not nm:
                    continue
                ty = re.search(r'type\s*=\s*["\']?(\w+)', ia, re.I)
                ty = ty.group(1).lower() if ty else "text"
                val = re.search(r'value\s*=\s*["\']([^"\']*)["\']', ia, re.I)
                if ty == "hidden":
                    hidden.append((nm.group(1), htmllib.unescape(val.group(1)) if val else ""))
                elif ty in ("text", "search") and qname is None:
                    qname = nm.group(1)
            if qname:
                forms.append((action, hidden, qname))
        _SEARCH_FORMS[base] = forms
    return [a + ("&" if "?" in a else "?") + urlencode(h + [(q, name)]) for a, h, q in _SEARCH_FORMS[base]]


def json_links(text):
    """[(url, title)] from the WordPress search API (/wp-json/wp/v2/search or /posts)."""
    out = []
    for it in json.loads(text):
        title = it.get("title")
        title = title.get("rendered") if isinstance(title, dict) else title
        url = it.get("url") or it.get("link")
        if url:
            out.append((url, strip_tags(title or "")))
    return out


def make_site_fn(base, host, k):
    def fn(name):
        if host in _DEAD_HOSTS:
            site_note(f"{host}: not reachable in this run (no internet, blocked or down) - skipped")
            return None
        need = set(sig_tokens(name))

        def attempts():
            for u in discover_search_urls(base, name):
                yield u, "html"
            yield base + "/wp-json/wp/v2/search?" + urlencode({"search": name, "per_page": 10}), "json"
            for tpl in TEMPLATES.get(k, TEMPLATES["generic"]):
                yield base + tpl.format(q=quote_plus(name)), "html"
        tried = set()
        for url, mode in attempts():
            if host in _DEAD_HOSTS:
                return None
            if url in tried:
                continue
            tried.add(url)
            try:
                text = http_text(url)
                links = json_links(text) if mode == "json" else parse_links(text, url)
            except Exception as e:
                site_note(f"{url} -> {why(e)}")
                if isinstance(e, (URLError, OSError)) and not getattr(e, "code", None):
                    _DEAD_HOSTS.add(host)               # a connection error: the other addresses would fail too
                continue
            hit = best_link(links, need, host)
            if not hit:
                site_note(f"{url} -> no result link with all the words of '{name}'")
                continue
            try:
                info = site_page_info(hit, need)
            except Exception as e:
                site_note(f"{hit} -> {type(e).__name__} {getattr(e, 'code', '')}".strip())
                continue
            if info:
                info["src"] = host
                return info
        return None
    return fn


# ---------------- TMDB (movies, series, cartoons, anime; Persian title with language=fa-IR) ----------------
def tmdb_get(path, params):
    cfg = load_link_webs()
    headers, q = {"accept": "application/json"}, dict(params)
    if cfg.get("tmdb_token"):
        headers["Authorization"] = "Bearer " + cfg["tmdb_token"]
    elif cfg.get("tmdb_key"):
        q["api_key"] = cfg["tmdb_key"]
    else:
        return None
    return json.loads(http_text("https://api.themoviedb.org/3" + path + "?" + urlencode(q), headers))


def src_tmdb(name, kind):
    need = set(sig_tokens(name))
    try:
        data = tmdb_get("/search/multi", {"query": name, "include_adult": "false", "language": "en-US"})
    except Exception as e:
        site_note(f"TMDB -> {type(e).__name__} {getattr(e, 'code', '')}".strip())
        return None
    best = None
    for it in (data or {}).get("results", []):
        if it.get("media_type") not in ("tv", "movie"):
            continue
        titles = [t for t in (it.get("name"), it.get("title"), it.get("original_name"), it.get("original_title")) if t]
        fit = [t for t in titles if covers(need, t)]
        if not fit:
            continue
        extra = min(len(set(tokstr(t).split()) - need) for t in fit)
        cand = (extra, -(it.get("popularity") or 0), it)
        if best is None or cand[:2] < best[:2]:
            best = cand
    if not best:                                         # TMDB shows the English title; the romaji is in its alternative titles
        cands = [it for it in (data or {}).get("results", []) if it.get("media_type") in ("tv", "movie")][:3]
        for it in cands:
            try:
                alt = tmdb_get(f"/{it['media_type']}/{it['id']}/alternative_titles", {}) or {}
            except Exception:
                continue
            alts = [x.get("title") for x in (alt.get("results") or alt.get("titles") or []) if x.get("title")]
            fit = [t for t in alts if covers(need, t)]
            if fit:
                best = (0, 0, it)
                break
    if not best:
        return None
    it = best[2]
    date = it.get("first_air_date") or it.get("release_date") or ""
    persian = None
    try:
        det = tmdb_get(f"/{it['media_type']}/{it['id']}", {"language": "fa-IR"}) or {}
        fa = det.get("name") or det.get("title") or ""
        if re.search(r"[\u0600-\u06FF]", fa) and persian_ok(fa):
            persian = fa.replace("ي", "ی").replace("ك", "ک")
    except Exception:
        pass
    poster = it.get("poster_path")
    return {"title": it.get("name") or it.get("title"), "year": int(date[:4]) if date[:4].isdigit() else None,
            "alts": [t for t in (it.get("original_name"), it.get("original_title")) if t and t.isascii()],
            "persian": persian, "loose": False, "src": "TMDB",
            "cover_url": ("https://image.tmdb.org/t/p/w500" + poster) if poster else None}


# ---------------- MyAnimeList (through the free Jikan API) and AniList ----------------
def src_jikan(name, kind):
    need = set(sig_tokens(name))
    ep = "anime" if kind == "video" else "manga"
    try:
        data = json.loads(http_text(f"https://api.jikan.moe/v4/{ep}?" + urlencode({"q": name, "limit": 8})))
    except Exception as e:
        site_note(f"MyAnimeList (Jikan) -> {type(e).__name__} {getattr(e, 'code', '')}".strip())
        return None
    best = None
    for it in data.get("data", []):
        titles = [t.get("title") for t in it.get("titles", []) if t.get("title")]
        fit = [t for t in titles if covers(need, t)]
        if not fit:
            continue
        extra = min(len(set(tokstr(t).split()) - need) for t in fit)
        if best is None or extra < best[0]:
            best = (extra, it, titles)
    if not best:
        return None
    _, it, titles = best
    en = next((t["title"] for t in it.get("titles", []) if t.get("type") == "English"), None)
    default = next((t["title"] for t in it.get("titles", []) if t.get("type") == "Default"), titles[0])
    span = (it.get("aired") or it.get("published") or {}).get("prop", {}).get("from", {})
    year = it.get("year") or span.get("year")
    return {"title": en or default, "alts": [t for t in titles if t.isascii()], "year": year, "persian": None,
            "loose": False, "src": "MyAnimeList",
            "cover_url": ((it.get("images") or {}).get("jpg") or {}).get("large_image_url")}


def src_anilist(name, kind):
    res, reached = lookup_series(name, kind, False)
    if not reached:
        site_note("AniList / Kitsu: the internet is not reachable")
        return None
    if not res:
        return None
    if res.get("loose"):
        site_note(f"AniList: '{res['title']}' is only a part of the name (another season?) - not used")
        return None
    return {"title": res["title"], "alts": list(res.get("alts", [])), "year": res.get("year"), "persian": None,
            "cover_url": None, "loose": False, "src": "AniList", "score": res.get("score", 0)}


def build_sources(kind):
    """[(label, function(name) -> result or None)] in the order:  TMDB, then the other sites."""
    cfg = load_link_webs()
    by_kind, seen = {}, set()
    for u in cfg["sites"]:
        k, host = site_kind(u)
        if host in seen:
            continue
        seen.add(host)
        p = urlparse(u)
        by_kind.setdefault(k, []).append((host, f"{p.scheme}://{p.netloc}"))
    order = (["tmdb", "anilist", "mal", "donghua", "generic"] if kind == "video"
             else ["kingofshojo", "webtoons", "anilist", "mal", "generic"])
    out = []
    for k in order:
        if k == "tmdb":
            if cfg.get("tmdb_token") or cfg.get("tmdb_key"):
                out.append(("TMDB", lambda n: src_tmdb(n, kind)))
        elif k == "anilist":
            out.append(("AniList", lambda n: src_anilist(n, kind)))
        elif k == "mal":
            out.append(("MyAnimeList", lambda n: src_jikan(n, kind)))
        else:
            for host, base in by_kind.get(k, []):
                out.append((host, make_site_fn(base, host, k)))
    return out


def cmd_sites(name, kind="video"):
    """Test every source with one name:  python anime_all.py sites "Haunted Heist" [--book]"""
    if USE_TG and TG_CFG.exists():
        refresh_site_addresses(tg_client())
    cfg = load_link_webs()
    print(f"link_webs.txt : {cfg['file'] or 'NOT FOUND (put it next to anime_all.py)'}")
    print(f"sites listed  : {len(cfg['sites'])} | TMDB key/token: {'yes' if cfg.get('tmdb_token') or cfg.get('tmdb_key') else 'no'}")
    print(f"searching for : {name}   ({'series / movies' if kind == 'video' else 'manhwa / books'})\n")
    for i, (label, fn) in enumerate(build_sources(kind), 1):
        del SITE_LOG[:]
        t0 = time.time()
        try:
            r = fn(name)
        except Exception as e:
            r = None
            site_note(f"error: {type(e).__name__} {e}")
        sec = time.time() - t0
        if r:
            print(f"{i}) {label}: FOUND  '{r['title']}'  year={r.get('year') or '-'}  persian={r.get('persian') or '-'}  "
                  f"picture={'yes' if r.get('cover_url') else 'no'}   ({sec:.1f}s)")
        else:
            print(f"{i}) {label}: not found   ({sec:.1f}s)")
        for n in SITE_LOG[:6]:
            print("      ", n)
    print("\nIf a site always says 'not found' or shows an HTTP error, send me this output.")


def library_lookup(names, persian, ctx):
    """Look for an existing folder with EVERY name we know (English, Latin, other spellings, Persian)."""
    lib = ctx.library
    for t in names:
        f = find_folder(key(t), lib)
        if f:
            return f, f"name '{t}'"
        ck = contain_match(t, ctx.lib_tok)
        if ck:
            return lib[ck], f"name '{t}' (inside the folder name)"
    if persian:
        f = ctx.fa_index.get(fa_key(persian))
        if f:
            return f, "Persian name"
    return None, ""


def first_latin_line(text):
    for line in _caption_lines(text):
        for part in re.split(r"\s*[|/&]\s*", line):
            part = re.sub(r"[\u0600-\u06FF\u200c]+", " ", part)
            part = CHAPTER.sub(" ", part)
            part = re.sub(r"\s+", " ", part).strip(" :：-–—.!?")
            if len(re.findall(r"[A-Za-z]", part)) >= 4 and len(part) <= 90:
                return part
    return None


def tg_file_title(client, handle, filename):
    """A file with only a chapter number ('[@Channel] Ch149.zip'): find its post in the channel; the caption names the series."""
    from telethon.errors import FloodWaitError
    stem = Path(filename).stem
    for q in unique([stem, re.sub(r"^\s*\[[^\]]*\]\s*", "", stem)]):
        try:
            for m in client.iter_messages(_tg_target(handle), search=q, limit=15):
                fn = getattr(getattr(m, "file", None), "name", "") or ""
                if fn.lower() == filename.lower():
                    t = first_latin_line(m.message or "")
                    if t:
                        return t
        except FloodWaitError as e:
            time.sleep(e.seconds + 1)
        except Exception:
            pass
        time.sleep(1.2)
    return None


HANDLE_NOISE = {"manhwa", "manga", "manhua", "scans", "scan", "translations", "translation", "comics", "comic", "official",
                "team", "novel", "webtoon", "donghua", "channel", "fans", "fan", "chapters", "chapter", "hub", "bot"}


def handle_words(handle):
    parts = re.findall(r"[A-Z][a-z]+|[A-Z]+(?![a-z])|[a-z]+|\d+", handle.replace("_", " "))
    return [w.lower() for w in parts if len(w) >= 4 and w.lower() not in HANDLE_NOISE]


def ask_title_less(p, handle, library):
    """The file has no series name. Show folders that may fit; the answer is remembered for this channel."""
    words = handle_words(handle)
    cands = [f for f in library.folders() if any(w in key(f.name) for w in words)][:5]
    print(f"   '{p.name}' has no series name (only a chapter number).")
    for i, f in enumerate(cands, 1):
        print(f"      {i}) {f.name}")
    print("      t) type the series name   s) skip (Enter)")
    while True:
        try:
            c = input("   Choose: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return "skip"
        if c in ("", "s"):
            return "skip"
        if c == "t":
            try:
                return input("   Series name: ").strip() or "skip"
            except (EOFError, KeyboardInterrupt):
                return "skip"
        if c.isdigit() and 1 <= int(c) <= len(cands):
            return cands[int(c) - 1]


def download_cover(url, path):
    download_file(url, path)


def fixed_cover_for(name):
    """Return a user-provided cover override for a series name, if available."""
    wanted = key(name)
    for title, image in FIXED_COVERS.items():
        if wanted == key(title) and Path(image).is_file():
            return Path(image)
    return None


def install_fixed_covers(lib):
    """Install exact user-provided covers into matching existing series folders."""
    for folder in scan_library(lib).folders():
        image = fixed_cover_for(folder.name)
        if image:
            try:
                shutil.copyfile(str(image), str(folder / "cover.jpg"))   # new time: the icon is redone
                print(f"   fixed cover installed: {folder.name}")
            except OSError as e:
                print(f"   fixed cover failed for {folder.name}: {e}")


def cmd_auto(src, lib, go, official_name=False, ask=True, site_first=False, delete_dups=False, new_in=None):
    """1) files whose series folder exists -> into that folder (a copy you already have goes to _duplicates)
       2) the rest: names from Telegram, then TMDB, AniList, MyAnimeList, your other sites;
          after each source your folders are searched again; only if nothing fits: new folder
          'English&Persian [year]' + picture + icon"""
    src, lib = Path(src), Path(lib)
    if "--no-check" not in sys.argv:
        check_downloads(src)
    print("STEP 1: files that already have a series folder\n")
    move_run(src, lib, go, False, False, False, False, delete_dups)
    if go:
        install_fixed_covers(lib)

    print("\n" + "=" * 60 + "\nSTEP 2: files with no folder -> Telegram -> other sources -> your folders again -> new folder\n")
    ctx = make_ctx(lib, src)
    library = ctx.library
    groups, no_title = {}, []
    for p in sorted(src.iterdir()):
        if not p.is_file() or p.suffix.lower() not in WANTED or p in BUSY:
            continue
        name, dest, how = locate_file(p, ctx)
        if dest is not None or how == "ambiguous":
            continue                                         # step 1 moves it / step 1 said why not
        if not name:
            t = tidy(COPY_SUFFIX.sub("", p.stem))
            if CHAPTER.search(t) or len(re.findall(r"[A-Za-z]", t)) < 4:
                no_title.append(p)                           # '[@Channel] Ch149' : no series name at all
                continue
            name = t
        fy = file_year(p.stem)                               # movies: "Rons.Gone.Wrong.2021-480p"
        if fy and len(name.split()) > 1 and name.split()[-1] == str(fy):
            name = " ".join(name.split()[:-1])               # the year is not part of the title
        k = key(name)
        if len(k) < 2:
            continue
        if k in ctx.aliases:                                 # step 1 would have moved it if that folder existed
            print(f"   WARNING: aliases.txt says '{name} = {ctx.aliases[k]}' but that folder does not exist - "
                  f"searching for it like a new series")
        grp = groups.setdefault(k, {"name": name, "files": [], "year": None})
        grp["files"].append(p)
        grp["year"] = grp["year"] or fy
    if not groups and not no_title:
        print("Nothing left without a folder.")
    interactive = go and ask and sys.stdin.isatty()
    client, channels = None, []
    if (groups or no_title) and USE_TG:
        client, channels = tg_client_for_covers()
        if client is None:
            print("Telegram is not available - only the websites will be used (no Telegram names / pictures).")
    results, new_dirs = [], []
    base_dir = (lib / new_in) if new_in else lib
    try:
        for p in no_title:                                   # files with only a chapter number
            hs = file_handles([p])
            t = tg_file_title(client, hs[0], p.name) if (client and hs) else None
            if t:
                print(f"Telegram post of '{p.name}' says the series is: {t}")
            elif interactive and hs:
                pick = ask_title_less(p, hs[0], library)
                if isinstance(pick, Path):
                    ident = file_ident(p.stem) or ""
                    handle = ident[1:] if ident.startswith("@") else hs[0]     # the FULL channel name
                    add_alias("@" + handle, pick.name)
                    ctx.aliases[key(handle)] = pick.name
                    if go:
                        results.append(place_file(p, season_destination(pick, p), src, delete_dups))
                    continue
                t = None if pick == "skip" else pick
            if not t:
                print(f"   no series name in: {p.name}   (write   {hs[0] if hs else 'channel'} = folder name   in aliases.txt)")
                continue
            grp = groups.setdefault(key(t), {"name": t, "files": [], "year": None})
            grp["files"].append(p)

        for k, g in groups.items():
            # Telegram/site searches for animations use the Latin title only.
            # The Persian title is collected separately from the poster caption.
            name = latin_folder_title(g["name"]) or g["name"]
            exts = {f.suffix.lower() for f in g["files"]}
            kind = "video" if exts & (VIDEO | SUBS) else "book"
            print(f"Searching: {name} ...")
            chans = list(dict.fromkeys(file_handles(g["files"]) + [str(c).lstrip("@") for c in channels]))
            need = set(sig_tokens(name))
            names = [name]
            tgr = info = None
            persian = cap_year = src_year = src_cover = src_title = src_persian = tmdb_cover = None
            existing, how = None, ""
            main = None

            # SOURCE 0: AnimotionArt - the name and the picture of animation come from here first
            if client and kind == "video":
                main = primary_post(client, name)
                if main:
                    print(f"   {PRIMARY_CHANNEL}: post found")

            # SOURCE 1: Telegram - 1 word, then 2, then 3, then the whole name; then the poster post
            if client:
                tgr = tg_progressive(client, chans, name)
                if tgr:
                    print(f"   Telegram: {tgr['hits']} posts found  (searched: '{tgr['query']}')")
                tg_names = (tgr or {}).get("names") or []
                for nm in unique(tg_names[:2] + [name])[:3]:
                    info = tg_post_info(client, chans, nm, kind, max_queries=2)
                    if info:
                        break
                names += tg_names
                if main:
                    info = main                              # AnimotionArt wins over the other channels
                persian = (info or {}).get("persian") or (tgr or {}).get("persian")
                if persian and not persian_ok(persian):
                    persian = None                           # an announcement, not a title
                cap_year = (info or {}).get("year") or (tgr or {}).get("year")
                existing, how = library_lookup(unique(names), persian, ctx)
                if existing and any(year_clash(f, existing) for f in g["files"]):
                    existing, how = None, ""                 # another year: a remake
                if existing:
                    print(f"   -> folder found by Telegram: {existing.name}")

            # SOURCES 2...: TMDB -> AniList -> MyAnimeList -> other sites. After each one the
            # folders are searched again with the new names; the first picture / year / Persian name is kept.
            if not existing:
                for label, fn in build_sources(kind):
                    del SITE_LOG[:]
                    try:
                        r = fn(name)
                        if not r and src_title and key(src_title) != key(name):
                            r = fn(src_title)               # the English title TMDB found ('Handbook for Superheroes')
                    except Exception as e:
                        print(f"   {label}: error ({type(e).__name__})")
                        continue
                    if not r:
                        print(f"   {label}: not found")
                        for note in SITE_LOG[:2]:
                            print(f"        {note[:150]}")
                        continue
                    print(f"   {label}: found '{r['title']}'" + (f" ({r['year']})" if r.get("year") else "")
                          + (f"  Persian: {r['persian']}" if r.get("persian") else ""))
                    names += [r["title"]] + list(r.get("alts", []))
                    src_title = src_title or r["title"]
                    src_year = src_year or r.get("year")
                    src_cover = src_cover or r.get("cover_url")
                    if label == "TMDB" and r.get("cover_url"):
                        tmdb_cover = r["cover_url"]         # the official poster beats a site page picture
                    src_persian = src_persian or r.get("persian")
                    existing, how = library_lookup(unique(names), persian or src_persian, ctx)
                    if existing and any(year_clash(f, existing) for f in g["files"]):
                        existing, how = None, ""
                    if existing:
                        print(f"   -> folder found by {label}: {existing.name}")
                        break
            persian = persian or src_persian

            cap = latin_candidates((info or {}).get("text", ""), need) + ((tgr or {}).get("names") or [])
            main_name = [english_title(main["text"], key(name)) or name] if main else []
            eng_candidates = ([src_title] if official_name and src_title else []) + main_name + cap + [src_title, name]
            eng = next((latin_folder_title(x) for x in eng_candidates if latin_folder_title(x) and
                        re.search(r"[A-Za-z]", latin_folder_title(x))), name)
            persian = preferred_persian_title(eng, persian or src_persian)
            year = cap_year or g.get("year") or src_year
            if not year and interactive:
                typed = input(f"   Year of '{name}' was not found. Type it (Enter = no year): ").translate(_DIGITS).strip()
                year = int(typed) if re.fullmatch(r"(19|20)\d\d", typed) else None
            new_name = (safe(eng).replace("&", " and ") + (f"&{safe(persian).replace('&', ' و ')}" if persian else "")
                        + (f" [{year}]" if year else ""))
            new_name = re.sub(r"\s+", " ", new_name)
            print(f"   names: English/Latin = {eng}  |  Persian = {persian or '-'}  |  year = {year or '-'}")

            dest, tag = None, ""
            if existing:
                dest, tag = existing, f"folder found by {how}"
            else:
                sims = similar_folders(unique(names), library)
                if sims and interactive:
                    pick = ask_folder(name, sims, new_name)
                    if pick == "skip":
                        print("   skipped - files stay where they are")
                        continue
                    if pick is not None:
                        dest, tag = pick, "folder chosen by you"
                        add_alias(name, pick.name)
                elif sims:
                    print("   similar folders exist: " + " | ".join(p.name for p in sims))
                    print("   (with --go in a normal window you will be asked which one; or write it in aliases.txt)")
            new = dest is None
            if new:
                dest = base_dir / new_name
                pic = PRIMARY_CHANNEL if main else ("website" if src_cover else "AniList / Telegram")
                tag = f"NEW folder, picture from {pic}"
            library[key(dest.name)] = dest
            library.texts[key(dest.name)] = dest.name
            print(f"   -> {dest.name}   ({len(g['files'])} files, {tag})")
            if not go:
                continue
            dest.mkdir(parents=True, exist_ok=True)
            if new:
                got = False
                tg_pic = (info or {}).get("msg") or (((tgr or {}).get("photo") or (None, None))[1])

                def from_fixed():
                    image = fixed_cover_for(eng)
                    if image is None:
                        return False
                    try:
                        shutil.copyfile(str(image), str(dest / "cover.jpg"))   # new time: the icon is redone
                        return True
                    except OSError as e:
                        print(f"   fixed cover failed ({type(e).__name__}: {e})")
                        return False

                def from_site():
                    for n in unique([eng, name]):
                        r = site_cover(n, dest)
                        if r:
                            return True
                    return False

                def from_tmdb():
                    if not tmdb_cover:
                        return False
                    try:
                        download_cover(tmdb_cover, dest / "cover.jpg")
                        return True
                    except Exception as e:
                        print(f"   picture from TMDB failed ({type(e).__name__})")
                        return False

                def from_source():
                    if not src_cover or src_cover == tmdb_cover:
                        return False
                    try:
                        download_cover(src_cover, dest / "cover.jpg")
                        return True
                    except Exception as e:
                        print(f"   picture from the website failed ({type(e).__name__})")
                        return False

                def from_telegram():
                    if client is None or tg_pic is None:
                        return False
                    return tg_save_poster(client, tg_pic, dest)

                def from_wiki():
                    return kind == "video" and wikipedia_cover(eng, dest)

                def from_imdb():
                    return kind == "video" and imdb_cover(eng, dest)

                def from_main():
                    return bool(main) and primary_picture(client, name, dest)

                # The MAIN poster first: fixed user poster, TMDB official poster, Wikipedia,
                # AniList, then the AnimotionArt poster post, then a site page picture,
                # then the other channels. Logos / screenshots are rejected on the way.
                # --site-cover-first puts the site page picture before AnimotionArt.
                order = [from_fixed, from_tmdb, from_wiki, from_site, from_imdb, from_main, from_source, from_telegram]
                if site_first:
                    order = [from_fixed, from_tmdb, from_source, from_wiki, from_site, from_imdb, from_main, from_telegram]
                for fnc in order:
                    if fnc():
                        got = True
                        break
                if not got:
                    print("   no vertical poster found (you can put one in the folder as cover.jpg)")
                new_dirs.append(dest)
            for f in g["files"]:
                # Keep Season 1/2/... inside the already selected series folder.
                results.append(place_file(f, season_destination(dest, f), src, delete_dups))
    finally:
        if client is not None:
            client.disconnect()
    if not go:
        print("\nPREVIEW ONLY. Nothing moved or created. Add --go to do it.")
        return
    if results:
        report_places(results)
    print("\nSTEP 3: folder icons from the pictures\n")
    cmd_icons(lib, True)



# =====================================================================
#  JOB 10: FIXNAMES  repair folder names made earlier ("Name&زیرنویس اضافه شد [2021]", "Name g&...")
# =====================================================================
def series_dirs(lib):
    """Every series folder (two levels deep, [year] folders are looked into, not listed)."""
    out, lib = [], Path(lib)
    for dirpath, dirnames, _ in os.walk(lib):
        depth = len(Path(dirpath).relative_to(lib).parts)
        if depth <= 2:
            for d in sorted(dirnames):
                if YEAR_FOLDER.match(d) or d.lower() in SKIP_DIRS or is_season_folder_name(d):
                    continue
                out.append(Path(dirpath) / d)
        if depth >= 2:
            dirnames[:] = []
    return out


def clean_folder_name(name):
    """The repaired name, or None if the name is fine. The design  Name&Other name&Persian name [year]  is kept.
    A wrong part after '&' is dropped, never kept as a 'Persian name': an announcement
    ('subtitle added'), a label ('نوع کار', 'مدت زمان ۷۲ دقیقه'), a channel name
    ('آرت انیموشن'), a sentence fragment ('می تونید به صورت'), a single label word
    ('اطلاعات', 'حذفیات') or a rating ('6.5'). A real Persian title stays, also a
    long one ('دفترچه خاطرات یک بچه چلمن کریسمس - فرار'). A stray letter after the
    first English name ('Last Boss g') is removed."""
    m = re.match(r"^(?P<body>[^\[\]]*?)\s*(?P<yr>\[\d{4}\])?\s*$", name)
    if not m:
        return None
    parts = [x.strip() for x in m["body"].split("&")]
    if len(parts) < 2:
        # A raw release folder ('DAVID.2025.720p.WEB-DL.x264.Pahe.Golchindl.DOUBLE',
        # 'Handbok_For_Superhjaltar_2025_1080p_WEB_DL_Farsi_Dubbed@Filiimokam') has no
        # '&...' part to repair, so it kept its download name and no poster search
        # could match it. Give it the same shape as every other folder: 'Title [year]'.
        if not re.search(r"[\u0600-\u06FF]", name) and \
                (QUALITY.search(name) or "@" in name or name.count("_") >= 2):
            title = search_name(name)
            year = last_year(name)
            if len(title) >= 3:
                new = title + (f" [{year}]" if year else "")
                return new if new != name else None
        return None
    out = []
    for i, x in enumerate(parts):
        if i >= 1 and re.fullmatch(r"(?i)(?:imdb\s*)?[\d۰-۹]+(?:[.,][\d۰-۹]+)?(?:\s*/\s*10)?", x):
            continue                                        # a rating ('6.5'), not a name
        fa = len(re.findall(r"[\u0600-\u06FF]", x))
        la = len(re.findall(r"[A-Za-z]", x))
        if fa and la <= fa * 0.2:                           # a Persian part
            y = _FA_NAME_LABEL.sub("", x).strip()
            if _FA_NAME_LABEL.match(x.replace("\u200c", " ")):
                y = _FA_NAME_LABEL.sub("", x.replace("\u200c", " ")).strip()
            y = y.replace("«", "").replace("»", "").strip()
            x = persian_clean(y)
            if not x and y and not _fa_bad_phrase(y.split()) and \
                    not any(fa_word(w) in _FA_NOTICE | _FA_HARD_LABELS for w in y.split()):
                x = y                                       # a long but real title: keep it
            if x and junk_persian(x):
                x = ""
        elif i == 0:
            w = x.split()
            while len(w) > 1 and re.fullmatch(r"[a-z]|[!?.]+", w[-1]):
                w.pop()
            x = " ".join(w)
        if x and x not in out:
            out.append(x)
    if not out:
        return None
    new = re.sub(r"[ ]{2,}", " ", "&".join(out) + (f" {m['yr']}" if m["yr"] else "")).strip()
    return new if new != name else None


def _online_persian(folder):
    """The real Persian title of a series folder from the sites / TMDB, or None.
    -> (persian, source, reached_a_title)  reached_a_title=False means the
    internet did not answer, so nothing is remembered for next time."""
    folder = Path(folder)
    eng, year = search_name(folder.name), last_year(folder.name)
    if len(eng) < 3:
        return None, None, False
    kind = "book" if folder_profile(folder)["kind"] == "book" else "video"
    reached = False
    sources = build_sources(kind)
    names = [eng]
    for _pass in (1, 2):
        # Second pass: search again with the other-language title a source found
        # ('Handbook for Superheroes' from TMDB), so the Persian sites can find
        # the Persian title of a folder named in Swedish / Japanese / ...
        for label, fn in sources:
            for query in list(names):
                try:
                    r = fn(query)
                except Exception:
                    continue
                if not r:
                    continue
                reached = True
                if year and r.get("year") and abs(int(r["year"]) - year) > 1:
                    continue                                # another year: a remake, not this folder
                for t in [r.get("title")] + list(r.get("alts") or []):
                    t = latin_folder_title(t or "")
                    if t and key(t) not in [key(x) for x in names] and len(names) < 3:
                        names.append(t)
                p = preferred_persian_title(eng, r.get("persian"))
                if p:
                    return p, label, True
        if len(names) == 1:
            break                                           # no other title was found: nothing new to try
    return None, None, reached


def cmd_fixnames(lib, go, online=True):
    """Repair wrong folder names. A wrong '&...' part is dropped; then, when the
    folder has no Persian title left, the real Persian title is looked up online
    and added ('English&Persian [year]') - and when none exists, the name stays
    English only. Answers are remembered in persian_cache.json (settings folder),
    so a title with no Persian name is not searched again every run."""
    cache_file = APP_DIR / "persian_cache.json"
    try:
        cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    except (OSError, ValueError):
        cache = {}

    def lookup(d):
        if d.name in cache:
            return cache[d.name].get("persian"), cache[d.name].get("src")
        print(f"   looking for the Persian title of: {d.name}", flush=True)
        p, src, reached = _online_persian(d)
        if reached or p:
            cache[d.name] = {"persian": p, "src": src}
            try:
                APP_DIR.mkdir(exist_ok=True)
                cache_file.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
            except OSError:
                pass
        return p, src

    todo = []
    for d in series_dirs(lib):
        n = clean_folder_name(d.name)
        base = n or d.name
        if online and not re.search(r"[\u0600-\u06FF]", base):
            p, src = lookup(d)
            if p:
                m = re.match(r"^(?P<body>[^\[\]]*?)\s*(?P<yr>\[\d{4}\])?\s*$", base)
                n = (m["body"].strip() + f"&{safe(p).replace('&', ' و ')}"
                     + (f" {m['yr']}" if m and m["yr"] else ""))
                print(f"   Persian title found ({src}): {p}")
        if n and n != d.name:
            todo.append((d, n))
    print(f"{len(todo)} folder names to repair.\n")
    for d, n in todo:
        print(f"   {d.name}\n      ->  {n}")
    if not todo:
        return
    if not go:
        print("\nPREVIEW ONLY. Nothing renamed. Add --go to rename.")
        return
    done = merged = 0
    for d, n in todo:
        target = d.with_name(safe(n))
        try:
            if target.exists() and target.resolve() != d.resolve():     # a folder with the right name exists: merge
                for f in list(d.iterdir()):
                    if (target / f.name).exists():
                        print(f"   SKIP (already inside {target.name}): {f.name}")
                        continue
                    shutil.move(str(f), str(target / f.name))
                try:
                    d.rmdir()
                except OSError:
                    print(f"   left (not empty): {d.name}")
                merged += 1
            else:
                d.rename(target)
                done += 1
        except OSError as e:
            print(f"   FAILED {d.name}: {e}")
    print(f"\nDone. Renamed: {done} | merged into an existing folder: {merged}")


# =====================================================================
#  JOB 8: AIRING  finished or still airing? weekly schedule? (AniList)
# =====================================================================
AIR_QUERY = ("query($s:String){Page(perPage:8){media(search:$s,type:ANIME){title{romaji english} synonyms "
             "status episodes format startDate{year} nextAiringEpisode{episode airingAt}}}}")
AIR_TEXT = {"FINISHED": "FINISHED", "RELEASING": "AIRING NOW", "NOT_YET_RELEASED": "NOT STARTED YET",
            "HIATUS": "ON HIATUS", "CANCELLED": "CANCELLED"}


def al_air(name):
    body = json.dumps({"query": AIR_QUERY, "variables": {"s": name}}).encode()
    req = Request("https://graphql.anilist.co", data=body, headers={**UA, "Content-Type": "application/json"})
    return json.load(OPENER.open(req, timeout=15))["data"]["Page"]["media"]


def air_status(folder_name):
    """-> (anime dict or None, reached_internet).  Prefers the entry with the same year as the folder."""
    name, fyear = search_name(folder_name), last_year(folder_name)
    if len(name) < 3:
        return None, True
    want, top = skey(name), None
    for q in query_variants(name)[:2]:
        try:
            items = al_air(q)
            time.sleep(0.8)
        except Exception:
            return None, False
        for it in items:
            t = it["title"]
            titles = [x for x in [t.get("romaji"), t.get("english")] + (it.get("synonyms") or []) if x]
            score = max((SequenceMatcher(None, want, skey(x)).ratio() for x in titles), default=0)
            if score < MIN_SCORE and len(want) >= 6 and any(want in skey(x) for x in titles):
                score = MIN_SCORE
            if score < MIN_SCORE:
                continue
            same_year = bool(fyear and (it.get("startDate") or {}).get("year") == fyear)
            rank = (same_year, score)
            if top is None or rank > top[0]:
                top = (rank, it)
        if top:
            break
    return (top[1] if top else None), True


def count_videos(folder):
    n, folder = 0, Path(folder)
    for dirpath, dirnames, files in os.walk(folder):
        if len(Path(dirpath).relative_to(folder).parts) >= 2:
            dirnames[:] = []
        n += sum(1 for f in files if Path(f).suffix.lower() in VIDEO)
    return n


def cmd_airing(lib, only_airing=False):
    folders = [p for p in scan_library(lib).folders() if p.name not in ("good", "broken", "duplicates")]
    folders = sorted(folders, key=lambda x: x.name.lower())
    print(f"Checking {len(folders)} series folders on AniList (finished or still airing) ...\n")
    rows, counts = [], {}
    for p in folders:
        it, reached = air_status(p.name)
        if not reached:
            print("AniList is not reachable (try --noproxy or a VPN). Stopped.")
            break
        have = count_videos(p)
        if it is None:
            status, total, nxt = "UNKNOWN", "", ""
            line = "not found on AniList (or not an anime)"
        else:
            status = AIR_TEXT.get(it.get("status"), it.get("status") or "UNKNOWN")
            total = it.get("episodes") or ""
            nx = it.get("nextAiringEpisode")
            nxt = ""
            if nx and nx.get("airingAt"):
                when = time.strftime("%a %Y-%m-%d %H:%M", time.localtime(nx["airingAt"]))
                nxt = f"episode {nx['episode']} on {when}"
            line = status + (f" | {total} episodes" if total else " | episode count not fixed yet")
            if nxt:
                line += f" | WEEKLY: next = {nxt}"
            elif status == "AIRING NOW":
                line += " | no date announced"
            if have and total:
                line += f" | you have {have} files" + (" (COMPLETE)" if have >= int(total) else f" ({int(total) - have} missing)")
        counts[status] = counts.get(status, 0) + 1
        rows.append([p.name, status, total, have, nxt])
        if only_airing and status != "AIRING NOW":
            continue
        print(f"{p.name}\n      {line}")
    out = Path(lib) / "airing_status.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["folder", "status", "episodes", "files_you_have", "next_episode"])
        w.writerows(rows)
    print("\n" + " | ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    print(f"Full list saved: {out}")
    print("(AniList dates are in your local time and can change a little; a delay is possible.)")


# =====================================================================
#  JOB 9: EPISODES  which episodes are missing inside each series folder?
# =====================================================================
def episode_numbers(stem, title=""):
    """-> (season, [episode numbers]) read from a file name, or None.
    title = the series name; when it ends in a number ("Toy Story 4") that number is not an episode."""
    s = stem.translate(_DIGITS).replace("_", " ")
    if " " not in s.strip() or s.count(".") >= 2:
        s = s.replace(".", " ")
    raw = s
    s = re.sub(r"[\[\(][^\]\)]*[\]\)]", " ", s)                       # [Group] [1080p] [ABCD1234]
    s = re.sub(r"\d{3,4}x\d{3,4}", " ", s)                              # 1920x1080
    s = QUALITY.sub(" ", s)
    s = re.sub(r"(?<![A-Za-z\d])(?:19|20)\d{2}(?![A-Za-z\d])", " ", s)   # a year is not an episode
    words = re.findall(r"[A-Za-z0-9]+", title)
    if words and words[-1].isdigit():
        s = re.sub(r"(?i)(?<![A-Za-z0-9])" + r"[^A-Za-z0-9]*".join(words) + r"(?![A-Za-z0-9])", " ", s)
    season = season_number(stem) or 1                                   # also "فصل ۲"
    s = re.sub(r"(?i)(?:فصل|(?<![A-Za-z])season)[\s._-]*\d{1,2}(?![A-Za-z\d])", " ", s)
    m = re.search(r"(?<![A-Za-z])[Ss](\d{1,2})[\s._-]*[Ee][Pp]?[\s._-]*(\d{1,4})(?!\d)", s)
    if m:
        return int(m.group(1)), [int(m.group(2))]
    m = re.search(r"(?<!\d)(\d{1,2})x(\d{1,3})(?!\d)", s)
    if m:
        return int(m.group(1)), [int(m.group(2))]
    m = re.search(r"(?<![A-Za-z])[Ee][Pp]?\.?\s*(\d{1,4})\s*[-~]\s*[Ee]?[Pp]?\.?\s*(\d{1,4})(?!\d)", s)
    if m and 0 <= int(m.group(2)) - int(m.group(1)) < 200:                # E01-E12 (a batch file)
        return season, list(range(int(m.group(1)), int(m.group(2)) + 1))
    for pat in (r"(?<![A-Za-z])(?:[Ee]pisode|[Ee][Pp]?)[\s._-]*(\d{1,4})(?![A-Za-z\d])",
                r"\u0642\u0633\u0645\u062a[\s._-]*(\d{1,4})(?!\d)",          # Persian word for "episode"
                r"\s-\s*(\d{1,4})(?:v\d)?(?![A-Za-z\d])",
                r"\s(\d{1,3})(?:v\d)?\s*$"):
        m = re.search(pat, s)
        if m:
            return season, [int(m.group(1))]
    m = re.search(r"[\[\(](\d{1,3})(?:v\d)?[\]\)]", raw)                     # "Show [05] [1080p]"
    return (season, [int(m.group(1))]) if m else None


def ranges_text(nums):
    nums, out = sorted(set(nums)), []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ", ".join(out)


def folder_episodes(folder):
    """-> ({season: set(episodes)}, [files without a number])"""
    seasons, nonum, folder = {}, [], Path(folder)
    for dirpath, dirnames, files in os.walk(folder):
        if len(Path(dirpath).relative_to(folder).parts) >= 2:
            dirnames[:] = []
        for f in files:
            if Path(f).suffix.lower() not in VIDEO:
                continue
            r = episode_numbers(Path(f).stem, search_name(folder.name))
            if r:
                seasons.setdefault(r[0], set()).update(r[1])
            else:
                nonum.append(f)
    return seasons, nonum


def cmd_episodes(root, only_airing=False, single=False, online=True):
    root = Path(root)
    folders = [root] if single else sorted((p for p in scan_library(root).folders()
                                            if p.name not in ("good", "broken", "duplicates")),
                                           key=lambda x: x.name.lower())
    print(f"Checking episodes in {len(folders)} folder(s) ...\n")
    rows, total_missing, checked = [], 0, 0
    for p in folders:
        seasons, nonum = folder_episodes(p)
        if not seasons:
            continue
        it = None
        if online:
            it, reached = air_status(p.name)
            if not reached:
                print("AniList is not reachable - checking only for holes between the episodes you have "
                      "(try --noproxy or a VPN).\n")
                online = False
        status = (it or {}).get("status")
        if only_airing and status != "RELEASING":
            continue
        total = (it or {}).get("episodes")
        nx = (it or {}).get("nextAiringEpisode")
        end, note = None, ""
        if status == "RELEASING" and nx:
            end = nx["episode"] - 1
            note = f"aired so far: {end}" + (f" of {total}" if total else "")
        elif status == "FINISHED" and total:
            end, note = int(total), f"finished, {total} episodes"
        elif it:
            note = AIR_TEXT.get(status, status or "") + ", number of aired episodes unknown"
        else:
            note = ("not found on AniList" if online else "no internet check") + " - only holes between your episodes are checked"
        multi = len(seasons) > 1
        miss = []                                            # (season label, [numbers])
        for sn, have in sorted(seasons.items()):
            top = max(have)
            if end and not multi:
                top = max(top, end)
            gone = sorted(set(range(1, top + 1)) - have)
            if gone:
                miss.append((f"season {sn}" if multi else "", gone))
        checked += 1
        have_txt = "; ".join((f"S{sn}: " if multi else "") + ranges_text(h) for sn, h in sorted(seasons.items()))
        print(f"{p.name}   ({note})")
        print(f"   you have: {have_txt}")
        if miss:
            for label, gone in miss:
                total_missing += len(gone)
                word = "episode" if len(gone) == 1 else "episodes"
                print(f"   MISSING {label + ' ' if label else ''}{word}: {ranges_text(gone)}")
                rows.append([p.name, label, ranges_text(gone), len(gone)])
            if status == "RELEASING" and end and not multi and end in miss[0][1]:
                print(f"   (episode {end} aired very recently - it may not be released yet)")
        else:
            print("   OK - nothing missing")
        if multi:
            print("   (several seasons in one folder: only holes inside each season are checked)")
        if nonum:
            print(f"   {len(nonum)} video file(s) without an episode number were not counted")
    out = root / "missing_episodes.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["folder", "season", "missing_episodes", "count"])
        w.writerows(rows)
    print(f"\nChecked: {checked} | Folders with missing episodes: {len(rows)} | Missing episodes: {total_missing}")
    print(f"Full list saved: {out}")


from collections import Counter


SEQUEL_WORDS = {"season", "part", "cour", "ii", "iii", "iv", "2nd", "3rd", "4th", "final", "ova", "movie", "special"}


COMIC_TEXT = re.compile(r"manhwa|manhua|manga|webtoon|مانهوا|مانگا|وبتون", re.I)           # words of a comics post


SMALL_WORDS = {"of", "the", "a", "an", "and", "to", "no", "wa", "ga", "wo", "ni", "de", "in", "on", "for", "with", "g"}


def tg_terms(name):
    """What a person types in the Telegram search box: the whole name first, then parts of it."""
    words = [w for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9']*", re.sub(r"[^\x00-\x7F]", " ", name))
             if not YEAR.fullmatch(w)]
    out = []

    def add(ws):
        t = " ".join(ws).strip()
        if len(t) >= 4 and any(len(w) >= 3 for w in ws) and t.lower() not in {x.lower() for x in out}:
            out.append(t)
    add(words)                                               # the whole name
    if len(words) > 4:
        add(words[:4])
    if len(words) > 3:
        add(words[:3])
    big = [w for w in words if w.lower() not in SMALL_WORDS]
    if big != words:
        add(big)                                             # without of / the / no / ga ...
    if len(words) > 2:
        add(words[:2])
    if len(big) > 2:
        add(big[-2:])                                        # the last words
    if len(words) > 1:
        add(["_".join(words[:4])])                           # hashtag form: #Kinomi_Master
    if words:
        strong = max(words, key=len)                         # one strong word
        if len(strong) >= 5:
            add([strong])
    for v in query_variants(" ".join(words)):
        add(v.split())
    return out[:8]


TG_TRANSIENT = {"RpcCallFailError", "RpcMcgetFailError", "ServerError", "InternalServerError", "RpcTimeoutError"}


def tg_list(c, ent, **kw):
    """All posts of one search / one stretch of history. When Telegram answers 'internal issues' or the
    connection hiccups: wait a little and ask again (3 tries)."""
    last = None
    for attempt in range(3):
        try:
            out = []
            for m_ in c.iter_messages(ent, **kw):
                out.append(m_)
                if len(out) % 1000 == 0:
                    print(f"      ... {len(out)} posts read")
            return out
        except Exception as e:
            last = e
            name = type(e).__name__
            if name in ("FloodWaitError", "SlowModeWaitError") and getattr(e, "seconds", 0):
                print(f"   Telegram asks to wait {e.seconds}s ...")
                time.sleep(e.seconds + 1)
            elif name in TG_TRANSIENT or isinstance(e, (TimeoutError, ConnectionError)):
                print(f"   Telegram hiccup ({name}) - asking again ...")
                time.sleep(3 * (attempt + 1))
            else:
                raise
    raise last


def tg_filters():
    """Search videos, then files, then everything (file names are found best with the media filters)."""
    try:
        from telethon.tl.types import InputMessagesFilterVideo, InputMessagesFilterDocument
        return [InputMessagesFilterVideo, InputMessagesFilterDocument, None]
    except Exception:
        return [None]


def post_score(text, name, year, kind):
    """How sure are we that a caption is about the series? 0 = no, 1 = weak, 2 = good, 3 = the whole name is in it."""
    nt, pt = tokstr(name, True).split(), tokstr(text).split()
    if not nt or not pt:
        return 0
    if kind == "video" and COMIC_TEXT.search(text):
        return 0
    cy = caption_year(text)
    if year and cy and abs(cy - year) > 1:
        return 0
    body = " " + " ".join(pt) + " "
    if len(nt) == 1:                                         # one-word names ("Avengers"): a title line that is ONLY this word
        for line in text.splitlines()[:6]:                   # ("Avengers: Doomsday" / "Next Avengers" are other films)
            if tokstr(line).split() == nt:
                return 2
        return 0
    if " " + " ".join(nt) + " " in body:
        return 3
    if " " + " ".join(nt[:3]) + " " in body:
        return 2
    if len(nt) >= 3 and set(nt) <= set(pt):
        return 1
    return 0


# =====================================================================
#  JOB 10: FETCH  missing episodes / chapters -> your Telegram Saved Messages
# =====================================================================

CH_NUM = re.compile(r"(?<![A-Za-z])(?:[Cc]hapter|[Cc]h)\.?[\s._-]*(\d{1,4}(?:\.\d+)?)(?![A-Za-z\d])")
FETCH_STATE = APP_DIR / "fetched.json"
FETCH_LIMIT = 300        # messages read per channel for one series
FETCH_DELAY = 2          # seconds between two forwards (keeps your account safe)
FETCH_MATCH = 0.85       # how much alike two series names must be (0 - 1)
FETCH_SUFFIX = (VIDEO | BOOKS)


def item_numbers(stem, title=""):
    """-> (season, [numbers]) for an episode OR a chapter, or None. (Ch12.5 style half chapters are skipped.)"""
    s = stem.translate(_DIGITS).replace("_", " ")
    m = CH_NUM.search(s)
    if m:
        return None if "." in m.group(1) else (1, [int(m.group(1))])
    return episode_numbers(stem, title)


def folder_info(folder):
    """-> ({season: set(numbers)}, Counter(series names), usual quality, [files], "video" or "book")"""
    seasons, names, quals, files_, kinds = {}, Counter(), Counter(), [], Counter()
    folder = Path(folder)
    for dirpath, dirnames, files in os.walk(folder):
        if len(Path(dirpath).relative_to(folder).parts) >= 2:
            dirnames[:] = []
        for f in files:
            if Path(f).suffix.lower() not in FETCH_SUFFIX:
                continue
            stem = Path(f).stem
            r = item_numbers(stem, search_name(folder.name))
            if not r:
                continue
            seasons.setdefault(r[0], set()).update(r[1])
            kinds["video" if Path(f).suffix.lower() in VIDEO else "book"] += 1
            files_.append(Path(dirpath) / f)
            nm = series_name(stem)
            if nm and key(nm):
                names[nm] += 1
            q = re.search(r"(?<!\d)(\d{3,4})p", stem, re.I)
            if q:
                quals[int(q.group(1))] += 1
    kind = "video" if kinds["video"] >= kinds["book"] else "book"
    return seasons, names, (quals.most_common(1)[0][0] if quals else None), files_, kind


FETCH_HISTORY = 3000     # posts read around the series post (or the newest posts) when the search shows no files
FETCH_BEFORE = 200       # ... starting this many posts BEFORE the oldest post the search found


def msg_names(m):
    """Names to read from a channel post: the file name first, then the first caption lines (+ the file type)."""
    f = getattr(m, "file", None)
    if not f:
        return []
    out, ext = [], (getattr(f, "ext", "") or "").lower()
    name = getattr(f, "name", "") or ""
    if name:
        out.append(name)
    if ext:
        lines = [l.strip().replace("/", " ").replace("\\", " ")
                 for l in (getattr(m, "message", "") or "").splitlines() if l.strip()]
        out.extend(l + ext for l in lines[:3])
    return out


def read_post(m, season, accept):
    """-> (series key, [numbers], quality) read from a channel post, or None.
    Videos are only taken for video folders, archives only for chapter folders (so subtitle .zip files are ignored)."""
    for text in msg_names(m):
        if Path(text).suffix.lower() not in accept:
            continue
        stem = Path(text).stem
        nm = series_name(stem)
        r = item_numbers(stem)
        if not nm or not key(nm) or not r or r[0] != season:
            continue
        q = re.search(r"(?<!\d)(\d{3,4})p", stem, re.I)
        return key(nm), r[1], (int(q.group(1)) if q else 0)
    return None


def key_score(k, want):
    """0 = other series | 1.x = our name is inside a longer name | 2.x = (almost) the same name"""
    r = SequenceMatcher(None, k, want).ratio()
    if r >= FETCH_MATCH:
        return 2 + r
    if len(want) >= 6 and want in k:
        return 1 + len(want) / len(k)
    return 0


def best_groups(groups, want):
    """Of the series names found in one channel keep the ones that are our series (the closest name wins)."""
    scored = {k: key_score(k, want) for k in groups}
    scored = {k: s for k, s in scored.items() if s}
    if not scored:
        return []
    top = max(scored.values())
    return [k for k, s in scored.items() if (s >= 2 if top >= 2 else s == top)]


# ---------------- index posts:  "480p : 1 | 2 | 3 ... 12"  (every number is a link to that episode) ----------------
TME = re.compile(r"t\.me/(?:c/(\d+)|([A-Za-z][A-Za-z0-9_]{3,}))/(\d+)")
QP = re.compile(r"(?<!\d)(\d{3,4})p", re.I)


class LazyRef:
    """An episode we only know by its link: the post is opened when it is really forwarded."""
    def __init__(self, chan, mid):
        self.chan, self.mid = chan, mid

    def get(self, client):
        return client.get_messages(self.chan, ids=self.mid)


def post_links(m):
    """Links of an index post, like  'Name: 1080p Hardsub'  followed by  '1 | 2 | 3 | ... | 12'.
    -> [(episode number, channel, message id, heading line)]"""
    text = getattr(m, "message", "") or ""
    try:
        pairs = list(m.get_entities_text())
    except Exception:
        return []
    out = []
    for ent, label in pairs:
        mm = TME.search(getattr(ent, "url", None) or "")
        t = (label or "").strip().translate(_DIGITS)
        if not mm or not t.isdigit() or len(t) > 4:
            continue
        chan = int("-100" + mm.group(1)) if mm.group(1) else mm.group(2)
        before = text.encode("utf-16-le")[: (getattr(ent, "offset", 0) or 0) * 2].decode("utf-16-le", "ignore")
        heads = [l.strip() for l in before.splitlines() if QP.search(l)]
        out.append((int(t), chan, int(mm.group(3)), heads[-1] if heads else ""))
    return out


def heading_quality(h):
    m = QP.search(h or "")
    return int(m.group(1)) if m else 0


def pick_link_group(groups, quality, hard):
    """Which row of links?  The same hardsub/softsub kind as your files, then the quality next to yours
    (the same or the next higher one), then no x265."""
    def score(h):
        q = heading_quality(h)
        hs = "هاردساب" in h or "hardsub" in h.lower()
        up = q >= (quality or 0)
        return (hard is None or hs == hard, up, -q if up else q, "265" not in h and "hevc" not in h.lower(), len(groups[h]))
    return max(groups, key=score)


def cmd_fetch(roots, go=False, from_start=False, deep=False, history=None):
    hist = history or FETCH_HISTORY
    reach = history or 20000                       # how far after the series post the episodes are looked for
    if not TG_CFG.exists():
        print("Run first:   python anime_all.py telegram-setup")
        return
    c = tg_client()
    if c is None:
        return
    extra = configured_channels()
    state = set()
    if FETCH_STATE.exists():
        try:
            state = set(json.loads(FETCH_STATE.read_text(encoding="utf-8")))
        except Exception:
            pass

    paths = set()
    for r in roots:
        paths.update(p for p in scan_library(r).values() if p.name.lower() not in ("good", "broken", "duplicates"))
    folders = sorted((p for p in paths if not any(q != p and q in p.parents for q in paths)),
                     key=lambda x: x.name.lower())
    print(f"Checking {len(folders)} series folder(s) in Telegram ..."
          f"{'' if go else '   (PREVIEW: nothing is forwarded, add --go)'}\n")

    filters = tg_filters()
    total = sent = 0
    jobs = []
    for p in folders:
        seasons, names, quality, files_, kind = folder_info(p)
        jobs += [(p, sn, have, names, quality, files_, kind) for sn, have in sorted(seasons.items())]
    for p, season, have, names, quality, files_, kind in jobs:
        state_key = f"{p.name}|" if season == 1 else f"{p.name}|S{season}|"
        label = p.name if season == 1 else f"{p.name}  (season {season})"
        accept = VIDEO if kind == "video" else BOOKS
        readable = names.most_common(1)[0][0] if names else tidy(p.name)
        want = key(readable)
        if not want:
            continue
        handles = file_handles(files_)
        source = {x.lower() for x in handles}
        terms = tg_terms(readable)
        print(f"   searching Telegram for: {' | '.join(terms[:4])}{' ...' if len(terms) > 4 else ''}")
        found = {}                                    # number -> [(channel rank, quality, message)]
        stat, samples = {}, {}                        # to explain "not found"
        url_seen = []                                 # links found inside posts that mention the series
        hard = True if any("هاردساب" in s or "hardsub" in s.lower() for s in [p.name] + [f.name for f in files_]) else None

        def take(h, rank, messages, ent=None, store=None):
            """Read posts. store = remember where the search found posts about this series (chat -> oldest post)."""
            n = named = link_hit = mention = 0
            groups, ex = {}, []
            for m in messages:
                n += 1
                nms = msg_names(m)
                named += 1 if nms else 0
                if len(ex) < 3:
                    ex.append(nms[0] if nms else ((getattr(m, "message", "") or "")[:50].replace("\n", " ") or "-"))
                if store is not None:
                    cid = ent if ent is not None else getattr(m, "chat_id", None)
                    mid = getattr(m, "id", None)
                    if cid is not None and mid is not None:
                        a_ = store.setdefault(cid, {"n": 0, "min": mid})
                        a_["n"] += 1
                        a_["min"] = min(a_["min"], mid)
                r = read_post(m, season, accept)
                if r:
                    for num in r[1]:
                        groups.setdefault(r[0], {}).setdefault(num, []).append((r[2], m))
                if post_score(getattr(m, "message", "") or "", readable, None, kind) >= 3:
                    mention += 1                             # the text names the series (cover / info / index post)
                    try:
                        for ent_, _lab in m.get_entities_text():
                            u_ = getattr(ent_, "url", None)
                            if u_ and u_ not in url_seen and len(url_seen) < 4:
                                url_seen.append(u_)
                    except Exception:
                        pass
                lk = post_links(m)                           # an index post: every number links to an episode
                said = season_number(getattr(m, "message", "") or "")
                if (said or 1) != season:
                    lk = []                                  # links of another season
                if len(lk) >= 3 and post_score(getattr(m, "message", "") or "", readable, None, kind) >= 3:
                    rows = {}
                    for num, cref, mid, heading in lk:
                        rows.setdefault(heading, {})[num] = (cref, mid)
                    pick = pick_link_group(rows, quality, hard)
                    for num, (cref, mid) in rows[pick].items():
                        found.setdefault(num, []).append((rank + 5, heading_quality(pick), LazyRef(cref, mid)))
                        link_hit += 1
            hit = link_hit
            for k in best_groups(groups, want):
                for num, opts in groups[k].items():
                    for q, m in opts:
                        found.setdefault(num, []).append((rank, q, m))
                        hit += 1
            s = stat.setdefault(h, {"searches": 0, "posts": 0, "named": 0, "hit": 0, "mention": 0})
            s["searches"] += 1
            s["posts"] += n
            s["named"] += named
            s["hit"] += hit
            s["mention"] += mention
            if len(samples.setdefault(h, [])) < 3:
                samples[h].extend(ex[:3 - len(samples[h])])
            return hit

        def ladder(h, ent, rank, key_ent=None, store=None, small=False):
            """Like a person: the whole name first, then parts of it; videos, then files, then everything."""
            for term in (terms[:2] if small else terms):
                got = 0
                for flt in ([None] if small else filters):
                    try:
                        got += take(h, rank, tg_list(c, ent, search=term, filter=flt, limit=FETCH_LIMIT),
                                    ent=key_ent, store=store)
                    except Exception as e:
                        print(f"   Telegram: {h} skipped ({type(e).__name__})")
                        return got
                    time.sleep(0.8)
                if got:
                    return got
            return 0

        def around(h, rank, ent, store, limit):
            """The search showed the cover / info post: the episodes are posted AFTER it, spread over the weeks the
            series aired.  Read forward in steps of 1000 posts; stop when the channel ends, or when episodes were
            found and 3000 posts passed without another one, or after `limit` posts."""
            print(f"   ... reading the posts after the series post ({h}), at most {limit}")
            pos = max(store[ent]["min"] - FETCH_BEFORE, 0)
            total, last_hit, got = 0, None, 0
            while total < limit:
                chunk = tg_list(c, ent, limit=min(1000, limit - total), offset_id=pos, reverse=True)
                if not chunk:
                    break
                hit = take(f"{h} (posts around the series post)", rank, chunk)
                got += hit
                total += len(chunk)
                if hit:
                    last_hit = total
                new_pos = max((getattr(m, "id", 0) or 0) for m in chunk)
                if new_pos <= pos or len(chunk) < 1000:
                    break
                pos = new_pos
                if last_hit is not None and total - last_hit >= 3000:
                    break
            return got

        # 1) ALL your chats - exactly what you do in the search box of the Telegram app
        glob = {}
        ladder("all your chats", None, 50, store=glob)
        # 2) the channels the files came from
        chan = {}
        for h in handles:
            if found and not deep:
                break
            ent, anc = _tg_target(h), {}
            ladder(f"@{h}", ent, 0, key_ent=ent, store=anc)
            chan[h] = (ent, anc)
        # 3) the other channels of your list (whole name, plain search)
        if not found:
            for h in all_channels(handles, extra):
                if h.lower() in source:
                    continue
                ladder(f"@{h}", _tg_target(h), 40, small=True)
                if found:
                    break
        # 4) last chance: read the posts around the cover / info post, or the newest posts
        if not found:
            try:
                for h, (ent, anc) in chan.items():
                    if ent in anc:
                        around(f"@{h}", 0, ent, anc, reach)
                    else:
                        print(f"   ... reading the newest {hist} posts of @{h}")
                        take(f"@{h} (newest posts)", 0, tg_list(c, ent, limit=hist))
                    if found:
                        break
                if not found:
                    for cid in [k for _, k in sorted(((v["n"], k) for k, v in glob.items()), reverse=True)[:2]]:
                        around(f"chat {cid}", 99, cid, glob, min(reach, 5000))
                        if found:
                            break
            except Exception as e:
                print(f"   Telegram: reading posts failed ({type(e).__name__})")

        if not found:
            print(f"[?] not found in Telegram: {label}   (searched: {' | '.join(terms)})")
            others = 0
            for k, s in stat.items():
                if k == "all your chats" or k.lstrip("@").split(" ")[0].lower() in source or k.startswith("chat "):
                    print(f"      {k} -> {s['searches']} searches, {s['posts']} posts seen, "
                          f"{s['named']} with a file, {s['mention']} mention the name, {s['hit']} match")
                    if samples.get(k):
                        print("      posts seen there, for example: " + " ;  ".join(samples[k]))
                else:
                    others += 1
            if others:
                print(f"      (+{others} other channels searched: nothing)")
            if not source:
                print("      (no @channel name in your file names)")
            if url_seen:
                print("      links inside the posts that mention the name, for example:  " + "   ".join(url_seen))
            print("      Tip: read even deeper with   python anime_all.py fetch --history 60000")
            continue
        start = 0 if from_start else min(have)
        missing = sorted(n for n in found if n > start and n not in have)
        missing = [n for n in missing if f"{state_key}{n}" not in state]
        if not missing:
            print(f"[OK] nothing to fetch: {label}   (you have up to {max(have)})")
            continue
        print(f"[+] {label}\n      you have: {ranges_text(have)} | Telegram has up to {max(found)} | "
              f"MISSING: {ranges_text(missing)}")
        for n in missing:
            total += 1
            if not go:
                continue
            best = sorted(found[n], key=lambda o: ((quality is not None and o[1] != quality), -o[1], o[0]))[0][2]
            if isinstance(best, LazyRef):                    # we only had the link: open the post now
                try:
                    best = best.get(c)
                except Exception as e:
                    print(f"      could not open the post of {n}: {type(e).__name__}")
                    continue
                if best is None:
                    print(f"      the link of {n} is broken (post not found)")
                    continue
            try:
                c.forward_messages("me", best)
                sent += 1
                state.add(f"{state_key}{n}")
                FETCH_STATE.write_text(json.dumps(sorted(state), ensure_ascii=False), encoding="utf-8")
                time.sleep(FETCH_DELAY)
            except Exception as e:
                print(f"      could not forward {n}: {type(e).__name__} (the channel may block forwarding)")
    print(f"\nMissing files found: {total}" + (f" | forwarded to Saved Messages: {sent}" if go else ""))
    if not go and total:
        print("Looks right? Run the same command with --go.")


# =====================================================================
#  JOB 11: DUPES  the same series in two folders  ->  merge (preview first)
# =====================================================================
JUNK_FILES = {"desktop.ini", "thumbs.db", "folder_icon.ico"}


def folder_profile(folder):
    kinds, names, nums, count = Counter(), Counter(), set(), 0
    for dirpath, dirnames, files in os.walk(folder):
        if len(Path(dirpath).relative_to(folder).parts) >= 1:
            dirnames[:] = []
        for f in files:
            s = Path(f).suffix.lower()
            if s not in WANTED:
                continue
            count += 1
            kinds["book" if s in BOOKS else "video"] += 1
            stem = Path(f).stem
            nm = series_name(stem)
            if nm and len(key(nm)) >= 3:
                names[key(nm)] += 1
            r = item_numbers(stem)
            if r:
                nums.update((r[0], n) for n in r[1])
    return {"kind": kinds.most_common(1)[0][0] if kinds else None,
            "fkey": names.most_common(1)[0][0] if names else "", "nums": nums, "count": count}


def season_tag(name):
    return tuple(w for w in tokstr(name, True).split() if w.isdigit() or w in SEQUEL_WORDS)


def same_series(a, ia, b, ib):
    """Why two folders are the same series (text), "OVERLAP" (looks the same but both hold the same numbers), or None."""
    ka, kb = key(a.name), key(b.name)
    if len(ka) >= 3 and ka == kb:
        return "same name"
    if season_tag(a.name) != season_tag(b.name):               # Season 1 and Season 2 are two folders on purpose
        return None
    why = None
    for x, y in ((ia["fkey"], kb), (ib["fkey"], ka), (ia["fkey"], ib["fkey"])):
        if x and len(x) >= 5 and x == y:
            why = "the files inside use the same series name"
    if not why:
        for s, l in ((a, b), (b, a)):
            ts, tl = tokstr(s.name, True).split(), tokstr(l.name, True).split()
            if len(ts) >= 2 and len("".join(ts)) >= 8 and len(tl) - len(ts) >= 3 and tl[:len(ts)] == ts:
                why = "one name is the beginning of the other"
    if not why:
        return None
    na, nb = ia["nums"], ib["nums"]
    if min(len(na), len(nb)) >= 3 and len(na & nb) >= 0.6 * min(len(na), len(nb)):
        return "OVERLAP"
    return why


def merge_folder(src, dst):
    """Move everything from src into dst, never overwrite, never lose a file. -> (moved, left, removed_folder)
    Only Windows decoration files and exact copies (same content) are removed."""
    src, dst = Path(src), Path(dst)
    moved = left = 0
    had_picture = any(x.suffix.lower() in IMAGES for x in dst.iterdir() if x.is_file())
    for dirpath, dirnames, files in os.walk(src, topdown=False):
        rel = Path(dirpath).relative_to(src)
        for f in files:
            sp = Path(dirpath) / f
            if f.lower() in JUNK_FILES:
                continue
            tp = dst / rel / f
            picture = sp.suffix.lower() in IMAGES
            if tp.exists() and picture and same_file(sp, tp):
                _remove_file(sp)                                 # exactly the same picture is already there
                continue
            second_poster = (picture and had_picture and rel == Path(".")
                             and any(w in sp.stem.lower() for w in ICON_PREFER))
            if tp.exists() and not second_poster and not (picture and rel == Path(".")):
                left += 1
                continue
            if tp.exists() or second_poster:
                # the other folder's own poster: keep it under a name that is never picked as the poster
                tp = dst / f"old_picture{sp.suffix.lower()}"
                if tp.exists():
                    tp = unique_path(tp)
            tp.parent.mkdir(parents=True, exist_ok=True)
            try:
                _put_attr(sp, 0x80)                              # Windows: not hidden / read-only
            except Exception:
                pass
            shutil.move(str(sp), str(tp))
            moved += 1
        rest = os.listdir(dirpath)
        if rest and all(f.lower() in JUNK_FILES for f in rest):
            for f in rest:
                _remove_file(Path(dirpath) / f)
        try:
            Path(dirpath).rmdir()
        except OSError:
            pass
    return moved, left, not src.exists()


def _remove_file(path):
    try:
        _put_attr(path, 0x80)                                    # normal file (Windows: not hidden / read-only)
    except Exception:
        pass
    try:
        Path(path).unlink()
    except OSError:
        pass


def series_folders(lib):
    """Every series folder (like scan_library, but two folders with the same name are BOTH listed)."""
    out, lib = [], Path(lib)
    for dirpath, dirnames, _ in os.walk(lib):
        depth = len(Path(dirpath).relative_to(lib).parts)
        if depth <= 2:
            for d in sorted(dirnames):
                if YEAR_FOLDER.match(d) or d.lower() in ("good", "broken", "duplicates") or is_season_folder_name(d):
                    continue
                if len(key(d)) >= 3:
                    out.append(Path(dirpath) / d)
        if depth >= 2:
            dirnames[:] = []
    return out


def cmd_dupes(lib, go=False):
    folders = sorted(series_folders(lib), key=lambda p: p.name.lower())
    print(f"Comparing {len(folders)} series folders (names + the file names inside) ...\n")
    info = {p: folder_profile(p) for p in folders}
    parent = {p: p for p in folders}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    reason, overlap, remakes = {}, [], []
    years = {p: ({last_year(p.name)} - {None}) for p in folders}    # years of the whole group (kept on its root)
    for i, a in enumerate(folders):
        for b in folders[i + 1:]:
            if a in b.parents or b in a.parents:
                continue
            ia, ib = info[a], info[b]
            if ia["kind"] and ib["kind"] and ia["kind"] != ib["kind"]:
                continue                                         # a film and a comic with the same name
            r = same_series(a, ia, b, ib)
            if r == "OVERLAP":
                overlap.append((a, b))
            elif r:
                ra, rb = root(a), root(b)
                if years[ra] and years[rb] and years[ra] != years[rb]:
                    remakes.append((a, b))                       # 1999 and 2011 versions: never merged alone
                    continue
                years[rb] |= years[ra]
                parent[ra] = rb
                reason.setdefault(a, r)
                reason.setdefault(b, r)
    groups = {}
    for p in folders:
        groups.setdefault(root(p), []).append(p)
    groups = [g for g in groups.values() if len(g) > 1]
    for a, b in remakes:
        print(f"NOT merged (different years - maybe a remake):\n     {a.name}\n     {b.name}\n")
    if not groups and not overlap:
        print("No folder of the same series exists twice.")
        return
    merged = 0
    for g in groups:
        target = max(g, key=lambda p: (info[p]["count"], len(p.name)))
        print(f"KEEP   {target.name}   ({info[target]['count']} files)")
        for s in sorted((p for p in g if p != target), key=lambda p: p.name.lower()):
            print(f"  <-   {s.name}   ({info[s]['count']} files)   [{reason.get(s, '')}]")
            if go:
                moved, left, gone = merge_folder(s, target)
                print(f"        moved {moved} | left {left} (same file name already in {target.name}) | " +
                      ("folder removed" if gone else "folder kept (it still has files)"))
                merged += 1
        print()
    for a, b in overlap:
        print(f"CHECK BY HAND (similar names, but the same chapter/episode numbers are in BOTH - maybe two series):\n"
              f"     {a.name}\n     {b.name}\n")
    if not go and groups:
        print("PREVIEW ONLY. Nothing moved. Add --go to merge (the folder with most files is kept; "
              "nothing is overwritten; an emptied folder is removed together with its own picture/icon).")
    elif go:
        print(f"Done. {merged} folder(s) merged.")


# =====================================================================
#  JOB 12: AUTOPILOT  the whole job with one number
# =====================================================================
AUTOPILOT_CFG = APP_DIR / "autopilot.json"


def _yes(question, default=True):
    """Y/n question; no keyboard (or Enter) = the default."""
    if not sys.stdin.isatty():
        return default
    try:
        a = input(f"{question} [{'Y/n' if default else 'y/N'}]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return default
    return default if not a else a[0] in ("y", "1")


def autopilot_cfg(change=False):
    """{'new_in': folder name or '', 'dupes': bool, 'fetch': bool}. Asked once, then remembered (menu 35 changes it)."""
    cfg = {"new_in": "", "dupes": True, "fetch": True}
    exists = AUTOPILOT_CFG.exists()
    if exists:
        try:
            cfg.update(json.loads(AUTOPILOT_CFG.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            exists = False
    if change and sys.stdin.isatty():
        print("\nAUTOPILOT settings\n")
        try:
            cur = cfg["new_in"]
            a = input(f"  NEW series folders go inside which folder of the library?\n"
                      f"  (example: در حال پخش     Enter = {'keep: ' + cur if cur else 'directly in the library'}"
                      f"     - = directly in the library): ").strip()
        except (EOFError, KeyboardInterrupt):
            a = ""
        if a == "-":
            cfg["new_in"] = ""
        elif a:
            cfg["new_in"] = a
        cfg["dupes"] = _yes("  Merge folders that are the same series (DUPES)?", cfg["dupes"])
        cfg["fetch"] = _yes("  Look for missing episodes in Telegram and forward them to Saved Messages (FETCH)?", cfg["fetch"])
        try:
            APP_DIR.mkdir(exist_ok=True)
            AUTOPILOT_CFG.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
        except OSError as e:
            print(f"  (could not save the settings: {e})")
    return cfg


def _step(title, fn, report):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)
    try:
        fn()
        report.append((title, "ok"))
    except KeyboardInterrupt:
        print("\n   (this step was stopped with Ctrl+C - going on with the next one)")
        report.append((title, "stopped by you"))
    except Exception as e:
        print(f"\n   THIS STEP FAILED ({type(e).__name__}: {e}) - going on with the next one")
        report.append((title, f"FAILED: {type(e).__name__}"))


def cmd_autopilot(lib, go, change_settings=False, overrides=None):
    lib = Path(lib)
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
    cfg.update(autopilot_cfg(change_settings))
    if change_settings:
        print("Saved.")
        return
    if overrides:
        cfg.update({k: v for k, v in overrides.items() if v is not None})
    tg_ready = TG_CFG.exists()
    print(f"AUTOPILOT  {'FOR REAL' if go else 'PREVIEW - nothing is changed'}      folder: {lib}"
          + ("" if AUTOPILOT_CFG.exists() or overrides else "      (default settings - menu 35 changes them)"))
    print(f"   new series go to : {(lib / cfg['new_in']) if cfg['new_in'] else lib}")
    print(f"   RENAME / UNIFY   : {'yes' if cfg['include_rename'] else 'no'}")
    print(f"   AUTO             : {'yes' if cfg['auto'] else 'no'}")
    print(f"   FIXNAMES         : {'yes' if cfg['fixnames'] else 'no'}")
    print(f"   merge DUPES      : {'yes' if cfg['dupes'] else 'no'}")
    print(f"   COVERS + ICONS   : {'yes' if cfg['covers'] else 'no'}")
    print(f"   EPISODES         : {'yes' if cfg['episodes'] else 'no'}")
    print(f"   CLEAN            : {'yes' if cfg['clean'] else 'no'}")
    print(f"   FETCH            : {'yes' if cfg['fetch'] and tg_ready else 'no' + (' (Telegram is not set up: option 13)' if cfg['fetch'] and not tg_ready else '')}")
    steps = []
    if cfg["include_rename"]:
        steps.append(("UNIFY - standardize episode file names",
                      lambda: cmd_unify(lib, console=True, auto_yes=go, preview_only=not go)))
    if cfg["auto"]:
        steps.append(("AUTO - downloaded files into their folders (or new folders)",
                      lambda: cmd_auto(lib, lib, go, new_in=cfg["new_in"] or None)))
    if cfg["fixnames"]:
        steps.append(("FIXNAMES - repair wrong folder names", lambda: cmd_fixnames(lib, go)))
    if cfg["dupes"]:
        steps.append(("DUPES - the same series in two folders", lambda: cmd_dupes(lib, go)))
    if cfg["covers"]:
        def covers_icons():
            cmd_covers(lib, go)
            cmd_icons(lib, go)
        steps.append(("COVERS + ICONS - missing pictures and folder icons", covers_icons))
    if cfg["episodes"]:
        steps.append(("EPISODES - which episodes are missing", lambda: cmd_episodes(lib, False, False, True)))
    if cfg["clean"]:
        steps.append(("CLEAN - broken / good / duplicate downloads", lambda: cmd_clean(lib, go)))
    if cfg["fetch"] and tg_ready and USE_TG:
        steps.append(("FETCH - missing episodes from your Telegram channels", lambda: cmd_fetch([lib], go)))
    if not steps:
        print("   No active steps selected.")
        return
    report = []
    for i, (label, fn) in enumerate(steps, 1):
        _step(f">>> AUTOPILOT [{i}/{len(steps)}]  {label}", fn, report)
    print("\n" + "=" * 70 + "\nAUTOPILOT finished" + ("" if go else "  (PREVIEW - nothing was changed; menu 24 does it for real)"))
    for title, state in report:
        print(f"   {title.split('  ', 1)[1].split(' - ')[0]:<14} {state}")


# =====================================================================
#  JOB 13: UNIFY  episode file names  ->  @AniPlus_Name_Quality_هاردساب_Ep05.mkv   (manhwa: @AniPlus_Name_Ch05.zip)
#  Works folder by folder (also all sub-folders), shows old -> new, renames only after you confirm.
# =====================================================================
UN_PREFIX = "@AniPlus"
UN_VIDEO_EXT = {".mkv", ".mp4", ".avi"}
UN_BOOK_EXT = {".zip", ".cbz", ".rar", ".cbr", ".7z", ".pdf", ".epub"}
UN_CHAPTER_MARK = (r"(?i)(?<![A-Za-z])(?:chapter|chap|cha|ch|چپتر|قسمت)\.?\s*[\[(]?\s*"
                r"(\d{1,4}(?:\.\d{1,2})?)(?![A-Za-z0-9])\s*[\])]?")
UN_LOG_GLOB = ".rename_log_*.json"
UN_STANDARD = re.compile(rf"{UN_PREFIX}_.+_\d{{3,4}}p_(?:هاردساب|سافت‌ساب|دوبله)_Ep\d+(?:\.5)?(?:v\d)?"
                      rf"|{UN_PREFIX}_.+_Ch\d+(?:\.\d+)?")
UN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
UN_DEC = "\x00"  # جای‌نگهدار ممیز در قسمت‌هایی مثل 12.5
UN_NUM = rf"\d{{1,4}}(?:{UN_DEC}5)?(?:v\d)?"

UN_SUB_TYPES = {
    "هاردساب": r"هارد\s*-?\s*ساب|hard\s*-?\s*sub(?:bed)?|\bh-?sub\b",
    "سافت‌ساب": r"سافت\s*-?\s*ساب|soft\s*-?\s*sub(?:bed)?",
    "دوبله": r"دوبله(?:\s*فارسی)?|\bdubbed\b",
}
UN_JUNK = (r"web[\s-]?dl|web[\s-]?rip|blu[\s-]?ray|bd[\s-]?rip|\bbd\b|hdtv|"
        r"\b[xh][\s]?26[45]\b|\bhevc\b|\bavc\b|\b(?:8|10)[\s-]?bit\b|"
        r"\b(?:aac|flac|opus|ac3)\b")


@dataclass
class UnEpisode:
    path: Path
    title: str = ""
    season: int = 1
    number: str = ""
    quality: str = ""
    sub: str = ""
    problems: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    new_name: str = ""
    book: bool = False     # مانهوا / مانگا (چپتر)
    marked: bool = True    # کنار شماره کلمه‌ی Ch یا Chapter هست
    used_default_name: bool = False  # نام از --name پر شده (مثل 181.zip)

    @property
    def key(self):
        """کلید اثر: فقط تفاوت فاصله، خط تیره و حروف بزرگ و کوچک نادیده گرفته می‌شود."""
        title = self.title.casefold()
        if self.book:      # «The Return ...» و «Return ...» یک اثرند
            return ("ch:" + re.sub(r"[\W_]+", "", re.sub(r"^the_", "", title)), 1)
        return (re.sub(r"[\W_]+", "", title), self.season)

    @property
    def value(self):
        return float(re.sub(r"v\d$", "", self.number))


def un_probe_quality(path):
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



def un_parse_book(path, default_name=""):
    """چپتر مانهوا: @AniPlus_Name_Ch05.zip  (کیفیت و زیرنویس ندارد)"""
    ep = UnEpisode(path, book=True)
    s = unicodedata.normalize("NFC", path.stem).translate(UN_DIGITS)
    s = re.sub(r"\s*\(\d{1,2}\)\s*$", "", s)                       # «(2)» نشانه‌ی کپی ویندوز
    s = s.replace(UN_PREFIX, " ")
    # آیدی کانال، حتی چسبیده به نام: @MANHWA_MAXThe_Return
    s = re.sub(r"@[A-Za-z0-9]+(?:_[A-Z0-9]+(?![a-z]))*", " ", s)
    s = re.sub(r"[_\u200c\u200e\u200f]+", " ", s)
    s = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", s)
    # [WM] و [KuraiScans] حذف می‌شوند، [75] می‌ماند
    s = re.sub(r"[\[({]([^\])}]*)[\])}]",
               lambda m: f" {m[1]} " if re.fullmatch(r"\s*\d{1,4}(?:\.\d+)?\s*", m[1]) else " ", s)

    def words_of(text):
        text = re.sub(r'[\u0600-\u06FF<>:"/\\|?*]+', " ", text)      # توضیح فارسی جزو نام نیست
        words = [w for w in re.split(r"[\s\-]+", text) if w]
        if len(words) == 1:                                           # IAmTheFatedVillain
            words = re.sub(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", words[0]).split()
        return words

    m = re.search(UN_CHAPTER_MARK, s)
    if m:
        words = words_of(s[:m.start()])
        if not words:
            after = words_of(s[m.end():])
            words = after if len(after) > 1 else []                   # یک کلمه‌ی تنها نام اثر نیست
    else:
        m = re.search(r"(?<![A-Za-z0-9.])(\d{1,4}(?:\.\d{1,2})?)\s*$", s)
        words = words_of(s[:m.start()]) if m else words_of(s)
        ep.marked = False
    if m:
        ep.number = m[1]
    else:
        ep.problems.append("شماره چپتر با اطمینان پیدا نشد")
    if words:
        ep.title = "_".join(words)
    elif default_name.strip():
        ep.title = "_".join(default_name.split())
        ep.used_default_name = True
    if not ep.title:
        ep.problems.append("نام اثر در نام فایل نیست (نام را در کادر بالا بنویسید یا --name)")
    try:
        if path.is_file() and path.stat().st_size == 0:
            ep.problems.append("فایل خراب است (حجم صفر)")
    except OSError:
        pass
    return ep


def un_parse(path, default_sub="", default_name="", probe=True):
    ep = UnEpisode(path)
    s = unicodedata.normalize("NFC", path.stem).translate(UN_DIGITS)
    s = s.replace("ي", "ی").replace("ك", "ک")
    s = re.sub(r"[_\u200c\u200e\u200f]+", " ", s)
    s = re.sub(r"@[A-Za-z0-9]+", " ", s)
    s = re.sub(r"(?i)\b(?:aac|ddp?\+?|dts|ac3)\s?\d\.\d\b", " ", s)
    s = re.sub(r"(?<=\d)\.(?=5(?![0-9A-Za-z]))", UN_DEC, s).replace(".", " ")

    # کیفیت
    found = {f"{m}p" for m in re.findall(r"(?i)(?<!\d)(2160|1080|720|480)p(?![a-z])", s)}
    found |= {f"{m}p" for m in re.findall(r"(?i)(?<!\d)\d{3,4}\s?[x×]\s?(2160|1080|720|480)(?!\d)", s)}
    s = re.sub(r"(?i)(?<!\d)(?:\d{3,4}\s?[x×]\s?)?(?:2160|1080|720|480)p(?![a-z])", " ", s)
    s = re.sub(r"(?i)(?<!\d)\d{3,4}\s?[x×]\s?(?:2160|1080|720|480)(?!\d)", " ", s)
    real = un_probe_quality(path) if probe else ""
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
    for label, pattern in UN_SUB_TYPES.items():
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
               lambda m: f" {m[1].strip()} " if re.fullmatch(rf"\s*{UN_NUM}\s*", m[1]) else " ", s)
    s = re.sub(f"(?i){UN_JUNK}", " ", s)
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
    m = re.search(rf"(?i)(?:(?<![A-Za-z])(?:episode|ep|e)|قسمت|#)[\s-]*({UN_NUM})(?![A-Za-z0-9])", s)
    if not m:
        # «Name - 05 - عنوان قسمت»
        m = re.search(rf"\s-\s*({UN_NUM})\s*-\s", s)
    if not m:
        numbers = list(re.finditer(rf"(?<![A-Za-z0-9])({UN_NUM})(?![A-Za-z0-9])", s))
        if numbers and not s[numbers[-1].end():].strip(" -"):
            m = numbers[-1]
    if not m:
        ep.problems.append("شماره قسمت با اطمینان پیدا نشد")
        title = s
    else:
        ep.number = m[1].replace(UN_DEC, ".")  # دقیقاً همان رقم‌ها، با همان صفرها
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


def un_build_plan(folder, sub="", name="", aliases=None, pad=0, probe=True):
    folder = Path(folder)
    files = sorted(p for p in folder.iterdir()
                   if p.is_file() and not p.is_symlink() and p.suffix.lower() in UN_VIDEO_EXT | UN_BOOK_EXT)
    eps = [un_parse_book(p, name) if p.suffix.lower() in UN_BOOK_EXT else un_parse(p, sub, name, probe)
           for p in files]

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
    good = Counter((e.key, e.title) for e in eps if UN_STANDARD.fullmatch(e.path.stem))
    canonical = {k: max(c, key=lambda t: (good[k, t], c[t], t.count("_"),
                                          sum(map(str.isupper, t)), t))
                 for k, c in variants.items()}
    canonical.update(forced)

    # PDF یا ZIP که فقط آخرش عدد دارد، تنها وقتی چپتر است که اثرش در همین پوشه شناخته شده باشد
    sizes = Counter(e.key for e in eps if e.book)
    marked = {e.key for e in eps if e.book and e.marked}
    for e in eps:
        if e.book and not e.marked and not e.used_default_name and e.title and not e.title.isdigit() \
                and e.key not in marked and sizes[e.key] < 3:
            e.problems.append("معلوم نیست این فایل چپتر باشد")

    # غلط تایپی (Tha به جای The): خودکار یکی نمی‌شود، فقط دست نمی‌خورد و خبر داده می‌شود
    totals = Counter(e.key for e in eps if e.title)
    for e in eps:
        if not e.title or e.key in {f for f in forced}:
            continue
        for other, count in totals.items():
            a, b = e.key[0], other[0]
            if (other != e.key and count >= 3 * totals[e.key] and len(a) >= 10
                    and re.findall(r"\d+", a) == re.findall(r"\d+", b)
                    and SequenceMatcher(None, a, b).ratio() >= 0.92):
                e.problems.append(f"نام شبیه «{canonical[other]}» است؛ شاید غلط تایپی باشد (--alias)")
                break

    for e in eps:
        if e.problems:
            continue
        number = e.number
        if pad:  # فقط صفر اضافه می‌شود و هرگز حذف نمی‌شود
            whole = re.match(r"\d+", number)[0]
            number = whole.zfill(pad) + number[len(whole):]
        if e.book:
            e.new_name = f"{UN_PREFIX}_{canonical[e.key]}_Ch{number}{e.path.suffix}"
            continue
        season = f"_S{e.season}" if e.season != 1 else ""
        e.new_name = (f"{UN_PREFIX}_{canonical[e.key]}{season}_{e.quality}_"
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


def un_order_warnings(eps):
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


def un_rename_all(folder, pairs):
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


def un_changes(eps):
    return [(e.path.name, e.new_name) for e in eps if e.new_name and e.new_name != e.path.name]


def un_build_tree(root, **options):
    """هر پوشه جداگانه بررسی می‌شود؛ فایل‌های دو پوشه هرگز با هم ترکیب نمی‌شوند."""
    results = []
    for current, dirs, _ in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith((".", "$"))
                         and d.lower() not in ("broken", "duplicates", "_duplicates"))
        try:
            eps = un_build_plan(current, **options)
        except OSError as error:
            print(f"پوشه خوانده نشد: {current} ({error})")
            continue
        if eps:
            results.append((Path(current), eps))
    return results


def un_new_stamp():
    return f"{datetime.now():%Y%m%d_%H%M%S_%f}"


def un_apply_plan(folder, eps, stamp=""):
    folder = Path(folder)
    pairs = un_changes(eps)
    if pairs:
        log = folder / f".rename_log_{stamp or un_new_stamp()}.json"
        log.write_text(json.dumps(pairs, ensure_ascii=False, indent=1), encoding="utf-8")
        try:
            un_rename_all(folder, pairs)
        except OSError:
            log.unlink()
            raise
    return len(pairs)


def un_apply_tree(results):
    stamp, count, errors = un_new_stamp(), 0, []
    for folder, eps in results:
        try:
            count += un_apply_plan(folder, eps, stamp)
        except OSError as error:
            errors.append(f"{folder}: {error}")
    return count, errors


def un_undo_log(log):
    pairs = json.loads(log.read_text(encoding="utf-8"))
    if any(Path(n).name != n for pair in pairs for n in pair):
        raise ValueError("فایل گزارش معتبر نیست")
    missing = [new for _, new in pairs if not (log.parent / new).exists()]
    if missing:
        raise FileNotFoundError("این فایل‌ها دیگر وجود ندارند: " + "، ".join(missing))
    un_rename_all(log.parent, [(new, old) for old, new in pairs])
    log.unlink()
    return len(pairs)


def un_undo(root):
    """آخرین اجرا را در همه‌ی پوشه‌ها برمی‌گرداند."""
    logs = list(Path(root).rglob(UN_LOG_GLOB))
    if not logs:
        return 0, []
    latest = max(log.name for log in logs)
    count, errors = 0, []
    for log in logs:
        if log.name == latest:
            try:
                count += un_undo_log(log)
            except (OSError, ValueError) as error:
                errors.append(f"{log.parent}: {error}")
    return count, errors


def un_show(eps):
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
    for warning in un_order_warnings(eps):
        print(f"\nهشدار: {warning}")


def un_window(root_folder, options):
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
    combo = ttk.Combobox(top, textvariable=sub, values=["—", *UN_SUB_TYPES], state="readonly",
                         width=10)
    combo.pack(side="left")
    combo.bind("<<ComboboxSelected>>", lambda _: refresh())
    ttk.Label(top, text="زیرنویسِ فایل‌های بدون برچسب").pack(side="left", padx=6)
    title = tk.StringVar(value=options.get("name") or "")
    row = ttk.Frame(root, padding=(8, 0))
    row.pack(fill="x")
    ttk.Label(row, text="نام اثر برای فایل‌های بدون نام (مثل 181.zip):").pack(side="right", padx=6)
    entry = ttk.Entry(row, textvariable=title, width=45)
    entry.pack(side="right")
    entry.bind("<Return>", lambda _: refresh())
    ttk.Button(row, text="اعمال", command=lambda: refresh()).pack(side="right", padx=6)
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
        options["name"] = title.get().strip()
        results[:] = un_build_tree(root_folder, **options)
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
            for warning in un_order_warnings(eps):
                tree.insert(node, "end", text="هشدار", values=(warning,), tags=("skip",))
        summary.set(f"تغییر می‌کنند: {total}    از قبل مرتب: {correct}    "
                    f"نامشخص و دست‌نخورده: {skipped}")
        confirm.configure(state="normal" if total else "disabled")

    def report(text, errors):
        messagebox.showinfo("نتیجه", "\n".join([text, *errors]))
        refresh()

    def on_confirm():
        count, errors = un_apply_tree(results)
        report(f"{count} فایل تغییر کرد.", errors)

    def on_undo():
        if messagebox.askyesno("برگرداندن", "آخرین تغییر نام برگردانده شود؟"):
            count, errors = un_undo(root_folder)
            report(f"{count} فایل برگردانده شد.", errors)

    confirm = ttk.Button(bar, text="تأیید و تغییر نام", command=on_confirm)
    confirm.pack(side="right")
    ttk.Button(bar, text="لغو و خروج", command=root.destroy).pack(side="right", padx=8)
    ttk.Button(bar, text="برگرداندن آخرین تغییر", command=on_undo).pack(side="left")
    refresh()
    root.mainloop()


def cmd_unify(folder, sub="", name="", pad=0, aliases=None, console=False, revert=False, auto_yes=False, preview_only=False):
    folder = Path(folder).resolve()
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return
    if revert:
        count, errors = un_undo(folder)
        print(f"Names restored: {count}", *errors, sep="\n")
        return
    options = dict(sub=sub, name=name, pad=pad, aliases=aliases or {})
    if not console:
        try:
            un_window(folder, options)
            return
        except Exception as e:                        # no tkinter / no screen: ask in this window instead
            print(f"The preview window cannot open ({type(e).__name__}), showing the list here.")
    results = un_build_tree(folder, **options)
    for current, eps in results:
        rest = [x for x in eps if x.new_name != x.path.name]
        if rest:
            print(f"\n######## {current}")
            un_show(rest)
    count = sum(len(un_changes(eps)) for _, eps in results)
    if not count:
        print("\nNothing to rename.")
        return
    if preview_only and not auto_yes:
        print(f"\nPREVIEW ONLY. {count} files ready to rename. Add --go (or --yes) to rename.")
        return
    if not auto_yes:
        try:
            answer = input(f"\nRename {count} files? [y/N]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            answer = ""
        if answer not in ("y", "yes", "بله"):
            print("Cancelled. Nothing changed.")
            return
    done, errors = un_apply_tree(results)
    print(f"Renamed: {done}   (undo: python anime_all.py unify --undo)", *errors, sep="\n")


# =====================================================================
#  command line + menu
# =====================================================================
VALUE_OPTS = {"--min-pop", "--only", "--type", "--lib", "--new-in", "--history", "--sub", "--name", "--pad",
              "--alias"}


def opt(args, name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def positional(args):
    out, skip = [], False
    for a in args:
        if skip:
            skip = False
        elif a in VALUE_OPTS:
            skip = True
        elif not a.startswith("--"):
            out.append(a)
    return out


def run(args):
    global USE_TG
    cmd, rest = args[0].lower(), args[1:]
    if "--no-telegram" in rest:
        USE_TG = False
    if "--noproxy" in rest:
        set_noproxy()
    pos = positional(rest)
    go = "--go" in rest
    if cmd == "sort":
        cmd_sort(pos[0] if pos else HERE, "--online" in rest, go)
    elif cmd == "missing":
        cmd_missing(pos[1] if len(pos) > 1 else HERE, pos[0] if pos else None,
                    int(opt(rest, "--min-pop", 1000)), "--upcoming" in rest, "--all-formats" in rest)
    elif cmd in ("marveldc", "marvel-dc", "marvel_dc"):
        cmd_marveldc(pos[0] if pos else HERE, opt(rest, "--only"), opt(rest, "--type"))
    elif cmd == "move":
        src = pos[0] if pos else HERE
        if "--no-check" not in rest:
            check_downloads(src)
        move_run(src, opt(rest, "--lib") or src, go, False, "--online" in rest, False, False,
                 delete_dups="--delete-dups" in rest)
    elif cmd == "newfolders":
        src = pos[0] if pos else HERE
        if "--no-check" not in rest:
            check_downloads(src)
        move_run(src, opt(rest, "--lib") or src, go, "--create" in rest, True, "--keep-name" in rest, True)
        if go and "--covers" in rest:
            cmd_covers(opt(rest, "--lib") or src, True)
        if go and "--icons" in rest:
            cmd_icons(opt(rest, "--lib") or src, True)
    elif cmd == "covers":
        cmd_covers(pos[0] if pos else HERE, go, "--telegram-only" in rest, "--site-only" in rest,
                   "--refresh" in rest)
        if go and "--icons" in rest:
            cmd_icons(pos[0] if pos else HERE, True)
    elif cmd == "auto":
        src = pos[0] if pos else HERE
        cmd_auto(src, opt(rest, "--lib") or src, go, "--official-name" in rest,
                 "--no-ask" not in rest, "--site-cover-first" in rest, "--delete-dups" in rest, opt(rest, "--new-in"))
    elif cmd in ("sites", "site"):
        cmd_sites(" ".join(pos) if pos else input("Name to test: ").strip(), "book" if "--book" in rest else "video")
    elif cmd in ("fixnames", "fix-names", "repair"):
        cmd_fixnames(pos[0] if pos else HERE, go, "--offline" not in rest)
    elif cmd in ("airing", "status"):
        cmd_airing(pos[0] if pos else HERE, "--only-airing" in rest)
    elif cmd in ("episodes", "gaps"):
        cmd_episodes(pos[0] if pos else HERE, "--only-airing" in rest, "--series" in rest, "--offline" not in rest)
    elif cmd in ("fetch", "getmissing"):
        hist = opt(rest, "--history")
        cmd_fetch(pos or [HERE], go, "--from-start" in rest, "--deep" in rest,
                  int(hist) if hist and hist.isdigit() else None)
    elif cmd in ("dupes", "merge"):
        cmd_dupes(pos[0] if pos else HERE, go)
    elif cmd in ("autopilot", "all", "everything"):
        def _flag_pair(on, off):
            return False if off in rest else (True if on in rest else None)
        ov = {
            "new_in": opt(rest, "--new-in"),
            "auto": _flag_pair("--auto", "--no-auto"),
            "fixnames": _flag_pair("--fixnames", "--no-fixnames"),
            "dupes": _flag_pair("--dupes", "--no-dupes"),
            "covers": _flag_pair("--covers", "--no-covers"),
            "episodes": _flag_pair("--episodes", "--no-episodes"),
            "fetch": _flag_pair("--fetch", "--no-fetch"),
            "clean": _flag_pair("--clean", "--no-clean"),
            "include_rename": _flag_pair("--include-rename", "--no-rename"),
        }
        cmd_autopilot(pos[0] if pos else HERE, go, overrides=ov)
    elif cmd in ("autopilot-settings", "autopilot-setup"):
        cmd_autopilot(HERE, False, True)
    elif cmd in ("unify", "rename"):
        pad = opt(rest, "--pad", "0")
        pairs = [rest[i + 1] for i, a in enumerate(rest[:-1]) if a == "--alias" and "=" in rest[i + 1]]
        auto_yes = ("--yes" in rest) or go
        preview_only = ("--preview" in rest) or (("--console" in rest) and not auto_yes and not sys.stdin.isatty())
        cmd_unify(pos[0] if pos else HERE, opt(rest, "--sub", ""), opt(rest, "--name", ""),
                  int(pad) if pad.isdigit() else 0, dict(x.split("=", 1) for x in pairs),
                  "--console" in rest or auto_yes or preview_only, "--undo" in rest,
                  auto_yes=auto_yes, preview_only=preview_only)
    elif cmd == "clean":
        cmd_clean(pos[0] if pos else HERE, go, "--delete-dups" in rest)
    elif cmd in ("icons", "icon"):
        cmd_icons(pos[0] if pos else HERE, go, "--force" in rest)
    elif cmd in ("telegram-setup", "telegram"):
        tg_setup()
    elif cmd in ("telegram-channels", "channels"):
        if pos:
            tg_channels_from_file(pos[0])
        else:
            tg_channels()
    else:
        print(__doc__)


MENU_TABLE = {"1": ["sort"], "2": ["sort", "--go"], "3": ["sort", "--online"],
              "4": ["sort", "--online", "--go"], "6": ["marveldc"], "7": ["move"],
              "8": ["move", "--go"], "9": ["newfolders"], "10": ["newfolders", "--go"],
              "11": ["move", "--online"], "12": ["move", "--online", "--go"],
              "13": ["telegram-setup"], "14": ["covers"], "15": ["covers", "--go"],
              "16": ["clean"], "17": ["clean", "--go"], "18": ["clean", "--go", "--delete-dups"],
              "19": ["icons"], "20": ["icons", "--go"], "21": ["telegram-channels"],
              "22": ["airing"], "23": ["autopilot"], "24": ["autopilot", "--go"], "25": ["episodes"],
              "26": ["fixnames"], "27": ["fixnames", "--go"], "28": ["sites"],
              "29": ["fetch"], "30": ["fetch", "--go"], "31": ["dupes"], "32": ["dupes", "--go"],
              "33": ["autopilot"], "34": ["autopilot", "--go"], "35": ["autopilot-settings"],
              "36": ["auto"], "37": ["auto", "--go"],
              "38": ["covers", "--go", "--refresh", "--icons"],
              "39": ["unify"], "40": ["unify", "--undo"]}


def menu_text():
    return f"""ANIME ALL-IN-ONE     folder: {HERE}

 *** THE WHOLE JOB WITH ONE NUMBER ***
  24) EVERYTHING AUTOMATICALLY (AUTOPILOT, for real):  files into folders (or new folders) -> repair names
      -> merge same series -> pictures + icons -> missing episodes list -> fetch missing episodes from Telegram
  23) the same, PREVIEW only (nothing is changed)
  35) AUTOPILOT settings (folder for new series, merge yes/no, fetch yes/no)

 --- separate jobs (every number can be used alone) ---
   1) SORT anime folders into [year] folders - PREVIEW
   2) SORT anime folders into [year] folders - MOVE for real
   3) SORT preview + internet search for folders without a year
   4) SORT move   + internet search for folders without a year
   5) MISSING anime of a year (internet)
   6) MISSING Marvel / DC animation
   7) MOVE loose files into matching series folders - PREVIEW
   8) MOVE loose files into matching series folders - MOVE for real
   9) NEW FOLDERS from the internet (name + year) for files without a folder - PREVIEW
  10) NEW FOLDERS from the internet - MOVE for real
  11) MOVE + internet (finds folders that have another-language name) - PREVIEW
  12) MOVE + internet - MOVE for real
  13) TELEGRAM setup (once) - lets the tool use your Telegram account
  14) COVER pictures - list folders that have no picture
  15) COVER pictures - download (your Telegram channels first, then the websites)
  16) CLEAN download folder (broken / good / duplicates) - PREVIEW
  17) CLEAN download folder - MOVE for real (duplicates go to a 'duplicates' folder)
  18) CLEAN download folder - MOVE for real and DELETE the duplicates
  19) ICONS - picture inside each folder becomes its icon - PREVIEW
  20) ICONS - set the folder icons for real
  21) TELEGRAM channels - pick which of your channels to search
  22) AIRING - which series are finished / still airing weekly (and what you miss)
  25) EPISODES - find the missing episode numbers inside each series folder
  26) FIXNAMES - repair wrong folder names, add the real Persian title when one exists - PREVIEW
  27) FIXNAMES - rename them for real
  28) SITES - test the sources (TMDB ...) with one name
  29) FETCH - missing episodes/chapters from your Telegram channels - PREVIEW
  30) FETCH - forward the missing ones to Saved Messages
  31) DUPES - the same series in two folders - PREVIEW
  32) DUPES - merge them for real
  36) AUTO only (step 1 of the autopilot: files into folders / new folder + Persian name + picture) - PREVIEW
  37) AUTO only - for real
  38) WRONG COVERS - get the pictures again for ALL folders (replaces existing ones) and redo the icons
  39) UNIFY episode file names (all sub-folders) - window with preview, renames only after you confirm
  40) UNIFY - restore the old names of the last run
   0) Exit      (several numbers at once are possible:  24 27 )
"""


def menu():
    while True:
        print("\n" + menu_text())
        try:
            raw = input("Choose a number (or several, like  24 27): ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        picks = [x for x in re.split(r"[\s,;+]+", raw) if x]
        if not picks or picks == ["0"]:
            return
        for c in picks:
            if c == "0":
                return
            print(f"\n>>>>>>>>>> {c}")
            try:
                if c == "5":
                    run(["missing", input("Year (like 2026 or 2020-2026): ").strip()])
                elif c == "28":
                    run(["sites"])
                elif c in MENU_TABLE:
                    run(MENU_TABLE[c])
                else:
                    print(f"   '{c}' is not in the menu")
            except KeyboardInterrupt:
                print("\n   (stopped with Ctrl+C)")
            except Exception as e:
                print(f"\n   ERROR in {c}: {type(e).__name__}: {e}")
        try:
            input("\nPress Enter to go back to the menu ...")
        except (EOFError, KeyboardInterrupt):
            return


def main():
    prepare_settings()
    args = sys.argv[1:]
    if args:
        run(args)
        return
    try:
        menu()
    except (EOFError, KeyboardInterrupt):
        pass


if __name__ == "__main__":
    main()
