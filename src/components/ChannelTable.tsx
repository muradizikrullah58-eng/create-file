import { useMemo, useState, type DragEvent } from 'react';
import {
  AlertTriangle,
  ArrowDown,
  ArrowUp,
  CheckCircle2,
  GripVertical,
  Info,
  RotateCcw,
  Search,
  Trash2,
} from 'lucide-react';
import {
  PRIMARY_CHANNEL,
  formatChannelDisplay,
  getChannelSpeedNotice,
  type ChannelItem,
} from '../utils/channels';

export interface ChannelTableProps {
  channels: readonly ChannelItem[];
  onToggle: (id: string) => void;
  onRequestDelete: (item: ChannelItem) => void;
  onReorder: (fromIndex: number, toIndex: number) => void;
  onRequestReset: () => void;
  onOpenBulkAdd: () => void;
}

type StatusFilter = 'all' | 'enabled' | 'disabled';

export function ChannelTable({
  channels,
  onToggle,
  onRequestDelete,
  onReorder,
  onRequestReset,
  onOpenBulkAdd,
}: ChannelTableProps) {
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  const [overIndex, setOverIndex] = useState<number | null>(null);

  const activeCount = useMemo(
    () => channels.filter((c) => c.enabled).length,
    [channels]
  );
  const speedNotice = getChannelSpeedNotice(activeCount);

  const isFiltering = query.trim().length > 0 || statusFilter !== 'all';

  const visibleRows = useMemo(() => {
    const q = query.trim().toLowerCase().replace(/^@/, '');
    return channels
      .map((item, realIndex) => ({ item, realIndex }))
      .filter(({ item }) => {
        if (statusFilter === 'enabled' && !item.enabled) return false;
        if (statusFilter === 'disabled' && item.enabled) return false;
        if (q && !item.id.toLowerCase().includes(q)) return false;
        return true;
      });
  }, [channels, query, statusFilter]);

  const handleDragStart = (e: DragEvent<HTMLTableRowElement>, index: number) => {
    if (isFiltering) {
      e.preventDefault();
      return;
    }
    setDragIndex(index);
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', String(index));
  };

  const handleDragOver = (e: DragEvent<HTMLTableRowElement>, index: number) => {
    if (isFiltering || dragIndex === null) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
    if (overIndex !== index) setOverIndex(index);
  };

  const handleDrop = (e: DragEvent<HTMLTableRowElement>, targetIndex: number) => {
    if (isFiltering) return;
    e.preventDefault();
    const from = dragIndex ?? Number(e.dataTransfer.getData('text/plain'));
    if (Number.isInteger(from) && from !== targetIndex) {
      onReorder(from, targetIndex);
    }
    setDragIndex(null);
    setOverIndex(null);
  };

  const handleDragEnd = () => {
    setDragIndex(null);
    setOverIndex(null);
  };

  return (
    <div className="space-y-4">
      {/* Counter & speed advisory */}
      <div
        className={`flex flex-col gap-2 rounded-lg border px-4 py-3 sm:flex-row sm:items-center sm:justify-between ${
          speedNotice.level === 'high'
            ? 'border-amber-200 bg-amber-50/80 text-amber-900'
            : speedNotice.level === 'optimal'
              ? 'border-emerald-200 bg-emerald-50/70 text-emerald-900'
              : 'border-slate-200 bg-slate-50 text-slate-700'
        }`}
      >
        <div className="flex items-start gap-2 text-xs leading-6 sm:items-center sm:text-sm">
          {speedNotice.level === 'high' ? (
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 sm:mt-0" />
          ) : speedNotice.level === 'optimal' ? (
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600 sm:mt-0" />
          ) : (
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-slate-500 sm:mt-0" />
          )}
          <span>{speedNotice.title}</span>
        </div>
        <div className="flex shrink-0 items-center gap-4 text-xs font-medium tabular-nums sm:text-sm">
          <span>
            فعال: <strong className="font-semibold">{activeCount}</strong>
          </span>
          <span className="text-slate-400">|</span>
          <span>
            کل: <strong className="font-semibold">{channels.length}</strong>
          </span>
        </div>
      </div>

      {/* Filter & toolbar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-1 flex-col gap-2 sm:flex-row sm:items-center">
          <div className="relative flex-1 sm:max-w-xs">
            <Search className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="جستجو در نام کانال‌ها..."
              aria-label="جستجو در نام کانال‌ها"
              className="w-full rounded-lg border border-slate-300 bg-white py-2 pr-9 pl-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div
            role="group"
            aria-label="فیلتر وضعیت"
            className="inline-flex w-full rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-medium sm:w-auto"
          >
            {(
              [
                ['all', 'همه'],
                ['enabled', 'فعال'],
                ['disabled', 'غیرفعال'],
              ] as const
            ).map(([key, label]) => (
              <button
                key={key}
                type="button"
                onClick={() => setStatusFilter(key)}
                className={`flex-1 rounded-md px-3 py-1.5 transition-colors whitespace-nowrap sm:flex-initial ${
                  statusFilter === key
                    ? 'bg-white text-slate-900 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        <button
          type="button"
          onClick={onRequestReset}
          className="inline-flex shrink-0 items-center justify-center gap-1.5 whitespace-nowrap rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-medium text-slate-700 transition-colors hover:bg-slate-50"
        >
          <RotateCcw className="h-3.5 w-3.5" />
          بازگردانی پیش‌فرض‌ها
        </button>
      </div>

      {/* Data table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[600px] text-right text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs font-medium text-slate-600">
                <th className="w-28 px-4 py-3 text-right">ترتیب جستجو</th>
                <th className="px-4 py-3 text-right">شناسه کانال</th>
                <th className="w-36 px-4 py-3 text-right">وضعیت</th>
                <th className="w-36 px-4 py-3 text-right">منبع</th>
                <th className="w-24 px-4 py-3 text-center">حذف</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {visibleRows.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-12 text-center">
                    <p className="text-sm font-medium text-slate-700">
                      {channels.length === 0
                        ? 'هیچ کانالی در لیست وجود ندارد.'
                        : 'کانالی با این فیلتر پیدا نشد.'}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {channels.length === 0
                        ? 'از کادر بالا یا دکمه افزودن گروهی کانال‌های موردنظر خود را اضافه کنید.'
                        : 'عبارت جستجو یا فیلتر وضعیت را تغییر دهید.'}
                    </p>
                    {channels.length === 0 && (
                      <div className="mt-4 flex items-center justify-center gap-2">
                        <button
                          type="button"
                          onClick={onOpenBulkAdd}
                          className="rounded-lg bg-blue-700 px-4 py-2 text-xs font-medium text-white hover:bg-blue-800"
                        >
                          افزودن گروهی
                        </button>
                        <button
                          type="button"
                          onClick={onRequestReset}
                          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
                        >
                          بازگردانی پیش‌فرض‌ها
                        </button>
                      </div>
                    )}
                  </td>
                </tr>
              ) : (
                visibleRows.map(({ item, realIndex }) => {
                  const isPrimary = item.id.toLowerCase() === PRIMARY_CHANNEL.toLowerCase();
                  const isDragging = dragIndex === realIndex;
                  const isDropTarget = overIndex === realIndex && dragIndex !== null && dragIndex !== realIndex;

                  return (
                    <tr
                      key={item.id}
                      draggable={!isFiltering}
                      onDragStart={(e) => handleDragStart(e, realIndex)}
                      onDragOver={(e) => handleDragOver(e, realIndex)}
                      onDrop={(e) => handleDrop(e, realIndex)}
                      onDragEnd={handleDragEnd}
                      className={`h-11 transition-colors ${
                        isDragging
                          ? 'bg-blue-50/70 opacity-60'
                          : isDropTarget
                            ? 'border-t-2 border-t-blue-600 bg-blue-50/30'
                            : 'hover:bg-slate-50/80'
                      } ${!item.enabled ? 'text-slate-400' : 'text-slate-900'}`}
                    >
                      <td className="px-4 py-2">
                        <div className="flex items-center gap-1.5">
                          <span
                            title={
                              isFiltering
                                ? 'برای جابه‌جایی، ابتدا فیلتر را پاک کنید'
                                : 'بکشید و رها کنید'
                            }
                            className={`inline-flex p-0.5 ${
                              isFiltering
                                ? 'cursor-not-allowed text-slate-200'
                                : 'cursor-grab text-slate-400 active:cursor-grabbing hover:text-slate-700'
                            }`}
                          >
                            <GripVertical className="h-4 w-4" />
                          </span>
                          <span className="w-6 text-center font-mono text-xs tabular-nums text-slate-500">
                            {realIndex + 1}
                          </span>
                          <div className="flex flex-col">
                            <button
                              type="button"
                              disabled={isFiltering || realIndex === 0}
                              onClick={() => onReorder(realIndex, realIndex - 1)}
                              aria-label={`بالا بردن ${item.id}`}
                              className="rounded p-0.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700 disabled:cursor-not-allowed disabled:opacity-30"
                            >
                              <ArrowUp className="h-3 w-3" />
                            </button>
                            <button
                              type="button"
                              disabled={isFiltering || realIndex === channels.length - 1}
                              onClick={() => onReorder(realIndex, realIndex + 1)}
                              aria-label={`پایین بردن ${item.id}`}
                              className="rounded p-0.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700 disabled:cursor-not-allowed disabled:opacity-30"
                            >
                              <ArrowDown className="h-3 w-3" />
                            </button>
                          </div>
                        </div>
                      </td>

                      <td className="px-4 py-2">
                        <div className="flex flex-wrap items-center gap-x-2.5 gap-y-0.5">
                          <span
                            dir="ltr"
                            className={`font-mono text-sm font-medium ${
                              item.enabled ? 'text-slate-900' : 'line-through text-slate-400'
                            }`}
                          >
                            {formatChannelDisplay(item.id)}
                          </span>
                          {isPrimary && (
                            <span className="text-xs text-blue-700">
                              کانال اصلی انیمیشن
                            </span>
                          )}
                          {item.isNumeric && (
                            <span className="text-xs text-slate-400">
                              شناسه عددی
                            </span>
                          )}
                        </div>
                      </td>

                      <td className="px-4 py-2">
                        <button
                          type="button"
                          role="switch"
                          aria-checked={item.enabled}
                          aria-label={`${item.enabled ? 'غیرفعال کردن' : 'فعال کردن'} ${item.id}`}
                          onClick={() => onToggle(item.id)}
                          className="inline-flex items-center gap-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 rounded-md"
                        >
                          <span
                            className={`relative inline-flex h-5 w-9 shrink-0 rounded-full transition-colors ${
                              item.enabled ? 'bg-emerald-600' : 'bg-slate-300'
                            }`}
                          >
                            <span
                              className={`pointer-events-none absolute top-0.5 h-4 w-4 rounded-full bg-white shadow-xs transition-all ${
                                item.enabled ? 'left-0.5' : 'left-4.5'
                              }`}
                            />
                          </span>
                          <span className={`text-xs ${item.enabled ? 'text-emerald-700 font-medium' : 'text-slate-500'}`}>
                            {item.enabled ? 'فعال' : 'غیرفعال'}
                          </span>
                        </button>
                      </td>

                      <td className="px-4 py-2 text-xs text-slate-600">
                        {item.source === 'default' ? 'پیش‌فرض' : 'افزوده‌ی کاربر'}
                      </td>

                      <td className="px-4 py-2 text-center">
                        <button
                          type="button"
                          onClick={() => onRequestDelete(item)}
                          aria-label={`حذف ${item.id}`}
                          className="inline-flex items-center justify-center rounded-md p-1.5 text-slate-400 transition-colors hover:bg-red-50 hover:text-red-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
        {isFiltering && channels.length > 0 && (
          <div className="border-t border-slate-100 bg-slate-50/70 px-4 py-2 text-xs text-slate-500">
            برای جابه‌جایی ترتیب با کشیدن ردیف‌ها، عبارت جستجو و فیلتر وضعیت را روی «همه» بگذارید.
          </div>
        )}
      </div>
    </div>
  );
}
