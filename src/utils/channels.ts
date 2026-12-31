export const DEFAULT_CHANNELS: readonly string[] = [
  'AnimotionArt',
  'aniplus',
  'FilimokamAnim',
  'Anime0city1',
  'ArmyManhwa',
  'WebtoonFarsifoladi',
  'FilmSerial2026NamaGroup',
  'ArchiveKuraiScans',
  'farghehsayehroshen',
  'RegaMovie',
  'Manhwa_Center_1',
  'Anime_Center_1',
  'Animation_onyx',
  'EmperorAnime',
  'manskee',
  'AnimeLand_a',
  'mangaup',
  'KuraiScans',
  'ManhwaDimension',
  'myanimelist',
  'AnimeLand_7',
  'AnimeLand_5',
  'AnimeCinema17',
  'soullandsh27',
  'Filiimokam',
  'KoreanGemdrama',
];

export const PRIMARY_CHANNEL = 'AnimotionArt';
export const STORAGE_KEY = 'anime_all_channel_manager_v1';
export const BASELINE_STORAGE_KEY = 'anime_all_channel_baseline_v1';
export const META_STORAGE_KEY = 'anime_all_channel_meta_v1';

export type ChannelSource = 'default' | 'user';

export interface ChannelItem {
  /** Normalized identifier: username without '@' or numeric ID like '-1001234567890' */
  id: string;
  /** Whether the channel is included in live searches and exported "channels" array */
  enabled: boolean;
  /** Origin of the channel entry */
  source: ChannelSource;
  /** True when identifier is a numeric Telegram channel/supergroup ID */
  isNumeric: boolean;
}

/**
 * Opaque container for extra keys imported from telegram_config.json
 * (e.g. api_id, api_hash, proxy, unknown user keys). Values are NEVER shown in the UI.
 */
export type OpaqueConfigMeta = Record<string, unknown>;

export interface StoredState {
  channels: ChannelItem[];
  baseline: ChannelItem[];
  meta: OpaqueConfigMeta;
}

export type ValidationErrorCode = 'empty' | 'invalid' | 'bot' | 'duplicate';

export interface ValidationResult {
  ok: boolean;
  normalized?: string;
  isNumeric?: boolean;
  errorCode?: ValidationErrorCode;
  error?: string;
}

export interface BulkEntry {
  raw: string;
  normalized: string;
  isNumeric: boolean;
  status: 'valid' | 'duplicate' | 'bot' | 'invalid';
  reason?: string;
}

export interface BulkParseResult {
  valid: BulkEntry[];
  duplicates: BulkEntry[];
  bots: BulkEntry[];
  invalid: BulkEntry[];
  ignoredComments: number;
}

export interface ChannelDiff {
  added: string[];
  removed: string[];
  enabled: string[];
  disabled: string[];
  reordered: boolean;
  hasChanges: boolean;
}

export interface ImportParseResult {
  ok: boolean;
  format?: 'json' | 'txt';
  channels?: ChannelItem[];
  meta?: OpaqueConfigMeta;
  hasPreservedAuthFields?: boolean;
  bulkReport?: BulkParseResult;
  error?: string;
}

const USERNAME_RE = /^[A-Za-z][A-Za-z0-9_]{3,31}$/;
const NUMERIC_ID_RE = /^-?\d{6,20}$/;
const T_ME_LINK_RE = /^(?:https?:\/\/)?(?:www\.)?(?:t\.me|telegram\.me)\/(?:s\/)?([^/?#\s]+)/i;

const PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹';
const ARABIC_DIGITS = '٠١٢٣٤٥٦٧٨٩';

const DEFAULT_CHANNEL_SET = new Set(DEFAULT_CHANNELS.map((c) => c.toLowerCase()));

/** Translate Persian and Arabic digits to ASCII digits. */
export function toAsciiDigits(input: string): string {
  let out = '';
  for (const ch of input) {
    const pIdx = PERSIAN_DIGITS.indexOf(ch);
    if (pIdx !== -1) {
      out += String(pIdx);
      continue;
    }
    const aIdx = ARABIC_DIGITS.indexOf(ch);
    if (aIdx !== -1) {
      out += String(aIdx);
      continue;
    }
    out += ch;
  }
  return out;
}

/** Check whether a normalized channel ID belongs to DEFAULT_CHANNELS. */
export function isDefaultChannel(id: string): boolean {
  return DEFAULT_CHANNEL_SET.has(id.toLowerCase());
}

/** Format a channel ID for display (`@username` or numeric ID). */
export function formatChannelDisplay(id: string): string {
  return NUMERIC_ID_RE.test(id) ? id : `@${id}`;
}

/**
 * Normalize user input into a bare username (without '@') or numeric ID.
 * Accepts: @Name, Name, https://t.me/Name, http://t.me/s/Name, t.me/Name, -1001234567890
 */
export function normalizeChannelInput(raw: string): string {
  let s = toAsciiDigits(raw).trim();
  if (!s) return '';

  // Remove bidi control marks / zero-width chars copied from Telegram
  s = s.replace(/[\u200B-\u200F\u202A-\u202E\u2066-\u2069]/g, '');

  const linkMatch = s.match(T_ME_LINK_RE);
  if (linkMatch) {
    s = linkMatch[1];
  } else if (s.startsWith('@')) {
    s = s.slice(1);
  }

  // Strip trailing slashes, query strings, or anchors if any remained
  s = s.replace(/[/?#].*$/, '').trim();
  return s;
}

/** Validate a single channel input against existing channel IDs. */
export function validateChannel(raw: string, existingIds: readonly string[]): ValidationResult {
  const normalized = normalizeChannelInput(raw);
  if (!normalized) {
    return {
      ok: false,
      errorCode: 'empty',
      error: 'لطفاً نام کاربری، لینک t.me یا شناسه عددی کانال را وارد کنید.',
    };
  }

  const isNumeric = NUMERIC_ID_RE.test(normalized);
  if (!isNumeric) {
    if (!USERNAME_RE.test(normalized)) {
      return {
        ok: false,
        normalized,
        errorCode: 'invalid',
        error:
          'فرمت نامعتبر است. نام کاربری باید با حرف انگلیسی شروع شود و ۴ تا ۳۲ کاراکتر (حروف انگلیسی، عدد یا _) باشد، یا شناسه عددی معتبر (مثل -1001234567890) وارد شود.',
      };
    }
    if (normalized.toLowerCase().endsWith('bot')) {
      return {
        ok: false,
        normalized,
        errorCode: 'bot',
        error: 'ربات‌ها (شناسه‌هایی که به bot ختم می‌شوند) مجاز نیستند.',
      };
    }
  }

  const exists = existingIds.some((id) => id.toLowerCase() === normalized.toLowerCase());
  if (exists) {
    return {
      ok: false,
      normalized,
      isNumeric,
      errorCode: 'duplicate',
      error: 'این کانال قبلاً در لیست وجود دارد.',
    };
  }

  return { ok: true, normalized, isNumeric };
}

/** Create the default seeded ChannelItem list (AnimotionArt first, all enabled). */
export function createDefaultChannels(): ChannelItem[] {
  return DEFAULT_CHANNELS.map((id) => ({
    id,
    enabled: true,
    source: 'default',
    isNumeric: NUMERIC_ID_RE.test(id),
  }));
}

/**
 * Parse multi-line bulk input (matching tg_channels_from_file in anime_all.py).
 * Ignores blank lines and '#' comment lines. Also extracts t.me links embedded inside a line.
 */
export function parseBulkChannels(text: string, existingIds: readonly string[]): BulkParseResult {
  const result: BulkParseResult = {
    valid: [],
    duplicates: [],
    bots: [],
    invalid: [],
    ignoredComments: 0,
  };

  const seenLower = new Set(existingIds.map((id) => id.toLowerCase()));
  const lines = text.split(/\r?\n/);

  for (const rawLine of lines) {
    const trimmed = toAsciiDigits(rawLine).trim();
    if (!trimmed) continue;
    if (trimmed.startsWith('#')) {
      result.ignoredComments += 1;
      continue;
    }

    // If a line contains extra words alongside a t.me link, extract the link first
    const embeddedLink = trimmed.match(/(?:https?:\/\/)?(?:www\.)?(?:t\.me|telegram\.me)\/(?:s\/)?([^\s/?#]+)/i);
    const candidateRaw = embeddedLink ? embeddedLink[0] : trimmed;

    const normalized = normalizeChannelInput(candidateRaw);
    if (!normalized) {
      result.invalid.push({
        raw: rawLine.trim(),
        normalized: '',
        isNumeric: false,
        status: 'invalid',
        reason: 'فرمت قابل تشخیص نیست',
      });
      continue;
    }

    const isNumeric = NUMERIC_ID_RE.test(normalized);
    if (!isNumeric && !USERNAME_RE.test(normalized)) {
      result.invalid.push({
        raw: rawLine.trim(),
        normalized,
        isNumeric: false,
        status: 'invalid',
        reason: 'نام کاربری یا شناسه عددی نامعتبر',
      });
      continue;
    }

    if (!isNumeric && normalized.toLowerCase().endsWith('bot')) {
      result.bots.push({
        raw: rawLine.trim(),
        normalized,
        isNumeric: false,
        status: 'bot',
        reason: 'ربات تلگرام (غیرمجاز)',
      });
      continue;
    }

    const key = normalized.toLowerCase();
    if (seenLower.has(key)) {
      result.duplicates.push({
        raw: rawLine.trim(),
        normalized,
        isNumeric,
        status: 'duplicate',
        reason: 'تکراری در لیست فعلی یا متن ورودی',
      });
      continue;
    }

    seenLower.add(key);
    result.valid.push({
      raw: rawLine.trim(),
      normalized,
      isNumeric,
      status: 'valid',
    });
  }

  return result;
}

/** Check whether an opaque config object contains hidden auth keys (without inspecting values). */
export function hasPreservedSecretKeys(meta: OpaqueConfigMeta): boolean {
  return Object.prototype.hasOwnProperty.call(meta, 'api_id') ||
    Object.prototype.hasOwnProperty.call(meta, 'api_hash');
}

/**
 * Parse an uploaded telegram_config.json or channels.txt file.
 * Preserves unknown keys (api_id, api_hash, proxy, etc.) opaquely in `meta`.
 */
export function parseImportedFile(
  filename: string,
  content: string,
  currentExistingIds: readonly string[] = []
): ImportParseResult {
  const trimmed = content.replace(/^\uFEFF/, '').trim();
  if (!trimmed) {
    return { ok: false, error: 'فایل انتخاب‌شده خالی است.' };
  }

  const looksJson = filename.toLowerCase().endsWith('.json') || trimmed.startsWith('{');
  if (looksJson) {
    let parsed: unknown;
    try {
      parsed = JSON.parse(trimmed);
    } catch {
      return { ok: false, error: 'ساختار فایل JSON نامعتبر است و خوانده نشد.' };
    }

    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      return { ok: false, error: 'فایل telegram_config.json باید یک شیء JSON معتبر باشد.' };
    }

    const obj = parsed as Record<string, unknown>;
    const meta: OpaqueConfigMeta = {};
    for (const [k, v] of Object.entries(obj)) {
      if (k !== 'channels' && k !== 'disabled_channels' && k !== 'max_channels') {
        meta[k] = v;
      }
    }

    const rawActive = Array.isArray(obj.channels) ? obj.channels : null;
    const rawDisabled = Array.isArray(obj.disabled_channels) ? obj.disabled_channels : [];

    // Seed from DEFAULT_CHANNELS only when "channels" key is absent, matching anime_all.py
    const activeList = rawActive !== null ? rawActive : [...DEFAULT_CHANNELS];
    const seen = new Set<string>();
    const channels: ChannelItem[] = [];

    const pushItem = (raw: unknown, enabled: boolean) => {
      const normalized = normalizeChannelInput(String(raw ?? ''));
      if (!normalized) return;
      const isNumeric = NUMERIC_ID_RE.test(normalized);
      if (!isNumeric && (!USERNAME_RE.test(normalized) || normalized.toLowerCase().endsWith('bot'))) {
        return;
      }
      const key = normalized.toLowerCase();
      if (seen.has(key)) return;
      seen.add(key);
      channels.push({
        id: normalized,
        enabled,
        source: isDefaultChannel(normalized) ? 'default' : 'user',
        isNumeric,
      });
    };

    for (const item of activeList) pushItem(item, true);
    for (const item of rawDisabled) pushItem(item, false);

    return {
      ok: true,
      format: 'json',
      channels,
      meta,
      hasPreservedAuthFields: hasPreservedSecretKeys(meta),
    };
  }

  const bulkReport = parseBulkChannels(trimmed, currentExistingIds);
  const channels: ChannelItem[] = bulkReport.valid.map((entry) => ({
    id: entry.normalized,
    enabled: true,
    source: isDefaultChannel(entry.normalized) ? 'default' : 'user',
    isNumeric: entry.isNumeric,
  }));

  return {
    ok: true,
    format: 'txt',
    channels,
    bulkReport,
  };
}

export interface ExportOptions {
  /** Include disabled channels under "disabled_channels" (ignored by anime_all.py, restored on re-import) */
  includeDisabledKey?: boolean;
  /** Redact secret keys for safe UI preview; NEVER set false for on-screen display */
  redactForPreview?: boolean;
}

/**
 * Build the telegram_config.json payload compatible with anime_all.py.
 * Preserves existing opaque keys (api_id, api_hash, proxy, etc.) during file export.
 */
export function buildExportConfigJson(
  channels: readonly ChannelItem[],
  meta: OpaqueConfigMeta = {},
  options: ExportOptions = {}
): string {
  const { includeDisabledKey = true, redactForPreview = false } = options;
  const activeIds = channels.filter((c) => c.enabled).map((c) => c.id);
  const disabledIds = channels.filter((c) => !c.enabled).map((c) => c.id);

  const output: Record<string, unknown> = {};
  if (!redactForPreview) {
    for (const [k, v] of Object.entries(meta)) {
      output[k] = v;
    }
  }

  output.channels = activeIds;
  output.max_channels = Math.max(12, activeIds.length);
  if (includeDisabledKey && disabledIds.length > 0) {
    output.disabled_channels = disabledIds;
  }

  return JSON.stringify(output, null, 2);
}

/** Build channels.txt (one @username or numeric ID per line). */
export function buildExportChannelsTxt(
  channels: readonly ChannelItem[],
  activeOnly = true
): string {
  const list = activeOnly ? channels.filter((c) => c.enabled) : channels;
  return list.map((c) => formatChannelDisplay(c.id)).join('\n') + (list.length ? '\n' : '');
}

/** Move an item from `fromIndex` to `toIndex` without mutating the source array. */
export function reorderChannels(
  channels: readonly ChannelItem[],
  fromIndex: number,
  toIndex: number
): ChannelItem[] {
  if (
    fromIndex === toIndex ||
    fromIndex < 0 ||
    toIndex < 0 ||
    fromIndex >= channels.length ||
    toIndex >= channels.length
  ) {
    return [...channels];
  }
  const next = [...channels];
  const [moved] = next.splice(fromIndex, 1);
  next.splice(toIndex, 0, moved);
  return next;
}

/** Compute preview diff between saved baseline and current working list. */
export function computeChannelDiff(
  baseline: readonly ChannelItem[],
  current: readonly ChannelItem[]
): ChannelDiff {
  const baseMap = new Map(baseline.map((c) => [c.id.toLowerCase(), c]));
  const currMap = new Map(current.map((c) => [c.id.toLowerCase(), c]));

  const added: string[] = [];
  const removed: string[] = [];
  const enabled: string[] = [];
  const disabled: string[] = [];

  for (const item of current) {
    const prev = baseMap.get(item.id.toLowerCase());
    if (!prev) {
      added.push(item.id);
    } else if (!prev.enabled && item.enabled) {
      enabled.push(item.id);
    } else if (prev.enabled && !item.enabled) {
      disabled.push(item.id);
    }
  }

  for (const item of baseline) {
    if (!currMap.has(item.id.toLowerCase())) {
      removed.push(item.id);
    }
  }

  const baseActiveOrder = baseline.filter((c) => c.enabled && currMap.get(c.id.toLowerCase())?.enabled).map((c) => c.id.toLowerCase());
  const currActiveOrder = current.filter((c) => c.enabled && baseMap.get(c.id.toLowerCase())?.enabled).map((c) => c.id.toLowerCase());
  const reordered =
    baseActiveOrder.length === currActiveOrder.length &&
    baseActiveOrder.some((id, i) => id !== currActiveOrder[i]);

  return {
    added,
    removed,
    enabled,
    disabled,
    reordered,
    hasChanges:
      added.length > 0 ||
      removed.length > 0 ||
      enabled.length > 0 ||
      disabled.length > 0 ||
      reordered,
  };
}

/** Parse and validate state read from localStorage, falling back to DEFAULT_CHANNELS seed. */
export function loadStoredChannels(rawJson: string | null): ChannelItem[] {
  if (!rawJson) return createDefaultChannels();
  try {
    const parsed = JSON.parse(rawJson);
    if (!Array.isArray(parsed)) return createDefaultChannels();
    const seen = new Set<string>();
    const out: ChannelItem[] = [];
    for (const item of parsed) {
      if (!item || typeof item !== 'object') continue;
      const normalized = normalizeChannelInput(String((item as ChannelItem).id ?? ''));
      if (!normalized) continue;
      const isNumeric = NUMERIC_ID_RE.test(normalized);
      if (!isNumeric && (!USERNAME_RE.test(normalized) || normalized.toLowerCase().endsWith('bot'))) {
        continue;
      }
      const key = normalized.toLowerCase();
      if (seen.has(key)) continue;
      seen.add(key);
      out.push({
        id: normalized,
        enabled: Boolean((item as ChannelItem).enabled),
        source: (item as ChannelItem).source === 'user' && !isDefaultChannel(normalized) ? 'user' : isDefaultChannel(normalized) ? 'default' : 'user',
        isNumeric,
      });
    }
    return out;
  } catch {
    return createDefaultChannels();
  }
}

/** Return speed-status guidance based on active channel count. */
export function getChannelSpeedNotice(activeCount: number): {
  level: 'low' | 'optimal' | 'high';
  title: string;
} {
  if (activeCount < 8) {
    return {
      level: 'low',
      title: 'تعداد کانال فعال کمتر از بازه‌ی پیشنهادی ۸ تا ۱۲ است (جستجو سریع اما پوشش محدودتر).',
    };
  }
  if (activeCount <= 12) {
    return {
      level: 'optimal',
      title: 'تعداد کانال فعال در بازه‌ی بهینه‌ی ۸ تا ۱۲ قرار دارد.',
    };
  }
  return {
    level: 'high',
    title: '۸ تا ۱۲ کانال بهترین سرعت را دارد؛ هر کانال جستجو را کندتر می‌کند.',
  };
}
