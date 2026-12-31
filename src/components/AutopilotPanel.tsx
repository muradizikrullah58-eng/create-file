import { useMemo, useRef, useState, type ChangeEvent, type InputHTMLAttributes } from 'react';
import {
  Check,
  CheckCircle2,
  Copy,
  Download,
  FolderOpen,
  Play,
  ShieldAlert,
  Terminal,
} from 'lucide-react';
import {
  buildAutopilotCommand,
  buildAutopilotJson,
  buildAutopilotSteps,
  scanFolderEntries,
  type AutopilotSettings,
  type FolderScanReport,
} from '../utils/autopilot';
import type { ChannelItem } from '../utils/channels';

type DirectoryInputProps = InputHTMLAttributes<HTMLInputElement> & {
  webkitdirectory?: string;
  directory?: string;
};

export interface AutopilotPanelProps {
  settings: AutopilotSettings;
  channels: readonly ChannelItem[];
  onChangeSettings: (next: AutopilotSettings) => void;
  onDownloadPreviewBat: () => void;
  onRequestRunGo: () => void;
  onDownloadAutopilotJson: () => void;
}

export function AutopilotPanel({
  settings,
  channels,
  onChangeSettings,
  onDownloadPreviewBat,
  onRequestRunGo,
  onDownloadAutopilotJson,
}: AutopilotPanelProps) {
  const dirInputRef = useRef<HTMLInputElement>(null);
  const [scanReport, setScanReport] = useState<FolderScanReport | null>(null);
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

  const handleFolderSelect = (e: ChangeEvent<HTMLInputElement>) => {
    const fileList = e.target.files;
    e.target.value = '';
    if (!fileList || fileList.length === 0) return;

    const entries = Array.from(fileList).map((file) => ({
      relativePath:
        (file as File & { webkitRelativePath?: string }).webkitRelativePath || file.name,
      size: file.size,
    }));
    const report = scanFolderEntries(
      entries,
      channels.map((c) => c.id)
    );
    setScanReport(report);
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

  const directoryProps: DirectoryInputProps = {
    type: 'file',
    multiple: true,
    webkitdirectory: '',
    directory: '',
    onChange: handleFolderSelect,
  };

  return (
    <div className="space-y-5">
      {/* Main One-Click Card */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 space-y-5">
        <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
          <div className="space-y-1.5">
            <h2 className="text-base font-semibold text-slate-900">
              اجرای همه‌کاره با یک کلیک (<span dir="ltr" className="inline-block font-mono text-sm">Autopilot</span>)
            </h2>
            <p className="max-w-2xl text-xs leading-6 text-slate-600">
              همه‌ی مراحل <span dir="ltr" className="inline-block font-mono">anime_all.py</span> را
              پشت سر هم روی پوشه‌ی انتخابی اجرا می‌کند: انتقال فایل‌ها، اصلاح نام پوشه‌ها، ادغام
              تکراری‌ها، دریافت کاور و آیکون، فهرست قسمت‌های جاافتاده و دریافت از کانال‌های فعال تلگرام.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 lg:shrink-0 lg:flex-nowrap">
            <button
              type="button"
              onClick={onDownloadPreviewBat}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-50"
            >
              <Download className="h-4 w-4" />
              پیش‌نمایش یک‌کلیک
            </button>
            <button
              type="button"
              onClick={onRequestRunGo}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-4 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-800"
            >
              <Play className="h-4 w-4" />
              اجرای همه‌کاره واقعی
            </button>
          </div>
        </div>

        {/* Folder Picker + Windows Path */}
        <div className="grid gap-4 border-t border-slate-100 pt-4 md:grid-cols-12">
          <div className="space-y-2 md:col-span-5">
            <span className="block text-sm font-medium text-slate-700">
              ۱. انتخاب پوشه برای بررسی و پیش‌نمایش
            </span>
            <input ref={dirInputRef} {...directoryProps} className="sr-only" />
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => dirInputRef.current?.click()}
                className="inline-flex items-center gap-2 whitespace-nowrap rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-sm font-medium text-slate-800 transition-colors hover:bg-slate-100"
              >
                <FolderOpen className="h-4 w-4 text-blue-700" />
                انتخاب پوشه
              </button>
              {scanReport && (
                <span className="truncate text-xs text-slate-600">
                  پوشه انتخاب‌شده:{' '}
                  <strong dir="ltr" className="inline-block font-mono text-slate-900">
                    {scanReport.rootName || 'انتخاب شده'}
                  </strong>
                </span>
              )}
            </div>
            <p className="text-xs leading-5 text-slate-500">
              بررسی مرورگر کاملاً فقط‌خواندنی است و هیچ فایلی روی سیستم تغییر نمی‌کند.
            </p>
          </div>

          <div className="space-y-2 md:col-span-7">
            <label
              htmlFor="autopilot-folder-path"
              className="block text-sm font-medium text-slate-700"
            >
              ۲. مسیر کامل پوشه در ویندوز (اختیاری)
            </label>
            <input
              id="autopilot-folder-path"
              type="text"
              dir="ltr"
              spellCheck={false}
              value={settings.folderPath}
              onChange={(e) =>
                onChangeSettings({ ...settings, folderPath: e.target.value })
              }
              placeholder="D:\Anime"
              className="w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-left font-mono text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
            <p className="text-xs leading-5 text-slate-500">
              مرورگر به‌دلیل امنیت، درایو و مسیر کامل را فاش نمی‌کند. اگر خالی باشد، فایل یک‌کلیک روی همان پوشه‌ای که{' '}
              <span dir="ltr" className="inline-block font-mono">
                anime_all.py
              </span>{' '}
              قرار دارد اجرا می‌شود.
            </p>
          </div>
        </div>

        <div className="flex flex-col gap-2.5 rounded-lg border border-amber-200 bg-amber-50/70 px-3.5 py-2.5 text-xs leading-6 text-amber-900 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-2">
            <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
            <span>
              فایل{' '}
              <span dir="ltr" className="inline-block font-mono">
                .bat
              </span>{' '}
              به‌طور خودکار کنار خود، پوشه‌ی نصب{' '}
              <span dir="ltr" className="inline-block font-mono">
                anime_all-CLI.exe
              </span>
              ، <span dir="ltr" className="inline-block font-mono">Downloads</span> و{' '}
              <span dir="ltr" className="inline-block font-mono">Desktop</span> دنبال{' '}
              <span dir="ltr" className="inline-block font-mono">
                anime_all.py
              </span>{' '}
              می‌گردد؛ اگر هنوز فایل اسکریپت را ندارید، از دکمه‌ی روبه‌رو دانلود کنید و کنار فایل{' '}
              <span dir="ltr" className="inline-block font-mono">.bat</span> قرار دهید.
            </span>
          </div>
          <div className="flex shrink-0 flex-wrap items-center gap-1.5">
            <a
              href="/assets/aistudio/anime_all_4cd1b0bc.py"
              download="anime_all.py"
              className="inline-flex items-center gap-1 whitespace-nowrap rounded-md border border-amber-300 bg-white px-2.5 py-1.5 text-xs font-medium text-amber-950 transition-colors hover:bg-amber-100/60"
            >
              <Download className="h-3.5 w-3.5" />
              دانلود <span dir="ltr" className="inline-block font-mono">anime_all.py</span>
            </a>
            {settings.includeRename && (
              <a
                href="/assets/aistudio/rename_episodes_45d13645.py"
                download="rename_episodes.py"
                className="inline-flex items-center gap-1 whitespace-nowrap rounded-md border border-amber-300 bg-white px-2.5 py-1.5 text-xs font-medium text-amber-950 transition-colors hover:bg-amber-100/60"
              >
                <Download className="h-3.5 w-3.5" />
                دانلود <span dir="ltr" className="inline-block font-mono">rename_episodes.py</span>
              </a>
            )}
          </div>
        </div>
      </section>

      {/* Real Browser Folder Scan Report */}
      {scanReport && (
        <section className="rounded-xl border border-slate-200 bg-white p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-900">
              نتیجه بررسی پوشه{' '}
              <span dir="ltr" className="inline-block font-mono">
                {scanReport.rootName || ''}
              </span>
            </h3>
            <span className="text-xs text-slate-500 tabular-nums">
              مجموع فایل‌های اسکن‌شده: {scanReport.totalFiles}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <StatCell
              label="ویدیو / کتاب و مانهوا"
              value={`${scanReport.videoCount} / ${scanReport.bookCount}`}
              hint={
                scanReport.needsRenameCount > 0
                  ? `${scanReport.needsRenameCount} ویدیو غیراستاندارد`
                  : 'همه ویدیوها استاندارد'
              }
            />
            <StatCell
              label="فایل رهاشده در ریشه"
              value={String(scanReport.rootMediaFiles.length)}
              hint="آماده انتقال در مرحله AUTO"
            />
            <StatCell
              label="پوشه بدون کاور / آیکون"
              value={`${scanReport.foldersMissingCover.length} / ${scanReport.foldersMissingIcon.length}`}
              hint={`از ${scanReport.seriesFolders.length} پوشه سری`}
            />
            <StatCell
              label="فایل نیمه‌کاره"
              value={String(scanReport.incompleteCount)}
              hint="در اجرا نادیده گرفته می‌شوند"
            />
          </div>

          {(scanReport.sampleLooseFiles.length > 0 || scanReport.detectedHandles.length > 0) && (
            <div className="grid gap-4 border-t border-slate-100 pt-3 md:grid-cols-2">
              {scanReport.sampleLooseFiles.length > 0 && (
                <div>
                  <div className="text-xs font-medium text-slate-700">
                    نمونه فایل‌های آماده انتقال ({scanReport.rootMediaFiles.length})
                  </div>
                  <ul className="mt-1.5 space-y-1 font-mono text-xs text-slate-600">
                    {scanReport.sampleLooseFiles.map((f) => (
                      <li key={f} className="truncate">
                        <span dir="ltr" className="inline-block">
                          {f}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {scanReport.detectedHandles.length > 0 && (
                <div>
                  <div className="text-xs font-medium text-slate-700">
                    کانال‌های شناسایی‌شده از نام فایل‌ها
                  </div>
                  <p className="mt-1.5 font-mono text-xs leading-6 text-slate-700">
                    <span dir="ltr" className="inline-block">
                      {scanReport.detectedHandles.map((h) => `@${h}`).join('  ·  ')}
                    </span>
                  </p>
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* Pipeline + Settings */}
      <div className="grid gap-5 lg:grid-cols-12">
        <section className="rounded-xl border border-slate-200 bg-white p-5 lg:col-span-7">
          <h3 className="text-sm font-semibold text-slate-900">
            مراحل اجرای خودکار (مطابق <span dir="ltr" className="inline-block font-mono">anime_all.py</span>)
          </h3>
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
                      step.enabled
                        ? 'bg-slate-900 text-white'
                        : 'bg-slate-100 text-slate-400'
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

        <section className="rounded-xl border border-slate-200 bg-white p-5 space-y-4 lg:col-span-5">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-sm font-semibold text-slate-900">تنظیمات همه‌کاره</h3>
            <button
              type="button"
              onClick={onDownloadAutopilotJson}
              className="inline-flex items-center gap-1 rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              <Download className="h-3.5 w-3.5" />
              خروجی autopilot.json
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
              label="اجرای rename_episodes.py قبل از autopilot"
              description="فقط در فایل .bat: ابتدا نام قسمت‌ها استانداردسازی می‌شود."
              checked={settings.includeRename}
              onChange={(includeRename) =>
                onChangeSettings({ ...settings, includeRename })
              }
            />
          </div>

          <div className="border-t border-slate-100 pt-3">
            <div className="text-xs font-medium text-slate-500">
              پیش‌نمایش{' '}
              <span dir="ltr" className="inline-block font-mono">
                autopilot.json
              </span>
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

      {/* Exact CMD command */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <Terminal className="h-4 w-4 text-slate-500" />
            دستور مستقیم خط فرمان
          </h3>
          <div className="flex items-center gap-2">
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
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-emerald-600" /> : <Copy className="h-3.5 w-3.5" />}
              {copied ? 'کپی شد' : 'کپی دستور'}
            </button>
          </div>
        </div>
        <pre
          dir="ltr"
          className="overflow-x-auto rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-left font-mono text-xs text-slate-800"
        >
          {command}
        </pre>
        <p className="flex items-center gap-1.5 text-xs text-slate-500">
          <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-emerald-600" />
          ابتدا فایل <span dir="ltr" className="inline-block font-mono">anime_all.py</span> به‌روزشده را از تب «راهنمای پایتون» کنار فایل{' '}
          <span dir="ltr" className="inline-block font-mono">.bat</span> قرار دهید.
        </p>
      </section>
    </div>
  );
}

function StatCell({ label, value, hint }: { label: string; value: string; hint: string }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50/60 p-3">
      <div className="text-xs text-slate-500">{label}</div>
      <div className="mt-1 font-mono text-lg font-semibold tabular-nums text-slate-900">
        {value}
      </div>
      <div className="mt-0.5 text-xs text-slate-500">{hint}</div>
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
