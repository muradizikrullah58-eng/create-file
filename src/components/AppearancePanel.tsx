import { useMemo, useState } from 'react';
import {
  AlertTriangle,
  Check,
  Moon,
  Palette,
  RotateCcw,
  Sparkles,
  Sun,
  Wand2,
} from 'lucide-react';
import {
  DEFAULT_LIGHT_PRESET_ID,
  PRESET_THEMES,
  defaultTheme,
  evaluateReadability,
  isThemeDark,
  isValidHex,
  normalizeHex,
  themeFromPreset,
  type ThemeConfig,
} from '../utils/theme';
import type { Lang } from '../utils/i18n';

interface AppearancePanelProps {
  theme: ThemeConfig;
  lang: Lang;
  onChange: (next: ThemeConfig) => void;
}

interface ColorFieldProps {
  label: string;
  value: string;
  onChange: (hex: string) => void;
}

function ColorField({ label, value, onChange }: ColorFieldProps) {
  const [draft, setDraft] = useState(value);
  const syncedDraft = isValidHex(draft) && normalizeHex(draft) === value ? draft : value;
  const displayValue = draft !== value && !isValidHex(draft) ? draft : syncedDraft;

  const handleText = (raw: string) => {
    setDraft(raw);
    const norm = normalizeHex(raw);
    if (norm) {
      onChange(norm);
    }
  };

  return (
    <div className="glass-subtle flex items-center justify-between gap-3 rounded-xl px-3.5 py-2.5">
      <span className="text-xs font-medium">{label}</span>
      <div className="flex items-center gap-2">
        <input
          type="text"
          dir="ltr"
          maxLength={7}
          value={displayValue}
          onChange={(e) => handleText(e.target.value)}
          onBlur={() => setDraft(value)}
          aria-label={`${label} HEX`}
          className="glass-input w-22 rounded-lg px-2 py-1 text-center font-mono text-xs uppercase"
        />
        <label
          className="relative h-8 w-11 shrink-0 cursor-pointer overflow-hidden rounded-lg border shadow-inner"
          style={{ borderColor: 'var(--theme-border-strong)' }}
        >
          <input
            type="color"
            value={value}
            onChange={(e) => {
              const norm = normalizeHex(e.target.value);
              if (norm) {
                setDraft(norm);
                onChange(norm);
              }
            }}
            aria-label={label}
            className="absolute -inset-2 h-14 w-16 cursor-pointer border-0 bg-transparent p-0"
          />
        </label>
      </div>
    </div>
  );
}

export function AppearancePanel({ theme, lang, onChange }: AppearancePanelProps) {
  const isEn = lang === 'en';
  const dark = isThemeDark(theme);
  const readability = useMemo(() => evaluateReadability(theme), [theme]);
  const warnings = isEn ? readability.warningsEn : readability.warningsFa;

  const updateField = <K extends keyof ThemeConfig>(key: K, value: ThemeConfig[K]) => {
    onChange({
      ...theme,
      presetId: 'custom',
      [key]: value,
    });
  };

  const handlePreset = (id: string) => {
    onChange(themeFromPreset(id, theme.lastDarkPresetId));
  };

  const handleToggleMode = () => {
    if (dark) {
      onChange(
        themeFromPreset(
          DEFAULT_LIGHT_PRESET_ID,
          theme.presetId !== 'custom' ? theme.presetId : theme.lastDarkPresetId
        )
      );
    } else {
      onChange(themeFromPreset(theme.lastDarkPresetId || 'galaxy', theme.lastDarkPresetId));
    }
  };

  const handleAutoFix = () => {
    onChange({
      ...theme,
      presetId: 'custom',
      textColor: readability.suggestedTextColor,
    });
  };

  const handleReset = () => {
    onChange(defaultTheme());
  };

  return (
    <div className="space-y-5">
      {/* Header + Quick Mode + Presets */}
      <section className="glass-panel rounded-2xl p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div
              className="flex h-10 w-10 items-center justify-center rounded-xl shadow-md"
              style={{
                background: `linear-gradient(135deg, ${theme.accentColor}, ${theme.bgEnd})`,
                color: readability.accentTextColor,
              }}
            >
              <Palette className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-bold">
                {isEn ? 'Colors & Appearance' : 'رنگ و ظاهر'}
              </h2>
              <p className="text-xs opacity-75">
                {isEn
                  ? 'Every change previews live and saves automatically.'
                  : 'هر تغییری همان لحظه دیده می‌شود و به‌صورت خودکار ذخیره می‌گردد.'}
              </p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleToggleMode}
              className="glass-btn inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold"
            >
              {dark ? (
                <>
                  <Sun className="h-4 w-4 text-amber-400" />
                  {isEn ? 'Switch to Light' : 'حالت روشن'}
                </>
              ) : (
                <>
                  <Moon className="h-4 w-4 text-indigo-600" />
                  {isEn ? 'Switch to Dark' : 'حالت تیره'}
                </>
              )}
            </button>

            <button
              type="button"
              onClick={handleReset}
              className="glass-btn inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              {isEn ? 'Reset to Default' : 'برگشت به پیش‌فرض'}
            </button>
          </div>
        </div>

        <h3 className="mt-5 mb-3 text-sm font-semibold">
          {isEn ? 'Preset Themes' : 'تم‌های آماده'}
        </h3>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {PRESET_THEMES.map((preset) => {
            const active = theme.presetId === preset.id;
            return (
              <button
                key={preset.id}
                type="button"
                data-testid={`preset-${preset.id}`}
                onClick={() => handlePreset(preset.id)}
                className="group relative overflow-hidden rounded-2xl p-3 text-start transition-transform duration-150 hover:-translate-y-0.5"
                style={{
                  background: `linear-gradient(135deg, ${preset.bgStart} 0%, ${preset.bgEnd} 100%)`,
                  border: active
                    ? `2.5px solid ${preset.accentColor}`
                    : '1.5px solid rgba(255,255,255,0.22)',
                  boxShadow: active
                    ? `0 10px 26px ${preset.accentColor}45`
                    : '0 6px 18px rgba(0,0,0,0.18)',
                }}
              >
                {/* Mini glass card inside swatch */}
                <div
                  className="mb-2.5 flex items-center justify-between rounded-xl p-2.5"
                  style={{
                    backgroundColor: preset.cardColor,
                    opacity: Math.max(0.75, preset.cardOpacity / 100),
                    border: preset.isDark
                      ? '1px solid rgba(255,255,255,0.18)'
                      : '1px solid rgba(15,23,42,0.12)',
                  }}
                >
                  <div className="space-y-1.5">
                    <div
                      className="h-2 w-16 rounded-full"
                      style={{ backgroundColor: preset.textColor, opacity: 0.85 }}
                    />
                    <div
                      className="h-1.5 w-11 rounded-full"
                      style={{ backgroundColor: preset.textColor, opacity: 0.45 }}
                    />
                  </div>
                  <div
                    className="h-4 w-10 rounded-md"
                    style={{ backgroundColor: preset.accentColor }}
                  />
                </div>

                <div
                  className="flex items-center justify-between gap-2 text-xs font-bold"
                  style={{ color: preset.textColor }}
                >
                  <span>{isEn ? preset.nameEn : preset.nameFa}</span>
                  <span className="inline-flex items-center gap-1 font-mono text-[10px] opacity-80" dir="ltr">
                    {active && (
                      <Check
                        className="h-3.5 w-3.5"
                        style={{ color: preset.accentColor }}
                      />
                    )}
                    {preset.accentColor}
                  </span>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* Readability Warning Banner (WCAG AA) */}
      {!readability.ok && (
        <section
          role="alert"
          className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-400/60 bg-amber-500/18 px-4 py-3.5"
        >
          <div className="flex items-start gap-2.5 text-xs leading-6">
            <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
            <div>
              <div className="font-bold">
                {isEn ? 'Readability Warning' : 'هشدار خوانایی متن'}
              </div>
              <ul className="list-disc ps-4 opacity-90">
                {warnings.map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </div>
          </div>
          <button
            type="button"
            onClick={handleAutoFix}
            className="inline-flex shrink-0 items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white shadow-md hover:bg-emerald-500"
          >
            <Wand2 className="h-3.5 w-3.5" />
            {isEn ? 'Auto-fix Text Color' : 'اصلاح خودکار رنگ متن'}
          </button>
        </section>
      )}

      {/* Custom Colors + Sliders */}
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2 lg:items-start">
        <section className="glass-panel space-y-3 rounded-2xl p-5">
          <h3 className="text-sm font-bold">
            {isEn ? 'Custom Colors (Picker / HEX)' : 'انتخاب رنگ دلخواه (پالت یا کد HEX)'}
          </h3>
          <ColorField
            label={isEn ? 'Background Start' : 'پس‌زمینه (شروع گرادیان)'}
            value={theme.bgStart}
            onChange={(v) => updateField('bgStart', v)}
          />
          <ColorField
            label={isEn ? 'Background End' : 'پس‌زمینه (پایان گرادیان)'}
            value={theme.bgEnd}
            onChange={(v) => updateField('bgEnd', v)}
          />
          <ColorField
            label={isEn ? 'Card Surface' : 'رنگ کارت‌ها'}
            value={theme.cardColor}
            onChange={(v) => updateField('cardColor', v)}
          />
          <ColorField
            label={isEn ? 'Buttons' : 'رنگ دکمه‌ها'}
            value={theme.buttonColor}
            onChange={(v) => updateField('buttonColor', v)}
          />
          <ColorField
            label={isEn ? 'Text Color' : 'رنگ متن'}
            value={theme.textColor}
            onChange={(v) => updateField('textColor', v)}
          />
          <ColorField
            label={isEn ? 'Accent Color' : 'رنگ تأکید (Accent)'}
            value={theme.accentColor}
            onChange={(v) => updateField('accentColor', v)}
          />
        </section>

        <div className="space-y-5">
          <section className="glass-panel space-y-4 rounded-2xl p-5">
            <h3 className="text-sm font-bold">
              {isEn ? 'Glass Effects & Geometry' : 'تنظیمات شیشه‌ای'}
            </h3>

            <label className="block space-y-1.5">
              <div className="flex items-center justify-between text-xs font-medium">
                <span>{isEn ? 'Card Opacity' : 'شفافیت کارت‌ها'}</span>
                <span className="font-mono tabular-nums" dir="ltr">
                  {theme.cardOpacity}%
                </span>
              </div>
              <input
                type="range"
                min={40}
                max={95}
                value={theme.cardOpacity}
                onChange={(e) => updateField('cardOpacity', Number(e.target.value))}
                className="theme-slider w-full"
              />
            </label>

            <label className="block space-y-1.5">
              <div className="flex items-center justify-between text-xs font-medium">
                <span>{isEn ? 'Corner Radius' : 'گردی گوشه‌ها'}</span>
                <span className="font-mono tabular-nums" dir="ltr">
                  {theme.cornerRadius}px
                </span>
              </div>
              <input
                type="range"
                min={6}
                max={24}
                value={theme.cornerRadius}
                onChange={(e) => updateField('cornerRadius', Number(e.target.value))}
                className="theme-slider w-full"
              />
            </label>

            <label className="block space-y-1.5">
              <div className="flex items-center justify-between text-xs font-medium">
                <span>{isEn ? 'Shadow Intensity' : 'شدت سایه'}</span>
                <span className="font-mono tabular-nums" dir="ltr">
                  {theme.shadowIntensity}%
                </span>
              </div>
              <input
                type="range"
                min={0}
                max={100}
                value={theme.shadowIntensity}
                onChange={(e) => updateField('shadowIntensity', Number(e.target.value))}
                className="theme-slider w-full"
              />
            </label>

            <div className="glass-subtle rounded-xl px-3.5 py-2.5 text-xs opacity-85">
              {isEn ? (
                <>
                  WCAG Contrast — Card: <strong dir="ltr">{readability.cardContrast}:1</strong> | Button:{' '}
                  <strong dir="ltr">{readability.buttonContrast}:1</strong> (min 4.5:1)
                </>
              ) : (
                <>
                  کنتراست خوانایی — کارت: <strong dir="ltr">{readability.cardContrast}:1</strong> | دکمه:{' '}
                  <strong dir="ltr">{readability.buttonContrast}:1</strong> (حداقل استاندارد ۴.۵:۱)
                </>
              )}
            </div>
          </section>

          {/* Live Mini Preview */}
          <section className="glass-panel space-y-3 rounded-2xl p-5">
            <h3 className="flex items-center gap-1.5 text-sm font-bold">
              <Sparkles className="h-4 w-4" style={{ color: theme.accentColor }} />
              {isEn ? 'Live Preview' : 'پیش‌نمایش زنده'}
            </h3>
            <p className="text-xs opacity-80" dir="auto">
              {isEn
                ? 'Sample filename inside text: @AniPlus_Solo_Leveling_Ch05.zip'
                : 'نمونه نام فایل داخل متن فارسی: '}
              {!isEn && (
                <span dir="ltr" className="font-mono font-semibold">
                  @AniPlus_Solo_Leveling_Ch05.zip
                </span>
              )}
            </p>
            <div className="flex flex-wrap items-center gap-2.5 pt-1">
              <button
                type="button"
                className="glass-btn-primary rounded-xl px-4 py-2 text-xs font-bold"
              >
                {isEn ? 'Primary Action' : 'دکمه اصلی گرادیانی'}
              </button>
              <button
                type="button"
                className="glass-btn rounded-xl px-4 py-2 text-xs font-semibold"
              >
                {isEn ? 'Secondary Button' : 'دکمه معمولی'}
              </button>
            </div>
            <div className="flex flex-wrap items-center gap-2 pt-1 text-[11px] font-semibold">
              <span className="rounded-lg bg-emerald-500/20 px-2.5 py-1 text-emerald-500">
                {isEn ? 'Success' : 'موفق'}
              </span>
              <span className="rounded-lg bg-amber-500/20 px-2.5 py-1 text-amber-500">
                {isEn ? 'Warning' : 'هشدار'}
              </span>
              <span className="rounded-lg bg-rose-500/20 px-2.5 py-1 text-rose-500">
                {isEn ? 'Error / Delete' : 'خطا و حذف'}
              </span>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
