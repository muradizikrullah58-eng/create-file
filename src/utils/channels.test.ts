import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  DEFAULT_CHANNELS,
  PRIMARY_CHANNEL,
  buildExportChannelsTxt,
  buildExportConfigJson,
  computeChannelDiff,
  createDefaultChannels,
  normalizeChannelInput,
  parseBulkChannels,
  parseImportedFile,
  reorderChannels,
  toAsciiDigits,
  validateChannel,
} from './channels.ts';

describe('toAsciiDigits & normalizeChannelInput', () => {
  it('translates Persian and Arabic digits to ASCII', () => {
    assert.equal(toAsciiDigits('-۱۰۰۱۲۳۴۵۶۷۸۹۰'), '-1001234567890');
    assert.equal(toAsciiDigits('٠١٢٣٤٥٦٧٨٩'), '0123456789');
  });

  it('normalizes supported Telegram channel formats', () => {
    assert.equal(normalizeChannelInput('@AnimotionArt'), 'AnimotionArt');
    assert.equal(normalizeChannelInput('  aniplus  '), 'aniplus');
    assert.equal(normalizeChannelInput('https://t.me/KuraiScans'), 'KuraiScans');
    assert.equal(normalizeChannelInput('https://t.me/s/AnimeLand_a/123?single'), 'AnimeLand_a');
    assert.equal(normalizeChannelInput('t.me/ManhwaDimension/'), 'ManhwaDimension');
    assert.equal(normalizeChannelInput('-۱۰۰۱۲۳۴۵۶۷۸۹۰'), '-1001234567890');
  });
});

describe('validateChannel', () => {
  const existing = ['AnimotionArt', 'aniplus'];

  it('accepts valid usernames and numeric IDs', () => {
    const u = validateChannel('https://t.me/NewChannel_1', existing);
    assert.equal(u.ok, true);
    assert.equal(u.normalized, 'NewChannel_1');
    assert.equal(u.isNumeric, false);

    const id = validateChannel('-۱۰۰۹۸۷۶۵۴۳۲۱۰', existing);
    assert.equal(id.ok, true);
    assert.equal(id.normalized, '-1009876543210');
    assert.equal(id.isNumeric, true);
  });

  it('rejects bots case-insensitively with Persian error', () => {
    const res = validateChannel('@AnimeSearchBOT', existing);
    assert.equal(res.ok, false);
    assert.equal(res.errorCode, 'bot');
    assert.match(res.error ?? '', /ربات/);
  });

  it('rejects duplicates case-insensitively', () => {
    const res = validateChannel('https://t.me/animotionart', existing);
    assert.equal(res.ok, false);
    assert.equal(res.errorCode, 'duplicate');
    assert.match(res.error ?? '', /قبلاً/);
  });

  it('rejects invalid usernames', () => {
    assert.equal(validateChannel('ab', existing).errorCode, 'invalid');
    assert.equal(validateChannel('1channel', existing).errorCode, 'invalid');
    assert.equal(validateChannel('', existing).errorCode, 'empty');
  });
});

describe('parseBulkChannels', () => {
  it('categorizes valid, duplicate, bot, invalid, and comment lines', () => {
    const text = [
      '# کامنت نمونه',
      'https://t.me/FreshChan_1',
      '@AnimotionArt',
      'freshchan_1',
      'https://t.me/HelperBot',
      '-۱۰۰۱۲۳۴۵۶۷۸۹۰',
      'bad',
    ].join('\n');
    const report = parseBulkChannels(text, ['animotionart']);
    assert.deepEqual(
      report.valid.map((v) => v.normalized),
      ['FreshChan_1', '-1001234567890']
    );
    assert.equal(report.duplicates.length, 2);
    assert.equal(report.bots.length, 1);
    assert.equal(report.invalid.length, 1);
    assert.equal(report.ignoredComments, 1);
  });
});

describe('import/export telegram_config.json & channels.txt', () => {
  it('preserves opaque api_id, api_hash, and proxy on export while redacting in preview', () => {
    const raw = JSON.stringify({
      api_id: 999888,
      api_hash: 'secret_hash_value',
      proxy: { type: 'socks5', host: '127.0.0.1', port: 1080 },
      channels: ['AnimotionArt', 'CustomChan'],
      disabled_channels: ['aniplus'],
      max_channels: 12,
    });
    const imported = parseImportedFile('telegram_config.json', raw);
    assert.equal(imported.ok, true);
    assert.equal(imported.hasPreservedAuthFields, true);
    assert.equal(imported.channels?.length, 3);

    const preview = buildExportConfigJson(imported.channels!, imported.meta!, {
      redactForPreview: true,
    });
    assert.equal(preview.includes('secret_hash_value'), false);
    assert.equal(preview.includes('999888'), false);
    assert.equal(preview.includes('api_hash'), false);

    const exported = JSON.parse(
      buildExportConfigJson(imported.channels!, imported.meta!, {
        redactForPreview: false,
      })
    );
    assert.equal(exported.api_id, 999888);
    assert.equal(exported.api_hash, 'secret_hash_value');
    assert.deepEqual(exported.proxy, { type: 'socks5', host: '127.0.0.1', port: 1080 });
    assert.deepEqual(exported.channels, ['AnimotionArt', 'CustomChan']);
    assert.deepEqual(exported.disabled_channels, ['aniplus']);
    assert.equal(exported.max_channels, 12);
  });

  it('seeds DEFAULT_CHANNELS when JSON lacks "channels" key', () => {
    const imported = parseImportedFile('telegram_config.json', '{"api_id": 12}');
    assert.equal(imported.ok, true);
    assert.equal(imported.channels?.length, DEFAULT_CHANNELS.length);
    assert.equal(imported.channels?.[0].id, PRIMARY_CHANNEL);
  });

  it('exports channels.txt with @ prefix for usernames and plain numeric IDs', () => {
    const txt = buildExportChannelsTxt([
      { id: 'AnimotionArt', enabled: true, source: 'default', isNumeric: false },
      { id: 'aniplus', enabled: false, source: 'default', isNumeric: false },
      { id: '-1001234567890', enabled: true, source: 'user', isNumeric: true },
    ]);
    assert.equal(txt, '@AnimotionArt\n-1001234567890\n');
  });
});

describe('reorderChannels & computeChannelDiff', () => {
  it('reorders cleanly without mutating the original array', () => {
    const base = createDefaultChannels().slice(0, 3);
    const next = reorderChannels(base, 2, 0);
    assert.equal(base[0].id, 'AnimotionArt');
    assert.equal(next[0].id, 'FilimokamAnim');
    assert.equal(next[1].id, 'AnimotionArt');
  });

  it('detects added, removed, enabled, disabled, and reordered changes', () => {
    const base = createDefaultChannels().slice(0, 3);
    const current = [
      { ...base[1], enabled: true },
      { ...base[0], enabled: false },
      { id: 'NewUserChan', enabled: true, source: 'user' as const, isNumeric: false },
    ];
    const diff = computeChannelDiff(base, current);
    assert.equal(diff.hasChanges, true);
    assert.deepEqual(diff.added, ['NewUserChan']);
    assert.deepEqual(diff.removed, ['FilimokamAnim']);
    assert.deepEqual(diff.disabled, ['AnimotionArt']);
  });
});
