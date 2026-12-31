import { DEFAULT_CHANNELS, type ChannelItem } from './channels.ts';

export const AUTOPILOT_SETTINGS_KEY = 'anime_all_autopilot_settings_v1';

export interface AutopilotSettings {
  /** Windows path (e.g. D:\Anime). Empty means run in the same folder as anime_all.py */
  folderPath: string;
  /** Subfolder name for newly created series folders (e.g. "در حال پخش"). Empty = library root */
  newIn: string;
  /** Merge duplicate folders (DUPES step) */
  dupes: boolean;
  /** Fetch missing episodes from Telegram Saved Messages (FETCH step) */
  fetch: boolean;
  /** Optionally run rename_episodes.py on the selected folder before autopilot */
  includeRename: boolean;
}

export const DEFAULT_AUTOPILOT_SETTINGS: AutopilotSettings = {
  folderPath: '',
  newIn: '',
  dupes: true,
  fetch: true,
  includeRename: false,
};

export interface FolderFileEntry {
  /** Relative path using forward slashes, e.g. "MyAnime/cover.jpg" or "loose_ep1.mkv" */
  relativePath: string;
  /** File size in bytes */
  size: number;
}

export interface FolderScanReport {
  rootName: string;
  totalFiles: number;
  videoCount: number;
  bookCount: number;
  incompleteCount: number;
  rootMediaFiles: string[];
  alreadyStandardCount: number;
  needsRenameCount: number;
  seriesFolders: string[];
  foldersMissingCover: string[];
  foldersMissingIcon: string[];
  detectedHandles: string[];
  sampleLooseFiles: string[];
}

export interface AutopilotStepInfo {
  id: 'auto' | 'fixnames' | 'dupes' | 'covers' | 'episodes' | 'fetch';
  code: string;
  title: string;
  detail: string;
  enabled: boolean;
}

const VIDEO_EXTS = new Set(['.mkv', '.mp4', '.avi', '.mov', '.wmv', '.m4v', '.webm', '.ts', '.flv']);
const BOOK_EXTS = new Set(['.pdf', '.cbz', '.cbr', '.epub', '.zip', '.rar']);
const INCOMPLETE_EXTS = new Set(['.part', '.crdownload', '.tmp', '.download', '.aria2', '.opdownload']);
const COVER_NAMES = new Set(['cover.jpg', 'cover.jpeg', 'cover.png', 'cover.webp', 'folder.jpg', 'poster.jpg']);
const ICON_NAMES = new Set(['folder.ico', 'icon.ico', 'desktop.ini']);
const IGNORED_FOLDERS = new Set(['good', 'broken', 'duplicates', 'season 1', 'season 2', 'season 3', 'season 4']);
const STANDARD_EP_RE = /^@AniPlus_.+_\d{3,4}p_(?:هاردساب|سافت‌ساب|دوبله)_Ep\d+(?:\.5)?(?:v\d)?$/i;

function getExtension(filename: string): string {
  const dot = filename.lastIndexOf('.');
  return dot === -1 ? '' : filename.slice(dot).toLowerCase();
}

function getStem(filename: string): string {
  const dot = filename.lastIndexOf('.');
  return dot === -1 ? filename : filename.slice(0, dot);
}

/**
 * Inspect browser-picked folder entries strictly read-only to preview what anime_all.py autopilot will find.
 */
export function scanFolderEntries(
  entries: readonly FolderFileEntry[],
  knownChannels: readonly string[] = DEFAULT_CHANNELS
): FolderScanReport {
  let rootName = '';
  let videoCount = 0;
  let bookCount = 0;
  let incompleteCount = 0;
  let alreadyStandardCount = 0;
  let needsRenameCount = 0;
  const rootMediaFiles: string[] = [];
  const seriesMap = new Map<string, { hasMedia: boolean; hasCover: boolean; hasIcon: boolean }>();
  const handles = new Set<string>();

  for (const entry of entries) {
    const cleanRel = entry.relativePath.replace(/\\/g, '/').replace(/^\/+/, '');
    const parts = cleanRel.split('/').filter(Boolean);
    if (parts.length === 0) continue;

    // webkitRelativePath starts with the selected root folder name
    if (!rootName && parts.length > 1) {
      rootName = parts[0];
    }

    const innerParts = rootName && parts[0] === rootName ? parts.slice(1) : parts;
    if (innerParts.length === 0) continue;

    const filename = innerParts[innerParts.length - 1];
    const lowerName = filename.toLowerCase();
    const ext = getExtension(filename);

    // Extract @handles matching file_handles() in anime_all.py
    const handleMatches = filename.match(/@([A-Za-z][A-Za-z0-9_]{3,})/g);
    if (handleMatches) {
      for (const m of handleMatches) {
        const full = m.slice(1);
        const matchedKnown = knownChannels.filter(
          (c) => full.toLowerCase() === c.toLowerCase() || full.toLowerCase().startsWith(c.toLowerCase() + '_')
        );
        const h = matchedKnown.length
          ? matchedKnown.sort((a, b) => b.length - a.length)[0]
          : full.split('_')[0];
        if (h.length >= 4) handles.add(h);
      }
    }

    if (INCOMPLETE_EXTS.has(ext) || entry.size === 0) {
      if (INCOMPLETE_EXTS.has(ext)) incompleteCount += 1;
    }

    const isVideo = VIDEO_EXTS.has(ext);
    const isBook = BOOK_EXTS.has(ext);

    if (isVideo) {
      videoCount += 1;
      if (STANDARD_EP_RE.test(getStem(filename))) {
        alreadyStandardCount += 1;
      } else {
        needsRenameCount += 1;
      }
    } else if (isBook) {
      bookCount += 1;
    }

    // Loose media directly inside the selected folder -> candidates for AUTO step
    if (innerParts.length === 1 && (isVideo || isBook)) {
      rootMediaFiles.push(filename);
    }

    // First-level subfolder tracking for COVERS + ICONS preview
    if (innerParts.length >= 2) {
      const topFolder = innerParts[0];
      if (!IGNORED_FOLDERS.has(topFolder.toLowerCase())) {
        let info = seriesMap.get(topFolder);
        if (!info) {
          info = { hasMedia: false, hasCover: false, hasIcon: false };
          seriesMap.set(topFolder, info);
        }
        if (isVideo || isBook) info.hasMedia = true;
        if (COVER_NAMES.has(lowerName)) info.hasCover = true;
        if (ICON_NAMES.has(lowerName)) info.hasIcon = true;
      }
    }
  }

  const seriesFolders: string[] = [];
  const foldersMissingCover: string[] = [];
  const foldersMissingIcon: string[] = [];

  for (const [folder, info] of [...seriesMap.entries()].sort((a, b) => a[0].localeCompare(b[0], 'fa'))) {
    if (!info.hasMedia && !info.hasCover) continue;
    seriesFolders.push(folder);
    if (!info.hasCover) foldersMissingCover.push(folder);
    if (!info.hasIcon) foldersMissingIcon.push(folder);
  }

  return {
    rootName,
    totalFiles: entries.length,
    videoCount,
    bookCount,
    incompleteCount,
    rootMediaFiles,
    alreadyStandardCount,
    needsRenameCount,
    seriesFolders,
    foldersMissingCover,
    foldersMissingIcon,
    detectedHandles: [...handles].sort(),
    sampleLooseFiles: rootMediaFiles.slice(0, 6),
  };
}

/** Build the ordered 6-stage Autopilot pipeline matching cmd_autopilot() in anime_all.py. */
export function buildAutopilotSteps(
  settings: AutopilotSettings,
  activeChannelCount: number
): AutopilotStepInfo[] {
  return [
    {
      id: 'auto',
      code: 'AUTO',
      title: 'انتقال و سازمان‌دهی فایل‌ها',
      detail: settings.newIn.trim()
        ? `فایل‌های دانلودشده به پوشه مربوطه یا پوشه جدید داخل «${settings.newIn.trim()}» منتقل می‌شوند.`
        : 'فایل‌های دانلودشده به پوشه مربوطه یا پوشه جدید در ریشه کتابخانه منتقل می‌شوند.',
      enabled: true,
    },
    {
      id: 'fixnames',
      code: 'FIXNAMES',
      title: 'اصلاح نام پوشه‌ها',
      detail: 'نام پوشه‌های نادرست با فیلتر سخت‌گیرانه عناوین فارسی بررسی و اصلاح می‌شوند.',
      enabled: true,
    },
    {
      id: 'dupes',
      code: 'DUPES',
      title: 'ادغام پوشه‌های تکراری',
      detail: 'پوشه‌هایی که مربوط به یک انیمه یا مانهوا هستند شناسایی و ادغام می‌شوند.',
      enabled: settings.dupes,
    },
    {
      id: 'covers',
      code: 'COVERS + ICONS',
      title: 'کاور و آیکون پوشه‌ها',
      detail: 'دریافت کاورهای جاافتاده و ساخت آیکون پوشه برای سری‌های بدون تصویر.',
      enabled: true,
    },
    {
      id: 'episodes',
      code: 'EPISODES',
      title: 'بررسی قسمت‌های جاافتاده',
      detail: 'فهرست قسمت‌های کمبود در فایل missing_episodes.csv ثبت می‌شود.',
      enabled: true,
    },
    {
      id: 'fetch',
      code: 'FETCH',
      title: 'دریافت قسمت‌های جاافتاده از تلگرام',
      detail:
        activeChannelCount > 0
          ? `جستجو در ${activeChannelCount} کانال فعال تلگرام و ارسال به Saved Messages.`
          : 'هیچ کانال فعالی انتخاب نشده؛ قبل از اجرا حداقل یک کانال را فعال کنید.',
      enabled: settings.fetch && activeChannelCount > 0,
    },
  ];
}

/** Safely quote a value for Windows CMD batch scripts. */
function quoteCmdArg(value: string): string {
  const cleaned = value.trim().replace(/"/g, '').replace(/\r?\n/g, ' ');
  return `"${cleaned}"`;
}

/** Build the single-line python command matching anime_all.py CLI options. */
export function buildAutopilotCommand(settings: AutopilotSettings, go: boolean): string {
  const parts: string[] = ['python', 'anime_all.py', 'autopilot'];
  const folder = settings.folderPath.trim();
  if (folder) {
    parts.push(quoteCmdArg(folder));
  }
  if (go) {
    parts.push('--go');
  }
  if (settings.newIn.trim()) {
    parts.push('--new-in', quoteCmdArg(settings.newIn.trim()));
  }
  parts.push(settings.dupes ? '--dupes' : '--no-dupes');
  parts.push(settings.fetch ? '--fetch' : '--no-fetch');
  return parts.join(' ');
}

/** Build the exact autopilot.json file saved at %USERPROFILE%\anime_all_settings\autopilot.json. */
export function buildAutopilotJson(settings: AutopilotSettings): string {
  return JSON.stringify(
    {
      new_in: settings.newIn.trim(),
      dupes: settings.dupes,
      fetch: settings.fetch,
    },
    null,
    2
  );
}

/** Build raw arguments string (without python script prefix) matching anime_all.py CLI options. */
function buildAutopilotArgsString(settings: AutopilotSettings, go: boolean): string {
  const parts: string[] = ['autopilot'];
  const folder = settings.folderPath.trim();
  if (folder) {
    parts.push(quoteCmdArg(folder));
  }
  if (go) {
    parts.push('--go');
  }
  if (settings.newIn.trim()) {
    parts.push('--new-in', quoteCmdArg(settings.newIn.trim()));
  }
  parts.push(settings.dupes ? '--dupes' : '--no-dupes');
  parts.push(settings.fetch ? '--fetch' : '--no-fetch');
  return parts.join(' ');
}

/**
 * Generate Windows CMD lines that auto-locate anime_all or rename_episodes
 * (both compiled EXEs and raw/hashed .py scripts) across common locations.
 * Uses plain `if exist` + `set` without nested parentheses blocks so paths like
 * `D:\انیمه\New folder (2)\...` never break CMD parsing.
 */
export function buildWindowsToolFinderLines(
  tool: 'anime_all' | 'rename_episodes',
  varName: string
): string[] {
  const names =
    tool === 'anime_all'
      ? ['anime_all-CLI.exe', 'anime_all.exe', 'anime_all.py', 'anime_all_4cd1b0bc.py']
      : ['rename_episodes.exe', 'rename_episodes.py', 'rename_episodes_45d13645.py'];

  const dirs = [
    '%~dp0',
    '%LOCALAPPDATA%\\Programs\\anime_all\\',
    '%USERPROFILE%\\Downloads\\',
    '%USERPROFILE%\\Desktop\\',
  ];

  const lines: string[] = [`set "${varName}="`];
  let first = true;
  for (const dir of dirs) {
    for (const name of names) {
      const prefix = first ? '' : `if not defined ${varName} `;
      lines.push(`${prefix}if exist "${dir}${name}" set "${varName}=${dir}${name}"`);
      first = false;
    }
  }
  return lines;
}

/**
 * Generate safe goto-based CMD execution lines for an EXE or Python script.
 * Avoids `if (...) else (...)` so parentheses in user folder paths are completely safe.
 */
export function buildWindowsExecLines(
  varName: string,
  argsString: string,
  exeLabel: string,
  doneLabel: string
): string[] {
  const trimmedArgs = argsString.trim();
  const suffix = trimmedArgs ? ` ${trimmedArgs}` : '';
  return [
    `if /i "%${varName}:~-4%"==".exe" goto :${exeLabel}`,
    `python "%${varName}%"${suffix}`,
    `goto :${doneLabel}`,
    `:${exeLabel}`,
    `"%${varName}%"${suffix}`,
    `:${doneLabel}`,
  ];
}

/**
 * Build a ready-to-double-click Windows UTF-8 (.bat) launcher for one-click execution.
 * Auto-locates anime_all-CLI.exe, anime_all.exe, anime_all.py, or anime_all_4cd1b0bc.py
 * (with drag-and-drop fallback). Never embeds api_id/api_hash.
 */
export function buildAutopilotBat(
  settings: AutopilotSettings,
  go: boolean,
  channels: readonly ChannelItem[]
): string {
  const activeCount = channels.filter((c) => c.enabled).length;
  const folder = settings.folderPath.trim();
  const autopilotArgs = buildAutopilotArgsString(settings, go);
  const renameArgs = folder ? quoteCmdArg(folder) : '';

  const lines = [
    '@echo off',
    'chcp 65001 >nul',
    'cd /d "%~dp0"',
    'echo ======================================================',
    go
      ? 'echo   anime_all AUTOPILOT - REAL RUN (--go)'
      : 'echo   anime_all AUTOPILOT - PREVIEW ONLY (no changes)',
    `echo   Active Telegram channels in web export: ${activeCount}`,
    folder ? `echo   Target folder: ${folder}` : 'echo   Target folder: (current folder beside script)',
    'echo ======================================================',
    'echo.',
    ...buildWindowsToolFinderLines('anime_all', 'RUN_ANIME'),
    'if defined RUN_ANIME goto :ANIME_FOUND',
    'echo [ERROR] anime_all.py / anime_all-CLI.exe not found!',
    'echo.',
    'echo Put this .bat file next to anime_all.py (or anime_all-CLI.exe),',
    'echo OR drag anime_all.py / anime_all-CLI.exe into this window and press Enter:',
    'set /p "RUN_ANIME=Path (Enter to cancel): "',
    'if not defined RUN_ANIME exit /b 1',
    'set "RUN_ANIME=%RUN_ANIME:"=%"',
    'if not exist "%RUN_ANIME%" goto :ANIME_BAD',
    'goto :ANIME_FOUND',
    ':ANIME_BAD',
    'echo [ERROR] Selected file does not exist!',
    'pause',
    'exit /b 1',
    ':ANIME_FOUND',
    'echo Using: "%RUN_ANIME%"',
    'echo.',
  ];

  if (settings.includeRename) {
    lines.push(
      ...buildWindowsToolFinderLines('rename_episodes', 'RUN_RENAME'),
      'if not defined RUN_RENAME goto :SKIP_RENAME',
      'echo [1/2] Running rename_episodes ...',
      ...buildWindowsExecLines('RUN_RENAME', renameArgs, 'RUN_RENAME_EXE', 'RENAME_DONE'),
      'echo [2/2] Running anime_all autopilot ...',
      'goto :AFTER_RENAME_CHECK',
      ':SKIP_RENAME',
      'echo [SKIP] rename_episodes.py / rename_episodes.exe not found.',
      ':AFTER_RENAME_CHECK'
    );
  }

  lines.push(
    ...buildWindowsExecLines('RUN_ANIME', autopilotArgs, 'RUN_ANIME_EXE', 'ALL_DONE'),
    'echo.',
    'echo Finished! Press any key to close.',
    'pause >nul',
    ''
  );

  return lines.join('\r\n');
}

/** Load autopilot settings safely from localStorage. */
export function loadAutopilotSettings(rawJson: string | null): AutopilotSettings {
  if (!rawJson) return { ...DEFAULT_AUTOPILOT_SETTINGS };
  try {
    const parsed = JSON.parse(rawJson);
    if (!parsed || typeof parsed !== 'object') return { ...DEFAULT_AUTOPILOT_SETTINGS };
    return {
      folderPath: typeof parsed.folderPath === 'string' ? parsed.folderPath : '',
      newIn: typeof parsed.newIn === 'string' ? parsed.newIn : '',
      dupes: typeof parsed.dupes === 'boolean' ? parsed.dupes : true,
      fetch: typeof parsed.fetch === 'boolean' ? parsed.fetch : true,
      includeRename: Boolean(parsed.includeRename),
    };
  } catch {
    return { ...DEFAULT_AUTOPILOT_SETTINGS };
  }
}
