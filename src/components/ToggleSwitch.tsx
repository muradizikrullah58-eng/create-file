export interface ToggleSwitchProps {
  checked: boolean;
  onChange: () => void;
  ariaLabel?: string;
  disabled?: boolean;
  showLabel?: boolean;
  onLabel?: string;
  offLabel?: string;
}

/**
 * Accessible toggle switch using CSS logical properties (`start-*`)
 * so the thumb animates cleanly in both Persian (RTL) and English (LTR).
 */
export function ToggleSwitch({
  checked,
  onChange,
  ariaLabel,
  disabled = false,
  showLabel = false,
  onLabel = 'فعال',
  offLabel = 'غیرفعال',
}: ToggleSwitchProps) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={ariaLabel}
      disabled={disabled}
      onClick={(e) => {
        e.stopPropagation();
        onChange();
      }}
      className="inline-flex shrink-0 items-center gap-2 rounded-md focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:cursor-not-allowed disabled:opacity-50"
    >
      <span
        className={`relative inline-flex h-5 w-9 shrink-0 rounded-full ring-1 ring-inset transition-all ${
          checked
            ? 'bg-emerald-500/95 ring-emerald-600/30 shadow-[inset_0_1px_2px_rgba(6,78,59,0.2)]'
            : 'bg-slate-400/35 ring-white/70 shadow-[inset_0_1px_2px_rgba(15,23,42,0.12)]'
        }`}
      >
        <span
          className={`pointer-events-none absolute top-0.5 h-4 w-4 rounded-full bg-white shadow-[0_1px_4px_rgba(15,23,42,0.22)] transition-all ${
            checked ? 'start-[18px]' : 'start-0.5'
          }`}
        />
      </span>
      {showLabel && (
        <span
          className={`whitespace-nowrap text-xs ${
            checked ? 'font-medium text-emerald-700' : 'text-slate-500'
          }`}
        >
          {checked ? onLabel : offLabel}
        </span>
      )}
    </button>
  );
}
