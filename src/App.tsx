import { useCallback, useEffect, useMemo, useRef, useState, type ChangeEvent, type InputHTMLAttributes } from 'react';
import { Globe, ListPlus } from 'lucide-react';
import { AddChannelBar } from './components/AddChannelBar';
import { AutopilotPanel } from './components/AutopilotPanel';
import { BulkAddModal } from './components/BulkAddModal';
import { ChannelTable } from './components/ChannelTable';
import { ConfirmDialog } from './components/ConfirmDialog';
import { ImportExportPanel } from './components/ImportExportPanel';
import { ModulesPanel } from './components/ModulesPanel';
import { PythonGuidePanel } from './components/PythonGuidePanel';
import {
  AUTOPILOT_SETTINGS_KEY,
  DEFAULT_AUTOPILOT_SETTINGS,
  buildAutopilotBat,
  buildAutopilotJson,
  loadAutopilotSettings,
  type AutopilotSettings,
} from './utils/autopilot';
import {
  BASELINE_STORAGE_KEY,
  META_STORAGE_KEY,
  STORAGE_KEY,
  buildExportChannelsTxt,
  buildExportConfigJson,
  computeChannelDiff,
  createDefaultChannels,
  formatChannelDisplay,
  isDefaultChannel,
  loadStoredChannels,
  parseImportedFile,
  reorderChannels,
  type BulkEntry,
  type ChannelItem,
  type OpaqueConfigMeta,
} from './utils/channels';
import {
  fetchDesktopAutopilot,
  fetchDesktopChannels,
  fetchDesktopJob,
  fetchDesktopStatus,
  pickFolderNative,
  runDesktopModule,
  saveDesktopAutopilot,
  saveDesktopChannels,
  stopDesktopJob,
  type DesktopJobState,
} from './utils/desktopApi';
import {
  APP_LOGO_PATH,
  DISABLED_MODULES_STORAGE_KEY,
  LANG_STORAGE_KEY,
  UI_COPY,
  formatNum,
  getLangDir,
  loadDisabledModules,
  loadStoredLang,
  type Lang,
} from './utils/i18n';
import {
  applyLocalFileActions,
  normalizeFolderEntries,
  readDirectoryHandleEntries,
  runLocalAutopilot,
  runLocalModule,
  type DirectoryHandleLike,
  type LocalFileRef,
  type LocalRunResult,
} from './utils/localEngine';
import { ALL_MODULES, type ModuleDefinition, type ModuleOptionValues } from './utils/modules';

type ActiveTab = 'channels' | 'modules' | 'autopilot' | 'export' | 'guide';

interface PendingConfirmAction {
  title: string;
  description: string;
  confirmLabel: string;
  action: () => void;
}

interface PendingImport {
  format: 'json' | 'txt';
  filename: string;
  channels: ChannelItem[];
  meta?: OpaqueConfigMeta;
  hasPreservedAuthFields?: boolean;
  summaryText: string;
}

function readStoredMeta(): OpaqueConfigMeta {
  try {
    const raw = window.localStorage.getItem(META_STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' && !Array.isArray(parsed)
      ? (parsed as OpaqueConfigMeta)
      : {};
  } catch {
    return {};
  }
}

function triggerDownload(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export default function App() {
  const [lang, setLang] = useState<Lang>(() => {
    try {
      return loadStoredLang(window.localStorage.getItem(LANG_STORAGE_KEY));
    } catch {
      return 'fa';
    }
  });
  const isEn = lang === 'en';
  const copy = UI_COPY[lang];

  const [activeTab, setActiveTab] = useState<ActiveTab>('channels');
  const [channels, setChannels] = useState<ChannelItem[]>(() => {
    try {
      return loadStoredChannels(window.localStorage.getItem(STORAGE_KEY));
    } catch {
      return createDefaultChannels();
    }
  });
  const [baseline, setBaseline] = useState<ChannelItem[]>(() => {
    try {
      const saved = window.localStorage.getItem(BASELINE_STORAGE_KEY);
      if (saved) return loadStoredChannels(saved);
      return loadStoredChannels(window.localStorage.getItem(STORAGE_KEY));
    } catch {
      return createDefaultChannels();
    }
  });
  const [meta, setMeta] = useState<OpaqueConfigMeta>(() => readStoredMeta());
  const [autopilotSettings, setAutopilotSettings] = useState<AutopilotSettings>(() => {
    try {
      return loadAutopilotSettings(window.localStorage.getItem(AUTOPILOT_SETTINGS_KEY));
    } catch {
      return { ...DEFAULT_AUTOPILOT_SETTINGS };
    }
  });
  const [disabledModules, setDisabledModules] = useState<string[]>(() => {
    try {
      return loadDisabledModules(window.localStorage.getItem(DISABLED_MODULES_STORAGE_KEY));
    } catch {
      return [];
    }
  });

  const [bulkOpen, setBulkOpen] = useState(false);
  const [pendingDelete, setPendingDelete] = useState<ChannelItem | null>(null);
  const [resetOpen, setResetOpen] = useState(false);
  const [autopilotGoOpen, setAutopilotGoOpen] = useState(false);
  const [pendingImport, setPendingImport] = useState<PendingImport | null>(null);
  const [pendingConfirm, setPendingConfirm] = useState<PendingConfirmAction | null>(null);
  const [desktopMode, setDesktopMode] = useState(false);
  const [desktopLoaded, setDesktopLoaded] = useState(false);
  const [desktopJob, setDesktopJob] = useState<DesktopJobState | null>(null);
  const [pickedFolderName, setPickedFolderName] = useState('');
  const [pickedFiles, setPickedFiles] = useState<LocalFileRef[]>([]);
  const [pickedDirHandle, setPickedDirHandle] = useState<DirectoryHandleLike | null>(null);
  const [localResult, setLocalResult] = useState<LocalRunResult | null>(null);
  const [localRunning, setLocalRunning] = useState(false);
  const [localUndoOps, setLocalUndoOps] = useState<{ from: string; to: string }[]>([]);
  const hiddenDirInputRef = useRef<HTMLInputElement>(null);
  const [toast, setToast] = useState<string | null>(null);
  const [importFeedback, setImportFeedback] = useState<{
    type: 'success' | 'error';
    message: string;
  } | null>(null);

  // Sync HTML lang, dir, title, and persist chosen language
  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = getLangDir(lang);
    document.title = isEn
      ? 'anime_all — Smart Media Archive Manager'
      : 'مدیریت رسانه anime_all';
    try {
      window.localStorage.setItem(LANG_STORAGE_KEY, lang);
    } catch {
      // Ignore storage quota errors gracefully
    }
  }, [lang, isEn]);

  // Persist disabled modules list
  useEffect(() => {
    try {
      window.localStorage.setItem(
        DISABLED_MODULES_STORAGE_KEY,
        JSON.stringify(disabledModules)
      );
    } catch {
      // Ignore storage quota errors gracefully
    }
  }, [disabledModules]);

  // Detect native desktop GUI runner (anime_all-GUI.exe) once on mount
  useEffect(() => {
    let cancelled = false;
    (async () => {
      const status = await fetchDesktopStatus();
      if (!status || cancelled) return;
      setDesktopMode(true);
      const [diskChannels, diskAutopilot] = await Promise.all([
        fetchDesktopChannels(),
        fetchDesktopAutopilot(),
      ]);
      if (!cancelled && diskChannels) {
        setChannels(diskChannels);
        setBaseline(diskChannels.map((c) => ({ ...c })));
      }
      if (!cancelled && diskAutopilot) {
        setAutopilotSettings((prev) => ({
          ...prev,
          newIn: typeof diskAutopilot.new_in === 'string' ? diskAutopilot.new_in : prev.newIn,
          dupes: typeof diskAutopilot.dupes === 'boolean' ? diskAutopilot.dupes : prev.dupes,
          fetch: typeof diskAutopilot.fetch === 'boolean' ? diskAutopilot.fetch : prev.fetch,
        }));
      }
      if (!cancelled) setDesktopLoaded(true);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  // Poll active desktop job output while running
  useEffect(() => {
    if (!desktopMode || !desktopJob?.running) return;
    const id = window.setInterval(async () => {
      const snap = await fetchDesktopJob();
      if (snap) setDesktopJob(snap);
    }, 450);
    return () => window.clearInterval(id);
  }, [desktopMode, desktopJob?.running]);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(channels));
    } catch {
      // Ignore storage quota errors gracefully
    }
    if (desktopMode && desktopLoaded) {
      void saveDesktopChannels(channels);
    }
  }, [channels, desktopMode, desktopLoaded]);

  useEffect(() => {
    try {
      window.localStorage.setItem(BASELINE_STORAGE_KEY, JSON.stringify(baseline));
    } catch {
      // Ignore storage quota errors gracefully
    }
  }, [baseline]);

  useEffect(() => {
    try {
      window.localStorage.setItem(META_STORAGE_KEY, JSON.stringify(meta));
    } catch {
      // Ignore storage quota errors gracefully
    }
  }, [meta]);

  useEffect(() => {
    try {
      window.localStorage.setItem(
        AUTOPILOT_SETTINGS_KEY,
        JSON.stringify(autopilotSettings)
      );
    } catch {
      // Ignore storage quota errors gracefully
    }
    if (desktopMode && desktopLoaded) {
      void saveDesktopAutopilot({
        new_in: autopilotSettings.newIn,
        dupes: autopilotSettings.dupes,
        fetch: autopilotSettings.fetch,
      });
    }
  }, [autopilotSettings, desktopMode, desktopLoaded]);

  useEffect(() => {
    if (!toast) return;
    const t = window.setTimeout(() => setToast(null), 3500);
    return () => window.clearTimeout(t);
  }, [toast]);

  const handleToggleModuleEnabled = useCallback((moduleId: string) => {
    setDisabledModules((prev) =>
      prev.includes(moduleId) ? prev.filter((id) => id !== moduleId) : [...prev, moduleId]
    );
  }, []);

  const handleSetAllModulesEnabled = useCallback((enabled: boolean) => {
    setDisabledModules(enabled ? [] : ALL_MODULES.map((m) => m.id));
  }, []);

  const handlePickNativeFolder = useCallback(async () => {
    const selected = await pickFolderNative(autopilotSettings.folderPath);
    if (selected) {
      setAutopilotSettings((prev) => ({ ...prev, folderPath: selected }));
      setToast(isEn ? `Folder selected: ${selected}` : `پوشه انتخاب شد: ${selected}`);
    }
  }, [autopilotSettings.folderPath, isEn]);

  const handleRunDesktopModule = useCallback(
    async (mod: ModuleDefinition, args: string[]) => {
      const res = await runDesktopModule(mod.tool, args);
      if (!res.ok) {
        setToast(res.message ?? (isEn ? 'Unable to run this module.' : 'امکان اجرای ماژول وجود ندارد.'));
        return;
      }
      const snap = await fetchDesktopJob();
      if (snap) setDesktopJob(snap);
      setToast(isEn ? `Started "${mod.id}".` : `ماژول «${mod.title}» شروع شد.`);
    },
    [isEn]
  );

  const handleStopDesktopJob = useCallback(async () => {
    await stopDesktopJob();
    const snap = await fetchDesktopJob();
    if (snap) setDesktopJob(snap);
    setToast(isEn ? 'Stop request sent.' : 'درخواست توقف عملیات ارسال شد.');
  }, [isEn]);

  const handleDownloadModuleBat = useCallback((filename: string, content: string) => {
    triggerDownload(filename, content, 'application/x-bat;charset=utf-8');
    setToast(isEn ? `Downloaded ${filename}.` : `فایل ${filename} دانلود شد.`);
  }, [isEn]);

  const handleDownloadCsv = useCallback((filename: string, content: string) => {
    triggerDownload(filename, content, 'text/csv;charset=utf-8');
    setToast(isEn ? `Downloaded ${filename}.` : `گزارش ${filename} دانلود شد.`);
  }, [isEn]);

  const handlePickAnyFolder = useCallback(async () => {
    if (desktopMode) {
      await handlePickNativeFolder();
      return;
    }

    const win = window as Window & {
      showDirectoryPicker?: (opts?: { mode?: 'read' | 'readwrite' }) => Promise<DirectoryHandleLike>;
    };

    if (typeof win.showDirectoryPicker === 'function') {
      try {
        const handle = await win.showDirectoryPicker({ mode: 'readwrite' });
        setLocalRunning(true);
        const entries = await readDirectoryHandleEntries(handle);
        const { rootName, files } = normalizeFolderEntries(entries);
        setPickedDirHandle(handle);
        setPickedFolderName(rootName || handle.name);
        setPickedFiles(files);
        setLocalResult(null);
        setLocalRunning(false);
        setToast(
          isEn
            ? `Loaded "${handle.name}" (${formatNum(files.length, lang)} files).`
            : `پوشه «${handle.name}» با ${formatNum(files.length, lang)} فایل بارگذاری شد.`
        );
        return;
      } catch (err) {
        setLocalRunning(false);
        if (err instanceof DOMException && err.name === 'AbortError') return;
        // Fall through silently to webkitdirectory input (e.g. sandboxed iframe)
      }
    }

    hiddenDirInputRef.current?.click();
  }, [desktopMode, handlePickNativeFolder, isEn, lang]);

  const handleHiddenDirChange = useCallback((e: ChangeEvent<HTMLInputElement>) => {
    const fileList = e.target.files;
    e.target.value = '';
    if (!fileList || fileList.length === 0) return;

    const entries = Array.from(fileList).map((file) => ({
      relativePath:
        (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name,
      size: file.size,
      file,
    }));
    const { rootName, files } = normalizeFolderEntries(entries);
    setPickedDirHandle(null);
    setPickedFolderName(rootName || (isEn ? 'Selected folder' : 'پوشه‌ی انتخاب‌شده'));
    setPickedFiles(files);
    setLocalResult(null);
    setToast(
      isEn
        ? `Loaded "${rootName || 'folder'}" (${formatNum(files.length, lang)} files).`
        : `پوشه «${rootName || 'انتخاب‌شده'}» با ${formatNum(files.length, lang)} فایل بارگذاری شد.`
    );
  }, [isEn, lang]);

  const refreshHandleAfterWrite = useCallback(async (handle: DirectoryHandleLike) => {
    const entries = await readDirectoryHandleEntries(handle);
    const { rootName, files } = normalizeFolderEntries(entries);
    setPickedFolderName(rootName || handle.name);
    setPickedFiles(files);
  }, []);

  const executeLocalResult = useCallback(
    async (res: LocalRunResult, mode: 'preview' | 'go' | 'undo', deleteDups = false) => {
      if (mode === 'go' && pickedDirHandle && res.items.length > 0) {
        const exec = await applyLocalFileActions(pickedDirHandle, res.items, deleteDups);
        if (exec.undoOps.length > 0) {
          setLocalUndoOps(exec.undoOps);
        }
        await refreshHandleAfterWrite(pickedDirHandle);
        setLocalResult({
          ...res,
          lines: [
            ...res.lines,
            '',
            isEn
              ? `>>> Applied: ${exec.applied} succeeded | ${exec.failed} failed`
              : `>>> اعمال واقعی: ${exec.applied} موفق | ${exec.failed} ناموفق`,
            ...exec.logs,
          ],
        });
        setToast(
          isEn
            ? `Applied ${exec.applied} real changes to your folder.`
            : `${exec.applied} تغییر واقعی روی پوشه اعمال شد.`
        );
        return;
      }

      if (mode === 'go' && !pickedDirHandle && res.items.length > 0) {
        setLocalResult({
          ...res,
          lines: [
            ...res.lines,
            '',
            isEn
              ? '>>> Preview and report ready. To apply changes directly to disk, open the folder in Chrome/Edge with write access or use anime_all-GUI.exe.'
              : '>>> پیش‌نمایش و گزارش کامل آماده شد. برای تغییر مستقیم فایل‌ها روی دیسک، پوشه را در Chrome/Edge با دسترسی تغییر باز کنید یا برنامه‌ی دسکتاپ anime_all-GUI.exe را اجرا نمایید.',
          ],
        });
        setToast(isEn ? 'Full report is ready.' : 'نتیجه‌ی کامل آماده شد.');
        return;
      }

      setLocalResult(res);
      setToast(isEn ? 'Completed successfully.' : 'اجرا با موفقیت انجام شد.');
    },
    [pickedDirHandle, refreshHandleAfterWrite, isEn]
  );

  const handleRunLocalAutopilot = useCallback(
    async (mode: 'preview' | 'go') => {
      if (pickedFiles.length === 0) {
        setToast(isEn ? 'Choose a folder first.' : 'ابتدا یک پوشه انتخاب کنید.');
        void handlePickAnyFolder();
        return;
      }
      setLocalRunning(true);
      try {
        const res = await runLocalAutopilot(pickedFiles, {
          mode,
          auto: autopilotSettings.auto,
          fixnames: autopilotSettings.fixnames,
          dupes: autopilotSettings.dupes,
          covers: autopilotSettings.covers,
          episodes: autopilotSettings.episodes,
          fetch: autopilotSettings.fetch,
          clean: autopilotSettings.clean,
          includeRename: autopilotSettings.includeRename,
          lang,
        });
        await executeLocalResult(res, mode, false);
      } finally {
        setLocalRunning(false);
      }
    },
    [pickedFiles, autopilotSettings, executeLocalResult, handlePickAnyFolder, isEn, lang]
  );

  const handleRunAutopilotAction = useCallback(
    async (mode: 'preview' | 'go') => {
      if (desktopMode) {
        const args = ['autopilot'];
        if (autopilotSettings.folderPath.trim()) args.push(autopilotSettings.folderPath.trim());
        if (mode === 'go') args.push('--go');
        if (autopilotSettings.newIn.trim()) args.push('--new-in', autopilotSettings.newIn.trim());
        args.push(autopilotSettings.dupes ? '--dupes' : '--no-dupes');
        args.push(autopilotSettings.fetch ? '--fetch' : '--no-fetch');
        const res = await runDesktopModule('anime_all', args);
        if (!res.ok) {
          setToast(res.message ?? (isEn ? 'Unable to start operation.' : 'امکان اجرای عملیات وجود ندارد.'));
          return;
        }
        const snap = await fetchDesktopJob();
        if (snap) setDesktopJob(snap);
        setToast(isEn ? 'Autopilot started.' : 'اجرای همه‌کاره شروع شد.');
        return;
      }
      await handleRunLocalAutopilot(mode);
    },
    [desktopMode, autopilotSettings, handleRunLocalAutopilot, isEn]
  );

  const handleRunLocalModule = useCallback(
    async (mod: ModuleDefinition, mode: 'preview' | 'go' | 'undo', values: ModuleOptionValues) => {
      if (mode === 'undo' && mod.id === 'rename_episodes') {
        if (!pickedDirHandle || localUndoOps.length === 0) {
          setLocalResult({
            moduleId: 'rename_episodes',
            mode: 'undo',
            lines: [
              isEn
                ? 'No recent rename operations recorded to undo.'
                : 'تغییر نام اخیری برای برگرداندن ثبت نشده است.',
            ],
            items: [],
            summary: [{ label: isEn ? 'Undoable items' : 'تغییرات قابل بازگشت', value: '0' }],
          });
          return;
        }
        setLocalRunning(true);
        try {
          const undoItems = localUndoOps.map((op) => ({
            kind: 'rename' as const,
            source: op.from,
            target: op.to,
            reason: isEn ? 'Restore previous name' : 'بازگردانی به نام قبلی',
          }));
          const exec = await applyLocalFileActions(pickedDirHandle, undoItems, false);
          setLocalUndoOps([]);
          await refreshHandleAfterWrite(pickedDirHandle);
          setLocalResult({
            moduleId: 'rename_episodes',
            mode: 'undo',
            lines: [
              isEn
                ? `>>> Restored ${exec.applied} files to their previous names.`
                : `>>> بازگردانی ${exec.applied} فایل به نام قبلی انجام شد.`,
              ...exec.logs,
            ],
            items: undoItems,
            summary: [{ label: isEn ? 'Restored' : 'برگردانده‌شده', value: String(exec.applied) }],
          });
        } finally {
          setLocalRunning(false);
        }
        return;
      }

      if (
        pickedFiles.length === 0 &&
        !['fetch', 'airing', 'missing', 'marveldc', 'sites'].includes(mod.id)
      ) {
        setToast(isEn ? 'Choose a folder first.' : 'ابتدا یک پوشه انتخاب کنید.');
        void handlePickAnyFolder();
        return;
      }

      setLocalRunning(true);
      try {
        const res = await runLocalModule(mod.id, pickedFiles, mode, {
          auto: autopilotSettings.auto,
          fixnames: autopilotSettings.fixnames,
          dupes: Boolean(values.dupes ?? autopilotSettings.dupes),
          covers: autopilotSettings.covers,
          episodes: autopilotSettings.episodes,
          fetch: Boolean(values.fetch ?? autopilotSettings.fetch),
          clean: autopilotSettings.clean,
          deleteDups: Boolean(values.delete_dups ?? false),
          includeRename: autopilotSettings.includeRename,
          lang,
        });
        await executeLocalResult(res, mode, Boolean(values.delete_dups ?? false));
      } finally {
        setLocalRunning(false);
      }
    },
    [
      pickedFiles,
      pickedDirHandle,
      localUndoOps,
      autopilotSettings,
      executeLocalResult,
      handlePickAnyFolder,
      refreshHandleAfterWrite,
      isEn,
      lang,
    ]
  );

  const existingIds = useMemo(() => channels.map((c) => c.id), [channels]);
  const diff = useMemo(() => computeChannelDiff(baseline, channels), [baseline, channels]);

  const handleAddSingle = useCallback((normalizedId: string, isNumeric: boolean) => {
    setChannels((prev) => [
      ...prev,
      {
        id: normalizedId,
        enabled: true,
        source: isDefaultChannel(normalizedId) ? 'default' : 'user',
        isNumeric,
      },
    ]);
    setToast(
      isEn
        ? `Added ${formatChannelDisplay(normalizedId)}.`
        : `کانال ${formatChannelDisplay(normalizedId)} به لیست اضافه شد.`
    );
  }, [isEn]);

  const handleBulkApply = useCallback((entries: BulkEntry[]) => {
    setChannels((prev) => {
      const seen = new Set(prev.map((c) => c.id.toLowerCase()));
      const next = [...prev];
      for (const entry of entries) {
        const key = entry.normalized.toLowerCase();
        if (seen.has(key)) continue;
        seen.add(key);
        next.push({
          id: entry.normalized,
          enabled: true,
          source: isDefaultChannel(entry.normalized) ? 'default' : 'user',
          isNumeric: entry.isNumeric,
        });
      }
      return next;
    });
    setToast(
      isEn
        ? `Added ${entries.length} new channels.`
        : `${entries.length} کانال جدید با موفقیت افزوده شد.`
    );
  }, [isEn]);

  const handleToggle = useCallback((id: string) => {
    setChannels((prev) =>
      prev.map((c) => (c.id === id ? { ...c, enabled: !c.enabled } : c))
    );
  }, []);

  const handleReorder = useCallback((fromIndex: number, toIndex: number) => {
    setChannels((prev) => reorderChannels(prev, fromIndex, toIndex));
  }, []);

  const handleConfirmDelete = useCallback(() => {
    if (!pendingDelete) return;
    const target = pendingDelete;
    setChannels((prev) => prev.filter((c) => c.id !== target.id));
    setPendingDelete(null);
    setToast(
      isEn
        ? `Removed ${formatChannelDisplay(target.id)}.`
        : `کانال ${formatChannelDisplay(target.id)} از لیست حذف شد.`
    );
  }, [pendingDelete, isEn]);

  const handleConfirmReset = useCallback(() => {
    const defaults = createDefaultChannels();
    setChannels(defaults);
    setResetOpen(false);
    setToast(
      isEn
        ? 'Restored 26 default channels (AnimotionArt first).'
        : 'لیست کانال‌ها به ۲۶ کانال پیش‌فرض (با اولویت AnimotionArt) بازگردانده شد.'
    );
  }, [isEn]);

  const handleExportJson = useCallback(
    (includeDisabledKey: boolean) => {
      const content = buildExportConfigJson(channels, meta, {
        includeDisabledKey,
        redactForPreview: false,
      });
      triggerDownload('telegram_config.json', content, 'application/json;charset=utf-8');
      setBaseline(channels.map((c) => ({ ...c })));
      setImportFeedback({
        type: 'success',
        message: isEn
          ? 'telegram_config.json exported successfully.'
          : 'فایل telegram_config.json با موفقیت آماده و دانلود شد.',
      });
      setToast(isEn ? 'Downloaded telegram_config.json.' : 'خروجی telegram_config.json دانلود شد.');
    },
    [channels, meta, isEn]
  );

  const handleExportTxt = useCallback(
    (activeOnly: boolean) => {
      const content = buildExportChannelsTxt(channels, activeOnly);
      triggerDownload('channels.txt', content, 'text/plain;charset=utf-8');
      setImportFeedback({
        type: 'success',
        message: isEn ? 'channels.txt downloaded.' : 'فایل channels.txt دانلود شد.',
      });
      setToast(isEn ? 'Downloaded channels.txt.' : 'خروجی channels.txt دانلود شد.');
    },
    [channels, isEn]
  );

  const handleDownloadAutopilotBat = useCallback(
    (go: boolean) => {
      const content = buildAutopilotBat(autopilotSettings, go, channels);
      const filename = go ? 'run_autopilot_go.bat' : 'run_autopilot_preview.bat';
      triggerDownload(filename, content, 'application/x-bat;charset=utf-8');
      setAutopilotGoOpen(false);
      setToast(
        isEn
          ? `Downloaded ${filename}.`
          : go
            ? 'فایل اجرای همه‌کاره واقعی (run_autopilot_go.bat) دانلود شد.'
            : 'فایل پیش‌نمایش یک‌کلیک (run_autopilot_preview.bat) دانلود شد.'
      );
    },
    [autopilotSettings, channels, isEn]
  );

  const handleDownloadAutopilotJson = useCallback(() => {
    const content = buildAutopilotJson(autopilotSettings);
    triggerDownload('autopilot.json', content, 'application/json;charset=utf-8');
    setToast(isEn ? 'Downloaded autopilot.json.' : 'فایل autopilot.json دانلود شد.');
  }, [autopilotSettings, isEn]);

  const handleImportFile = useCallback(
    (filename: string, content: string) => {
      const parsed = parseImportedFile(filename, content, existingIds);
      if (!parsed.ok || !parsed.channels || !parsed.format) {
        setImportFeedback({
          type: 'error',
          message: parsed.error ?? (isEn ? 'Could not parse the selected file.' : 'فایل انتخاب‌شده قابل پردازش نیست.'),
        });
        return;
      }

      if (parsed.format === 'json') {
        const activeCount = parsed.channels.filter((c) => c.enabled).length;
        const disabledCount = parsed.channels.length - activeCount;
        const authNote = parsed.hasPreservedAuthFields
          ? isEn
            ? ' Existing auth fields are preserved silently on export.'
            : ' فیلدهای احراز هویت موجود در فایل نیز به‌صورت مخفی برای خروجی بعدی ذخیره می‌شوند.'
          : '';
        setPendingImport({
          format: 'json',
          filename,
          channels: parsed.channels,
          meta: parsed.meta,
          hasPreservedAuthFields: parsed.hasPreservedAuthFields,
          summaryText: isEn
            ? `"${filename}" contains ${activeCount} active${disabledCount > 0 ? ` and ${disabledCount} disabled` : ''} channels. Replace your current list?${authNote}`
            : `فایل «${filename}» شامل ${activeCount} کانال فعال${disabledCount > 0 ? ` و ${disabledCount} کانال غیرفعال` : ''} است. با تأیید، لیست فعلی با این لیست جایگزین می‌شود.${authNote}`,
        });
        return;
      }

      const report = parsed.bulkReport;
      if (!report || report.valid.length === 0) {
        setImportFeedback({
          type: 'error',
          message: isEn
            ? `No new valid channels found in "${filename}" (duplicates: ${report?.duplicates.length ?? 0}, bots: ${report?.bots.length ?? 0}, invalid: ${report?.invalid.length ?? 0}).`
            : `در فایل «${filename}» کانال معتبر جدیدی پیدا نشد (تکراری: ${report?.duplicates.length ?? 0}، ربات: ${report?.bots.length ?? 0}، نامعتبر: ${report?.invalid.length ?? 0}).`,
        });
        return;
      }

      setPendingImport({
        format: 'txt',
        filename,
        channels: parsed.channels,
        summaryText: isEn
          ? `Found ${report.valid.length} new valid channels in "${filename}" (duplicates: ${report.duplicates.length}, bots skipped: ${report.bots.length}, invalid: ${report.invalid.length}). Add to your list?`
          : `در فایل «${filename}»، ${report.valid.length} کانال معتبر جدید پیدا شد (تکراری: ${report.duplicates.length}، ربات ردشده: ${report.bots.length}، نامعتبر: ${report.invalid.length}). آیا به لیست فعلی اضافه شوند؟`,
      });
    },
    [existingIds, isEn]
  );

  const handleConfirmImport = useCallback(() => {
    if (!pendingImport) return;
    if (pendingImport.format === 'json') {
      setChannels(pendingImport.channels);
      setBaseline(pendingImport.channels.map((c) => ({ ...c })));
      if (pendingImport.meta) {
        setMeta(pendingImport.meta);
      }
      setImportFeedback({
        type: 'success',
        message: isEn
          ? `Imported channels from "${pendingImport.filename}".${pendingImport.hasPreservedAuthFields ? ' Auth fields preserved silently.' : ''}`
          : `لیست کانال‌ها از «${pendingImport.filename}» بارگذاری شد.${pendingImport.hasPreservedAuthFields ? ' اطلاعات اتصال به‌صورت مخفی حفظ شده‌اند.' : ''}`,
      });
      setToast(isEn ? 'Imported JSON config.' : 'تنظیمات از فایل JSON وارد شد.');
    } else {
      setChannels((prev) => {
        const seen = new Set(prev.map((c) => c.id.toLowerCase()));
        const next = [...prev];
        for (const item of pendingImport.channels) {
          if (!seen.has(item.id.toLowerCase())) {
            seen.add(item.id.toLowerCase());
            next.push(item);
          }
        }
        return next;
      });
      setImportFeedback({
        type: 'success',
        message: isEn
          ? `Added ${pendingImport.channels.length} new channels from "${pendingImport.filename}".`
          : `${pendingImport.channels.length} کانال جدید از «${pendingImport.filename}» به لیست اضافه شد.`,
      });
      setToast(
        isEn
          ? `Added ${pendingImport.channels.length} channels from txt.`
          : `${pendingImport.channels.length} کانال از فایل txt افزوده شد.`
      );
    }
    setPendingImport(null);
  }, [pendingImport, isEn]);

  const navItems: readonly [ActiveTab, string][] = [
    ['channels', copy.tabChannels],
    ['modules', copy.tabModules],
    ['autopilot', copy.tabAutopilot],
    ['export', diff.hasChanges ? `${copy.tabExport} *` : copy.tabExport],
    ['guide', copy.tabGuide],
  ];

  const autopilotTargetName =
    desktopMode && autopilotSettings.folderPath.trim()
      ? autopilotSettings.folderPath.trim()
      : pickedFolderName || (isEn ? 'the selected folder' : 'پوشه‌ی انتخاب‌شده');

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Sticky Top Navigation Bar */}
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur-xs">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between gap-2 px-3 sm:gap-3 sm:px-6">
          <div className="flex min-w-0 items-center gap-2 sm:gap-2.5">
            <img
              src={APP_LOGO_PATH}
              alt="Smart Media Archive Manager"
              className="h-9 w-9 shrink-0 rounded-lg object-cover ring-1 ring-slate-200/80 shadow-xs"
            />
            <h1 className="truncate whitespace-nowrap text-sm font-bold text-slate-900 sm:text-base">
              {isEn ? (
                <>
                  <span className="font-mono font-semibold">anime_all</span>
                  <span className="hidden sm:inline"> Media Manager</span>
                </>
              ) : (
                <>
                  <span className="hidden sm:inline">مدیریت رسانه </span>
                  <span dir="ltr" className="font-mono font-semibold">anime_all</span>
                </>
              )}
            </h1>
          </div>

          <nav
            aria-label={copy.navLabel}
            className="hidden items-center gap-1 lg:flex"
          >
            {navItems.map(([tab, label]) => (
              <button
                key={tab}
                type="button"
                onClick={() => setActiveTab(tab)}
                className={`whitespace-nowrap shrink-0 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                  activeTab === tab
                    ? 'bg-slate-100 text-slate-900'
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`}
              >
                {label}
              </button>
            ))}
          </nav>

          <div className="flex shrink-0 items-center gap-1.5 sm:gap-2">
            <button
              type="button"
              data-testid="lang-toggle"
              onClick={() => setLang((prev) => (prev === 'fa' ? 'en' : 'fa'))}
              aria-label={copy.switchLangAria}
              className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50 sm:px-2.5 sm:py-2"
            >
              <Globe className="h-3.5 w-3.5 text-slate-500" />
              {copy.switchLangLabel}
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('autopilot')}
              className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-blue-800 sm:px-4 sm:py-2 sm:text-sm"
            >
              {copy.runAllCta}
            </button>
          </div>
        </div>

        {/* Tablet & Mobile navigation row */}
        <nav
          aria-label={copy.navMobileLabel}
          className="flex items-center gap-1 overflow-x-auto border-t border-slate-100 px-4 py-1.5 lg:hidden"
        >
          {navItems.map(([tab, label]) => (
            <button
              key={tab}
              type="button"
              onClick={() => setActiveTab(tab)}
              className={`whitespace-nowrap shrink-0 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                activeTab === tab
                  ? 'bg-slate-100 text-slate-900'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {label}
            </button>
          ))}
        </nav>
      </header>

      <main className="mx-auto max-w-6xl space-y-5 px-4 py-6 sm:px-6">
        {toast && (
          <div
            role="status"
            aria-live="polite"
            className="rounded-lg border border-slate-200 bg-slate-900 px-4 py-2.5 text-xs font-medium text-white shadow-xs"
          >
            {toast}
          </div>
        )}

        {activeTab === 'channels' && (
          <div className="space-y-5">
            <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-4 sm:p-5">
              <AddChannelBar existingIds={existingIds} lang={lang} onAdd={handleAddSingle} />
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3">
                <span className="text-xs text-slate-500">{copy.addChannelHintPrefix}</span>
                <button
                  type="button"
                  onClick={() => setBulkOpen(true)}
                  className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-3.5 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
                >
                  <ListPlus className="h-4 w-4" />
                  {copy.bulkAdd}
                </button>
              </div>
            </section>

            <ChannelTable
              channels={channels}
              lang={lang}
              onToggle={handleToggle}
              onRequestDelete={setPendingDelete}
              onReorder={handleReorder}
              onRequestReset={() => setResetOpen(true)}
              onOpenBulkAdd={() => setBulkOpen(true)}
            />
          </div>
        )}

        {activeTab === 'modules' && (
          <ModulesPanel
            folderPath={autopilotSettings.folderPath}
            onChangeFolderPath={(folderPath) =>
              setAutopilotSettings((prev) => ({ ...prev, folderPath }))
            }
            lang={lang}
            disabledModules={disabledModules}
            onToggleModuleEnabled={handleToggleModuleEnabled}
            onSetAllModulesEnabled={handleSetAllModulesEnabled}
            desktopMode={desktopMode}
            pickedFolderName={pickedFolderName}
            pickedFileCount={pickedFiles.length}
            hasWriteAccess={Boolean(pickedDirHandle)}
            job={desktopJob}
            localResult={localResult}
            localRunning={localRunning}
            onPickFolder={handlePickAnyFolder}
            onRunDesktop={handleRunDesktopModule}
            onRunLocal={handleRunLocalModule}
            onStopDesktop={handleStopDesktopJob}
            onDownloadCsv={handleDownloadCsv}
            onDownloadBat={handleDownloadModuleBat}
            onRequestConfirmGo={setPendingConfirm}
          />
        )}

        {activeTab === 'autopilot' && (
          <AutopilotPanel
            settings={autopilotSettings}
            channels={channels}
            lang={lang}
            desktopMode={desktopMode}
            pickedFolderName={pickedFolderName}
            pickedFileCount={pickedFiles.length}
            hasWriteAccess={Boolean(pickedDirHandle)}
            job={desktopJob}
            localResult={localResult}
            localRunning={localRunning}
            onChangeSettings={setAutopilotSettings}
            onPickFolder={handlePickAnyFolder}
            onRunPreview={() => void handleRunAutopilotAction('preview')}
            onRequestRunGo={() => setAutopilotGoOpen(true)}
            onStopDesktop={handleStopDesktopJob}
            onDownloadCsv={handleDownloadCsv}
            onDownloadAutopilotJson={handleDownloadAutopilotJson}
            onDownloadPreviewBat={() => handleDownloadAutopilotBat(false)}
            onDownloadGoBat={() => handleDownloadAutopilotBat(true)}
          />
        )}

        {activeTab === 'export' && (
          <ImportExportPanel
            channels={channels}
            baseline={baseline}
            meta={meta}
            lang={lang}
            onExportJson={handleExportJson}
            onExportTxt={handleExportTxt}
            onImportFile={handleImportFile}
            importFeedback={importFeedback}
          />
        )}

        {activeTab === 'guide' && <PythonGuidePanel lang={lang} />}
      </main>

      <BulkAddModal
        open={bulkOpen}
        existingIds={existingIds}
        lang={lang}
        onClose={() => setBulkOpen(false)}
        onApply={handleBulkApply}
      />

      <ConfirmDialog
        open={pendingDelete !== null}
        title={copy.deleteConfirmTitle}
        description={
          pendingDelete
            ? isEn
              ? `Remove "${formatChannelDisplay(pendingDelete.id)}" from your live channel list? After exporting, anime_all.py will stop scanning it.`
              : `آیا از حذف کانال «${formatChannelDisplay(pendingDelete.id)}» از لیست زنده مطمئن هستید؟ پس از خروجی‌گیری جدید، دیگر در جستجوهای anime_all.py بررسی نمی‌شود.`
            : ''
        }
        confirmLabel={copy.deleteConfirmBtn}
        cancelLabel={copy.cancel}
        closeLabel={copy.close}
        variant="danger"
        onConfirm={handleConfirmDelete}
        onCancel={() => setPendingDelete(null)}
      />

      <ConfirmDialog
        open={resetOpen}
        title={copy.resetConfirmTitle}
        description={copy.resetConfirmDesc}
        confirmLabel={copy.resetConfirmBtn}
        cancelLabel={copy.cancel}
        closeLabel={copy.close}
        variant="danger"
        onConfirm={handleConfirmReset}
        onCancel={() => setResetOpen(false)}
      />

      <ConfirmDialog
        open={autopilotGoOpen}
        title={copy.autopilotGoTitle}
        description={
          isEn
            ? `All enabled autopilot steps will run on "${autopilotTargetName}". We recommend running Preview first.`
            : `همه‌ی مراحل فعال اجرای خودکار روی «${autopilotTargetName}» اجرا می‌شوند. پیشنهاد می‌شود ابتدا از «پیش‌نمایش» استفاده کنید.`
        }
        confirmLabel={copy.autopilotGoBtn}
        cancelLabel={copy.cancel}
        closeLabel={copy.close}
        variant="primary"
        onConfirm={() => {
          setAutopilotGoOpen(false);
          void handleRunAutopilotAction('go');
        }}
        onCancel={() => setAutopilotGoOpen(false)}
      />

      <input
        ref={hiddenDirInputRef}
        {...({
          type: 'file',
          multiple: true,
          webkitdirectory: '',
          directory: '',
          onChange: handleHiddenDirChange,
        } as InputHTMLAttributes<HTMLInputElement>)}
        className="sr-only"
      />

      <ConfirmDialog
        open={pendingConfirm !== null}
        title={pendingConfirm?.title ?? ''}
        description={pendingConfirm?.description ?? ''}
        confirmLabel={pendingConfirm?.confirmLabel ?? copy.confirm}
        cancelLabel={copy.cancel}
        closeLabel={copy.close}
        variant="danger"
        onConfirm={() => {
          const fn = pendingConfirm?.action;
          setPendingConfirm(null);
          fn?.();
        }}
        onCancel={() => setPendingConfirm(null)}
      />

      <ConfirmDialog
        open={pendingImport !== null}
        title={
          pendingImport?.format === 'json' ? copy.importJsonTitle : copy.importTxtTitle
        }
        description={pendingImport?.summaryText ?? ''}
        confirmLabel={
          pendingImport?.format === 'json' ? copy.importJsonBtn : copy.importTxtBtn
        }
        cancelLabel={copy.cancel}
        closeLabel={copy.close}
        variant="primary"
        onConfirm={handleConfirmImport}
        onCancel={() => setPendingImport(null)}
      />
    </div>
  );
}
