export type Lang = 'fa' | 'en';

export const LANG_STORAGE_KEY = 'anime_all_lang_v1';
export const DISABLED_MODULES_STORAGE_KEY = 'anime_all_disabled_modules_v1';
export const APP_LOGO_PATH = '/assets/aistudio/logo_cb2f2fc5.png';

export function loadStoredLang(raw: string | null): Lang {
  return raw === 'en' ? 'en' : 'fa';
}

export function getLangDir(lang: Lang): 'rtl' | 'ltr' {
  return lang === 'fa' ? 'rtl' : 'ltr';
}

export function loadDisabledModules(raw: string | null): string[] {
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter((x): x is string => typeof x === 'string' && x.length > 0);
  } catch {
    return [];
  }
}

export function formatNum(value: number, lang: Lang): string {
  return value.toLocaleString(lang === 'fa' ? 'fa-IR' : 'en-US');
}

export function isLtrToken(text: string): boolean {
  return !/[\u0600-\u06FF]/.test(text);
}

export interface ModuleText {
  title: string;
  shortDesc: string;
  positionalLabel?: string;
  positionalPlaceholder?: string;
  options?: Record<string, { label: string; placeholder?: string }>;
}

export const MODULE_TEXT_EN: Record<string, ModuleText> = {
  autopilot: {
    title: 'All-in-One Runner (Autopilot)',
    shortDesc: 'Runs the full pipeline AUTO → FIXNAMES → DUPES → COVERS/ICONS → EPISODES → FETCH on one folder.',
    options: {
      new_in: { label: 'Subfolder for new series', placeholder: 'e.g. Airing' },
      dupes: { label: 'Merge duplicate folders (DUPES)' },
      fetch: { label: 'Fetch missing episodes from Telegram (FETCH)' },
    },
  },
  auto: {
    title: 'Auto Move & Organize (AUTO)',
    shortDesc: 'Moves loose downloads into matching series folders or creates new folders with verified titles and covers.',
    options: {
      new_in: { label: 'Subfolder for new series', placeholder: 'e.g. Airing' },
      official_name: { label: 'Use official site name' },
      site_cover_first: { label: 'Prefer site covers over Telegram' },
      delete_dups: { label: 'Delete duplicate files' },
    },
  },
  sort: {
    title: 'Sort by Year (SORT)',
    shortDesc: 'Groups anime and manhwa folders into release year folders ([2025], [2026], etc.).',
    options: {
      online: { label: 'Lookup missing years online' },
    },
  },
  move: {
    title: 'Move Files to Folders (MOVE)',
    shortDesc: 'Moves loose files directly into matching existing folders inside the library.',
    options: {
      online: { label: 'Search online for alternate titles' },
      delete_dups: { label: 'Delete duplicate files' },
      no_check: { label: 'Skip incomplete download check' },
    },
  },
  newfolders: {
    title: 'Create New Folders (NEW FOLDERS)',
    shortDesc: 'Looks up title and release year online for unmatched files and creates folders for them.',
    options: {
      create: { label: 'Create new folders for unmatched files' },
      covers: { label: 'Fetch covers after moving' },
      icons: { label: 'Create folder icons after moving' },
      keep_name: { label: 'Keep original filenames' },
    },
  },
  fixnames: {
    title: 'Fix Folder Names (FIXNAMES)',
    shortDesc: 'Removes invalid Persian channel/tutorial/noise text using strict anti-false-positive filters.',
    options: {
      offline: { label: 'Offline mode (no internet lookup)' },
    },
  },
  dupes: {
    title: 'Merge Duplicate Folders (DUPES)',
    shortDesc: 'Detects multiple folders belonging to the same series and merges them into one.',
  },
  clean: {
    title: 'Clean Download Folder (CLEAN)',
    shortDesc: 'Separates files into healthy, broken/incomplete, and duplicate buckets.',
    options: {
      delete_dups: { label: 'Permanently delete duplicates (instead of moving to duplicates/)' },
    },
  },
  covers: {
    title: 'Fetch Covers (COVERS)',
    shortDesc: 'Downloads missing cover artwork from Telegram channels and online databases.',
    options: {
      icons: { label: 'Convert cover to folder icon after download' },
      refresh: { label: 'Overwrite existing covers' },
      telegram_only: { label: 'Telegram channels only' },
      site_only: { label: 'Web databases only' },
    },
  },
  icons: {
    title: 'Build Folder Icons (ICONS)',
    shortDesc: 'Converts each folder cover image into a native Windows folder icon.',
    options: {
      force: { label: 'Rebuild all icons even if they already exist' },
    },
  },
  episodes: {
    title: 'Missing Episodes (EPISODES)',
    shortDesc: 'Scans episode gaps inside every series folder and exports missing_episodes.csv.',
    options: {
      only_airing: { label: 'Currently airing series only' },
      series: { label: 'Show series summary only' },
      offline: { label: 'Offline mode' },
    },
  },
  fetch: {
    title: 'Fetch from Telegram (FETCH)',
    shortDesc: 'Searches active Telegram channels for missing episodes and forwards them to Saved Messages.',
    options: {
      from_start: { label: 'Check from Episode 1 (even before first local file)' },
      deep: { label: 'Deep search inside source channels' },
      history: { label: 'Posts to scan (e.g. 15000)', placeholder: 'Default: 3000' },
    },
  },
  airing: {
    title: 'Airing Status (AIRING)',
    shortDesc: 'Shows which series have finished airing and which ones still release weekly.',
    options: {
      only_airing: { label: 'Show airing titles only' },
    },
  },
  missing: {
    title: 'Missing Titles by Year (MISSING)',
    shortDesc: 'Lists popular titles from a year or range (e.g. 2026 or 2020-2026) missing from your library.',
    positionalLabel: 'Year or year range',
    positionalPlaceholder: '2026 or 2020-2026',
    options: {
      upcoming: { label: 'Include upcoming titles' },
      all_formats: { label: 'All formats (Movies, OVA, etc.)' },
    },
  },
  marveldc: {
    title: 'Marvel / DC Animations',
    shortDesc: 'Lists missing Marvel and DC animated titles compared to your local library.',
    options: {
      only: { label: 'Brand filter (marvel or dc)', placeholder: 'marvel or dc' },
    },
  },
  sites: {
    title: 'Test Site Search (SITES)',
    shortDesc: 'Tests title lookup across AniList, TMDB, and MAL to verify match quality.',
    positionalLabel: 'Title to test',
    positionalPlaceholder: 'e.g. Frieren',
    options: {
      book: { label: 'Search as manhwa/manga (--book)' },
    },
  },
  rename_episodes: {
    title: 'Standardize Episodes & Chapters (rename_episodes / unify)',
    shortDesc: 'Renames anime (@AniPlus_Name_Quality_SubType_EpNumber.mkv) and manhwa chapters (@AniPlus_Name_Ch05.zip) with exact digits and Undo.',
    options: {
      sub: { label: 'Default subtitle type (for unlabeled videos)', placeholder: 'هاردساب / سافت‌ساب / دوبله' },
      name: { label: 'Series title (for untitled files like 181.zip)', placeholder: 'e.g. Solo Leveling' },
      pad: { label: 'Min episode/chapter digits (0 = keep exact)', placeholder: 'e.g. 2' },
    },
  },
};

export const CATEGORY_LABELS_EN: Record<string, string> = {
  all: 'All Modules',
  organize: 'Organize & Move',
  media: 'Covers, Icons & Episodes',
  telegram: 'Telegram & Fetch',
  tools: 'Audit & Naming',
};

export const UI_COPY = {
  fa: {
    brandTitle: 'مدیریت رسانه anime_all',
    navLabel: 'بخش‌های برنامه',
    navMobileLabel: 'بخش‌های برنامه در موبایل',
    tabChannels: 'کانال‌ها',
    tabModules: 'همه‌ی ماژول‌ها',
    tabAutopilot: 'اجرای خودکار',
    tabExport: 'پیش‌نمایش و خروجی',
    tabAppearance: 'رنگ و ظاهر',
    tabGuide: 'راهنمای پایتون',
    runAllCta: 'اجرای همه‌کاره',
    switchLangLabel: 'English',
    switchLangAria: 'تغییر زبان به انگلیسی',
    addChannelHintPrefix: 'لیست آماده است؟ می‌توانید چند کانال را یکجا اضافه کنید یا فایل txt بارگذاری نمایید.',
    bulkAdd: 'افزودن گروهی',
    cancel: 'انصراف',
    close: 'بستن',
    confirm: 'تأیید',
    deleteConfirmTitle: 'تأیید حذف کانال',
    deleteConfirmBtn: 'حذف کانال',
    resetConfirmTitle: 'بازگردانی کانال‌های پیش‌فرض',
    resetConfirmDesc: 'آیا مطمئن هستید که می‌خواهید لیست فعلی با ۲۶ کانال پیش‌فرض (با قرار گرفتن AnimotionArt در ردیف اول) جایگزین شود؟',
    resetConfirmBtn: 'بازگردانی پیش‌فرض‌ها',
    autopilotGoTitle: 'تأیید اجرای همه‌کاره',
    autopilotGoBtn: 'اجرای همه‌کاره',
    importJsonTitle: 'تأیید جایگزینی از فایل JSON',
    importTxtTitle: 'تأیید افزودن از فایل متنی',
    importJsonBtn: 'جایگزینی لیست',
    importTxtBtn: 'افزودن به لیست',
    active: 'فعال',
    disabled: 'غیرفعال',
    all: 'همه',
    enableAll: 'فعال‌سازی همه',
    disableAll: 'غیرفعال‌سازی همه',
    enabledCount: 'فعال',
    totalCount: 'کل',
    pickFolder: 'انتخاب پوشه',
    noFolderSelected: 'هنوز پوشه‌ای انتخاب نشده است.',
    selectedFolder: 'پوشه‌ی انتخاب‌شده',
    activeFolder: 'پوشه‌ی فعال',
    filesWord: 'فایل',
    writeAccessOn: 'دسترسی تغییر فعال',
    preview: 'پیش‌نمایش',
    runModule: 'اجرای ماژول',
    runPreview: 'اجرای پیش‌نمایش',
    runReal: 'اجرای واقعی',
    undoLast: 'برگرداندن آخرین تغییر',
    stop: 'توقف',
    running: 'در حال اجرا...',
    done: 'انجام شد',
    downloadCsv: 'دانلود CSV',
    outputTitle: 'خروجی اجرا',
    liveLogTitle: 'گزارش اجرای زنده',
    waitingOutput: 'در انتظار خروجی...',
    detailsTitle: 'جزئیات موارد شناسایی‌شده',
    itemsWord: 'مورد',
    colSource: 'فایل / پوشه',
    colTarget: 'تغییر / نتیجه',
    colReason: 'توضیح',
    copyCommand: 'کپی دستور',
    copied: 'کپی شد',
    downloadLauncher: 'دانلود لانچر',
    cliOptional: 'دستور خط فرمان (اختیاری)',
    cliOptionsAutopilot: 'گزینه‌های خط فرمان و دانلود فایل کمکی (اختیاری)',
    show: 'نمایش',
    realModeFlag: 'واقعی (--go)',
    commandModeAria: 'حالت دستور',
  },
  en: {
    brandTitle: 'anime_all Media Manager',
    navLabel: 'App sections',
    navMobileLabel: 'Mobile app sections',
    tabChannels: 'Channels',
    tabModules: 'All Modules',
    tabAutopilot: 'Autopilot',
    tabExport: 'Preview & Export',
    tabAppearance: 'Colors & Theme',
    tabGuide: 'Python Guide',
    runAllCta: 'Run All',
    switchLangLabel: 'فارسی',
    switchLangAria: 'Switch language to Persian',
    addChannelHintPrefix: 'Already have a list? Add multiple channels at once or upload a txt file.',
    bulkAdd: 'Bulk Add',
    cancel: 'Cancel',
    close: 'Close',
    confirm: 'Confirm',
    deleteConfirmTitle: 'Confirm Channel Removal',
    deleteConfirmBtn: 'Remove Channel',
    resetConfirmTitle: 'Restore Default Channels',
    resetConfirmDesc: 'Replace the current list with the 26 default channels (with AnimotionArt prioritized first)?',
    resetConfirmBtn: 'Restore Defaults',
    autopilotGoTitle: 'Confirm Full Autopilot Run',
    autopilotGoBtn: 'Run All-in-One',
    importJsonTitle: 'Confirm JSON Replacement',
    importTxtTitle: 'Confirm Text Import',
    importJsonBtn: 'Replace List',
    importTxtBtn: 'Add to List',
    active: 'Enabled',
    disabled: 'Disabled',
    all: 'All',
    enableAll: 'Enable all',
    disableAll: 'Disable all',
    enabledCount: 'Active',
    totalCount: 'Total',
    pickFolder: 'Choose Folder',
    noFolderSelected: 'No folder selected yet.',
    selectedFolder: 'Selected folder',
    activeFolder: 'Active folder',
    filesWord: 'files',
    writeAccessOn: 'Write access granted',
    preview: 'Preview',
    runModule: 'Run Module',
    runPreview: 'Run Preview',
    runReal: 'Run Real',
    undoLast: 'Undo Last Change',
    stop: 'Stop',
    running: 'Running...',
    done: 'Done',
    downloadCsv: 'Download CSV',
    outputTitle: 'Execution Output',
    liveLogTitle: 'Live Execution Log',
    waitingOutput: 'Waiting for output...',
    detailsTitle: 'Detected Items',
    itemsWord: 'items',
    colSource: 'File / Folder',
    colTarget: 'Change / Result',
    colReason: 'Details',
    copyCommand: 'Copy command',
    copied: 'Copied',
    downloadLauncher: 'Download launcher',
    cliOptional: 'CLI command (optional)',
    cliOptionsAutopilot: 'CLI options & helper launcher (optional)',
    show: 'Show',
    realModeFlag: 'Real (--go)',
    commandModeAria: 'Command mode',
  },
} as const;
