import { useMemo, useState } from 'react';
import {
  Check,
  Copy,
  Download,
  FolderOpen,
  Play,
  Square,
  Terminal,
} from 'lucide-react';
import {
  buildAutopilotCommand,
  buildAutopilotJson,
  buildAutopilotSteps,
  type AutopilotSettings,
  type AutopilotStepId,
} from '../utils/autopilot';
import type { ChannelItem } from '../utils/channels';
import type { DesktopJobState } from '../utils/desktopApi';
import type { LocalRunResult } from '../utils/localEngine';
import { UI_COPY, formatNum, type Lang } from '../utils/i18n';
import { LocalResultConsole } from './LocalResultConsole';
import { ToggleSwitch } from './ToggleSwitch';

export interface AutopilotPanelProps {
  settings: AutopilotSettings;
  channels: readonly ChannelItem[];
  lang: Lang;
  desktopMode: boolean;
  pickedFolderName: string;
  pickedFileCount: number;
  hasWriteAccess: boolean;
  job: DesktopJobState | null;
  localResult: LocalRunResult | null;
  localRunning: boolean;
  onChangeSettings: (next: AutopilotSettings) => void;
  onPickFolder: () => void;
  onRunPreview: () => void;
  onRequestRunGo: () => void;
  onStopDesktop: () => void;
  onDownloadCsv: (filename: string, content: string) => void;
  onDownloadAutopilotJson: () => void;
  onDownloadPreviewBat: () => void;
  onDownloadGoBat: () => void;
}

export function AutopilotPanel({
  settings,
  channels,
  lang,
  desktopMode,
  pickedFolderName,
  pickedFileCount,
  hasWriteAccess,
  job,
  localResult,
  localRunning,
  onChangeSettings,
  onPickFolder,
  onRunPreview,
  onRequestRunGo,
  onStopDesktop,
  onDownloadCsv,
  onDownloadAutopilotJson,
  onDownloadPreviewBat,
  onDownloadGoBat,
}: AutopilotPanelProps) {
  const isEn = lang === 'en';
  const copy = UI_COPY[lang];
  const [copied, setCopied] = useState(false);
  const [showGoCmd, setShowGoCmd] = useState(false);

  const activeChannelCount = useMemo(
    () => channels.filter((c) => c.enabled).length,
    [channels]
  );

  const steps = useMemo(
    () => buildAutopilotSteps(settings, activeChannelCount, lang),
    [settings, activeChannelCount, lang]
  );

  const enabledStepsCount = useMemo(
    () => steps.filter((s) => s.enabled).length,
    [steps]
  );

  const command = useMemo(
    () => buildAutopilotCommand(settings, showGoCmd),
    [settings, showGoCmd]
  );

  const autopilotJsonPreview = useMemo(
    () => buildAutopilotJson(settings),
    [settings]
  );

  const busy = desktopMode ? Boolean(job?.running) : localRunning;

  const handleToggleStep = (id: AutopilotStepId) => {
    onChangeSettings({ ...settings, [id]: !settings[id] });
  };

  const handleSetAllSteps = (enabled: boolean) => {
    onChangeSettings({
      ...settings,
      includeRename: enabled,
      auto: enabled,
      fixnames: enabled,
      dupes: enabled,
      covers: enabled,
      episodes: enabled,
      fetch: enabled,
      clean: enabled,
    });
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(command);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard may be restricted in some iframes
    }
  };

  return (
    <div className="space-y-5">
      {/* Main One-Click Execution Card */}
      <section className="space-y-5 rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
          <div className="space-y-1.5">
            <h2 className="text-base font-semibold text-slate-900">
              {isEn ? (
                <>All-in-One Runner (<span className="font-mono text-sm">Autopilot</span>)</>
              ) : (
                <>اجرای همه‌کاره (<span dir="ltr" className="inline-block font-mono text-sm">Autopilot</span>)</>
              )}
            </h2>
            <p className="max-w-2xl text-xs leading-6 text-slate-600">
              {isEn
                ? 'Choose your folder, enable or disable any command step below, and run the entire pipeline directly inside the app.'
                : 'پوشه را انتخاب کنید، مراحل دلخواه را فعال یا غیرفعال نمایید و همه‌ی کارها را همین‌جا اجرا کنید.'}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 lg:shrink-0 lg:flex-nowrap">
            <button
              type="button"
              disabled={busy || enabledStepsCount === 0}
              onClick={onRunPreview}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-50 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {copy.preview}
            </button>
            <button
              type="button"
              disabled={busy || enabledStepsCount === 0}
              onClick={onRequestRunGo}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-800 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {copy.runAllCta}
            </button>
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
        </div>

        {/* Folder Picker Row */}
        <div className="flex flex-col gap-3 border-t border-slate-100 pt-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={onPickFolder}
              className="inline-flex items-center gap-2 whitespace-nowrap rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-100"
            >
              <FolderOpen className="h-4 w-4 text-blue-700" />
              {copy.pickFolder}
            </button>

            <div className="text-xs text-slate-600">
              {desktopMode && settings.folderPath.trim() ? (
                <span dir="ltr" className="inline-block font-mono text-slate-900">
                  {settings.folderPath.trim()}
                </span>
              ) : pickedFolderName ? (
                <span>
                  {copy.selectedFolder}:{' '}
                  <strong dir="ltr" className="inline-block font-mono text-slate-900">
                    {pickedFolderName}
                  </strong>{' '}
                  <span className="tabular-nums text-slate-500">
                    ({formatNum(pickedFileCount, lang)} {copy.filesWord}
                    {hasWriteAccess ? ` • ${copy.writeAccessOn}` : ''})
                  </span>
                </span>
              ) : (
                copy.noFolderSelected
              )}
            </div>
          </div>

          {desktopMode && (
            <input
              id="autopilot-folder-path"
              type="text"
              dir="ltr"
              spellCheck={false}
              value={settings.folderPath}
              onChange={(e) => onChangeSettings({ ...settings, folderPath: e.target.value })}
              placeholder="D:\Anime"
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-left font-mono text-xs text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100 sm:w-72"
            />
          )}
        </div>
      </section>

      {/* Live Execution Results */}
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
          <pre dir="auto" className="max-h-72 overflow-y-auto overflow-x-hidden whitespace-pre-wrap break-words p-4 font-sans text-xs leading-7 text-slate-200">
            {job.lines.join('\n') || copy.waitingOutput}
          </pre>
        </section>
      )}

      {!desktopMode && localResult && localResult.moduleId === 'autopilot' && (
        <LocalResultConsole
          result={localResult}
          lang={lang}
          running={localRunning}
          onDownloadCsv={onDownloadCsv}
        />
      )}

      {/* Pipeline with Enable/Disable switches + Settings */}
      <div className="grid gap-5 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-5 lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-2">
            <div>
              <h3 className="text-sm font-semibold text-slate-900">
                {isEn ? 'Autopilot Steps' : 'مراحل اجرای خودکار'}
              </h3>
              <p className="text-xs text-slate-500 tabular-nums">
                {isEn
                  ? `${enabledStepsCount} of ${steps.length} steps active`
                  : `${formatNum(enabledStepsCount, lang)} از ${formatNum(steps.length, lang)} مرحله فعال`}
              </p>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => handleSetAllSteps(true)}
                className="rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                {copy.enableAll}
              </button>
              <button
                type="button"
                onClick={() => handleSetAllSteps(false)}
                className="rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                {copy.disableAll}
              </button>
            </div>
          </div>

          <ol className="mt-2 divide-y divide-slate-100">
            {steps.map((step, i) => {
              const switchChecked = Boolean(settings[step.id]);
              return (
                <li
                  key={step.id}
                  className={`flex items-start justify-between gap-3 py-3 transition-colors ${
                    step.enabled ? 'text-slate-900' : 'text-slate-400'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    <span
                      className={`mt-0.5 inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-md font-mono text-xs font-semibold tabular-nums ${
                        step.enabled ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-400'
                      }`}
                    >
                      {i + 1}
                    </span>
                    <div className="space-y-0.5">
                      <div className="flex flex-wrap items-center gap-2 text-sm font-medium">
                        <span className={!switchChecked ? 'line-through' : ''}>{step.title}</span>
                        <span dir="ltr" className="inline-block font-mono text-xs text-slate-400">
                          {step.code}
                        </span>
                      </div>
                      <p className="text-xs leading-5 text-slate-500">{step.detail}</p>
                    </div>
                  </div>
                  <div className="pt-0.5">
                    <ToggleSwitch
                      checked={switchChecked}
                      onChange={() => handleToggleStep(step.id)}
                      showLabel
                      onLabel={copy.active}
                      offLabel={copy.disabled}
                      ariaLabel={`${switchChecked ? copy.disabled : copy.active} ${step.title}`}
                    />
                  </div>
                </li>
              );
            })}
          </ol>
        </section>

        <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 lg:col-span-5">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-900">
              {isEn ? 'Autopilot Settings' : 'تنظیمات همه‌کاره'}
            </h3>
            <button
              type="button"
              onClick={onDownloadAutopilotJson}
              className="inline-flex items-center gap-1 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" />
              {isEn ? 'Export' : 'خروجی'}{' '}
              <span dir="ltr" className="inline-block font-mono">autopilot.json</span>
            </button>
          </div>

          <div className="space-y-1.5">
            <label htmlFor="autopilot-new-in" className="block text-xs font-medium text-slate-700">
              {isEn ? 'Subfolder for new series (optional)' : 'نام زیرپوشه برای سری‌های جدید (اختیاری)'}
            </label>
            <input
              id="autopilot-new-in"
              type="text"
              value={settings.newIn}
              onChange={(e) => onChangeSettings({ ...settings, newIn: e.target.value })}
              placeholder={isEn ? 'e.g. Airing (empty = library root)' : 'مثال: در حال پخش (خالی = ریشه کتابخانه)'}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div className="border-t border-slate-100 pt-3">
            <div className="text-xs font-medium text-slate-500">
              {isEn ? 'Configuration' : 'تنظیمات'}{' '}
              <span dir="ltr" className="inline-block font-mono">autopilot.json</span>
            </div>
            <pre
              dir="ltr"
              className="mt-1.5 rounded-lg border border-slate-200 bg-slate-50 p-3 text-left font-mono text-xs text-slate-800"
            >
              {autopilotJsonPreview}
            </pre>
          </div>
        </section>
      </div>

      {/* Collapsed Advanced / CLI Section */}
      <details className="rounded-xl border border-slate-200 bg-white px-5 py-3.5 text-xs text-slate-600">
        <summary className="flex cursor-pointer list-none items-center justify-between font-medium text-slate-700">
          <span className="inline-flex items-center gap-2">
            <Terminal className="h-4 w-4 text-slate-400" />
            {copy.cliOptionsAutopilot}
          </span>
          <span className="text-[11px] text-slate-400">{copy.show}</span>
        </summary>
        <div className="mt-4 space-y-3 border-t border-slate-100 pt-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div
              role="group"
              aria-label={copy.commandModeAria}
              className="inline-flex rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-medium"
            >
              <button
                type="button"
                onClick={() => setShowGoCmd(false)}
                className={`rounded-md px-3 py-1 transition-colors ${
                  !showGoCmd ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
                }`}
              >
                {copy.preview}
              </button>
              <button
                type="button"
                onClick={() => setShowGoCmd(true)}
                className={`rounded-md px-3 py-1 transition-colors ${
                  showGoCmd ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
                }`}
              >
                {copy.realModeFlag}
              </button>
            </div>
            <div className="flex flex-wrap items-center gap-1.5">
              <button
                type="button"
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
                {copied ? copy.copied : copy.copyCommand}
              </button>
              <button
                type="button"
                onClick={onDownloadPreviewBat}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                <Download className="h-3.5 w-3.5" />
                {isEn ? 'Preview launcher' : 'لانچر پیش‌نمایش'}
              </button>
              <button
                type="button"
                onClick={onDownloadGoBat}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                <Download className="h-3.5 w-3.5" />
                {isEn ? 'Real launcher' : 'لانچر واقعی'}
              </button>
            </div>
          </div>
          <pre
            dir="ltr"
            className="overflow-x-auto rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-left font-mono text-xs text-slate-800"
          >
            {command}
          </pre>
        </div>
      </details>
    </div>
  );
}
