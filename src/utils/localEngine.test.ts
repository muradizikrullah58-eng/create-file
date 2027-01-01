import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  extractEpisodeNumber,
  isValidPersianTitle,
  runLocalAutopilot,
  runLocalClean,
  runLocalDupes,
  runLocalEpisodes,
  runLocalFixnames,
  runLocalRenamePreview,
  runLocalSort,
  type LocalFileRef,
} from './localEngine.ts';

describe('isValidPersianTitle (anti-false-positive)', () => {
  it('rejects all known-bad false positives', () => {
    const badCases = [
      'آموزش خواندن مانهوا کره ای',
      'آرت انیموشن تقدیم می کند',
      'عنوان فارسی داستان',
      'زیرنویس فارسی اضافه شد قسمت',
      'کانال تلگرام ما',
      'نام مانهوا',
    ];
    for (const c of badCases) {
      assert.equal(isValidPersianTitle(c), false, `Should reject: ${c}`);
    }
  });

  it('accepts genuine Persian series titles', () => {
    assert.equal(isValidPersianTitle('حمله به تایتان'), true);
    assert.equal(isValidPersianTitle('دفترچه مرگ'), true);
    assert.equal(isValidPersianTitle('فرار از زندان'), true);
  });
});

describe('extractEpisodeNumber', () => {
  it('parses Persian/ASCII digits and skips ambiguous multi-episode or resolutions', () => {
    assert.deepEqual(extractEpisodeNumber('Frieren Ep۰۵ 1080p.mkv'), { ep: 5, ambiguous: false });
    assert.deepEqual(extractEpisodeNumber('Solo.Leveling.S01E12.720p.mkv'), { ep: 12, ambiguous: false });
    assert.deepEqual(extractEpisodeNumber('Show Ep01-02.mkv'), { ep: null, ambiguous: true });
    assert.deepEqual(extractEpisodeNumber('Movie 1080p.mkv'), { ep: null, ambiguous: false });
  });
});

describe('local module runners', () => {
  const sampleFiles: LocalFileRef[] = [
    { relPath: 'LooseShow_Ep01_1080p.mkv', name: 'LooseShow_Ep01_1080p.mkv', size: 1024 },
    { relPath: 'broken.part', name: 'broken.part', size: 500 },
    { relPath: 'empty.mkv', name: 'empty.mkv', size: 0 },
    { relPath: 'Frieren [2023]/Ep01.mkv', name: 'Ep01.mkv', size: 2048 },
    { relPath: 'Frieren [2023]/Ep03.mkv', name: 'Ep03.mkv', size: 2048 },
    { relPath: 'Frieren [2023]/cover.jpg', name: 'cover.jpg', size: 100 },
    { relPath: 'Frieren (2023)/Ep02.mkv', name: 'Ep02.mkv', size: 2048 },
    { relPath: 'BadShow - آموزش خواندن مانهوا کره ای/Ep01.mkv', name: 'Ep01.mkv', size: 3000 },
    { relPath: 'Clean/@AniPlus_Solo_1080p_سافت‌ساب_Ep01.mkv', name: '@AniPlus_Solo_1080p_سافت‌ساب_Ep01.mkv', size: 4000 },
  ];

  it('detects bad Persian folder names in fixnames', () => {
    const res = runLocalFixnames(sampleFiles, 'preview');
    assert.equal(res.items.length, 1);
    assert.equal(res.items[0].target, 'BadShow');
  });

  it('detects duplicate series folders in dupes and keeps the folder with more media', () => {
    const res = runLocalDupes(sampleFiles, 'preview', 'en');
    assert.equal(res.items.length, 1);
    assert.equal(res.items[0].target, 'Frieren [2023]');
    assert.equal(res.items[0].source, 'Frieren (2023)');
  });

  it('detects release years in sort', () => {
    const res = runLocalSort(sampleFiles, 'preview');
    assert.ok(res.items.some((i) => i.target === '[2023]/Frieren [2023]'));
  });

  it('finds missing episodes and generates CSV export', () => {
    const res = runLocalEpisodes(sampleFiles);
    assert.equal(res.items.length, 1);
    assert.ok(res.items[0].reason.includes('Ep02'));
    assert.ok(res.csvExport?.content.includes('Ep02'));
  });

  it('detects incomplete/empty and duplicate-size files in clean', async () => {
    const res = await runLocalClean(sampleFiles, 'preview');
    assert.ok(res.items.some((i) => i.source === 'broken.part'));
    assert.ok(res.items.some((i) => i.source === 'empty.mkv'));
    assert.ok(res.items.some((i) => i.reason.includes('تکراری')));
  });

  it('skips already-standard @AniPlus episodes in rename preview', () => {
    const res = runLocalRenamePreview(sampleFiles, 'preview');
    assert.equal(res.items.some((i) => i.source.includes('@AniPlus_Solo')), false);
    assert.ok(res.items.some((i) => i.kind === 'rename' && i.source === 'LooseShow_Ep01_1080p.mkv'));
  });

  it('chains full autopilot pipeline with live logs and summary', async () => {
    const res = await runLocalAutopilot(sampleFiles, {
      mode: 'preview',
      dupes: true,
      fetch: true,
      includeRename: true,
    });
    assert.ok(res.lines.length > 10);
    assert.equal(res.summary.length, 4);
    assert.ok(res.items.length > 0);
  });

  it('skips disabled steps and outputs English when lang is en', async () => {
    const res = await runLocalAutopilot(sampleFiles, {
      mode: 'preview',
      auto: false,
      fixnames: false,
      dupes: false,
      covers: false,
      episodes: false,
      fetch: false,
      clean: false,
      includeRename: false,
      lang: 'en',
    });
    assert.equal(res.items.length, 0);
    assert.ok(res.lines.some((l) => l.includes('AUTO (disabled)')));
    assert.equal(res.summary[0].label, 'Files to move');
  });
});
