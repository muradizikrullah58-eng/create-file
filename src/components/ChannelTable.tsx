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
import { formatNum, type Lang } from '../utils/i18n';
import { ToggleSwitch } from './ToggleSwitch';

export interface ChannelTableProps {
  channels: readonly ChannelItem[];
  lang?: Lang;
  onToggle: (id: string) => void;
  onRequestDelete: (item: ChannelItem) => void;
  onReorder: (fromIndex: number, toIndex: number) => void;
  onRequestReset: () => void;
  onOpenBulkAdd: () => void;
}

type StatusFilter = 'all' | 'enabled' | 'disabled';

export function ChannelTable({
  channels,
  lang = 'fa',
  onToggle,
  onRequestDelete,
  onReorder,
  onRequestReset,
  onOpenBulkAdd,
}: ChannelTableProps) {
  const isEn = lang === 'en';
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all');
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  const [overIndex, setOverIndex] = useState<number | null>(null);

  const activeCount = useMemo(
    () => channels.filter((c) => c.enabled).length,
    [channels]
  );
  const rawNotice = getChannelSpeedNotice(activeCount);
  const speedTitle = isEn
    ? rawNotice.level === 'low'
      ? 'Fewer than the recommended 8–12 active channels (faster search, narrower coverage).'
      : rawNotice.level === 'optimal'
        ? 'Active channel count is in the optimal 8–12 range.'
        : '8–12 channels gives the best speed; each extra channel slows down searches.'
    : rawNotice.title;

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
          rawNotice.level === 'high'
            ? 'border-amber-200 bg-amber-50/80 text-amber-900'
            : rawNotice.level === 'optimal'
              ? 'border-emerald-200 bg-emerald-50/70 text-emerald-900'
              : 'border-slate-200 bg-slate-50 text-slate-700'
        }`}
      >
        <div className="flex items-start gap-2 text-xs leading-6 sm:items-center sm:text-sm">
          {rawNotice.level === 'high' ? (
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 sm:mt-0" />
          ) : rawNotice.level === 'optimal' ? (
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600 sm:mt-0" />
          ) : (
            <Info className="mt-0.5 h-4 w-4 shrink-0 text-slate-500 sm:mt-0" />
          )}
          <span>{speedTitle}</span>
        </div>
        <div className="flex shrink-0 items-center gap-4 text-xs font-medium tabular-nums sm:text-sm">
          <span>
            {isEn ? 'Active:' : 'فعال:'} <strong className="font-semibold">{formatNum(activeCount, lang)}</strong>
          </span>
          <span className="text-slate-400">|</span>
          <span>
            {isEn ? 'Total:' : 'کل:'} <strong className="font-semibold">{formatNum(channels.length, lang)}</strong>
          </span>
        </div>
      </div>

      {/* Filter & toolbar */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-1 flex-col gap-2 sm:flex-row sm:items-center">
          <div className="relative flex-1 sm:max-w-xs">
            <Search className="pointer-events-none absolute start-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={isEn ? 'Search channel names...' : 'جستجو در نام کانال‌ها...'}
              aria-label={isEn ? 'Search channel names' : 'جستجو در نام کانال‌ها'}
              className="w-full rounded-lg border border-slate-300 bg-white py-2 ps-9 pe-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div
            role="group"
            aria-label={isEn ? 'Status filter' : 'فیلتر وضعیت'}
            className="inline-flex w-full rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-medium sm:w-auto"
          >
            {(
              [
                ['all', isEn ? 'All' : 'همه'],
                ['enabled', isEn ? 'Enabled' : 'فعال'],
                ['disabled', isEn ? 'Disabled' : 'غیرفعال'],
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
          {isEn ? 'Restore Defaults' : 'بازگردانی پیش‌فرض‌ها'}
        </button>
      </div>

      {/* Data table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <div className="overflow-x-auto">
          <table className={`w-full min-w-[600px] text-sm ${isEn ? 'text-left' : 'text-right'}`}>
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs font-medium text-slate-600">
                <th className={`w-28 px-4 py-3 ${isEn ? 'text-left' : 'text-right'}`}>
                  {isEn ? 'Priority' : 'ترتیب جستجو'}
                </th>
                <th className={`px-4 py-3 ${isEn ? 'text-left' : 'text-right'}`}>
                  {isEn ? 'Channel ID' : 'شناسه کانال'}
                </th>
                <th className={`w-36 px-4 py-3 ${isEn ? 'text-left' : 'text-right'}`}>
                  {isEn ? 'Status' : 'وضعیت'}
                </th>
                <th className={`w-36 px-4 py-3 ${isEn ? 'text-left' : 'text-right'}`}>
                  {isEn ? 'Source' : 'منبع'}
                </th>
                <th className="w-24 px-4 py-3 text-center">
                  {isEn ? 'Remove' : 'حذف'}
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {visibleRows.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-12 text-center">
                    <p className="text-sm font-medium text-slate-700">
                      {channels.length === 0
                        ? isEn
                          ? 'No channels in the list.'
                          : 'هیچ کانالی در لیست وجود ندارد.'
                        : isEn
                          ? 'No channels match this filter.'
                          : 'کانالی با این فیلتر پیدا نشد.'}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {channels.length === 0
                        ? isEn
                          ? 'Add channels using the bar above or Bulk Add.'
                          : 'از کادر بالا یا دکمه افزودن گروهی کانال‌های موردنظر خود را اضافه کنید.'
                        : isEn
                          ? 'Try changing the search query or status filter.'
                          : 'عبارت جستجو یا فیلتر وضعیت را تغییر دهید.'}
                    </p>
                    {channels.length === 0 && (
                      <div className="mt-4 flex items-center justify-center gap-2">
                        <button
                          type="button"
                          onClick={onOpenBulkAdd}
                          className="rounded-lg bg-blue-700 px-4 py-2 text-xs font-medium text-white hover:bg-blue-800"
                        >
                          {isEn ? 'Bulk Add' : 'افزودن گروهی'}
                        </button>
                        <button
                          type="button"
                          onClick={onRequestReset}
                          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
                        >
                          {isEn ? 'Restore Defaults' : 'بازگردانی پیش‌فرض‌ها'}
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
                                ? isEn
                                  ? 'Clear filters to reorder rows'
                                  : 'برای جابه‌جایی، ابتدا فیلتر را پاک کنید'
                                : isEn
                                  ? 'Drag and drop to reorder'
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
                              aria-label={isEn ? `Move ${item.id} up` : `بالا بردن ${item.id}`}
                              className="rounded p-0.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700 disabled:cursor-not-allowed disabled:opacity-30"
                            >
                              <ArrowUp className="h-3 w-3" />
                            </button>
                            <button
                              type="button"
                              disabled={isFiltering || realIndex === channels.length - 1}
                              onClick={() => onReorder(realIndex, realIndex + 1)}
                              aria-label={isEn ? `Move ${item.id} down` : `پایین بردن ${item.id}`}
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
                              {isEn ? 'Primary anime channel' : 'کانال اصلی انیمیشن'}
                            </span>
                          )}
                          {item.isNumeric && (
                            <span className="text-xs text-slate-400">
                              {isEn ? 'Numeric ID' : 'شناسه عددی'}
                            </span>
                          )}
                        </div>
                      </td>

                      <td className="px-4 py-2">
                        <ToggleSwitch
                          checked={item.enabled}
                          onChange={() => onToggle(item.id)}
                          showLabel
                          onLabel={isEn ? 'Enabled' : 'فعال'}
                          offLabel={isEn ? 'Disabled' : 'غیرفعال'}
                          ariaLabel={
                            isEn
                              ? `${item.enabled ? 'Disable' : 'Enable'} ${item.id}`
                              : `${item.enabled ? 'غیرفعال کردن' : 'فعال کردن'} ${item.id}`
                          }
                        />
                      </td>

                      <td className="px-4 py-2 text-xs text-slate-600">
                        {item.source === 'default'
                          ? isEn
                            ? 'Default'
                            : 'پیش‌فرض'
                          : isEn
                            ? 'User added'
                            : 'افزوده‌ی کاربر'}
                      </td>

                      <td className="px-4 py-2 text-center">
                        <button
                          type="button"
                          onClick={() => onRequestDelete(item)}
                          aria-label={isEn ? `Remove ${item.id}` : `حذف ${item.id}`}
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
            {isEn
              ? 'Reset search and filter to "All" to reorder rows by dragging.'
              : 'برای جابه‌جایی ترتیب با کشیدن ردیف‌ها، عبارت جستجو و فیلتر وضعیت را روی «همه» بگذارید.'}
          </div>
        )}
      </div>
    </div>
  );
}
