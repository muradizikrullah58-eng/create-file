import { Download, Terminal } from 'lucide-react';
import type { Lang } from '../utils/i18n';

export function PythonGuidePanel({ lang = 'fa' }: { lang?: Lang }) {
  const isEn = lang === 'en';

  return (
    <div className="space-y-4">
      <section className="rounded-xl border border-slate-200 bg-white p-5">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="space-y-1.5">
            <h2 className="text-base font-semibold text-slate-900">
              {isEn ? (
                <>Direct Integration with <span className="font-mono text-sm">anime_all.py</span></>
              ) : (
                <>هماهنگی مستقیم با <span dir="ltr" className="font-mono text-sm">anime_all.py</span></>
              )}
            </h2>
            <p className="max-w-2xl text-sm leading-7 text-slate-600">
              {isEn ? (
                <>
                  The updated <span className="font-mono">anime_all.py</span> reads the live <span className="font-mono">channels</span> list from <span className="font-mono">telegram_config.json</span> across <span className="font-mono">auto</span>, <span className="font-mono">fetch</span>, <span className="font-mono">covers</span>, and <span className="font-mono">move --online</span> without forcing disabled defaults back in.
                </>
              ) : (
                <>
                  نسخه‌ی به‌روزشده‌ی <span dir="ltr" className="font-mono">anime_all.py</span> دیگر{' '}
                  <span dir="ltr" className="font-mono">DEFAULT_CHANNELS</span> را به جستجو تحمیل نمی‌کند. هر زمان کلید{' '}
                  <span dir="ltr" className="font-mono">channels</span> در{' '}
                  <span dir="ltr" className="font-mono">telegram_config.json</span> وجود داشته باشد، دقیقاً همان لیست زنده
                  در همه‌ی عملیات‌های <span dir="ltr" className="font-mono">auto</span>،{' '}
                  <span dir="ltr" className="font-mono">fetch</span>،{' '}
                  <span dir="ltr" className="font-mono">covers</span> و{' '}
                  <span dir="ltr" className="font-mono">move --online</span> خوانده می‌شود.
                </>
              )}
            </p>
          </div>

          <a
            href="/assets/aistudio/anime_all_4cd1b0bc.py"
            download="anime_all.py"
            className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg bg-blue-700 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-800"
          >
            <Download className="h-4 w-4" />
            {isEn ? 'Download anime_all.py' : 'دانلود anime_all.py به‌روزشده'}
          </a>
        </div>
      </section>

      <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-5">
        <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-900">
          <Terminal className="h-4 w-4 text-slate-500" />
          {isEn ? 'Config File Location & Preview Commands' : 'مسیر فایل تنظیمات و دستورهای پیش‌نمایش'}
        </h3>

        <div className="space-y-2 text-xs leading-6 text-slate-600">
          <p>
            {isEn
              ? '1. Import your existing telegram_config.json in the Preview & Export tab so existing credentials remain preserved silently.'
              : '۱. ابتدا فایل telegram_config.json فعلی را از تب «پیش‌نمایش و خروجی» وارد کنید تا اطلاعات اتصال قبلی شما به‌صورت مخفی حفظ شوند.'}
          </p>
          <p>
            {isEn
              ? '2. After editing your channels, place the exported file at:'
              : '۲. پس از ویرایش کانال‌ها، فایل خروجی را در این مسیر جایگزین کنید:'}
          </p>
          <pre
            dir="ltr"
            className="overflow-x-auto rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-left font-mono text-xs text-slate-800"
          >
            %USERPROFILE%\anime_all_settings\telegram_config.json
          </pre>
          <p>
            {isEn
              ? '3. Always run in preview mode first (without --go):'
              : '۳. همیشه ابتدا در حالت پیش‌نمایش (بدون --go) اجرا کنید:'}
          </p>
          <pre
            dir="ltr"
            className="overflow-x-auto rounded-lg border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-left font-mono text-xs leading-6 text-slate-800"
          >{`python anime_all.py auto
python anime_all.py fetch
python anime_all.py covers
python anime_all.py move --online`}</pre>
          <p className="text-slate-500">
            {isEn ? (
              <>
                Note: <span className="font-mono">@channel</span> tags inside filenames are still detected via <span className="font-mono">file_handles()</span>. Disabling or removing <span className="font-mono">AnimotionArt</span> stops it from being prioritized in metadata lookups.
              </>
            ) : (
              <>
                نکته: نام‌های{' '}
                <span dir="ltr" className="inline-block font-mono">
                  @channel
                </span>{' '}
                موجود داخل نام فایل‌ها همچنان از طریق{' '}
                <span dir="ltr" className="inline-block font-mono">
                  file_handles()
                </span>{' '}
                شناسایی می‌شوند. اگر{' '}
                <span dir="ltr" className="inline-block font-mono">
                  AnimotionArt
                </span>{' '}
                را حذف یا غیرفعال کنید، دیگر در جستجوی عنوان و کاور اولویت داده نمی‌شود.
              </>
            )}
          </p>
        </div>
      </section>
    </div>
  );
}
