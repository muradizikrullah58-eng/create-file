import { useEffect, useRef } from 'react';
import { X } from 'lucide-react';

export interface ConfirmDialogProps {
  open: boolean;
  title: string;
  description: string;
  confirmLabel: string;
  cancelLabel?: string;
  closeLabel?: string;
  variant?: 'danger' | 'primary';
  onConfirm: () => void;
  onCancel: () => void;
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  cancelLabel = 'انصراف',
  closeLabel = 'بستن',
  variant = 'danger',
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  return (
    <dialog
      ref={ref}
      onCancel={(e) => {
        e.preventDefault();
        onCancel();
      }}
      onClick={(e) => {
        if (e.target === ref.current) onCancel();
      }}
      className="glass-panel-strong m-auto w-[min(92vw,440px)] rounded-2xl p-0 text-slate-900"
    >
      <div className="flex items-start justify-between gap-4 border-b border-white/65 px-5 py-4">
        <h2 className="text-base font-semibold text-slate-900">{title}</h2>
        <button
          type="button"
          onClick={onCancel}
          aria-label={closeLabel}
          className="rounded-lg p-1 text-slate-500 transition-colors hover:bg-white/65 hover:text-slate-800"
        >
          <X className="h-4 w-4" />
        </button>
      </div>
      <div className="px-5 py-4 text-sm leading-7 text-slate-700">{description}</div>
      <div className="flex items-center justify-end gap-2 border-t border-white/65 bg-white/38 px-5 py-3">
        <button
          type="button"
          autoFocus
          onClick={onCancel}
          className="glass-btn rounded-xl px-4 py-2 text-sm font-medium text-slate-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-slate-400"
        >
          {cancelLabel}
        </button>
        <button
          type="button"
          onClick={onConfirm}
          className={
            variant === 'danger'
              ? 'glass-btn-danger rounded-xl px-4 py-2 text-sm font-medium text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-rose-600'
              : 'glass-btn-primary rounded-xl px-4 py-2 text-sm font-medium text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700'
          }
        >
          {confirmLabel}
        </button>
      </div>
    </dialog>
  );
}
