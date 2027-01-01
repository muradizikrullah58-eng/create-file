import { toAsciiDigits } from './channels.ts';

export interface LocalFileRef {
  /** Relative path separated by '/', excluding root folder name */
  relPath: string;
  /** File basename */
  name: string;
  /** File size in bytes */
  size: number;
  /** Optional browser File object (for real SHA-256 duplicate hashing) */
  file?: File;
}

export interface LocalActionItem {
  kind: 'move' | 'rename' | 'fixname' | 'merge' | 'missing' | 'clean' | 'cover' | 'info' | 'skip';
  source: string;
  target?: string;
  reason: string;
}

export interface LocalRunResult {
  moduleId: string;
  mode: 'preview' | 'go' | 'undo';
  lines: string[];
  items: LocalActionItem[];
  summary: { label: string; value: string }[];
  csvExport?: { filename: string; content: string };
  requiresDesktopFor?: string;
}

// ---------------------------------------------------------------------------
// Constants shared with anime_all.py & rename_episodes.py
// ---------------------------------------------------------------------------

const VIDEO_EXTS = new Set(['.mkv', '.mp4', '.avi', '.mov', '.wmv', '.m4v', '.webm', '.ts', '.flv']);
const BOOK_EXTS = new Set(['.pdf', '.cbz', '.cbr', '.epub', '.zip', '.rar']);
const INCOMPLETE_EXTS = new Set(['.part', '.crdownload', '.tmp', '.download', '.aria2', '.opdownload']);
const COVER_NAMES = new Set(['cover.jpg', 'cover.jpeg', 'cover.png', 'cover.webp', 'folder.jpg', 'poster.jpg']);
const ICON_NAMES = new Set(['folder.ico', 'icon.ico', 'desktop.ini']);
const IGNORED_FOLDERS = new Set(['good', 'broken', 'duplicates', 'season 1', 'season 2', 'season 3', 'season 4']);
const STANDARD_EP_RE = /^@AniPlus_.+_\d{3,4}p_(?:هاردساب|سافت‌ساب|دوبله)_Ep\d+(?:\.5)?(?:v\d)?$/i;

// Strengthened Persian title false-positive filters (synced with anime_all.py)
const FA_CHANNEL_WORDS = new Set([
  'انیموشن', 'ارت', 'آرت', 'کینگ', 'شوجو', 'مانهواسنتر', 'انیمه سنتر', 'انیمه',
  'تلگرام', 'کانال', 'چنل', 'تیم', 'گروه', 'وبتون', 'وب‌تون', 'انیپلاس', 'آنیپلاس',
  'اسکن', 'مترجم', 'ادیتور', 'تایپست', 'کلینر', 'سافتساب', 'هاردساب', 'کاور',
]);

const FA_BAD_SINGLE = new Set([
  'آموزش', 'اموزش', 'راهنما', 'راهنمای', 'دانلود', 'قسمت', 'چپتر', 'فصل', 'عنوان',
  'نام', 'اثر', 'داستان', 'خلاصه', 'منبع', 'ترجمه', 'زیرنویس', 'دوبله', 'پخش',
  'منتشر', 'اضافه', 'جدید', 'کانال', 'تلگرام', 'لینک', 'عضویت', 'تقدیم', 'ارسال',
  'فایل', 'پوشه', 'نسخه', 'کیفیت', 'وضعیت', 'توضیحات', 'معرفی', 'پیشنهاد', 'تبلیغ',
  'اسکن', 'وبتون', 'مانهوا', 'مانگا', 'انیمه', 'کره', 'ای', 'ما', 'شد', 'می', 'کند',
  'فارسی', 'انگلیسی', 'ژانر', 'سال', 'تعداد', 'پایان', 'مترجم',
]);

const FA_COMPOUND_BAD_PATTERNS: RegExp[] = [
  /(?:آموزش|اموزش|راهنمای?)\s+(?:خواندن|دانلود|دیدن|نصب|استفاده|مشاهده)/u,
  /آرت\s*انیموشن|کینگ\s*(?:اف|آف)\s*شوجو|مانهوا\s*سنتر|انیمه\s*سنتر/u,
  /تقدیم\s*می[\u200c\s]?کند/u,
  /(?:عنوان|نام)\s*(?:فارسی|اصلی|اثر|انیمه|مانهوا|مانگا|داستان|سریال)/u,
  /(?:زیرنویس|دوبله|قسمت|چپتر|فصل)(?:\s+فارسی|\s+جدید)?\s*(?:اضافه|منتشر|قرار|آپلود|اپلود)\s*شد/u,
  /(?:کانال|چنل|گروه)\s*(?:تلگرام|ما|رسمی|اصلی)/u,
  /(?:ترجمه|کاری)\s*(?:تیم|از)/u,
  /منبع\s*(?:وبتون|وب‌تون|تلگرام|مانهوا)/u,
  /خواندن\s*مانهوا/u,
];

function getExt(name: string): string {
  const dot = name.lastIndexOf('.');
  return dot === -1 ? '' : name.slice(dot).toLowerCase();
}

function getStem(name: string): string {
  const dot = name.lastIndexOf('.');
  return dot === -1 ? name : name.slice(0, dot);
}

function normalizeFa(text: string): string {
  return toAsciiDigits(text)
    .normalize('NFC')
    .replace(/ي/g, 'ی')
    .replace(/ك/g, 'ک')
    .replace(/\u200c+/g, '\u200c')
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Strict Persian title validator matching anime_all.py's anti-false-positive policy:
 * when in doubt, return false (English-only folder name is preferred over wrong Persian).
 */
export function isValidPersianTitle(raw: string): boolean {
  const cleaned = normalizeFa(raw)
    .replace(/[:؛،,.!?()\[\]{}«»"'`~@#$%^&*+=<>\/\\|_–—-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

  if (!cleaned || cleaned.length < 2) return false;
  if (!/[\u0600-\u06FF]/.test(cleaned)) return false;

  for (const re of FA_COMPOUND_BAD_PATTERNS) {
    if (re.test(cleaned)) return false;
  }

  const tokens = cleaned
    .split(' ')
    .map((t) => t.replace(/\u200c/g, '').trim())
    .filter(Boolean);

  if (tokens.length === 0) return false;

  // Reject if any token is a known channel word
  if (tokens.some((t) => FA_CHANNEL_WORDS.has(t))) return false;

  // Reject if single token is in bad-single set
  if (tokens.length === 1 && FA_BAD_SINGLE.has(tokens[0])) return false;

  // Reject if >= 50% of tokens are junk/meta/announcement words
  const badCount = tokens.filter((t) => FA_BAD_SINGLE.has(t)).length;
  if (badCount >= 2 || badCount / tokens.length >= 0.5) return false;

  return true;
}

/** Normalize raw folder entries (with optional webkitRelativePath prefix) into clean LocalFileRef list. */
export function normalizeFolderEntries(
  entries: readonly { relativePath: string; size: number; file?: File }[]
): { rootName: string; files: LocalFileRef[] } {
  let rootName = '';
  const files: LocalFileRef[] = [];

  for (const entry of entries) {
    const clean = entry.relativePath.replace(/\\/g, '/').replace(/^\/+/, '');
    const parts = clean.split('/').filter(Boolean);
    if (parts.length === 0) continue;

    if (!rootName && parts.length > 1) {
      rootName = parts[0];
    }

    const inner = rootName && parts[0] === rootName ? parts.slice(1) : parts;
    if (inner.length === 0) continue;

    files.push({
      relPath: inner.join('/'),
      name: inner[inner.length - 1],
      size: entry.size,
      file: entry.file,
    });
  }

  return { rootName, files };
}

function getSeriesFolders(files: readonly LocalFileRef[]): Map<string, LocalFileRef[]> {
  const map = new Map<string, LocalFileRef[]>();
  for (const f of files) {
    const parts = f.relPath.split('/');
    if (parts.length < 2) continue;
    const top = parts[0];
    if (IGNORED_FOLDERS.has(top.toLowerCase())) continue;
    let list = map.get(top);
    if (!list) {
      list = [];
      map.set(top, list);
    }
    list.push(f);
  }
  return map;
}

function normalizeSeriesKey(name: string): string {
  return normalizeFa(name)
    .toLowerCase()
    .replace(/\(\s*(?:19|20)\d{2}\s*\)|\[\s*(?:19|20)\d{2}\s*\]/g, ' ')
    .replace(/\b(?:season|s|part|cour)\s*\d+\b/gi, ' ')
    .replace(/[\u0600-\u06FF]+/g, ' ')
    .replace(/[^a-z0-9]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function extractReleaseYear(folderName: string): string | null {
  const norm = toAsciiDigits(folderName);
  const bracketed = norm.match(/[\[(]\s*((?:19[7-9]\d|20[0-3]\d))\s*[\])]/);
  if (bracketed) return bracketed[1];
  const trailing = norm.match(/\b(19[7-9]\d|20[0-3]\d)\b/);
  return trailing ? trailing[1] : null;
}

/** Extract episode number safely from a video filename (returns null if ambiguous multi-ep or missing). */
export function extractEpisodeNumber(filename: string): { ep: number | null; ambiguous: boolean } {
  const stem = toAsciiDigits(getStem(filename));

  // Detect multi-episode ranges like Ep01-02 or E01-E03
  if (/(?:ep?|episode|قسمت)[\s._-]*\d{1,3}\s*[-~&]\s*(?:ep?|episode|قسمت)?[\s._-]*\d{1,3}/i.test(stem)) {
    return { ep: null, ambiguous: true };
  }

  const patterns = [
    /(?:ep|episode|قسمت)[\s._-]*(\d{1,3})(?!\d)/i,
    /\bS\d{1,2}E(\d{1,3})(?!\d)/i,
    /\bE(\d{1,3})(?!\d)/i,
    /[\s._-]+(\d{1,3})(?:v\d)?$/i,
  ];

  for (const re of patterns) {
    const m = stem.match(re);
    if (m) {
      const n = Number.parseInt(m[1], 10);
      if (n >= 0 && n <= 999) {
        // Guard against matching 720 / 480 / 1080 resolution
        if (n === 480 || n === 720 || n === 1080 || n === 2160) continue;
        return { ep: n, ambiguous: false };
      }
    }
  }
  return { ep: null, ambiguous: false };
}

function detectQualityTag(filename: string): string {
  const s = toAsciiDigits(filename).toLowerCase();
  if (s.includes('2160') || s.includes('4k')) return '2160p';
  if (s.includes('1080')) return '1080p';
  if (s.includes('720')) return '720p';
  if (s.includes('480')) return '480p';
  if (s.includes('360')) return '360p';
  return '720p';
}

function detectSubTag(filename: string): string {
  const s = normalizeFa(filename).toLowerCase();
  if (s.includes('دوبله') || s.includes('dub') || s.includes('farsi dub')) return 'دوبله';
  if (s.includes('هاردساب') || s.includes('hardsub') || s.includes('hs')) return 'هاردساب';
  return 'سافت‌ساب';
}

function cleanEnglishBaseName(filename: string): string {
  let s = toAsciiDigits(getStem(filename))
    .replace(/@[A-Za-z][A-Za-z0-9_]{2,}/g, ' ')
    .replace(/\[[^\]]*\]|\([^)]*\)/g, ' ')
    .replace(/\b(?:2160p|4k|1080p|720p|480p|360p|x264|x265|hevc|10bit|web[- ]?dl|bluray|softsub|hardsub|dub|farsi)\b/gi, ' ')
    .replace(/(?:ep|episode|قسمت)[\s._-]*\d{1,3}(?:v\d)?/gi, ' ')
    .replace(/\bS\d{1,2}E\d{1,3}\b/gi, ' ')
    .replace(/[\u0600-\u06FF]+/g, ' ')
    .replace(/[._-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
  if (!s) s = 'Episode';
  return s.replace(/\s+/g, '_');
}

// ---------------------------------------------------------------------------
// Individual real local module runners (zero mocks!)
// ---------------------------------------------------------------------------

export function runLocalFixnames(files: readonly LocalFileRef[], mode: 'preview' | 'go'): LocalRunResult {
  const series = getSeriesFolders(files);
  const items: LocalActionItem[] = [];
  const lines: string[] = [`>>> بررسی نام ${series.size} پوشه با فیلتر سخت‌گیرانه عناوین فارسی...`];

  for (const folder of [...series.keys()].sort((a, b) => a.localeCompare(b, 'fa'))) {
    const parts = folder.split(/\s*[-–—|]\s*/).map((p) => p.trim()).filter(Boolean);
    const persianParts = parts.filter((p) => /[\u0600-\u06FF]/.test(p));
    if (persianParts.length === 0) continue;

    const badParts = persianParts.filter((p) => !isValidPersianTitle(p));
    if (badParts.length > 0) {
      const kept = parts.filter((p) => !badParts.includes(p)).join(' - ').trim();
      const target = kept || folder.replace(/[\u0600-\u06FF]+/g, '').replace(/\s+/g, ' ').trim();
      if (target && target !== folder) {
        items.push({
          kind: 'fixname',
          source: folder,
          target,
          reason: `عبارت فارسی نامعتبر: «${badParts.join(' / ')}»`,
        });
        lines.push(`[FIX] "${folder}"  ->  "${target}"  (${badParts.join('، ')})`);
      }
    }
  }

  if (items.length === 0) {
    lines.push('هیچ پوشه‌ای با عنوان فارسی اشتباه یا نویز کانال پیدا نشد.');
  }

  return {
    moduleId: 'fixnames',
    mode,
    lines,
    items,
    summary: [
      { label: 'پوشه‌های بررسی‌شده', value: String(series.size) },
      { label: 'نیازمند اصلاح نام', value: String(items.length) },
    ],
  };
}

export function runLocalDupes(
  files: readonly LocalFileRef[],
  mode: 'preview' | 'go',
  lang: 'fa' | 'en' = 'fa'
): LocalRunResult {
  const isEn = lang === 'en';
  const series = getSeriesFolders(files);
  const groups = new Map<string, string[]>();
  const items: LocalActionItem[] = [];
  const lines: string[] = [
    isEn
      ? `>>> Scanning duplicate folders across ${series.size} folders...`
      : `>>> بررسی پوشه‌های تکراری در بین ${series.size} پوشه...`,
  ];

  for (const folder of series.keys()) {
    const key = normalizeSeriesKey(folder);
    if (!key || key.length < 2) continue;
    const list = groups.get(key) ?? [];
    list.push(folder);
    groups.set(key, list);
  }

  let dupGroups = 0;
  for (const [key, list] of groups.entries()) {
    if (list.length < 2) continue;
    dupGroups += 1;
    // Prefer the folder with the most media files; break ties by cleaner (shorter) name
    const ranked = [...list].sort((a, b) => {
      const countA = (series.get(a) ?? []).filter(
        (f) => VIDEO_EXTS.has(getExt(f.name)) || BOOK_EXTS.has(getExt(f.name))
      ).length;
      const countB = (series.get(b) ?? []).filter(
        (f) => VIDEO_EXTS.has(getExt(f.name)) || BOOK_EXTS.has(getExt(f.name))
      ).length;
      if (countB !== countA) return countB - countA;
      return a.length - b.length;
    });
    const target = ranked[0];
    lines.push(
      isEn
        ? `[DUP] Group "${key}": keep "${target}" | merge ${ranked.slice(1).join(', ')}`
        : `[DUP] گروه «${key}»: حفظ «${target}» | ادغام: ${ranked.slice(1).join('  |  ')}`
    );
    for (const dup of ranked.slice(1)) {
      items.push({
        kind: 'merge',
        source: dup,
        target,
        reason: isEn ? `Merge into "${target}"` : `هم‌نام با «${target}»`,
      });
    }
  }

  if (dupGroups === 0) {
    lines.push(isEn ? 'No duplicate series folders found.' : 'هیچ پوشه‌ی تکراری پیدا نشد.');
  }

  return {
    moduleId: 'dupes',
    mode,
    lines,
    items,
    summary: [
      { label: isEn ? 'Scanned folders' : 'پوشه‌های بررسی‌شده', value: String(series.size) },
      { label: isEn ? 'Duplicate groups' : 'گروه‌های تکراری', value: String(dupGroups) },
    ],
  };
}

export function runLocalSort(files: readonly LocalFileRef[], mode: 'preview' | 'go'): LocalRunResult {
  const series = getSeriesFolders(files);
  const items: LocalActionItem[] = [];
  const years = new Map<string, number>();
  const lines: string[] = [`>>> شناسایی سال انتشار برای ${series.size} پوشه...`];

  for (const folder of [...series.keys()].sort((a, b) => a.localeCompare(b, 'fa'))) {
    // Already inside a [YYYY] bucket?
    if (/^\[\d{4}\]$/.test(folder.trim())) continue;
    const year = extractReleaseYear(folder);
    if (year) {
      years.set(year, (years.get(year) ?? 0) + 1);
      items.push({
        kind: 'move',
        source: folder,
        target: `[${year}]/${folder}`,
        reason: `انتقال به دسته‌ی سال ${year}`,
      });
      lines.push(`[SORT] "${folder}"  ->  "[${year}]/${folder}"`);
    }
  }

  if (items.length === 0) {
    lines.push('پوشه‌ای با سال انتشار مشخص در نام پیدا نشد (برای جستجوی آنلاین سال از نسخه‌ی دسکتاپ استفاده کنید).');
  }

  return {
    moduleId: 'sort',
    mode,
    lines,
    items,
    summary: [
      { label: 'آماده مرتب‌سازی', value: String(items.length) },
      { label: 'تعداد سال‌ها', value: String(years.size) },
    ],
  };
}

export function runLocalCoversAudit(files: readonly LocalFileRef[], mode: 'preview' | 'go', moduleId: 'covers' | 'icons' = 'covers'): LocalRunResult {
  const series = getSeriesFolders(files);
  const items: LocalActionItem[] = [];
  let missingCover = 0;
  let missingIcon = 0;
  const lines: string[] = [`>>> بررسی کاور و آیکون در ${series.size} پوشه...`];

  for (const [folder, list] of [...series.entries()].sort((a, b) => a[0].localeCompare(b[0], 'fa'))) {
    const hasMedia = list.some((f) => VIDEO_EXTS.has(getExt(f.name)) || BOOK_EXTS.has(getExt(f.name)));
    if (!hasMedia) continue;
    const hasCover = list.some((f) => COVER_NAMES.has(f.name.toLowerCase()));
    const hasIcon = list.some((f) => ICON_NAMES.has(f.name.toLowerCase()));

    if (!hasCover) missingCover += 1;
    if (!hasIcon) missingIcon += 1;

    if (moduleId === 'icons' ? !hasIcon : !hasCover || !hasIcon) {
      const missing: string[] = [];
      if (!hasCover && moduleId !== 'icons') missing.push('کاور');
      if (!hasIcon) missing.push('آیکون');
      items.push({
        kind: 'cover',
        source: folder,
        reason: `فاقد ${missing.join(' و ')}`,
      });
      lines.push(`[MISSING] "${folder}" — فاقد ${missing.join(' و ')}`);
    }
  }

  if (items.length === 0) {
    lines.push('همه‌ی پوشه‌های دارای رسانه، کاور و آیکون دارند.');
  }

  return {
    moduleId,
    mode,
    lines,
    items,
    summary: [
      { label: 'بدون کاور', value: String(missingCover) },
      { label: 'بدون آیکون', value: String(missingIcon) },
    ],
  };
}

export function runLocalEpisodes(files: readonly LocalFileRef[]): LocalRunResult {
  const series = getSeriesFolders(files);
  const items: LocalActionItem[] = [];
  const csvRows: string[] = ['Series,Have,Missing'];
  const lines: string[] = [`>>> بررسی قسمت‌های جاافتاده در ${series.size} پوشه...`];
  let totalMissing = 0;

  for (const [folder, list] of [...series.entries()].sort((a, b) => a[0].localeCompare(b[0], 'fa'))) {
    const eps = new Set<number>();
    for (const f of list) {
      if (!VIDEO_EXTS.has(getExt(f.name))) continue;
      const { ep, ambiguous } = extractEpisodeNumber(f.name);
      if (!ambiguous && ep !== null && ep >= 1) eps.add(ep);
    }
    if (eps.size < 2) continue;

    const sorted = [...eps].sort((a, b) => a - b);
    const minEp = sorted[0];
    const maxEp = sorted[sorted.length - 1];
    const missing: number[] = [];
    for (let i = minEp; i <= maxEp; i++) {
      if (!eps.has(i)) missing.push(i);
    }

    if (missing.length > 0) {
      totalMissing += missing.length;
      const missStr = missing.map((n) => `Ep${String(n).padStart(2, '0')}`).join(', ');
      items.push({
        kind: 'missing',
        source: folder,
        reason: `قسمت‌های کمبود: ${missStr}`,
      });
      csvRows.push(`"${folder.replace(/"/g, '""')}",${eps.size},"${missStr}"`);
      lines.push(`[GAP] "${folder}" — موجود: ${eps.size} | کمبود: ${missStr}`);
    }
  }

  if (totalMissing === 0) {
    lines.push('هیچ قسمت جاافتاده‌ای بین اولین تا آخرین قسمت هر پوشه پیدا نشد.');
  }

  return {
    moduleId: 'episodes',
    mode: 'preview',
    lines,
    items,
    summary: [
      { label: 'سری‌های ناقص', value: String(items.length) },
      { label: 'کل قسمت‌های کمبود', value: String(totalMissing) },
    ],
    csvExport:
      items.length > 0
        ? { filename: 'missing_episodes.csv', content: '\uFEFF' + csvRows.join('\r\n') + '\r\n' }
        : undefined,
  };
}

export async function runLocalClean(
  files: readonly LocalFileRef[],
  mode: 'preview' | 'go',
  deleteDups = false
): Promise<LocalRunResult> {
  const items: LocalActionItem[] = [];
  const lines: string[] = [`>>> بررسی سلامت و تکراری‌بودن ${files.length} فایل...`];
  let brokenCount = 0;
  let dupCount = 0;

  // Group by exact byte size first (fast path)
  const bySize = new Map<number, LocalFileRef[]>();
  for (const f of files) {
    const ext = getExt(f.name);
    if (INCOMPLETE_EXTS.has(ext) || f.size === 0) {
      brokenCount += 1;
      items.push({
        kind: 'clean',
        source: f.relPath,
        target: `broken/${f.name}`,
        reason: f.size === 0 ? 'فایل خالی (۰ بایت)' : 'دانلود نیمه‌کاره',
      });
      lines.push(`[BROKEN] "${f.relPath}" (${f.size === 0 ? '0 B' : ext})`);
      continue;
    }

    if (VIDEO_EXTS.has(ext) || BOOK_EXTS.has(ext)) {
      const list = bySize.get(f.size) ?? [];
      list.push(f);
      bySize.set(f.size, list);
    }
  }

  // Verify exact duplicates via SHA-256 when browser File handle is available
  for (const [size, group] of bySize.entries()) {
    if (group.length < 2) continue;

    const hashMap = new Map<string, LocalFileRef>();
    for (const f of group) {
      let sig = `size:${size}`;
      if (f.file && typeof crypto !== 'undefined' && crypto.subtle && size <= 150 * 1024 * 1024) {
        try {
          const buf = await f.file.slice(0, Math.min(size, 4 * 1024 * 1024)).arrayBuffer();
          const digest = await crypto.subtle.digest('SHA-256', buf);
          sig = `${size}:${Array.from(new Uint8Array(digest)).slice(0, 8).map((b) => b.toString(16).padStart(2, '0')).join('')}`;
        } catch {
          // Fallback to size signature
        }
      }
      const existing = hashMap.get(sig);
      if (existing) {
        dupCount += 1;
        items.push({
          kind: 'clean',
          source: f.relPath,
          target: deleteDups ? undefined : `duplicates/${f.name}`,
          reason: deleteDups
            ? `تکراری با «${existing.relPath}» (آماده حذف)`
            : `تکراری با «${existing.relPath}»`,
        });
        lines.push(`[DUP] "${f.relPath}"  ==  "${existing.relPath}"`);
      } else {
        hashMap.set(sig, f);
      }
    }
  }

  if (items.length === 0) {
    lines.push('همه‌ی فایل‌ها سالم و بدون تکرار هستند.');
  }

  return {
    moduleId: 'clean',
    mode,
    lines,
    items,
    summary: [
      { label: 'فایل‌های خراب/نیمه‌کاره', value: String(brokenCount) },
      { label: 'فایل‌های تکراری', value: String(dupCount) },
    ],
  };
}

export function runLocalMovePreview(
  files: readonly LocalFileRef[],
  mode: 'preview' | 'go',
  moduleId: 'auto' | 'move' | 'newfolders' = 'move'
): LocalRunResult {
  const series = getSeriesFolders(files);
  const seriesKeys = [...series.keys()].map((folder) => ({
    folder,
    key: normalizeSeriesKey(folder),
  })).filter((s) => s.key.length >= 2);

  const items: LocalActionItem[] = [];
  const rootMedia = files.filter((f) => !f.relPath.includes('/') && (VIDEO_EXTS.has(getExt(f.name)) || BOOK_EXTS.has(getExt(f.name))));
  const lines: string[] = [`>>> بررسی ${rootMedia.length} فایل رهاشده در ریشه‌ی پوشه...`];

  for (const f of rootMedia) {
    const fileKey = normalizeSeriesKey(cleanEnglishBaseName(f.name).replace(/_/g, ' '));
    const matched = seriesKeys.find((s) => fileKey && (fileKey.includes(s.key) || s.key.includes(fileKey)));
    if (matched) {
      items.push({
        kind: 'move',
        source: f.name,
        target: `${matched.folder}/${f.name}`,
        reason: `تطبیق با پوشه‌ی موجود «${matched.folder}»`,
      });
      lines.push(`[MOVE] "${f.name}"  ->  "${matched.folder}/${f.name}"`);
    } else {
      const folderGuess = cleanEnglishBaseName(f.name).replace(/_/g, ' ').trim();
      items.push({
        kind: moduleId === 'move' ? 'skip' : 'move',
        source: f.name,
        target: moduleId === 'move' ? undefined : `${folderGuess}/${f.name}`,
        reason: moduleId === 'move' ? 'پوشه‌ی منطبق پیدا نشد' : `ساخت پوشه‌ی جدید «${folderGuess}»`,
      });
      lines.push(
        moduleId === 'move'
          ? `[SKIP] "${f.name}" — پوشه‌ی منطبق در ریشه پیدا نشد`
          : `[NEW] "${f.name}"  ->  "${folderGuess}/${f.name}"`
      );
    }
  }

  if (rootMedia.length === 0) {
    lines.push('هیچ فایل رسانه‌ای رهاشده‌ای در ریشه‌ی پوشه پیدا نشد.');
  }

  return {
    moduleId,
    mode,
    lines,
    items,
    summary: [
      { label: 'فایل‌های رهاشده', value: String(rootMedia.length) },
      { label: 'آماده انتقال', value: String(items.filter((i) => i.kind === 'move').length) },
    ],
  };
}

export function runLocalRenamePreview(files: readonly LocalFileRef[], mode: 'preview' | 'go' | 'undo'): LocalRunResult {
  const items: LocalActionItem[] = [];
  const videos = files.filter((f) => VIDEO_EXTS.has(getExt(f.name)));
  const lines: string[] = [`>>> بررسی استانداردسازی ${videos.length} فایل ویدیویی...`];
  let skippedStd = 0;
  let skippedAmbig = 0;

  for (const f of videos) {
    if (STANDARD_EP_RE.test(getStem(f.name))) {
      skippedStd += 1;
      continue;
    }

    const { ep, ambiguous } = extractEpisodeNumber(f.name);
    if (ambiguous || ep === null) {
      skippedAmbig += 1;
      items.push({
        kind: 'skip',
        source: f.relPath,
        reason: ambiguous ? 'چندقسمتی مبهم (رد شد)' : 'شماره قسمت نامشخص (رد شد)',
      });
      lines.push(`[SKIP] "${f.relPath}" — ${ambiguous ? 'چندقسمتی مبهم' : 'شماره قسمت نامشخص'}`);
      continue;
    }

    const ext = getExt(f.name) || '.mkv';
    const baseName = cleanEnglishBaseName(f.name);
    const quality = detectQualityTag(f.name);
    const subType = detectSubTag(f.name);
    const epTag = `Ep${String(ep).padStart(2, '0')}`;
    const newName = `@AniPlus_${baseName}_${quality}_${subType}_${epTag}${ext}`;

    if (newName !== f.name) {
      const dir = f.relPath.includes('/') ? f.relPath.slice(0, f.relPath.lastIndexOf('/')) : '';
      const target = dir ? `${dir}/${newName}` : newName;
      items.push({
        kind: 'rename',
        source: f.relPath,
        target,
        reason: 'استانداردسازی نام قسمت',
      });
      lines.push(`[RENAME] "${f.name}"  ->  "${newName}"`);
    }
  }

  if (items.length === 0) {
    lines.push('همه‌ی ویدیوها استاندارد هستند یا نیازی به تغییر نام ندارند.');
  }

  return {
    moduleId: 'rename_episodes',
    mode,
    lines,
    items,
    summary: [
      { label: 'آماده تغییر نام', value: String(items.filter((i) => i.kind === 'rename').length) },
      { label: 'از قبل استاندارد', value: String(skippedStd) },
      { label: 'مبهم / ردشده', value: String(skippedAmbig) },
    ],
  };
}

export async function runLocalAutopilot(
  files: readonly LocalFileRef[],
  options: {
    mode: 'preview' | 'go';
    auto?: boolean;
    fixnames?: boolean;
    dupes: boolean;
    covers?: boolean;
    episodes?: boolean;
    fetch: boolean;
    clean?: boolean;
    includeRename: boolean;
    lang?: 'fa' | 'en';
  }
): Promise<LocalRunResult> {
  const isEn = options.lang === 'en';
  const doAuto = options.auto ?? true;
  const doFixnames = options.fixnames ?? true;
  const doCovers = options.covers ?? true;
  const doEpisodes = options.episodes ?? true;
  const doClean = options.clean ?? true;

  const lines: string[] = [
    isEn
      ? `>>> Autopilot (${options.mode === 'go' ? 'real' : 'preview'}) on ${files.length} files`
      : `>>> اجرای خودکار (${options.mode === 'go' ? 'واقعی' : 'پیش‌نمایش'}) روی ${files.length} فایل`,
  ];
  const allItems: LocalActionItem[] = [];
  let moveCount = 0;
  let fixCount = 0;
  let coverCount = 0;
  let missingSeriesCount = 0;
  let csvExport: { filename: string; content: string } | undefined;

  if (options.includeRename) {
    const ren = runLocalRenamePreview(files, options.mode);
    lines.push(
      '',
      isEn
        ? `--- Step 0: RENAME (${ren.items.filter((i) => i.kind === 'rename').length} items) ---`
        : `--- مرحله ۰: استانداردسازی نام قسمت‌ها (${ren.items.filter((i) => i.kind === 'rename').length} مورد) ---`,
      ...ren.lines.slice(1)
    );
    allItems.push(...ren.items);
  } else {
    lines.push('', isEn ? '--- Step 0: RENAME (disabled) ---' : '--- مرحله ۰: RENAME (غیرفعال) ---');
  }

  if (doAuto) {
    const auto = runLocalMovePreview(files, options.mode, 'auto');
    moveCount = auto.items.filter((i) => i.kind === 'move').length;
    lines.push(
      '',
      isEn
        ? `--- Step 1: AUTO (${auto.items.length} items) ---`
        : `--- مرحله ۱: انتقال فایل‌ها / AUTO (${auto.items.length} مورد) ---`,
      ...auto.lines.slice(1)
    );
    allItems.push(...auto.items);
  } else {
    lines.push('', isEn ? '--- Step 1: AUTO (disabled) ---' : '--- مرحله ۱: AUTO (غیرفعال) ---');
  }

  if (doFixnames) {
    const fix = runLocalFixnames(files, options.mode);
    fixCount = fix.items.length;
    lines.push(
      '',
      isEn
        ? `--- Step 2: FIXNAMES (${fix.items.length} items) ---`
        : `--- مرحله ۲: اصلاح نام پوشه‌ها / FIXNAMES (${fix.items.length} مورد) ---`,
      ...fix.lines.slice(1)
    );
    allItems.push(...fix.items);
  } else {
    lines.push('', isEn ? '--- Step 2: FIXNAMES (disabled) ---' : '--- مرحله ۲: FIXNAMES (غیرفعال) ---');
  }

  if (options.dupes) {
    const dup = runLocalDupes(files, options.mode, options.lang ?? 'fa');
    lines.push(
      '',
      isEn
        ? `--- Step 3: DUPES (${dup.items.length} items) ---`
        : `--- مرحله ۳: ادغام تکراری‌ها / DUPES (${dup.items.length} مورد) ---`,
      ...dup.lines.slice(1)
    );
    allItems.push(...dup.items);
  } else {
    lines.push('', isEn ? '--- Step 3: DUPES (disabled) ---' : '--- مرحله ۳: DUPES (غیرفعال) ---');
  }

  if (doCovers) {
    const cov = runLocalCoversAudit(files, options.mode, 'covers');
    coverCount = cov.items.length;
    lines.push(
      '',
      isEn
        ? `--- Step 4: COVERS + ICONS (${cov.items.length} folders need art) ---`
        : `--- مرحله ۴: کاور و آیکون / COVERS + ICONS (${cov.items.length} پوشه نیازمند) ---`,
      ...cov.lines.slice(1)
    );
    allItems.push(...cov.items);
  } else {
    lines.push('', isEn ? '--- Step 4: COVERS + ICONS (disabled) ---' : '--- مرحله ۴: COVERS + ICONS (غیرفعال) ---');
  }

  if (doEpisodes) {
    const eps = runLocalEpisodes(files);
    missingSeriesCount = eps.items.length;
    csvExport = eps.csvExport;
    lines.push(
      '',
      isEn
        ? `--- Step 5: EPISODES (${eps.items.length} incomplete series) ---`
        : `--- مرحله ۵: قسمت‌های جاافتاده / EPISODES (${eps.items.length} سری ناقص) ---`,
      ...eps.lines.slice(1)
    );
    allItems.push(...eps.items);
  } else {
    lines.push('', isEn ? '--- Step 5: EPISODES (disabled) ---' : '--- مرحله ۵: EPISODES (غیرفعال) ---');
  }

  if (doClean) {
    const cln = await runLocalClean(files, options.mode);
    lines.push(
      '',
      isEn
        ? `--- Step 6: CLEAN (${cln.items.length} items) ---`
        : `--- مرحله ۶: بررسی سلامت و تکراری / CLEAN (${cln.items.length} مورد) ---`,
      ...cln.lines.slice(1)
    );
    allItems.push(...cln.items);
  } else {
    lines.push('', isEn ? '--- Step 6: CLEAN (disabled) ---' : '--- مرحله ۶: CLEAN (غیرفعال) ---');
  }

  return {
    moduleId: 'autopilot',
    mode: options.mode,
    lines,
    items: allItems,
    csvExport,
    summary: [
      { label: isEn ? 'Files to move' : 'فایل آماده انتقال', value: String(moveCount) },
      { label: isEn ? 'Bad Persian titles' : 'نام فارسی نیازمند اصلاح', value: String(fixCount) },
      { label: isEn ? 'Missing cover/icon' : 'پوشه بدون کاور/آیکون', value: String(coverCount) },
      { label: isEn ? 'Incomplete series' : 'سری‌های با قسمت کمبود', value: String(missingSeriesCount) },
    ],
    requiresDesktopFor: options.fetch
      ? isEn
        ? 'Telegram episode fetching and online cover downloads run inside the desktop app.'
        : 'دریافت قسمت‌ها از تلگرام و دانلود کاور آنلاین در نسخه‌ی دسکتاپ اجرا می‌شود.'
      : undefined,
  };
}

/**
 * Dispatcher for running any module right inside the browser on real user-selected files.
 */
export async function runLocalModule(
  moduleId: string,
  files: readonly LocalFileRef[],
  mode: 'preview' | 'go' | 'undo',
  options: {
    auto?: boolean;
    fixnames?: boolean;
    dupes?: boolean;
    covers?: boolean;
    episodes?: boolean;
    fetch?: boolean;
    clean?: boolean;
    deleteDups?: boolean;
    includeRename?: boolean;
    lang?: 'fa' | 'en';
  } = {}
): Promise<LocalRunResult> {
  const isEn = options.lang === 'en';
  if (files.length === 0 && !['fetch', 'airing', 'missing', 'marveldc', 'sites'].includes(moduleId)) {
    return {
      moduleId,
      mode,
      lines: [
        isEn
          ? 'Please choose a folder first so the scan runs on your real files.'
          : 'ابتدا یک پوشه از سیستم خود انتخاب کنید تا بررسی واقعی روی فایل‌های آن انجام شود.',
      ],
      items: [],
      summary: [{ label: isEn ? 'Selected files' : 'فایل‌های انتخاب‌شده', value: '0' }],
    };
  }

  switch (moduleId) {
    case 'autopilot':
      return runLocalAutopilot(files, {
        mode: mode === 'go' ? 'go' : 'preview',
        auto: options.auto ?? true,
        fixnames: options.fixnames ?? true,
        dupes: options.dupes ?? true,
        covers: options.covers ?? true,
        episodes: options.episodes ?? true,
        fetch: options.fetch ?? true,
        clean: options.clean ?? true,
        includeRename: options.includeRename ?? false,
        lang: options.lang ?? 'fa',
      });
    case 'auto':
    case 'move':
    case 'newfolders':
      return runLocalMovePreview(files, mode === 'go' ? 'go' : 'preview', moduleId);
    case 'sort':
      return runLocalSort(files, mode === 'go' ? 'go' : 'preview');
    case 'fixnames':
      return runLocalFixnames(files, mode === 'go' ? 'go' : 'preview');
    case 'dupes':
      return runLocalDupes(files, mode === 'go' ? 'go' : 'preview', options.lang ?? 'fa');
    case 'clean':
      return runLocalClean(files, mode === 'go' ? 'go' : 'preview', options.deleteDups);
    case 'covers':
      return runLocalCoversAudit(files, mode === 'go' ? 'go' : 'preview', 'covers');
    case 'icons':
      return runLocalCoversAudit(files, mode === 'go' ? 'go' : 'preview', 'icons');
    case 'episodes':
      return runLocalEpisodes(files);
    case 'rename_episodes':
      return runLocalRenamePreview(files, mode);
    default:
      return {
        moduleId,
        mode,
        lines: isEn
          ? [
              `Module "${moduleId}" requires direct Telegram or online database access.`,
              'Run this module inside the desktop app (anime_all-GUI.exe).',
            ]
          : [
              `ماژول «${moduleId}» برای اجرا نیاز به اتصال مستقیم به تلگرام یا سرویس‌های آنلاین دارد.`,
              'در نسخه‌ی دسکتاپ برنامه (anime_all-GUI.exe) این ماژول مستقیماً اجرا می‌شود.',
            ],
        items: [],
        summary: [{ label: isEn ? 'Status' : 'وضعیت', value: isEn ? 'Requires online app' : 'نیازمند اتصال آنلاین' }],
        requiresDesktopFor: moduleId,
      };
  }
}

// ---------------------------------------------------------------------------
// Real File System Access API reader & executor (Chrome/Edge)
// ---------------------------------------------------------------------------

export type DirectoryHandleLike = {
  name: string;
  entries?: () => AsyncIterable<[string, unknown]>;
  getFileHandle?: (name: string, opts?: { create?: boolean }) => Promise<{
    createWritable: () => Promise<{ write: (data: Blob) => Promise<void>; close: () => Promise<void> }>;
    getFile: () => Promise<File>;
  }>;
  getDirectoryHandle?: (name: string, opts?: { create?: boolean }) => Promise<DirectoryHandleLike>;
  removeEntry?: (name: string, opts?: { recursive?: boolean }) => Promise<void>;
  queryPermission?: (desc: { mode: 'read' | 'readwrite' }) => Promise<'granted' | 'denied' | 'prompt'>;
  requestPermission?: (desc: { mode: 'read' | 'readwrite' }) => Promise<'granted' | 'denied' | 'prompt'>;
};

/** Recursively read all files from a FileSystemDirectoryHandle without changing anything. */
export async function readDirectoryHandleEntries(
  root: DirectoryHandleLike,
  prefix = ''
): Promise<{ relativePath: string; size: number; file: File }[]> {
  const out: { relativePath: string; size: number; file: File }[] = [];
  if (!root.entries) return out;

  for await (const [entryName, raw] of root.entries()) {
    const entry = raw as { kind: 'file' | 'directory'; getFile?: () => Promise<File> };
    const nextPath = prefix ? `${prefix}/${entryName}` : `${root.name}/${entryName}`;
    if (entry.kind === 'file' && entry.getFile) {
      try {
        const f = await entry.getFile();
        out.push({ relativePath: nextPath, size: f.size, file: f });
      } catch {
        // Ignore unreadable locked files
      }
    } else if (entry.kind === 'directory') {
      const sub = await readDirectoryHandleEntries(raw as DirectoryHandleLike, nextPath);
      out.push(...sub);
    }
  }
  return out;
}

/**
 * Execute real file move/rename operations directly on disk via the File System Access API
 * (only when the user explicitly confirms --go and grants readwrite permission).
 */
export async function applyLocalFileActions(
  root: DirectoryHandleLike,
  items: readonly LocalActionItem[],
  deleteDups = false
): Promise<{ applied: number; failed: number; logs: string[]; undoOps: { from: string; to: string }[] }> {
  const logs: string[] = [];
  const undoOps: { from: string; to: string }[] = [];
  let applied = 0;
  let failed = 0;

  if (root.requestPermission) {
    const perm = await root.requestPermission({ mode: 'readwrite' });
    if (perm !== 'granted') {
      return {
        applied: 0,
        failed: items.length,
        logs: ['اجازه‌ی نوشتن روی پوشه صادر نشد؛ هیچ تغییری اعمال نشد.'],
        undoOps: [],
      };
    }
  }

  const getParentAndName = async (path: string, createDirs: boolean) => {
    const parts = path.split('/').filter(Boolean);
    const filename = parts.pop()!;
    let curr = root;
    for (const part of parts) {
      if (!curr.getDirectoryHandle) throw new Error('Directory handle missing');
      curr = await curr.getDirectoryHandle(part, { create: createDirs });
    }
    return { parent: curr, filename };
  };

  const copyDirRecursive = async (
    srcDir: DirectoryHandleLike,
    dstDir: DirectoryHandleLike,
    srcRel: string,
    dstRel: string
  ) => {
    if (!srcDir.entries) return;
    for await (const [entryName, raw] of srcDir.entries()) {
      const entry = raw as { kind: 'file' | 'directory'; getFile?: () => Promise<File> };
      const childSrc = `${srcRel}/${entryName}`;
      const childDst = `${dstRel}/${entryName}`;
      if (entry.kind === 'file' && entry.getFile && dstDir.getFileHandle) {
        const fileData = await entry.getFile();
        const dstFile = await dstDir.getFileHandle(entryName, { create: true });
        const writable = await dstFile.createWritable();
        await writable.write(fileData);
        await writable.close();
        undoOps.push({ from: childDst, to: childSrc });
        applied += 1;
        logs.push(`[OK] ${childSrc} -> ${childDst}`);
      } else if (entry.kind === 'directory' && dstDir.getDirectoryHandle) {
        const nextDst = await dstDir.getDirectoryHandle(entryName, { create: true });
        await copyDirRecursive(raw as DirectoryHandleLike, nextDst, childSrc, childDst);
      }
    }
  };

  for (const item of items) {
    if (
      item.kind !== 'move' &&
      item.kind !== 'rename' &&
      item.kind !== 'clean' &&
      item.kind !== 'fixname' &&
      item.kind !== 'merge'
    ) {
      continue;
    }

    try {
      // Directory-level fixname / merge operations (recursive safe copy + remove source)
      if ((item.kind === 'fixname' || item.kind === 'merge') && item.target && root.getDirectoryHandle && root.removeEntry) {
        const srcDir = await root.getDirectoryHandle(item.source, { create: false });
        const dstDir = await root.getDirectoryHandle(item.target, { create: true });
        await copyDirRecursive(srcDir, dstDir, item.source, item.target);
        await root.removeEntry(item.source, { recursive: true });
        continue;
      }

      const src = await getParentAndName(item.source, false);
      if (item.kind === 'clean' && !item.target && deleteDups) {
        if (!src.parent.removeEntry) throw new Error('Cannot remove');
        await src.parent.removeEntry(src.filename);
        applied += 1;
        logs.push(`[DELETED] ${item.source}`);
        continue;
      }

      if (!item.target || !src.parent.getFileHandle) continue;

      // Support folder moves generated by SORT (e.g. "Frieren [2023]" -> "[2023]/Frieren [2023]")
      if (item.kind === 'move' && !item.source.includes('/') && root.getDirectoryHandle && root.removeEntry) {
        let isDir = false;
        let srcDirHandle: DirectoryHandleLike | null = null;
        try {
          srcDirHandle = await root.getDirectoryHandle(item.source, { create: false });
          isDir = true;
        } catch {
          isDir = false;
        }
        if (isDir && srcDirHandle) {
          const targetParts = item.target.split('/').filter(Boolean);
          let dstDir: DirectoryHandleLike = root;
          for (const part of targetParts) {
            if (!dstDir.getDirectoryHandle) throw new Error('Directory handle missing');
            dstDir = await dstDir.getDirectoryHandle(part, { create: true });
          }
          await copyDirRecursive(srcDirHandle, dstDir, item.source, item.target);
          await root.removeEntry(item.source, { recursive: true });
          continue;
        }
      }

      const dst = await getParentAndName(item.target, true);
      if (!dst.parent.getFileHandle || !src.parent.removeEntry) continue;

      const srcFileHandle = await src.parent.getFileHandle(src.filename, { create: false });
      const fileData = await srcFileHandle.getFile();
      const dstFileHandle = await dst.parent.getFileHandle(dst.filename, { create: true });
      const writable = await dstFileHandle.createWritable();
      await writable.write(fileData);
      await writable.close();
      await src.parent.removeEntry(src.filename);

      applied += 1;
      undoOps.push({ from: item.target, to: item.source });
      logs.push(`[OK] ${item.source} -> ${item.target}`);
    } catch (err) {
      failed += 1;
      logs.push(`[ERR] ${item.source}: ${err instanceof Error ? err.message : 'خطای دسترسی'}`);
    }
  }

  return { applied, failed, logs, undoOps };
}
