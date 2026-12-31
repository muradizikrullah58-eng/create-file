import { useMemo, useRef, useState, type ChangeEvent } from 'react';
import {
  CheckCircle2,
  Download,
  FileJson,
  FileText,
  ShieldCheck,
  Upload,
} from 'lucide-react';
import {
  buildExportChannelsTxt,
  buildExportConfigJson,
  computeChannelDiff,
  formatChannelDisplay,
  hasPreservedSecretKeys,
  type ChannelItem,
  type OpaqueConfigMeta,
} from '../utils/channels';

export interface ImportExportPanelProps {
  channels: readonly ChannelItem[];
  baseline: readonly ChannelItem[];
  meta: OpaqueConfigMeta;
  onExportJson: (includeDisabledKey: boolean) => void;
  onExportTxt: (activeOnly: boolean) => void;
  onImportFile: (filename: string, content: string) => void;
  importFeedback: { type: 'success' | 'error'; message: string } | null;
}

export function ImportExportPanel({
  channels,
  baseline,
  meta,
  onExportJson,
  onExportTxt,
  onImportFile,
  importFeedback,
}: ImportExportPanelProps) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [includeDisabledKey, setIncludeDisabledKey] = useState(true);
  const [txtActiveOnly, setTxtActiveOnly] = useState(true);

  const diff = useMemo(
    () => computeChannelDiff(baseline, channels),
    [baseline, channels]
  );

  // NEVER expose api_id / api_hash / proxy values in the on-screen preview.
  const safePreviewJson = useMemo(
    () =>
      buildExportConfigJson(channels, meta, {
        includeDisabledKey,
        redactForPreview: true,
      }),
    [channels, meta, includeDisabledKey]
  );

  const txtPreview = useMemo(
    () => buildExportChannelsTxt(channels, txtActiveOnly),
    [channels, txtActiveOnly]
  );

  const hasAuth = hasPreservedSecretKeys(meta);
  const activeCount = channels.filter((c) => c.enabled).length;
  const disabledCount = channels.length - activeCount;

  const handleFilePick = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const content = typeof reader.result === 'string' ? reader.result : '';
      onImportFile(file.name, content);
    };
    reader.readAsText(file, 'utf-8');
  };

  return (
    <div className="space-y-6">
      {/* Import/Export Actions */}
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
          <div className="space-y-1.5">
            <h2 className="text-base font-semibold text-slate-900">
              ورود و خروجی تنظیمات{' '}
              <span dir="ltr" className="inline-block font-mono text-sm">
                telegram_config.json
              </span>
            </h2>
            <p className="max-w-xl text-xs leading-6 text-slate-600">
              خروجی JSON دقیقاً با ساختار{' '}
              <span dir="ltr" className="inline-block font-mono">
                anime_all.py
              </span>{' '}
              سازگار است و فقط کانال‌های فعال در کلید{' '}
              <span dir="ltr" className="inline-block font-mono">
                channels
              </span>{' '}
              قرار می‌گیرند.
            </p>
            <p className="inline-flex items-start gap-1.5 text-xs leading-5 text-emerald-700">
              <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0" />
              <span>
                {hasAuth
                  ? 'فیلدهای احراز هویت فایل ورودی شما به‌صورت مخفی در خروجی حفظ می‌شوند و هرگز نمایش داده نمی‌شوند.'
                  : 'مقادیر احراز هویت تلگرام هرگز در این برنامه پرسیده یا نمایش داده نمی‌شوند؛ اگر فایل قبلی را وارد کنید، در خروجی حفظ می‌شوند.'}
              </span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 xl:shrink-0 xl:flex-nowrap">
            <input
              ref={fileRef}
              type="file"
              accept=".json,.txt,application/json,text/plain"
              onChange={handleFilePick}
              className="sr-only"
            />
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              <Upload className="h-4 w-4" />
              ورود از فایل
            </button>
            <button
              type="button"
              onClick={() => onExportTxt(txtActiveOnly)}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              <FileText className="h-4 w-4" />
              خروجی channels.txt
            </button>
            <button
              type="button"
              onClick={() => onExportJson(includeDisabledKey)}
              className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-3.5 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-800"
            >
              <Download className="h-4 w-4" />
              خروجی گرفتن JSON
            </button>
          </div>
        </div>

        {importFeedback && (
          <div
            role="status"
            className={`mt-4 rounded-lg border px-3.5 py-2.5 text-xs ${
              importFeedback.type === 'success'
                ? 'border-emerald-200 bg-emerald-50 text-emerald-800'
                : 'border-red-200 bg-red-50 text-red-800'
            }`}
          >
            {importFeedback.message}
          </div>
        )}
      </section>

      {/* Diff preview */}
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-sm font-semibold text-slate-900">
            پیش‌نمایش تغییرات نسبت به آخرین مبنا
          </h3>
          {!diff.hasChanges ? (
            <span className="inline-flex items-center gap-1 text-xs text-emerald-700">
              <CheckCircle2 className="h-3.5 w-3.5" />
              بدون تغییر ذخیره‌نشده
            </span>
          ) : (
            <span className="text-xs font-medium text-amber-700">
              تغییرات آماده خروجی‌گیری است
            </span>
          )}
        </div>

        {!diff.hasChanges ? (
          <p className="mt-2 text-xs text-slate-500">
            لیست فعلی ({activeCount} کانال فعال، {disabledCount} غیرفعال) با آخرین وضعیت واردشده یا خروجی‌گرفته‌شده یکسان است.
          </p>
        ) : (
          <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <DiffColumn title="افزوده‌شده" items={diff.added} tone="green" />
            <DiffColumn title="حذف‌شده" items={diff.removed} tone="red" />
            <DiffColumn title="فعال‌شده" items={diff.enabled} tone="blue" />
            <DiffColumn title="غیرفعال‌شده" items={diff.disabled} tone="amber" />
          </div>
        )}
        {diff.reordered && (
          <p className="mt-3 text-xs text-slate-600">
            ترتیب جستجوی کانال‌های فعال نیز تغییر کرده است.
          </p>
        )}
      </section>

      {/* Side-by-side safe previews */}
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-slate-50 px-4 py-2.5">
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700">
              <FileJson className="h-4 w-4 text-slate-500" />
              پیش‌نمایش بخش کانال‌ها در JSON
            </span>
            <label className="inline-flex cursor-pointer items-center gap-1.5 text-xs text-slate-600">
              <input
                type="checkbox"
                checked={includeDisabledKey}
                onChange={(e) => setIncludeDisabledKey(e.target.checked)}
                className="rounded border-slate-300 text-blue-700 focus:ring-blue-600"
              />
              ذخیره غیرفعال‌ها در <span dir="ltr" className="font-mono">disabled_channels</span>
            </label>
          </div>
          <pre
            dir="ltr"
            className="max-h-72 overflow-auto p-4 text-left font-mono text-xs leading-6 text-slate-800"
          >
            {safePreviewJson}
          </pre>
        </section>

        <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-slate-50 px-4 py-2.5">
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700">
              <FileText className="h-4 w-4 text-slate-500" />
              پیش‌نمایش <span dir="ltr" className="font-mono">channels.txt</span>
            </span>
            <label className="inline-flex cursor-pointer items-center gap-1.5 text-xs text-slate-600">
              <input
                type="checkbox"
                checked={txtActiveOnly}
                onChange={(e) => setTxtActiveOnly(e.target.checked)}
                className="rounded border-slate-300 text-blue-700 focus:ring-blue-600"
              />
              فقط کانال‌های فعال
            </label>
          </div>
          <pre
            dir="ltr"
            className="max-h-72 overflow-auto p-4 text-left font-mono text-xs leading-6 text-slate-800"
          >
            {txtPreview || '# لیستی برای نمایش وجود ندارد'}
          </pre>
        </section>
      </div>
    </div>
  );
}

function DiffColumn({
  title,
  items,
  tone,
}: {
  title: string;
  items: readonly string[];
  tone: 'green' | 'red' | 'blue' | 'amber';
}) {
  const headingColor = {
    green: 'text-emerald-700',
    red: 'text-red-700',
    blue: 'text-blue-700',
    amber: 'text-amber-700',
  }[tone];

  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50/60 p-3">
      <div className={`text-xs font-semibold tabular-nums ${headingColor}`}>
        {title} ({items.length})
      </div>
      {items.length === 0 ? (
        <p className="mt-1.5 text-xs text-slate-400">—</p>
      ) : (
        <ul className="mt-1.5 space-y-0.5 text-right font-mono text-xs text-slate-700">
          {items.map((id) => (
            <li key={id} className="truncate">
              <span dir="ltr" className="inline-block">
                {formatChannelDisplay(id)}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
