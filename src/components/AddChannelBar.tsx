import { useState, type FormEvent } from 'react';
import { Plus, AlertCircle } from 'lucide-react';
import {
  formatChannelDisplay,
  normalizeChannelInput,
  validateChannel,
} from '../utils/channels';

export interface AddChannelBarProps {
  existingIds: readonly string[];
  onAdd: (normalizedId: string, isNumeric: boolean) => void;
}

export function AddChannelBar({ existingIds, onAdd }: AddChannelBarProps) {
  const [value, setValue] = useState('');
  const [error, setError] = useState<string | null>(null);

  const preview = value.trim() ? normalizeChannelInput(value) : '';
  const showPreview =
    preview &&
    preview !== value.trim().replace(/^@/, '') &&
    !error;

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const res = validateChannel(value, existingIds);
    if (!res.ok || !res.normalized) {
      setError(res.error ?? 'ورودی نامعتبر است.');
      return;
    }
    onAdd(res.normalized, Boolean(res.isNumeric));
    setValue('');
    setError(null);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-2" noValidate>
      <label htmlFor="channel-input" className="block text-sm font-medium text-slate-700">
        افزودن کانال جدید
      </label>
      <div className="flex flex-col gap-2 sm:flex-row">
        <div className="relative flex-1">
          <input
            id="channel-input"
            type="text"
            dir="ltr"
            autoComplete="off"
            spellCheck={false}
            value={value}
            onChange={(e) => {
              setValue(e.target.value);
              if (error) setError(null);
            }}
            placeholder="@Name | t.me/Name | -1001234567890"
            aria-invalid={error ? 'true' : undefined}
            aria-describedby={error ? 'channel-input-error' : 'channel-input-hint'}
            className={`w-full rounded-lg border bg-white px-3.5 py-2.5 text-left font-mono text-sm text-slate-900 placeholder:font-sans placeholder:text-slate-400 focus:outline-none focus:ring-2 ${
              error
                ? 'border-red-400 focus:border-red-500 focus:ring-red-200'
                : 'border-slate-300 focus:border-blue-600 focus:ring-blue-100'
            }`}
          />
        </div>
        <button
          type="submit"
          className="inline-flex shrink-0 items-center justify-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-5 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
        >
          <Plus className="h-4 w-4" />
          افزودن
        </button>
      </div>

      {error ? (
        <p
          id="channel-input-error"
          role="alert"
          className="flex items-start gap-1.5 text-xs leading-5 text-red-700"
        >
          <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          <span>{error}</span>
        </p>
      ) : (
        <div
          id="channel-input-hint"
          className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500"
        >
          <span>
            فرمت‌های مجاز: نام کاربری، لینک <span dir="ltr" className="font-mono">t.me</span> یا شناسه عددی (پشتیبانی از ارقام فارسی).
          </span>
          {showPreview && (
            <span className="text-slate-700">
              شناسه نرمال‌شده:{' '}
              <span dir="ltr" className="font-mono font-medium text-blue-700">
                {formatChannelDisplay(preview)}
              </span>
            </span>
          )}
        </div>
      )}
    </form>
  );
}
