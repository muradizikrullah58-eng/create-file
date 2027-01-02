import { buildWindowsExecLines, buildWindowsToolFinderLines } from './autopilot.ts';

export type ModuleTool = 'anime_all' | 'rename_episodes';

export type ModuleCategory = 'organize' | 'media' | 'telegram' | 'tools';

export interface ModuleOptionDef {
  id: string;
  label: string;
  description?: string;
  type: 'boolean' | 'text';
  flag: string;
  /** If true, passing the flag when false instead of true */
  invertFlag?: boolean;
  placeholder?: string;
  defaultValue: boolean | string;
}

export interface ModuleDefinition {
  id: string;
  tool: ModuleTool;
  command: string;
  title: string;
  shortDesc: string;
  category: ModuleCategory;
  /** True when the module supports preview vs --go real changes */
  supportsGo: boolean;
  /** True when running --go can permanently delete files */
  destructiveOption?: string;
  /** Requires a positional argument (e.g. year for missing, query for sites) */
  positionalArg?: {
    label: string;
    placeholder: string;
    required: boolean;
    defaultValue?: string;
  };
  /** Accepts target folder path as positional arg */
  acceptsFolder: boolean;
  /** Supports --undo (rename_episodes.py) */
  supportsUndo?: boolean;
  options: ModuleOptionDef[];
}

export const MODULE_CATEGORIES: readonly { id: ModuleCategory | 'all'; label: string }[] = [
  { id: 'all', label: 'همه‌ی ماژول‌ها' },
  { id: 'organize', label: 'مرتب‌سازی و انتقال' },
  { id: 'media', label: 'کاور، آیکون و قسمت‌ها' },
  { id: 'telegram', label: 'تلگرام و دریافت' },
  { id: 'tools', label: 'بررسی و نام‌گذاری' },
];

export const ALL_MODULES: readonly ModuleDefinition[] = [
  {
    id: 'autopilot',
    tool: 'anime_all',
    command: 'autopilot',
    title: 'اجرای همه‌کاره (Autopilot)',
    shortDesc: 'اجرای زنجیره‌ای \u2066AUTO → FIXNAMES → DUPES → COVERS/ICONS → EPISODES → FETCH\u2069 روی یک پوشه.',
    category: 'organize',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'new_in', label: 'زیرپوشه سری‌های جدید', type: 'text', flag: '--new-in', placeholder: 'مثال: در حال پخش', defaultValue: '' },
      { id: 'dupes', label: 'ادغام پوشه‌های تکراری (DUPES)', type: 'boolean', flag: '--no-dupes', invertFlag: true, defaultValue: true },
      { id: 'fetch', label: 'دریافت قسمت‌های جاافتاده از تلگرام (FETCH)', type: 'boolean', flag: '--no-fetch', invertFlag: true, defaultValue: true },
    ],
  },
  {
    id: 'auto',
    tool: 'anime_all',
    command: 'auto',
    title: 'انتقال خودکار (AUTO)',
    shortDesc: 'فایل‌های دانلودشده را به پوشه سری منتقل می‌کند یا پوشه جدید همراه با نام فارسی و کاور می‌سازد.',
    category: 'organize',
    supportsGo: true,
    destructiveOption: 'delete_dups',
    acceptsFolder: true,
    options: [
      { id: 'new_in', label: 'زیرپوشه سری‌های جدید', type: 'text', flag: '--new-in', placeholder: 'مثال: در حال پخش', defaultValue: '' },
      { id: 'official_name', label: 'استفاده از نام رسمی سایت', type: 'boolean', flag: '--official-name', defaultValue: false },
      { id: 'site_cover_first', label: 'اولویت کاور سایت بر تلگرام', type: 'boolean', flag: '--site-cover-first', defaultValue: false },
      { id: 'delete_dups', label: 'حذف فایل‌های تکراری', type: 'boolean', flag: '--delete-dups', defaultValue: false },
    ],
  },
  {
    id: 'sort',
    tool: 'anime_all',
    command: 'sort',
    title: 'مرتب‌سازی بر اساس سال (SORT)',
    shortDesc: 'پوشه‌های انیمه/مانهوا را داخل پوشه‌های سال انتشار (\u2066[2025]\u2069، \u2066[2026]\u2069 و…) دسته‌بندی می‌کند.',
    category: 'organize',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'online', label: 'جستجوی آنلاین برای پوشه‌های بدون سال', type: 'boolean', flag: '--online', defaultValue: true },
    ],
  },
  {
    id: 'move',
    tool: 'anime_all',
    command: 'move',
    title: 'انتقال فایل‌ها به پوشه (MOVE)',
    shortDesc: 'فایل‌های رهاشده را به پوشه‌ی هم‌نام و منطبق داخل کتابخانه منتقل می‌کند.',
    category: 'organize',
    supportsGo: true,
    destructiveOption: 'delete_dups',
    acceptsFolder: true,
    options: [
      { id: 'online', label: 'جستجوی آنلاین برای نام‌های دیگر', type: 'boolean', flag: '--online', defaultValue: true },
      { id: 'delete_dups', label: 'حذف فایل‌های تکراری', type: 'boolean', flag: '--delete-dups', defaultValue: false },
      { id: 'no_check', label: 'بدون بررسی فایل‌های در حال دانلود', type: 'boolean', flag: '--no-check', defaultValue: false },
    ],
  },
  {
    id: 'newfolders',
    tool: 'anime_all',
    command: 'newfolders',
    title: 'ساخت پوشه جدید (NEW FOLDERS)',
    shortDesc: 'برای فایل‌های بدون پوشه از اینترنت نام و سال پیدا کرده و پوشه جدید می‌سازد.',
    category: 'organize',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'create', label: 'ساخت پوشه جدید برای فایل‌های جدید', type: 'boolean', flag: '--create', defaultValue: true },
      { id: 'covers', label: 'دریافت کاور بعد از انتقال', type: 'boolean', flag: '--covers', defaultValue: true },
      { id: 'icons', label: 'ساخت آیکون پوشه بعد از انتقال', type: 'boolean', flag: '--icons', defaultValue: true },
      { id: 'keep_name', label: 'حفظ نام اصلی فایل', type: 'boolean', flag: '--keep-name', defaultValue: false },
    ],
  },
  {
    id: 'fixnames',
    tool: 'anime_all',
    command: 'fixnames',
    title: 'اصلاح نام پوشه‌ها (FIXNAMES)',
    shortDesc: 'نام‌های اشتباه پوشه‌ها را با فیلتر سخت‌گیرانه عناوین فارسی اصلاح و مرتب می‌کند.',
    category: 'organize',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'offline', label: 'حالت آفلاین (بدون جستجوی اینترنتی)', type: 'boolean', flag: '--offline', defaultValue: false },
    ],
  },
  {
    id: 'dupes',
    tool: 'anime_all',
    command: 'dupes',
    title: 'ادغام پوشه‌های تکراری (DUPES)',
    shortDesc: 'پوشه‌هایی که مربوط به یک اثر یکسان هستند را پیدا و در یک پوشه ادغام می‌کند.',
    category: 'organize',
    supportsGo: true,
    acceptsFolder: true,
    options: [],
  },
  {
    id: 'clean',
    tool: 'anime_all',
    command: 'clean',
    title: 'پاک‌سازی پوشه دانلود (CLEAN)',
    shortDesc: 'فایل‌ها را به پوشه‌های سالم، خراب و تکراری تفکیک می‌کند.',
    category: 'organize',
    supportsGo: true,
    destructiveOption: 'delete_dups',
    acceptsFolder: true,
    options: [
      { id: 'delete_dups', label: 'حذف دائمی فایل‌های تکراری (به‌جای انتقال به duplicates)', type: 'boolean', flag: '--delete-dups', defaultValue: false },
    ],
  },
  {
    id: 'covers',
    tool: 'anime_all',
    command: 'covers',
    title: 'دریافت کاورها (COVERS)',
    shortDesc: 'تصویر کاور پوشه‌های بدون تصویر را از تلگرام و سایت‌ها دریافت می‌کند.',
    category: 'media',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'icons', label: 'تبدیل کاور به آیکون پوشه پس از دانلود', type: 'boolean', flag: '--icons', defaultValue: true },
      { id: 'refresh', label: 'بازنویسی کاورهای قبلی (تعمیر کاورهای اشتباه)', type: 'boolean', flag: '--refresh', defaultValue: false },
      { id: 'telegram_only', label: 'فقط از کانال‌های تلگرام', type: 'boolean', flag: '--telegram-only', defaultValue: false },
      { id: 'site_only', label: 'فقط از وب‌سایت‌ها', type: 'boolean', flag: '--site-only', defaultValue: false },
    ],
  },
  {
    id: 'icons',
    tool: 'anime_all',
    command: 'icons',
    title: 'ساخت آیکون پوشه‌ها (ICONS)',
    shortDesc: 'کاور موجود داخل هر پوشه را به آیکون رسمی ویندوز همان پوشه تبدیل می‌کند.',
    category: 'media',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'force', label: 'بازسازی همه‌ی آیکون‌ها حتی اگر وجود دارند', type: 'boolean', flag: '--force', defaultValue: false },
    ],
  },
  {
    id: 'episodes',
    tool: 'anime_all',
    command: 'episodes',
    title: 'قسمت‌های جاافتاده (EPISODES)',
    shortDesc: 'قسمت‌های کمبود داخل هر پوشه سری را پیدا کرده و گزارش missing_episodes.csv می‌سازد.',
    category: 'media',
    supportsGo: false,
    acceptsFolder: true,
    options: [
      { id: 'only_airing', label: 'فقط انیمه‌های در حال پخش', type: 'boolean', flag: '--only-airing', defaultValue: false },
      { id: 'series', label: 'نمایش فقط خلاصه‌ی سری‌ها', type: 'boolean', flag: '--series', defaultValue: false },
      { id: 'offline', label: 'حالت آفلاین', type: 'boolean', flag: '--offline', defaultValue: false },
    ],
  },
  {
    id: 'fetch',
    tool: 'anime_all',
    command: 'fetch',
    title: 'دریافت از تلگرام (FETCH)',
    shortDesc: 'قسمت‌های جاافتاده را از لیست زنده‌ی کانال‌های تلگرام به Saved Messages ارسال می‌کند.',
    category: 'telegram',
    supportsGo: true,
    acceptsFolder: true,
    options: [
      { id: 'from_start', label: 'بررسی از قسمت ۱ (حتی قبل از اولین فایل موجود)', type: 'boolean', flag: '--from-start', defaultValue: false },
      { id: 'deep', label: 'جستجوی عمیق‌تر در کانال‌های منبع فایل‌ها', type: 'boolean', flag: '--deep', defaultValue: false },
      { id: 'history', label: 'تعداد پست برای بررسی (مثال: 15000)', type: 'text', flag: '--history', placeholder: 'پیش‌فرض: 3000', defaultValue: '' },
    ],
  },
  {
    id: 'airing',
    tool: 'anime_all',
    command: 'airing',
    title: 'وضعیت پخش (AIRING)',
    shortDesc: 'نشان می‌دهد کدام آثار تمام شده‌اند و کدام‌ها هنوز هفتگی پخش می‌شوند.',
    category: 'tools',
    supportsGo: false,
    acceptsFolder: true,
    options: [
      { id: 'only_airing', label: 'نمایش فقط آثار در حال پخش', type: 'boolean', flag: '--only-airing', defaultValue: false },
    ],
  },
  {
    id: 'missing',
    tool: 'anime_all',
    command: 'missing',
    title: 'آثار غایب یک سال (MISSING)',
    shortDesc: 'آثار محبوب یک سال مشخص (مثل 2026 یا 2020-2026) که در پوشه‌ی شما نیستند را لیست می‌کند.',
    category: 'tools',
    supportsGo: false,
    acceptsFolder: true,
    positionalArg: { label: 'سال یا بازه‌ی سال', placeholder: '2026 یا 2020-2026', required: true, defaultValue: '2026' },
    options: [
      { id: 'upcoming', label: 'شامل آثار در پیش رو', type: 'boolean', flag: '--upcoming', defaultValue: false },
      { id: 'all_formats', label: 'همه‌ی فرمت‌ها (سینمایی، OVA و…)', type: 'boolean', flag: '--all-formats', defaultValue: false },
    ],
  },
  {
    id: 'marveldc',
    tool: 'anime_all',
    command: 'marveldc',
    title: 'انیمیشن‌های Marvel / DC',
    shortDesc: 'لیست انیمیشن‌های کمبود از دنیای مارول و دی‌سی نسبت به کتابخانه‌ی شما.',
    category: 'tools',
    supportsGo: false,
    acceptsFolder: true,
    options: [
      { id: 'only', label: 'فیلتر برند (marvel یا dc)', type: 'text', flag: '--only', placeholder: 'marvel یا dc', defaultValue: '' },
    ],
  },
  {
    id: 'sites',
    tool: 'anime_all',
    command: 'sites',
    title: 'تست جستجو در سایت‌ها (SITES)',
    shortDesc: 'جستجوی تستی یک عنوان در منابع آنلاین (AniList، TMDB، MAL) برای بررسی نتیجه.',
    category: 'tools',
    supportsGo: false,
    acceptsFolder: false,
    positionalArg: { label: 'نام اثر برای تست', placeholder: 'مثال: Frieren', required: true, defaultValue: '' },
    options: [
      { id: 'book', label: 'جستجو به‌عنوان مانهوا/مانگا (--book)', type: 'boolean', flag: '--book', defaultValue: false },
    ],
  },
  {
    id: 'rename_episodes',
    tool: 'rename_episodes',
    command: '',
    title: 'استانداردسازی نام قسمت‌ها و چپترها (rename_episodes / unify)',
    shortDesc: 'نام فایل‌های انیمه (\u2066@AniPlus_Name_Quality_SubType_EpNumber.mkv\u2069) و چپتر مانهوا (\u2066@AniPlus_Name_Ch05.zip\u2069) را با حفظ دقیق رقم‌ها و امکان \u2066Undo\u2069 یکسان می‌کند.',
    category: 'tools',
    supportsGo: true,
    supportsUndo: true,
    acceptsFolder: true,
    options: [
      { id: 'sub', label: 'زیرنویس پیش‌فرض (برای ویدیوهای بدون برچسب)', type: 'text', flag: '--sub', placeholder: 'هاردساب / سافت‌ساب / دوبله', defaultValue: '' },
      { id: 'name', label: 'نام اثر (برای فایل‌های بدون نام مثل 181.zip)', type: 'text', flag: '--name', placeholder: 'مثال: Solo Leveling', defaultValue: '' },
      { id: 'pad', label: 'حداقل تعداد رقم قسمت/چپتر (۰ = بدون تغییر)', type: 'text', flag: '--pad', placeholder: 'مثال: 2', defaultValue: '' },
    ],
  },
];

export type ModuleOptionValues = Record<string, boolean | string>;

export function getDefaultOptionValues(mod: ModuleDefinition): ModuleOptionValues {
  const out: ModuleOptionValues = {};
  for (const opt of mod.options) {
    out[opt.id] = opt.defaultValue;
  }
  return out;
}

/** Build raw CLI arguments array suitable for desktop backend execution. */
export function buildModuleArgs(
  mod: ModuleDefinition,
  folderPath: string,
  values: ModuleOptionValues,
  options: { go?: boolean; undo?: boolean; positional?: string } = {}
): string[] {
  const args: string[] = [];

  if (mod.tool === 'rename_episodes') {
    const folder = folderPath.trim();
    if (folder) args.push(folder);
    if (options.undo) {
      args.push('--undo');
      return args;
    }
    if (options.go) args.push('--console', '--yes');
    else args.push('--preview');
    for (const opt of mod.options) {
      const rawVal = values[opt.id] ?? opt.defaultValue;
      if (typeof rawVal === 'string' && rawVal.trim()) {
        args.push(opt.flag, rawVal.trim());
      }
    }
    return args;
  }

  args.push(mod.command);

  const pos = (options.positional ?? '').trim();
  if (mod.positionalArg && pos) {
    args.push(pos);
  }

  const folder = folderPath.trim();
  if (mod.acceptsFolder && folder) {
    args.push(folder);
  }

  if (mod.supportsGo && options.go) {
    args.push('--go');
  }

  for (const opt of mod.options) {
    const rawVal = values[opt.id] ?? opt.defaultValue;
    if (opt.type === 'boolean') {
      const checked = Boolean(rawVal);
      if (opt.invertFlag ? !checked : checked) {
        args.push(opt.flag);
      }
    } else if (typeof rawVal === 'string' && rawVal.trim()) {
      args.push(opt.flag, rawVal.trim());
    }
  }

  return args;
}

function quoteCmd(arg: string): string {
  const safe = arg.replace(/"/g, '').replace(/\r?\n/g, ' ');
  return /[\s&|<>^()]/.test(safe) || safe.includes('\\') || /[^\x20-\x7E]/.test(safe)
    ? `"${safe}"`
    : safe;
}

/** Build a displayable Windows CMD command string for any module. */
export function buildModuleCommandString(
  mod: ModuleDefinition,
  folderPath: string,
  values: ModuleOptionValues,
  options: { go?: boolean; undo?: boolean; positional?: string } = {}
): string {
  const script = mod.tool === 'anime_all' ? 'anime_all.py' : 'rename_episodes.py';
  const args = buildModuleArgs(mod, folderPath, values, options).map(quoteCmd);
  return ['python', script, ...args].join(' ');
}

/** Build a ready-to-double-click UTF-8 Windows .bat launcher for any single module. */
export function buildModuleBat(
  mod: ModuleDefinition,
  folderPath: string,
  values: ModuleOptionValues,
  options: { go?: boolean; undo?: boolean; positional?: string } = {}
): string {
  const script = mod.tool === 'anime_all' ? 'anime_all.py' : 'rename_episodes.py';
  const exeHint = mod.tool === 'anime_all' ? 'anime_all-CLI.exe' : 'rename_episodes.exe';
  const argsString = buildModuleArgs(mod, folderPath, values, options).map(quoteCmd).join(' ');
  const modeLabel = options.undo ? 'UNDO' : options.go ? 'REAL RUN (--go)' : 'PREVIEW (no changes)';

  return [
    '@echo off',
    'chcp 65001 >nul',
    'cd /d "%~dp0"',
    'echo ======================================================',
    `echo   ${mod.id.toUpperCase()} - ${modeLabel}`,
    'echo ======================================================',
    ...buildWindowsToolFinderLines(mod.tool, 'RUN_TOOL'),
    'if defined RUN_TOOL goto :TOOL_FOUND',
    `echo [ERROR] ${script} / ${exeHint} not found!`,
    'echo.',
    `echo Put this .bat file next to ${script} (or ${exeHint}),`,
    `echo OR drag ${script} / ${exeHint} into this window and press Enter:`,
    'set /p "RUN_TOOL=Path (Enter to cancel): "',
    'if not defined RUN_TOOL exit /b 1',
    'set "RUN_TOOL=%RUN_TOOL:"=%"',
    'if not exist "%RUN_TOOL%" goto :TOOL_BAD',
    'goto :TOOL_FOUND',
    ':TOOL_BAD',
    'echo [ERROR] Selected file does not exist!',
    'pause',
    'exit /b 1',
    ':TOOL_FOUND',
    'echo Using: "%RUN_TOOL%"',
    'echo.',
    ...buildWindowsExecLines('RUN_TOOL', argsString, 'RUN_TOOL_EXE', 'TOOL_DONE'),
    'echo.',
    'echo Finished! Press any key to close.',
    'pause >nul',
    '',
  ].join('\r\n');
}
