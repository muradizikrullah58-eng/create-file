export interface ThemePreset {
  id: string;
  nameFa: string;
  nameEn: string;
  isDark: boolean;
  bgStart: string;
  bgEnd: string;
  cardColor: string;
  buttonColor: string;
  textColor: string;
  accentColor: string;
  cardOpacity: number;
  cornerRadius: number;
  shadowIntensity: number;
}

export interface ThemeConfig {
  presetId: string;
  bgStart: string;
  bgEnd: string;
  cardColor: string;
  buttonColor: string;
  textColor: string;
  accentColor: string;
  cardOpacity: number; // 40..95
  cornerRadius: number; // 6..24
  shadowIntensity: number; // 0..100
  lastDarkPresetId: string;
}

export interface ReadabilityReport {
  ok: boolean;
  cardContrast: number;
  buttonContrast: number;
  accentContrast: number;
  accentTextColor: string;
  suggestedTextColor: string;
  warningsFa: string[];
  warningsEn: string[];
}

export const THEME_STORAGE_KEY = 'anime_all_theme_v2';

export const PRESET_THEMES: ThemePreset[] = [
  {
    id: 'galaxy',
    nameFa: 'شب کهکشانی',
    nameEn: 'Galaxy Night',
    isDark: true,
    bgStart: '#0F1029',
    bgEnd: '#3B1D6E',
    cardColor: '#1B1D42',
    buttonColor: '#2A2D5E',
    textColor: '#F1F5F9',
    accentColor: '#22D3EE',
    cardOpacity: 48,
    cornerRadius: 18,
    shadowIntensity: 55,
  },
  {
    id: 'sakura',
    nameFa: 'ساکورا',
    nameEn: 'Sakura',
    isDark: true,
    bgStart: '#2A1030',
    bgEnd: '#7A2E5D',
    cardColor: '#3E1945',
    buttonColor: '#5B245C',
    textColor: '#FFF1F7',
    accentColor: '#FF8FC7',
    cardOpacity: 48,
    cornerRadius: 20,
    shadowIntensity: 52,
  },
  {
    id: 'ocean',
    nameFa: 'اقیانوس',
    nameEn: 'Ocean',
    isDark: true,
    bgStart: '#06202F',
    bgEnd: '#0E5A6B',
    cardColor: '#0D3145',
    buttonColor: '#144963',
    textColor: '#ECFEFF',
    accentColor: '#5EEAD4',
    cardOpacity: 48,
    cornerRadius: 18,
    shadowIntensity: 52,
  },
  {
    id: 'sunset',
    nameFa: 'غروب',
    nameEn: 'Sunset',
    isDark: true,
    bgStart: '#2B1220',
    bgEnd: '#8A3B24',
    cardColor: '#431E2A',
    buttonColor: '#632B2E',
    textColor: '#FFF7ED',
    accentColor: '#FFB454',
    cardOpacity: 50,
    cornerRadius: 18,
    shadowIntensity: 55,
  },
  {
    id: 'forest',
    nameFa: 'جنگل',
    nameEn: 'Forest',
    isDark: true,
    bgStart: '#0B1F17',
    bgEnd: '#1F5A40',
    cardColor: '#133326',
    buttonColor: '#1D4B38',
    textColor: '#F0FDF4',
    accentColor: '#A3E635',
    cardOpacity: 50,
    cornerRadius: 18,
    shadowIntensity: 50,
  },
  {
    id: 'ice_light',
    nameFa: 'روشن یخی',
    nameEn: 'Ice Light',
    isDark: false,
    bgStart: '#EEF4FF',
    bgEnd: '#DCE6FF',
    cardColor: '#FFFFFF',
    buttonColor: '#E8EEFC',
    textColor: '#0F172A',
    accentColor: '#4F46E5',
    cardOpacity: 54,
    cornerRadius: 18,
    shadowIntensity: 38,
  },
];

export const DEFAULT_PRESET_ID = 'galaxy';
export const DEFAULT_LIGHT_PRESET_ID = 'ice_light';

const HEX_RE = /^#?([0-9a-fA-F]{6})$/;

export function normalizeHex(raw: string): string | null {
  const m = HEX_RE.exec((raw || '').trim());
  return m ? `#${m[1].toUpperCase()}` : null;
}

export function isValidHex(raw: string): boolean {
  return HEX_RE.test((raw || '').trim());
}

export function hexToRgb(hex: string): [number, number, number] {
  const norm = normalizeHex(hex) ?? '#000000';
  return [
    parseInt(norm.slice(1, 3), 16),
    parseInt(norm.slice(3, 5), 16),
    parseInt(norm.slice(5, 7), 16),
  ];
}

export function rgbToHex([r, g, b]: [number, number, number]): string {
  const clamp = (n: number) => Math.max(0, Math.min(255, Math.round(n)));
  return (
    '#' +
    [clamp(r), clamp(g), clamp(b)]
      .map((n) => n.toString(16).padStart(2, '0'))
      .join('')
      .toUpperCase()
  );
}

export function blendRgb(
  a: [number, number, number],
  b: [number, number, number],
  t: number
): [number, number, number] {
  const u = Math.max(0, Math.min(1, t));
  return [
    Math.round(a[0] + (b[0] - a[0]) * u),
    Math.round(a[1] + (b[1] - a[1]) * u),
    Math.round(a[2] + (b[2] - a[2]) * u),
  ];
}

export function alphaComposite(
  fg: [number, number, number],
  bg: [number, number, number],
  alpha: number
): [number, number, number] {
  const a = Math.max(0, Math.min(1, alpha));
  return [
    Math.round(fg[0] * a + bg[0] * (1 - a)),
    Math.round(fg[1] * a + bg[1] * (1 - a)),
    Math.round(fg[2] * a + bg[2] * (1 - a)),
  ];
}

function linearize(c: number): number {
  const s = c / 255;
  return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
}

export function relativeLuminance(rgb: [number, number, number]): number {
  return 0.2126 * linearize(rgb[0]) + 0.7152 * linearize(rgb[1]) + 0.0722 * linearize(rgb[2]);
}

export function contrastRatio(fg: [number, number, number], bg: [number, number, number]): number {
  const l1 = relativeLuminance(fg);
  const l2 = relativeLuminance(bg);
  const lighter = Math.max(l1, l2);
  const darker = Math.min(l1, l2);
  return (lighter + 0.05) / (darker + 0.05);
}

export function suggestReadableTextColor(bg: [number, number, number]): string {
  const light: [number, number, number] = [248, 250, 252];
  const dark: [number, number, number] = [15, 23, 42];
  return rgbToHex(contrastRatio(light, bg) >= contrastRatio(dark, bg) ? light : dark);
}

export function shiftBrightness(hex: string, delta: number): string {
  const rgb = hexToRgb(hex);
  return delta >= 0
    ? rgbToHex(blendRgb(rgb, [255, 255, 255], delta))
    : rgbToHex(blendRgb(rgb, [0, 0, 0], -delta));
}

export function getPreset(id: string): ThemePreset {
  return PRESET_THEMES.find((p) => p.id === id) ?? PRESET_THEMES[0];
}

export function themeFromPreset(id: string, lastDarkPresetId?: string): ThemeConfig {
  const p = getPreset(id);
  const fallbackDark =
    lastDarkPresetId && getPreset(lastDarkPresetId).isDark ? lastDarkPresetId : DEFAULT_PRESET_ID;
  return {
    presetId: p.id,
    bgStart: p.bgStart,
    bgEnd: p.bgEnd,
    cardColor: p.cardColor,
    buttonColor: p.buttonColor,
    textColor: p.textColor,
    accentColor: p.accentColor,
    cardOpacity: p.cardOpacity,
    cornerRadius: p.cornerRadius,
    shadowIntensity: p.shadowIntensity,
    lastDarkPresetId: p.isDark ? p.id : fallbackDark,
  };
}

export function defaultTheme(): ThemeConfig {
  return themeFromPreset(DEFAULT_PRESET_ID);
}

export function isThemeDark(theme: ThemeConfig): boolean {
  const mid = blendRgb(hexToRgb(theme.bgStart), hexToRgb(theme.bgEnd), 0.5);
  return relativeLuminance(mid) < 0.42;
}

export function clampTheme(theme: ThemeConfig): ThemeConfig {
  const fb = getPreset(theme.presetId);
  const knownPreset =
    PRESET_THEMES.some((p) => p.id === theme.presetId) || theme.presetId === 'custom';
  const lastDarkOk = PRESET_THEMES.some((p) => p.id === theme.lastDarkPresetId && p.isDark);
  return {
    presetId: knownPreset ? theme.presetId : DEFAULT_PRESET_ID,
    bgStart: normalizeHex(theme.bgStart) ?? fb.bgStart,
    bgEnd: normalizeHex(theme.bgEnd) ?? fb.bgEnd,
    cardColor: normalizeHex(theme.cardColor) ?? fb.cardColor,
    buttonColor: normalizeHex(theme.buttonColor) ?? fb.buttonColor,
    textColor: normalizeHex(theme.textColor) ?? fb.textColor,
    accentColor: normalizeHex(theme.accentColor) ?? fb.accentColor,
    cardOpacity: Math.max(40, Math.min(95, Math.round(Number(theme.cardOpacity) || fb.cardOpacity))),
    cornerRadius: Math.max(6, Math.min(24, Math.round(Number(theme.cornerRadius) || fb.cornerRadius))),
    shadowIntensity: Math.max(
      0,
      Math.min(100, Math.round(Number.isFinite(Number(theme.shadowIntensity)) ? Number(theme.shadowIntensity) : fb.shadowIntensity))
    ),
    lastDarkPresetId: lastDarkOk ? theme.lastDarkPresetId : DEFAULT_PRESET_ID,
  };
}

export function evaluateReadability(theme: ThemeConfig): ReadabilityReport {
  const t = clampTheme(theme);
  const bgMid = blendRgb(hexToRgb(t.bgStart), hexToRgb(t.bgEnd), 0.5);
  const cardEff = alphaComposite(hexToRgb(t.cardColor), bgMid, t.cardOpacity / 100);
  const btnEff = alphaComposite(hexToRgb(t.buttonColor), cardEff, 0.88);
  const textRgb = hexToRgb(t.textColor);
  const accentRgb = hexToRgb(t.accentColor);
  const accentTextColor = suggestReadableTextColor(accentRgb);

  const cardCr = contrastRatio(textRgb, cardEff);
  const btnCr = contrastRatio(textRgb, btnEff);
  const accentCr = contrastRatio(hexToRgb(accentTextColor), accentRgb);

  const warningsFa: string[] = [];
  const warningsEn: string[] = [];

  if (cardCr < 4.5) {
    warningsFa.push(`کنتراست متن روی کارت‌ها کم است (${cardCr.toFixed(1)}:۱ — حداقل پیشنهادی ۴.۵:۱).`);
    warningsEn.push(`Card text contrast is low (${cardCr.toFixed(1)}:1 — recommended minimum 4.5:1).`);
  }
  if (btnCr < 4.5) {
    warningsFa.push(`کنتراست متن روی دکمه‌ها کم است (${btnCr.toFixed(1)}:۱).`);
    warningsEn.push(`Button text contrast is low (${btnCr.toFixed(1)}:1).`);
  }
  if (t.cardOpacity < 48) {
    warningsFa.push('شفافیت کارت‌ها بسیار زیاد است؛ ممکن است متن محو شود.');
    warningsEn.push('Card transparency is very high; text readability may suffer.');
  }

  return {
    ok: warningsFa.length === 0,
    cardContrast: Number(cardCr.toFixed(2)),
    buttonContrast: Number(btnCr.toFixed(2)),
    accentContrast: Number(accentCr.toFixed(2)),
    accentTextColor,
    suggestedTextColor: suggestReadableTextColor(cardEff),
    warningsFa,
    warningsEn,
  };
}

export function loadStoredTheme(raw: string | null): ThemeConfig {
  if (!raw) return defaultTheme();
  try {
    const parsed = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object') return defaultTheme();
    return clampTheme({ ...defaultTheme(), ...parsed });
  } catch {
    return defaultTheme();
  }
}

export function applyThemeToDocument(theme: ThemeConfig): void {
  const t = clampTheme(theme);
  const dark = isThemeDark(t);
  const report = evaluateReadability(t);
  const root = document.documentElement;

  const [cardR, cardG, cardB] = hexToRgb(t.cardColor);
  const [btnR, btnG, btnB] = hexToRgb(t.buttonColor);
  const [txtR, txtG, txtB] = hexToRgb(t.textColor);
  const [accR, accG, accB] = hexToRgb(t.accentColor);

  const cardAlpha = t.cardOpacity / 100;
  const subtleAlpha = Math.max(0.26, cardAlpha - 0.16);
  const strongAlpha = Math.min(0.96, cardAlpha + 0.16);
  const headerAlpha = Math.min(0.92, cardAlpha + 0.08);
  const shadowRatio = t.shadowIntensity / 100;

  root.dataset.themeMode = dark ? 'dark' : 'light';
  root.dataset.themePreset = t.presetId;

  const vars: Record<string, string> = {
    '--theme-bg-start': t.bgStart,
    '--theme-bg-end': t.bgEnd,
    '--theme-card-rgb': `${cardR}, ${cardG}, ${cardB}`,
    '--theme-card-alpha': cardAlpha.toFixed(3),
    '--theme-subtle-alpha': subtleAlpha.toFixed(3),
    '--theme-strong-alpha': strongAlpha.toFixed(3),
    '--theme-header-alpha': headerAlpha.toFixed(3),
    '--theme-btn-rgb': `${btnR}, ${btnG}, ${btnB}`,
    '--theme-btn-hover': shiftBrightness(t.buttonColor, dark ? 0.12 : -0.05),
    '--theme-text': t.textColor,
    '--theme-text-muted': `rgba(${txtR}, ${txtG}, ${txtB}, ${dark ? 0.72 : 0.68})`,
    '--theme-text-faint': `rgba(${txtR}, ${txtG}, ${txtB}, ${dark ? 0.52 : 0.5})`,
    '--theme-accent': t.accentColor,
    '--theme-accent-rgb': `${accR}, ${accG}, ${accB}`,
    '--theme-accent-hi': shiftBrightness(t.accentColor, 0.18),
    '--theme-accent-lo': shiftBrightness(t.accentColor, -0.14),
    '--theme-accent-text': report.accentTextColor,
    '--theme-border': dark ? 'rgba(255, 255, 255, 0.18)' : 'rgba(255, 255, 255, 0.80)',
    '--theme-border-strong': dark ? 'rgba(255, 255, 255, 0.30)' : 'rgba(15, 23, 42, 0.16)',
    '--theme-radius': `${t.cornerRadius}px`,
    '--theme-radius-ctrl': `${Math.max(6, t.cornerRadius - 4)}px`,
    '--theme-shadow-alpha': (shadowRatio * (dark ? 0.44 : 0.18)).toFixed(3),
    '--theme-shadow-blur': `${Math.round(shadowRatio * 48)}px`,
    '--theme-shadow-y': `${Math.round(shadowRatio * 18)}px`,
    '--theme-glow-alpha': (0.28 + shadowRatio * 0.25).toFixed(3),
    '--theme-input-bg': dark ? 'rgba(11, 16, 34, 0.52)' : 'rgba(255, 255, 255, 0.70)',
    '--theme-input-focus': dark ? 'rgba(11, 16, 34, 0.76)' : 'rgba(255, 255, 255, 0.94)',
    '--theme-semantic-success': dark ? '#22C55E' : '#15803D',
    '--theme-semantic-warning': dark ? '#F59E0B' : '#B45309',
    '--theme-semantic-error': dark ? '#EF4444' : '#B91C1C',
  };

  for (const [k, v] of Object.entries(vars)) {
    root.style.setProperty(k, v);
  }
}
