import { useEffect, useMemo, useRef, useState, type ChangeEvent } from 'react';
import { Upload, X, CheckCircle2, AlertTriangle, Ban, Copy } from 'lucide-react';
import {
  formatChannelDisplay,
  parseBulkChannels,
  type BulkEntry,
} from '../utils/channels';
import type { Lang } from '../utils/i18n';

export interface BulkAddModalProps {
  open: boolean;
  existingIds: readonly string[];
  lang?: Lang;
  onClose: () => void;
  onApply: (entries: BulkEntry[]) => void;
}

export function BulkAddModal({ open, existingIds, lang = 'fa', onClose, onApply }: BulkAddModalProps) {
  const isEn = lang === 'en';
  const dialogRef = useRef<HTMLDialogElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const [text, setText] = useState('');
  const [fileError, setFileError] = useState<string | null>(null);
  const [loadedFileName, setLoadedFileName] = useState<string | null>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  const report = useMemo(
    () => (text.trim() ? parseBulkChannels(text, existingIds) : null),
    [text, existingIds]
  );

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    if (file.size > 1024 * 1024) {
      setFileError(isEn ? 'File size must not exceed 1 MB.' : 'حجم فایل نباید بیشتر از ۱ مگابایت باشد.');
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      const content = typeof reader.result === 'string' ? reader.result : '';
      setText(content);
      setLoadedFileName(file.name);
      setFileError(null);
    };
    reader.onerror = () => {
      setFileError(isEn ? 'Failed to read the file.' : 'خواندن فایل با خطا مواجه شد.');
    };
    reader.readAsText(file, 'utf-8');
  };

  const handleClose = () => {
    setText('');
    setFileError(null);
    setLoadedFileName(null);
    onClose();
  };

  const handleConfirm = () => {
    if (!report || report.valid.length === 0) return;
    onApply(report.valid);
    handleClose();
  };

  return (
    <dialog
      ref={dialogRef}
      onCancel={(e) => {
        e.preventDefault();
        handleClose();
      }}
      onClick={(e) => {
        if (e.target === dialogRef.current) handleClose();
      }}
      className="m-auto w-[min(94vw,680px)] rounded-xl border border-slate-200 bg-white p-0 text-slate-900 shadow-lg"
    >
      <div className="flex items-start justify-between gap-4 border-b border-slate-100 px-5 py-4">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            {isEn ? 'Bulk Add Channels' : 'افزودن گروهی کانال‌ها'}
          </h2>
          <p className="mt-0.5 text-xs text-slate-500">
            {isEn ? (
              <>
                One <span className="font-mono">t.me</span> link, <span className="font-mono">@username</span>, or numeric ID per line. Lines starting with <span className="font-mono">#</span> are ignored.
              </>
            ) : (
              <>
                هر خط یک لینک <span dir="ltr" className="font-mono">t.me</span>، نام کاربری با{' '}
                <span dir="ltr" className="font-mono">@</span> یا شناسه عددی. خطوط با{' '}
                <span dir="ltr" className="font-mono">#</span> به‌عنوان یادداشت نادیده گرفته می‌شوند.
              </>
            )}
          </p>
        </div>
        <button
          type="button"
          onClick={handleClose}
          aria-label={isEn ? 'Close' : 'بستن'}
          className="rounded-md p-1 text-slate-400 transition-colors hover:bg-slate-100 hover:text-slate-700"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <div className="space-y-4 px-5 py-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <label htmlFor="bulk-textarea" className="text-sm font-medium text-slate-700">
            {isEn ? 'Channel list' : 'متن یا لیست کانال‌ها'}
          </label>
          <div className="flex items-center gap-2">
            {loadedFileName && (
              <span dir="ltr" className="font-mono text-xs text-slate-500">
                {loadedFileName}
              </span>
            )}
            <input
              ref={fileRef}
              type="file"
              accept=".txt,text/plain"
              onChange={handleFileChange}
              className="sr-only"
            />
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
            >
              <Upload className="h-3.5 w-3.5" />
              {isEn ? 'Load txt file' : 'بارگذاری فایل txt'}
            </button>
          </div>
        </div>

        <textarea
          id="bulk-textarea"
          dir="ltr"
          rows={6}
          spellCheck={false}
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            if (loadedFileName) setLoadedFileName(null);
          }}
          placeholder={
            isEn
              ? '# Sample channels.txt\n@AnimotionArt\nhttps://t.me/NewChannel_1\nt.me/s/AnotherChannel\n-1001234567890'
              : '# نمونه فرمت channels.txt\n@AnimotionArt\nhttps://t.me/NewChannel_1\nt.me/s/AnotherChannel\n-1001234567890'
          }
          className="w-full rounded-lg border border-slate-300 bg-slate-50/40 p-3 text-left font-mono text-xs leading-6 text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-100"
        />

        {fileError && (
          <p role="alert" className="text-xs text-red-700">
            {fileError}
          </p>
        )}

        {report && (
          <div className="space-y-3 rounded-lg border border-slate-200 bg-slate-50/70 p-3.5">
            <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5 text-xs font-medium tabular-nums">
              <span className="inline-flex items-center gap-1.5 text-emerald-700">
                <CheckCircle2 className="h-3.5 w-3.5" />
                {isEn ? `Valid: ${report.valid.length}` : `معتبر و آماده افزودن: ${report.valid.length}`}
              </span>
              <span className="inline-flex items-center gap-1.5 text-slate-600">
                <Copy className="h-3.5 w-3.5" />
                {isEn ? `Duplicates: ${report.duplicates.length}` : `تکراری: ${report.duplicates.length}`}
              </span>
              <span className="inline-flex items-center gap-1.5 text-amber-700">
                <Ban className="h-3.5 w-3.5" />
                {isEn ? `Bots skipped: ${report.bots.length}` : `ربات (ردشده): ${report.bots.length}`}
              </span>
              <span className="inline-flex items-center gap-1.5 text-red-700">
                <AlertTriangle className="h-3.5 w-3.5" />
                {isEn ? `Invalid: ${report.invalid.length}` : `نامعتبر: ${report.invalid.length}`}
              </span>
            </div>

            {(report.valid.length > 0 ||
              report.duplicates.length > 0 ||
              report.bots.length > 0 ||
              report.invalid.length > 0) && (
              <div className="max-h-44 overflow-y-auto rounded-md border border-slate-200 bg-white">
                <table className={`w-full text-xs ${isEn ? 'text-left' : 'text-right'}`}>
                  <thead className="sticky top-0 border-b border-slate-200 bg-slate-50 text-slate-600">
                    <tr>
                      <th className="px-3 py-1.5 font-medium">{isEn ? 'Value' : 'مقدار'}</th>
                      <th className="px-3 py-1.5 font-medium">{isEn ? 'Status' : 'نتیجه بررسی'}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {report.valid.map((item, i) => (
                      <tr key={`v-${i}`}>
                        <td className="px-3 py-1.5 font-mono text-slate-900">
                          <span dir="ltr" className="inline-block">{formatChannelDisplay(item.normalized)}</span>
                        </td>
                        <td className="px-3 py-1.5 text-emerald-700">
                          {isEn ? 'Valid — will be added' : 'معتبر — افزوده می‌شود'}
                        </td>
                      </tr>
                    ))}
                    {report.duplicates.map((item, i) => (
                      <tr key={`d-${i}`}>
                        <td className="px-3 py-1.5 font-mono text-slate-500">
                          <span dir="ltr" className="inline-block">{formatChannelDisplay(item.normalized)}</span>
                        </td>
                        <td className="px-3 py-1.5 text-slate-500">
                          {isEn ? 'Duplicate entry' : item.reason}
                        </td>
                      </tr>
                    ))}
                    {report.bots.map((item, i) => (
                      <tr key={`b-${i}`}>
                        <td className="px-3 py-1.5 font-mono text-amber-800">
                          <span dir="ltr" className="inline-block">{formatChannelDisplay(item.normalized)}</span>
                        </td>
                        <td className="px-3 py-1.5 text-amber-700">
                          {isEn ? 'Telegram bot (blocked)' : item.reason}
                        </td>
                      </tr>
                    ))}
                    {report.invalid.map((item, i) => (
                      <tr key={`inv-${i}`}>
                        <td className="px-3 py-1.5 font-mono text-red-700">
                          <span dir="ltr" className="inline-block">{item.raw}</span>
                        </td>
                        <td className="px-3 py-1.5 text-red-700">
                          {isEn ? 'Invalid format' : item.reason}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="flex items-center justify-between gap-2 border-t border-slate-100 bg-slate-50/70 px-5 py-3">
        <span className="text-xs text-slate-500">
          {isEn ? 'No changes are applied until you confirm.' : 'پیش از تأیید، هیچ تغییری در لیست اعمال نمی‌شود.'}
        </span>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleClose}
            className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-50"
          >
            {isEn ? 'Cancel' : 'انصراف'}
          </button>
          <button
            type="button"
            onClick={handleConfirm}
            disabled={!report || report.valid.length === 0}
            className="rounded-lg bg-blue-700 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-800 disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {report && report.valid.length > 0
              ? isEn
                ? `Add (${report.valid.length})`
                : `تأیید و افزودن (${report.valid.length})`
              : isEn
                ? 'Confirm & Add'
                : 'تأیید و افزودن'}
          </button>
        </div>
      </div>
    </dialog>
  );
}
