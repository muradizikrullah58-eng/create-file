import { useEffect, useRef } from 'react';
import { Download } from 'lucide-react';
import type { LocalRunResult } from '../utils/localEngine';

export interface LocalResultConsoleProps {
  result: LocalRunResult;
  running?: boolean;
  onDownloadCsv?: (filename: string, content: string) => void;
}

export function LocalResultConsole({
  result,
  running = false,
  onDownloadCsv,
}: LocalResultConsoleProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    containerRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }, [result]);

  const modeLabel =
    result.mode === 'go'
      ? 'واقعی'
      : result.mode === 'undo'
        ? 'بازگردانی'
        : 'پیش‌نمایش';

  return (
    <div ref={containerRef} className="space-y-4">
      {/* Compact Summary Row */}
      {result.summary.length > 0 && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {result.summary.map((item) => (
            <div
              key={item.label}
              className="rounded-lg border border-slate-200 bg-slate-50/70 px-3.5 py-2.5"
            >
              <div className="text-xs text-slate-500">{item.label}</div>
              <div className="mt-1 font-sans text-base font-semibold leading-snug tabular-nums text-slate-900">
                {item.value}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Live Output Console */}
      <section className="overflow-hidden rounded-xl border border-slate-200 bg-slate-950 text-slate-100">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 px-4 py-2.5 text-xs">
          <span className="font-medium">
            خروجی اجرا —{' '}
            <span dir="ltr" className="inline-block font-mono text-slate-300">
              {result.moduleId}
            </span>{' '}
            <span className="text-slate-400">({modeLabel})</span>
          </span>
          <div className="flex items-center gap-2">
            {result.csvExport && onDownloadCsv && (
              <button
                type="button"
                onClick={() => onDownloadCsv(result.csvExport!.filename, result.csvExport!.content)}
                className="inline-flex items-center gap-1 rounded border border-slate-700 bg-slate-900 px-2.5 py-1 text-[11px] font-medium text-slate-200 hover:bg-slate-800"
              >
                <Download className="h-3 w-3" />
                دانلود CSV
              </button>
            )}
            <span className={running ? 'text-amber-400' : 'text-emerald-400'}>
              {running ? 'در حال اجرا...' : 'انجام شد'}
            </span>
          </div>
        </div>
        <pre
          dir="rtl"
          className="max-h-72 overflow-y-auto overflow-x-hidden whitespace-pre-wrap break-words p-4 font-sans text-xs leading-7 text-slate-200"
        >
          {result.lines.join('\n') || 'در انتظار خروجی...'}
        </pre>
      </section>

      {/* Structured Action Table (Before -> After) */}
      {result.items.length > 0 && (
        <section className="overflow-hidden rounded-xl border border-slate-200 bg-white">
          <div className="flex items-center justify-between border-b border-slate-100 px-4 py-2.5 text-xs">
            <span className="font-semibold text-slate-800">جزئیات موارد شناسایی‌شده</span>
            <span className="tabular-nums text-slate-500">
              {result.items.length.toLocaleString('fa-IR')} مورد
            </span>
          </div>
          <div className="max-h-72 overflow-auto">
            <table className="w-full text-right text-xs">
              <thead className="sticky top-0 bg-slate-50 text-slate-500">
                <tr>
                  <th className="px-4 py-2 font-medium">فایل / پوشه</th>
                  <th className="px-4 py-2 font-medium">تغییر / نتیجه</th>
                  <th className="px-4 py-2 font-medium">توضیح</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {result.items.slice(0, 150).map((it, idx) => (
                  <tr key={`${it.kind}-${it.source}-${idx}`} className="hover:bg-slate-50/70">
                    <td className="max-w-[260px] truncate px-4 py-2 font-mono text-slate-800" dir="ltr">
                      {it.source}
                    </td>
                    <td className="max-w-[260px] truncate px-4 py-2 font-mono text-blue-800" dir="ltr">
                      {it.target ?? '—'}
                    </td>
                    <td className="px-4 py-2 text-slate-600">{it.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
