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
} from '../utils/autopilot';
import type { ChannelItem } from '../utils/channels';
import type { DesktopJobState } from '../utils/desktopApi';
import type { LocalRunResult } from '../utils/localEngine';
import { LocalResultConsole } from './LocalResultConsole';

export interface AutopilotPanelProps {
  settings: AutopilotSettings;
  channels: readonly ChannelItem[];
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
  const [copied, setCopied] = useState(false);
  const [showGoCmd, setShowGoCmd] = useState(false);

  const activeChannelCount = useMemo(
    () => channels.filter((c) => c.enabled).length,
    [channels]
  );

  const steps = useMemo(
    () => buildAutopilotSteps(settings, activeChannelCount),
    [settings, activeChannelCount]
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
              اجرای همه‌کاره (<span dir="ltr" className="inline-block font-mono text-sm">Autopilot</span>)
            </h2>
            <p className="max-w-2xl text-xs leading-6 text-slate-600">
              پوشه را انتخاب کنید و همه‌ی مراحل انتقال، اصلاح نام، ادغام تکراری‌ها، بررسی کاور و آیکون،
              قسمت‌های جاافتاده و پاک‌سازی را همین‌جا اجرا کنید.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 lg:shrink-0 lg:flex-nowrap">
            <button
              type="button"
              disabled={busy}
              onClick={onRunPreview}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-50 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              پیش‌نمایش
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={onRequestRunGo}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-800 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              اجرای همه‌کاره
            </button>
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
              انتخاب پوشه
            </button>

            <div className="text-xs text-slate-600">
              {desktopMode && settings.folderPath.trim() ? (
                <span dir="ltr" className="inline-block font-mono text-slate-900">
                  {settings.folderPath.trim()}
                </span>
              ) : pickedFolderName ? (
                <span>
                  پوشه‌ی انتخاب‌شده:{' '}
                  <strong dir="ltr" className="inline-block font-mono text-slate-900">
                    {pickedFolderName}
                  </strong>{' '}
                  <span className="tabular-nums text-slate-500">
                    ({pickedFileCount.toLocaleString('fa-IR')} فایل
                    {hasWriteAccess ? ' • دسترسی تغییر فعال' : ''})
                  </span>
                </span>
              ) : (
                'هنوز پوشه‌ای انتخاب نشده است.'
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

      {/* Live Execution Results (Desktop or Real In-App Local Engine) */}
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
          <pre dir="auto" className="max-h-72 overflow-y-auto overflow-x-hidden whitespace-pre-wrap break-words p-4 font-sans text-xs leading-7 text-slate-200">
            {job.lines.join('\n') || 'در انتظار خروجی...'}
          </pre>
        </section>
      )}

      {!desktopMode && localResult && localResult.moduleId === 'autopilot' && (
        <LocalResultConsole
          result={localResult}
          running={localRunning}
          onDownloadCsv={onDownloadCsv}
        />
      )}

      {/* Pipeline + Settings */}
      <div className="grid gap-5 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-5 lg:col-span-7">
          <h3 className="text-sm font-semibold text-slate-900">مراحل اجرای خودکار</h3>
          <ol className="mt-3 divide-y divide-slate-100">
            {steps.map((step, i) => (
              <li
                key={step.id}
                className={`flex items-start justify-between gap-3 py-3 ${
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
                      <span>{step.title}</span>
                      <span dir="ltr" className="inline-block font-mono text-xs text-slate-400">
                        {step.code}
                      </span>
                    </div>
                    <p className="text-xs leading-5 text-slate-500">{step.detail}</p>
                  </div>
                </div>
                <span
                  className={`shrink-0 text-xs font-medium ${
                    step.enabled ? 'text-emerald-700' : 'text-slate-400'
                  }`}
                >
                  {step.enabled ? 'فعال' : 'رد می‌شود'}
                </span>
              </li>
            ))}
          </ol>
        </section>

        <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 lg:col-span-5">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-900">تنظیمات همه‌کاره</h3>
            <button
              type="button"
              onClick={onDownloadAutopilotJson}
              className="inline-flex items-center gap-1 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" />
              خروجی <span dir="ltr" className="inline-block font-mono">autopilot.json</span>
            </button>
          </div>

          <div className="space-y-1.5">
            <label htmlFor="autopilot-new-in" className="block text-xs font-medium text-slate-700">
              نام زیرپوشه برای سری‌های جدید (اختیاری)
            </label>
            <input
              id="autopilot-new-in"
              type="text"
              value={settings.newIn}
              onChange={(e) => onChangeSettings({ ...settings, newIn: e.target.value })}
              placeholder="مثال: در حال پخش (خالی = ریشه کتابخانه)"
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div className="space-y-2.5 pt-1">
            <ToggleOption
              label="ادغام پوشه‌های تکراری (DUPES)"
              description="پوشه‌های مربوط به یک اثر را با هم ادغام می‌کند."
              checked={settings.dupes}
              onChange={(dupes) => onChangeSettings({ ...settings, dupes })}
            />
            <ToggleOption
              label="جستجو و ارسال قسمت‌های جاافتاده (FETCH)"
              description={`از ${activeChannelCount} کانال فعال تلگرام به Saved Messages ارسال می‌شود.`}
              checked={settings.fetch}
              onChange={(fetch) => onChangeSettings({ ...settings, fetch })}
            />
            <ToggleOption
              label="استانداردسازی نام قسمت‌ها قبل از اجرا"
              description="پیش از مرتب‌سازی، فایل‌های ویدیویی غیراستاندارد بررسی و نام‌گذاری می‌شوند."
              checked={settings.includeRename}
              onChange={(includeRename) => onChangeSettings({ ...settings, includeRename })}
            />
          </div>

          <div className="border-t border-slate-100 pt-3">
            <div className="text-xs font-medium text-slate-500">
              تنظیمات <span dir="ltr" className="inline-block font-mono">autopilot.json</span>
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

      {/* Collapsed Advanced / CLI Section (never shoved in user's face) */}
      <details className="rounded-xl border border-slate-200 bg-white px-5 py-3.5 text-xs text-slate-600">
        <summary className="flex cursor-pointer list-none items-center justify-between font-medium text-slate-700">
          <span className="inline-flex items-center gap-2">
            <Terminal className="h-4 w-4 text-slate-400" />
            گزینه‌های خط فرمان و دانلود فایل کمکی (اختیاری)
          </span>
          <span className="text-[11px] text-slate-400">نمایش</span>
        </summary>
        <div className="mt-4 space-y-3 border-t border-slate-100 pt-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div
              role="group"
              aria-label="حالت دستور"
              className="inline-flex rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-medium"
            >
              <button
                type="button"
                onClick={() => setShowGoCmd(false)}
                className={`rounded-md px-3 py-1 transition-colors ${
                  !showGoCmd ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
                }`}
              >
                پیش‌نمایش
              </button>
              <button
                type="button"
                onClick={() => setShowGoCmd(true)}
                className={`rounded-md px-3 py-1 transition-colors ${
                  showGoCmd ? 'bg-white text-slate-900 shadow-xs' : 'text-slate-600'
                }`}
              >
                واقعی (--go)
              </button>
            </div>
            <div className="flex flex-wrap items-center gap-1.5">
              <button
                type="button"
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
                {copied ? 'کپی شد' : 'کپی دستور'}
              </button>
              <button
                type="button"
                onClick={onDownloadPreviewBat}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                <Download className="h-3.5 w-3.5" />
                لانچر پیش‌نمایش
              </button>
              <button
                type="button"
                onClick={onDownloadGoBat}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                <Download className="h-3.5 w-3.5" />
                لانچر واقعی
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

function ToggleOption({
  label,
  description,
  checked,
  onChange,
}: {
  label: string;
  description: string;
  checked: boolean;
  onChange: (value: boolean) => void;
}) {
  return (
    <label className="flex cursor-pointer items-start justify-between gap-3 rounded-lg border border-slate-200 p-3 transition-colors hover:bg-slate-50/70">
      <div className="space-y-0.5">
        <div className="text-xs font-medium text-slate-900">{label}</div>
        <div className="text-xs leading-5 text-slate-500">{description}</div>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={`relative mt-0.5 inline-flex h-5 w-9 shrink-0 rounded-full transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 ${
          checked ? 'bg-emerald-600' : 'bg-slate-300'
        }`}
      >
        <span
          className={`pointer-events-none absolute top-0.5 h-4 w-4 rounded-full bg-white shadow-xs transition-all ${
            checked ? 'left-0.5' : 'left-4.5'
          }`}
        />
      </button>
    </label>
  );
}
