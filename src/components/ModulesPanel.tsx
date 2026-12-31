import { useEffect, useMemo, useRef, useState } from 'react';
import {
  Check,
  Copy,
  Download,
  FolderOpen,
  Play,
  RotateCcw,
  Square,
  Terminal,
} from 'lucide-react';
import {
  ALL_MODULES,
  MODULE_CATEGORIES,
  buildModuleArgs,
  buildModuleBat,
  buildModuleCommandString,
  getDefaultOptionValues,
  type ModuleCategory,
  type ModuleDefinition,
  type ModuleOptionValues,
} from '../utils/modules';
import type { DesktopJobState } from '../utils/desktopApi';
import type { LocalRunResult } from '../utils/localEngine';
import { LocalResultConsole } from './LocalResultConsole';

export interface ModulesPanelProps {
  folderPath: string;
  onChangeFolderPath: (next: string) => void;
  desktopMode: boolean;
  pickedFolderName: string;
  pickedFileCount: number;
  hasWriteAccess: boolean;
  job: DesktopJobState | null;
  localResult: LocalRunResult | null;
  localRunning: boolean;
  onPickFolder: () => void;
  onRunDesktop: (mod: ModuleDefinition, args: string[]) => void;
  onRunLocal: (
    mod: ModuleDefinition,
    mode: 'preview' | 'go' | 'undo',
    values: ModuleOptionValues
  ) => void;
  onStopDesktop: () => void;
  onDownloadCsv: (filename: string, content: string) => void;
  onDownloadBat: (filename: string, content: string) => void;
  onRequestConfirmGo: (payload: {
    title: string;
    description: string;
    confirmLabel: string;
    action: () => void;
  }) => void;
}

export function ModulesPanel({
  folderPath,
  onChangeFolderPath,
  desktopMode,
  pickedFolderName,
  pickedFileCount,
  hasWriteAccess,
  job,
  localResult,
  localRunning,
  onPickFolder,
  onRunDesktop,
  onRunLocal,
  onStopDesktop,
  onDownloadCsv,
  onDownloadBat,
  onRequestConfirmGo,
}: ModulesPanelProps) {
  const [category, setCategory] = useState<ModuleCategory | 'all'>('all');
  const [selectedId, setSelectedId] = useState<string>('autopilot');
  const [optionMap, setOptionMap] = useState<Record<string, ModuleOptionValues>>(() => {
    const init: Record<string, ModuleOptionValues> = {};
    for (const m of ALL_MODULES) init[m.id] = getDefaultOptionValues(m);
    return init;
  });
  const [positionalMap, setPositionalMap] = useState<Record<string, string>>(() => {
    const init: Record<string, string> = {};
    for (const m of ALL_MODULES) {
      if (m.positionalArg) init[m.id] = m.positionalArg.defaultValue ?? '';
    }
    return init;
  });
  const [copied, setCopied] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const logRef = useRef<HTMLPreElement>(null);
  const detailRef = useRef<HTMLElement>(null);

  const visibleModules = useMemo(
    () =>
      category === 'all'
        ? ALL_MODULES
        : ALL_MODULES.filter((m) => m.category === category),
    [category]
  );

  const selected = useMemo(
    () => ALL_MODULES.find((m) => m.id === selectedId) ?? ALL_MODULES[0],
    [selectedId]
  );

  const currentValues = optionMap[selected.id] ?? {};
  const currentPositional = positionalMap[selected.id] ?? '';

  const previewCmd = useMemo(
    () =>
      buildModuleCommandString(selected, folderPath, currentValues, {
        go: false,
        positional: currentPositional,
      }),
    [selected, folderPath, currentValues, currentPositional]
  );

  const busy = desktopMode ? Boolean(job?.running) : localRunning;

  useEffect(() => {
    if (logRef.current) {
      logRef.current.scrollTop = logRef.current.scrollHeight;
    }
  }, [job?.lines?.length]);

  const setOption = (optId: string, val: boolean | string) => {
    setOptionMap((prev) => ({
      ...prev,
      [selected.id]: { ...(prev[selected.id] ?? {}), [optId]: val },
    }));
  };

  const validatePositional = (): boolean => {
    if (selected.positionalArg?.required && !currentPositional.trim()) {
      setFormError(`لطفاً «${selected.positionalArg.label}» را وارد کنید.`);
      return false;
    }
    setFormError(null);
    return true;
  };

  const execute = (opts: { go?: boolean; undo?: boolean }) => {
    if (!validatePositional()) return;
    if (desktopMode) {
      const args = buildModuleArgs(selected, folderPath, currentValues, {
        ...opts,
        positional: currentPositional,
      });
      onRunDesktop(selected, args);
    } else {
      const mode = opts.undo ? 'undo' : opts.go ? 'go' : 'preview';
      onRunLocal(selected, mode, currentValues);
    }
  };

  const handleGoClick = () => {
    if (!validatePositional()) return;
    const destructive =
      selected.destructiveOption && Boolean(currentValues[selected.destructiveOption]);
    onRequestConfirmGo({
      title: `تأیید اجرای واقعی «${selected.title}»`,
      description: destructive
        ? 'گزینه‌ی حذف فایل‌های تکراری فعال است و ممکن است فایل‌هایی برای همیشه حذف شوند. آیا مطمئن هستید که ابتدا پیش‌نمایش را بررسی کرده‌اید؟'
        : `این عملیات تغییرات را روی ${
            desktopMode && folderPath.trim()
              ? `مسیر «${folderPath.trim()}»`
              : pickedFolderName
                ? `پوشه‌ی «${pickedFolderName}»`
                : 'پوشه‌ی انتخاب‌شده'
          } اعمال می‌کند. ادامه می‌دهید؟`,
      confirmLabel: 'اجرای واقعی',
      action: () => execute({ go: true }),
    });
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(previewCmd);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    } catch {
      // Ignore clipboard restriction
    }
  };

  return (
    <div className="space-y-5">
      {/* Shared Target Folder Bar */}
      <section className="rounded-xl border border-slate-200 bg-white p-4 sm:p-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={onPickFolder}
              className="inline-flex shrink-0 items-center justify-center gap-2 whitespace-nowrap rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-100"
            >
              <FolderOpen className="h-4 w-4 text-blue-700" />
              انتخاب پوشه
            </button>
            <div className="text-xs text-slate-600">
              {desktopMode && folderPath.trim() ? (
                <span dir="ltr" className="inline-block font-mono text-slate-900">
                  {folderPath.trim()}
                </span>
              ) : pickedFolderName ? (
                <span>
                  پوشه‌ی فعال:{' '}
                  <strong dir="ltr" className="inline-block font-mono text-slate-900">
                    {pickedFolderName}
                  </strong>{' '}
                  <span className="tabular-nums text-slate-500">
                    ({pickedFileCount.toLocaleString('fa-IR')} فایل
                    {hasWriteAccess ? ' • دسترسی تغییر فعال' : ''})
                  </span>
                </span>
              ) : (
                'پوشه‌ی انیمه یا مانهوا را انتخاب کنید تا همه‌ی ماژول‌ها روی آن اجرا شوند.'
              )}
            </div>
          </div>

          {desktopMode && (
            <input
              id="modules-folder-path"
              type="text"
              dir="ltr"
              spellCheck={false}
              value={folderPath}
              onChange={(e) => onChangeFolderPath(e.target.value)}
              placeholder="D:\Anime"
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-left font-mono text-xs text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100 sm:w-72"
            />
          )}
        </div>
      </section>

      {/* Category Filter */}
      <div className="flex flex-wrap items-center gap-1.5">
        {MODULE_CATEGORIES.map((cat) => (
          <button
            key={cat.id}
            type="button"
            onClick={() => setCategory(cat.id)}
            className={`whitespace-nowrap rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors ${
              category === cat.id
                ? 'border-slate-900 bg-slate-900 text-white'
                : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-slate-900'
            }`}
          >
            {cat.label}
          </button>
        ))}
      </div>

      {/* Two-pane Module GUI */}
      <div className="grid gap-5 lg:grid-cols-12">
        {/* Module list */}
        <aside className="rounded-xl border border-slate-200 bg-white p-2 lg:col-span-4">
          <div className="mb-1.5 flex items-center justify-between border-b border-slate-100 px-2.5 pb-2 pt-1 text-xs text-slate-500">
            <span className="font-medium text-slate-700">فهرست ماژول‌ها</span>
            <span className="tabular-nums">{visibleModules.length.toLocaleString('fa-IR')} ماژول</span>
          </div>
          <div className="max-h-[260px] space-y-1 overflow-y-auto lg:max-h-[560px]">
            {visibleModules.map((mod) => {
              const isActive = mod.id === selected.id;
              return (
                <button
                  key={mod.id}
                  data-testid={`module-item-${mod.id}`}
                  type="button"
                  onClick={() => {
                    setSelectedId(mod.id);
                    setFormError(null);
                    if (window.innerWidth < 1024) {
                      window.requestAnimationFrame(() => {
                        detailRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                      });
                    }
                  }}
                  className={`w-full rounded-lg px-3 py-2.5 text-right transition-colors ${
                    isActive
                      ? 'bg-blue-50 text-blue-900 ring-1 ring-inset ring-blue-200'
                      : 'text-slate-700 hover:bg-slate-50'
                  }`}
                >
                  <div className="text-sm font-medium">{mod.title}</div>
                  <div className="mt-0.5 line-clamp-1 text-xs text-slate-500">
                    {mod.shortDesc}
                  </div>
                </button>
              );
            })}
          </div>
        </aside>

        {/* Active module panel */}
        <section
          ref={detailRef}
          className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 lg:col-span-8"
        >
          <div className="space-y-1 border-b border-slate-100 pb-4">
            <h2 className="text-base font-semibold text-slate-900">{selected.title}</h2>
            <p className="text-sm leading-6 text-slate-600">{selected.shortDesc}</p>
          </div>

          {selected.positionalArg && (
            <div className="space-y-1.5">
              <label
                htmlFor={`pos-${selected.id}`}
                className="block text-xs font-medium text-slate-700"
              >
                {selected.positionalArg.label}
              </label>
              <input
                id={`pos-${selected.id}`}
                type="text"
                value={currentPositional}
                onChange={(e) => {
                  setPositionalMap((prev) => ({ ...prev, [selected.id]: e.target.value }));
                  if (formError) setFormError(null);
                }}
                placeholder={selected.positionalArg.placeholder}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
              />
            </div>
          )}

          {selected.options.length > 0 && (
            <div className="space-y-2.5">
              {selected.options.map((opt) =>
                opt.type === 'boolean' ? (
                  <label
                    key={opt.id}
                    className="flex cursor-pointer items-center justify-between gap-3 rounded-lg border border-slate-200 px-3.5 py-2.5 hover:bg-slate-50/70"
                  >
                    <span className="text-xs font-medium text-slate-800">{opt.label}</span>
                    <button
                      type="button"
                      role="switch"
                      aria-checked={Boolean(currentValues[opt.id])}
                      onClick={() => setOption(opt.id, !currentValues[opt.id])}
                      className={`relative inline-flex h-5 w-9 shrink-0 rounded-full transition-colors ${
                        currentValues[opt.id] ? 'bg-emerald-600' : 'bg-slate-300'
                      }`}
                    >
                      <span
                        className={`pointer-events-none absolute top-0.5 h-4 w-4 rounded-full bg-white shadow-xs transition-all ${
                          currentValues[opt.id] ? 'left-0.5' : 'left-4.5'
                        }`}
                      />
                    </button>
                  </label>
                ) : (
                  <div key={opt.id} className="space-y-1">
                    <label
                      htmlFor={`opt-${selected.id}-${opt.id}`}
                      className="block text-xs font-medium text-slate-700"
                    >
                      {opt.label}
                    </label>
                    <input
                      id={`opt-${selected.id}-${opt.id}`}
                      type="text"
                      value={String(currentValues[opt.id] ?? '')}
                      onChange={(e) => setOption(opt.id, e.target.value)}
                      placeholder={opt.placeholder}
                      className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
                    />
                  </div>
                )
              )}
            </div>
          )}

          {formError && (
            <p role="alert" className="text-xs text-red-700">
              {formError}
            </p>
          )}

          {/* Clean Real Action Buttons (no .bat labels!) */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <button
              type="button"
              disabled={busy}
              onClick={() => execute({ go: false })}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-50 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {selected.supportsGo ? 'اجرای پیش‌نمایش' : 'اجرای ماژول'}
            </button>

            {selected.supportsGo && (
              <button
                type="button"
                disabled={busy}
                onClick={handleGoClick}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-800 disabled:opacity-50"
              >
                <Play className="h-4 w-4" />
                اجرای واقعی
              </button>
            )}

            {selected.supportsUndo && (
              <button
                type="button"
                disabled={busy}
                onClick={() => execute({ undo: true })}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 disabled:opacity-50"
              >
                <RotateCcw className="h-4 w-4" />
                برگرداندن آخرین تغییر
              </button>
            )}

            {desktopMode && job?.running && (
              <button
                type="button"
                onClick={onStopDesktop}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-red-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-red-700"
              >
                <Square className="h-3.5 w-3.5" />
                توقف
              </button>
            )}
          </div>

          {/* Quiet collapsed CLI / optional launcher */}
          <details className="border-t border-slate-100 pt-3 text-xs text-slate-500">
            <summary className="inline-flex cursor-pointer list-none items-center gap-1.5 font-medium text-slate-500 hover:text-slate-700">
              <Terminal className="h-3.5 w-3.5" />
              دستور خط فرمان (اختیاری)
            </summary>
            <div className="mt-2.5 space-y-2">
              <pre
                dir="ltr"
                className="overflow-x-auto rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-left font-mono text-xs text-slate-800"
              >
                {previewCmd}
              </pre>
              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  onClick={handleCopy}
                  className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2.5 py-1 text-xs text-slate-600 hover:bg-slate-50"
                >
                  {copied ? <Check className="h-3 w-3 text-emerald-600" /> : <Copy className="h-3 w-3" />}
                  {copied ? 'کپی شد' : 'کپی دستور'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    const bat = buildModuleBat(selected, folderPath, currentValues, {
                      go: false,
                      positional: currentPositional,
                    });
                    onDownloadBat(`run_${selected.id}_preview.bat`, bat);
                  }}
                  className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2.5 py-1 text-xs text-slate-600 hover:bg-slate-50"
                >
                  <Download className="h-3 w-3" />
                  دانلود لانچر
                </button>
              </div>
            </div>
          </details>
        </section>
      </div>

      {/* Live Output Log Console */}
      {desktopMode && job && (job.running || job.lines.length > 0) && (
        <section className="overflow-hidden rounded-xl border border-slate-200 bg-slate-950 text-slate-100">
          <div className="flex items-center justify-between border-b border-slate-800 px-4 py-2.5 text-xs">
            <span className="font-medium">
              گزارش اجرای زنده —{' '}
              <span dir="ltr" className="inline-block font-mono text-slate-300">
                {job.tool} {job.args.join(' ')}
              </span>
            </span>
            <span className={job.running ? 'text-amber-400' : job.exitCode === 0 ? 'text-emerald-400' : 'text-red-400'}>
              {job.running ? 'در حال اجرا...' : job.exitCode === 0 ? 'انجام شد' : `پایان با خطا (${job.exitCode})`}
            </span>
          </div>
          <pre
            ref={logRef}
            dir="auto"
            className="max-h-72 overflow-y-auto overflow-x-hidden whitespace-pre-wrap break-words p-4 font-sans text-xs leading-7 text-slate-200"
          >
            {job.lines.join('\n') || 'در انتظار خروجی...'}
          </pre>
        </section>
      )}

      {!desktopMode && localResult && localResult.moduleId === selected.id && (
        <LocalResultConsole
          result={localResult}
          running={localRunning}
          onDownloadCsv={onDownloadCsv}
        />
      )}
    </div>
  );
}
