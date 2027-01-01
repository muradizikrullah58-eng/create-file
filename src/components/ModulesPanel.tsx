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
import {
  CATEGORY_LABELS_EN,
  MODULE_TEXT_EN,
  UI_COPY,
  formatNum,
  type Lang,
} from '../utils/i18n';
import { LocalResultConsole } from './LocalResultConsole';
import { ToggleSwitch } from './ToggleSwitch';

export interface ModulesPanelProps {
  folderPath: string;
  onChangeFolderPath: (next: string) => void;
  lang: Lang;
  disabledModules: readonly string[];
  onToggleModuleEnabled: (moduleId: string) => void;
  onSetAllModulesEnabled: (enabled: boolean) => void;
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

type StatusFilter = 'all' | 'enabled' | 'disabled';

export function ModulesPanel({
  folderPath,
  onChangeFolderPath,
  lang,
  disabledModules,
  onToggleModuleEnabled,
  onSetAllModulesEnabled,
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
  const isEn = lang === 'en';
  const copy = UI_COPY[lang];
  const disabledSet = useMemo(() => new Set(disabledModules), [disabledModules]);

  const [category, setCategory] = useState<ModuleCategory | 'all'>('all');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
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
      ALL_MODULES.filter((m) => {
        if (category !== 'all' && m.category !== category) return false;
        const isEnabled = !disabledSet.has(m.id);
        if (statusFilter === 'enabled' && !isEnabled) return false;
        if (statusFilter === 'disabled' && isEnabled) return false;
        return true;
      }),
    [category, statusFilter, disabledSet]
  );

  const activeCount = ALL_MODULES.length - disabledSet.size;

  const selected = useMemo(
    () => ALL_MODULES.find((m) => m.id === selectedId) ?? ALL_MODULES[0],
    [selectedId]
  );

  const selectedEnabled = !disabledSet.has(selected.id);
  const selectedEn = MODULE_TEXT_EN[selected.id];
  const selectedTitle = isEn ? selectedEn?.title ?? selected.title : selected.title;
  const selectedDesc = isEn ? selectedEn?.shortDesc ?? selected.shortDesc : selected.shortDesc;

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
    const posLabel = isEn
      ? selectedEn?.positionalLabel ?? selected.positionalArg?.label
      : selected.positionalArg?.label;
    if (selected.positionalArg?.required && !currentPositional.trim()) {
      setFormError(
        isEn
          ? `Please enter "${posLabel}".`
          : `لطفاً «${posLabel}» را وارد کنید.`
      );
      return false;
    }
    setFormError(null);
    return true;
  };

  const execute = (opts: { go?: boolean; undo?: boolean }) => {
    if (!selectedEnabled) return;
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
    if (!selectedEnabled || !validatePositional()) return;
    const destructive =
      selected.destructiveOption && Boolean(currentValues[selected.destructiveOption]);
    const targetName =
      desktopMode && folderPath.trim()
        ? folderPath.trim()
        : pickedFolderName || (isEn ? 'the selected folder' : 'پوشه‌ی انتخاب‌شده');

    onRequestConfirmGo({
      title: isEn
        ? `Confirm Real Run: "${selectedTitle}"`
        : `تأیید اجرای واقعی «${selectedTitle}»`,
      description: destructive
        ? isEn
          ? 'Duplicate deletion is enabled and may permanently remove files. Have you reviewed the preview first?'
          : 'گزینه‌ی حذف فایل‌های تکراری فعال است و ممکن است فایل‌هایی برای همیشه حذف شوند. آیا مطمئن هستید که ابتدا پیش‌نمایش را بررسی کرده‌اید؟'
        : isEn
          ? `This will apply changes to "${targetName}". Continue?`
          : `این عملیات تغییرات را روی «${targetName}» اعمال می‌کند. ادامه می‌دهید؟`,
      confirmLabel: copy.runReal,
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
              {copy.pickFolder}
            </button>
            <div className="text-xs text-slate-600">
              {desktopMode && folderPath.trim() ? (
                <span dir="ltr" className="inline-block font-mono text-slate-900">
                  {folderPath.trim()}
                </span>
              ) : pickedFolderName ? (
                <span>
                  {copy.activeFolder}:{' '}
                  <strong dir="ltr" className="inline-block font-mono text-slate-900">
                    {pickedFolderName}
                  </strong>{' '}
                  <span className="tabular-nums text-slate-500">
                    ({formatNum(pickedFileCount, lang)} {copy.filesWord}
                    {hasWriteAccess ? ` • ${copy.writeAccessOn}` : ''})
                  </span>
                </span>
              ) : isEn ? (
                'Choose your anime or manhwa folder to run any module directly.'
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

      {/* Category + Status Filters */}
      <div className="flex flex-wrap items-center justify-between gap-2">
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
              {isEn ? CATEGORY_LABELS_EN[cat.id] ?? cat.label : cat.label}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div
            role="group"
            aria-label={isEn ? 'Module status filter' : 'فیلتر وضعیت ماژول‌ها'}
            className="inline-flex rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-medium"
          >
            {(
              [
                ['all', copy.all],
                ['enabled', copy.active],
                ['disabled', copy.disabled],
              ] as const
            ).map(([key, label]) => (
              <button
                key={key}
                type="button"
                onClick={() => setStatusFilter(key)}
                className={`rounded-md px-2.5 py-1 transition-colors whitespace-nowrap ${
                  statusFilter === key
                    ? 'bg-white text-slate-900 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
          <span className="text-xs text-slate-500 tabular-nums">
            {copy.enabledCount}: <strong className="text-slate-800">{formatNum(activeCount, lang)}</strong> / {formatNum(ALL_MODULES.length, lang)}
          </span>
        </div>
      </div>

      {/* Two-pane Module GUI */}
      <div className="grid gap-5 lg:grid-cols-12">
        {/* Module list with Enable/Disable switches */}
        <aside className="rounded-xl border border-slate-200 bg-white p-2 lg:col-span-4">
          <div className="mb-1.5 flex items-center justify-between gap-2 border-b border-slate-100 px-2.5 pb-2 pt-1 text-xs text-slate-500">
            <span className="font-medium text-slate-700">
              {isEn ? 'Modules' : 'فهرست ماژول‌ها'} ({formatNum(visibleModules.length, lang)})
            </span>
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => onSetAllModulesEnabled(true)}
                className="rounded px-1.5 py-0.5 text-[11px] text-emerald-700 hover:bg-emerald-50"
              >
                {copy.enableAll}
              </button>
              <span className="text-slate-300">|</span>
              <button
                type="button"
                onClick={() => onSetAllModulesEnabled(false)}
                className="rounded px-1.5 py-0.5 text-[11px] text-slate-500 hover:bg-slate-100"
              >
                {copy.disableAll}
              </button>
            </div>
          </div>

          <div className="max-h-[300px] space-y-1 overflow-y-auto lg:max-h-[560px]">
            {visibleModules.length === 0 ? (
              <p className="px-3 py-8 text-center text-xs text-slate-500">
                {isEn ? 'No modules match this filter.' : 'ماژولی با این فیلتر پیدا نشد.'}
              </p>
            ) : (
              visibleModules.map((mod) => {
                const isActive = mod.id === selected.id;
                const modEnabled = !disabledSet.has(mod.id);
                const modEn = MODULE_TEXT_EN[mod.id];
                const modTitle = isEn ? modEn?.title ?? mod.title : mod.title;
                const modDesc = isEn ? modEn?.shortDesc ?? mod.shortDesc : mod.shortDesc;

                return (
                  <div
                    key={mod.id}
                    data-testid={`module-item-${mod.id}`}
                    role="button"
                    tabIndex={0}
                    onClick={() => {
                      setSelectedId(mod.id);
                      setFormError(null);
                      if (window.innerWidth < 1024) {
                        window.requestAnimationFrame(() => {
                          detailRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                        });
                      }
                    }}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault();
                        setSelectedId(mod.id);
                        setFormError(null);
                      }
                    }}
                    className={`flex cursor-pointer items-center justify-between gap-2 rounded-lg px-3 py-2.5 transition-colors ${
                      isActive
                        ? 'bg-blue-50 text-blue-900 ring-1 ring-inset ring-blue-200'
                        : 'text-slate-700 hover:bg-slate-50'
                    } ${!modEnabled ? 'opacity-65' : ''}`}
                  >
                    <div className="min-w-0 flex-1">
                      <div className={`truncate text-sm font-medium ${!modEnabled ? 'line-through text-slate-500' : ''}`}>
                        {modTitle}
                      </div>
                      <div className="mt-0.5 line-clamp-1 text-xs text-slate-500">
                        {modDesc}
                      </div>
                    </div>
                    <ToggleSwitch
                      checked={modEnabled}
                      onChange={() => onToggleModuleEnabled(mod.id)}
                      ariaLabel={`${modEnabled ? copy.disabled : copy.active} ${modTitle}`}
                    />
                  </div>
                );
              })
            )}
          </div>
        </aside>

        {/* Active module panel */}
        <section
          ref={detailRef}
          className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 lg:col-span-8"
        >
          <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
            <div className="space-y-1">
              <h2 className="text-base font-semibold text-slate-900">{selectedTitle}</h2>
              <p className="text-sm leading-6 text-slate-600">{selectedDesc}</p>
            </div>
            <ToggleSwitch
              checked={selectedEnabled}
              onChange={() => onToggleModuleEnabled(selected.id)}
              showLabel
              onLabel={copy.active}
              offLabel={copy.disabled}
              ariaLabel={`${selectedEnabled ? copy.disabled : copy.active} ${selectedTitle}`}
            />
          </div>

          {!selectedEnabled && (
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-xs text-slate-600">
              <span>
                {isEn
                  ? 'This module is currently disabled and will not run.'
                  : 'این ماژول غیرفعال است و در حال حاضر اجرا نمی‌شود.'}
              </span>
              <button
                type="button"
                onClick={() => onToggleModuleEnabled(selected.id)}
                className="rounded-md bg-emerald-600 px-2.5 py-1 text-xs font-medium text-white hover:bg-emerald-700"
              >
                {isEn ? 'Enable module' : 'فعال کردن ماژول'}
              </button>
            </div>
          )}

          {selected.positionalArg && (
            <div className="space-y-1.5">
              <label
                htmlFor={`pos-${selected.id}`}
                className="block text-xs font-medium text-slate-700"
              >
                {isEn
                  ? selectedEn?.positionalLabel ?? selected.positionalArg.label
                  : selected.positionalArg.label}
              </label>
              <input
                id={`pos-${selected.id}`}
                type="text"
                value={currentPositional}
                onChange={(e) => {
                  setPositionalMap((prev) => ({ ...prev, [selected.id]: e.target.value }));
                  if (formError) setFormError(null);
                }}
                placeholder={
                  isEn
                    ? selectedEn?.positionalPlaceholder ?? selected.positionalArg.placeholder
                    : selected.positionalArg.placeholder
                }
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
              />
            </div>
          )}

          {selected.options.length > 0 && (
            <div className="space-y-2.5">
              {selected.options.map((opt) => {
                const optEn = selectedEn?.options?.[opt.id];
                const optLabel = isEn ? optEn?.label ?? opt.label : opt.label;
                const optPlaceholder = isEn
                  ? optEn?.placeholder ?? opt.placeholder
                  : opt.placeholder;

                return opt.type === 'boolean' ? (
                  <div
                    key={opt.id}
                    onClick={() => setOption(opt.id, !currentValues[opt.id])}
                    className="flex cursor-pointer items-center justify-between gap-3 rounded-lg border border-slate-200 px-3.5 py-2.5 hover:bg-slate-50/70"
                  >
                    <span className="text-xs font-medium text-slate-800">{optLabel}</span>
                    <ToggleSwitch
                      checked={Boolean(currentValues[opt.id])}
                      onChange={() => setOption(opt.id, !currentValues[opt.id])}
                      ariaLabel={optLabel}
                    />
                  </div>
                ) : (
                  <div key={opt.id} className="space-y-1">
                    <label
                      htmlFor={`opt-${selected.id}-${opt.id}`}
                      className="block text-xs font-medium text-slate-700"
                    >
                      {optLabel}
                    </label>
                    <input
                      id={`opt-${selected.id}-${opt.id}`}
                      type="text"
                      value={String(currentValues[opt.id] ?? '')}
                      onChange={(e) => setOption(opt.id, e.target.value)}
                      placeholder={optPlaceholder}
                      className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
                    />
                  </div>
                );
              })}
            </div>
          )}

          {formError && (
            <p role="alert" className="text-xs text-red-700">
              {formError}
            </p>
          )}

          {/* Clean Real Action Buttons */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <button
              type="button"
              disabled={busy || !selectedEnabled}
              onClick={() => execute({ go: false })}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-50 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {selected.supportsGo ? copy.runPreview : copy.runModule}
            </button>

            {selected.supportsGo && (
              <button
                type="button"
                disabled={busy || !selectedEnabled}
                onClick={handleGoClick}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-800 disabled:opacity-50"
              >
                <Play className="h-4 w-4" />
                {copy.runReal}
              </button>
            )}

            {selected.supportsUndo && (
              <button
                type="button"
                disabled={busy || !selectedEnabled}
                onClick={() => execute({ undo: true })}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50 disabled:opacity-50"
              >
                <RotateCcw className="h-4 w-4" />
                {copy.undoLast}
              </button>
            )}

            {desktopMode && job?.running && (
              <button
                type="button"
                onClick={onStopDesktop}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-red-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-red-700"
              >
                <Square className="h-3.5 w-3.5" />
                {copy.stop}
              </button>
            )}
          </div>

          {/* Quiet collapsed CLI / optional launcher */}
          <details className="border-t border-slate-100 pt-3 text-xs text-slate-500">
            <summary className="inline-flex cursor-pointer list-none items-center gap-1.5 font-medium text-slate-500 hover:text-slate-700">
              <Terminal className="h-3.5 w-3.5" />
              {copy.cliOptional}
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
                  {copied ? copy.copied : copy.copyCommand}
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
                  {copy.downloadLauncher}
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
              {copy.liveLogTitle} —{' '}
              <span dir="ltr" className="inline-block font-mono text-slate-300">
                {job.tool} {job.args.join(' ')}
              </span>
            </span>
            <span className={job.running ? 'text-amber-400' : job.exitCode === 0 ? 'text-emerald-400' : 'text-red-400'}>
              {job.running
                ? copy.running
                : job.exitCode === 0
                  ? copy.done
                  : isEn
                    ? `Exited with error (${job.exitCode})`
                    : `پایان با خطا (${job.exitCode})`}
            </span>
          </div>
          <pre
            ref={logRef}
            dir="auto"
            className="max-h-72 overflow-y-auto overflow-x-hidden whitespace-pre-wrap break-words p-4 font-sans text-xs leading-7 text-slate-200"
          >
            {job.lines.join('\n') || copy.waitingOutput}
          </pre>
        </section>
      )}

      {!desktopMode && localResult && localResult.moduleId === selected.id && (
        <LocalResultConsole
          result={localResult}
          lang={lang}
          running={localRunning}
          onDownloadCsv={onDownloadCsv}
        />
      )}
    </div>
  );
}
