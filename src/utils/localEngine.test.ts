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

  it('skips already-standard @AniPlus episodes and refuses to guess missing subtitle type', () => {
    const res = runLocalRenamePreview(sampleFiles, 'preview');
    assert.equal(res.items.some((i) => i.source.includes('@AniPlus_Solo')), false);
    assert.equal(
      res.items.some((i) => i.kind === 'skip' && i.source === 'LooseShow_Ep01_1080p.mkv'),
      true
    );

    const withSub = runLocalRenamePreview(sampleFiles, 'preview', { sub: 'سافت‌ساب' });
    assert.ok(
      withSub.items.some(
        (i) =>
          i.kind === 'rename' &&
          i.source === 'LooseShow_Ep01_1080p.mkv' &&
          i.target === '@AniPlus_LooseShow_1080p_سافت‌ساب_Ep01.mkv'
      )
    );
  });

  it('matches exact unify spec: preserves commas, exact digits, detects collisions, and handles seasons', () => {
    const unifyFiles: LocalFileRef[] = [
      {
        relPath: 'Tensei/[@AniPlus] Tensei Kizoku, Kante - 720p هاردساب - Ep36.mkv',
        name: '[@AniPlus] Tensei Kizoku, Kante - 720p هاردساب - Ep36.mkv',
        size: 1000,
      },
      {
        relPath: 'Show/My Show 1080p softsub Ep5.mkv',
        name: 'My Show 1080p softsub Ep5.mkv',
        size: 1000,
      },
      {
        relPath: 'Dup/Hero 1080p hardsub Ep01.mkv',
        name: 'Hero 1080p hardsub Ep01.mkv',
        size: 1000,
      },
      {
        relPath: 'Dup/Hero_1080p_هاردساب_E01.mkv',
        name: 'Hero_1080p_هاردساب_E01.mkv',
        size: 1000,
      },
      {
        relPath: 'Missing/NoQuality hardsub Ep01.mkv',
        name: 'NoQuality hardsub Ep01.mkv',
        size: 1000,
      },
    ];

    const res = runLocalRenamePreview(unifyFiles, 'preview');
    assert.ok(
      res.items.some(
        (i) =>
          i.kind === 'rename' &&
          i.target === 'Tensei/@AniPlus_Tensei_Kizoku,_Kante_720p_هاردساب_Ep36.mkv'
      )
    );
    assert.ok(
      res.items.some(
        (i) => i.kind === 'rename' && i.target === 'Show/@AniPlus_My_Show_1080p_سافت‌ساب_Ep5.mkv'
      )
    );
    assert.equal(res.items.some((i) => i.kind === 'rename' && i.source.startsWith('Dup/')), false);
    assert.equal(
      res.items.some((i) => i.kind === 'skip' && i.source.includes('NoQuality')),
      true
    );
  });

  it('unifies manhwa/manga chapters with CamelCase split, handle stripping, typo/unmarked guards, and --name', () => {
    const books: LocalFileRef[] = [
      { relPath: 'M/@MANHWA_MAXThe_Return Ch 05 [WM].zip', name: '@MANHWA_MAXThe_Return Ch 05 [WM].zip', size: 1000 },
      { relPath: 'M/Return Chapter 5.zip', name: 'Return Chapter 5.zip', size: 1000 },
      { relPath: 'M/IAmTheFatedVillain [75].7z', name: 'IAmTheFatedVillain [75].7z', size: 1000 },
      { relPath: 'M/ZeroByte Ch10.zip', name: 'ZeroByte Ch10.zip', size: 0 },
      { relPath: 'M/SomeBook 12.pdf', name: 'SomeBook 12.pdf', size: 1000 },
      { relPath: 'Typo/TheGreatSwordmaster Ch01.zip', name: 'TheGreatSwordmaster Ch01.zip', size: 1000 },
      { relPath: 'Typo/TheGreatSwordmaster Ch02.zip', name: 'TheGreatSwordmaster Ch02.zip', size: 1000 },
      { relPath: 'Typo/TheGreatSwordmaster Ch03.zip', name: 'TheGreatSwordmaster Ch03.zip', size: 1000 },
      { relPath: 'Typo/TheGreatSwordmastor Ch04.zip', name: 'TheGreatSwordmastor Ch04.zip', size: 1000 },
      { relPath: 'Solo/181.zip', name: '181.zip', size: 1000 },
    ];

    const res = runLocalRenamePreview(books, 'preview', { name: 'Solo Leveling' });
    // Duplicate chapter 05 vs 5 (with 'The_' prefix normalized) must both be skipped
    assert.equal(res.items.some((i) => i.kind === 'rename' && i.source.includes('Return')), false);
    // Zero-byte book skipped
    assert.equal(res.items.some((i) => i.kind === 'skip' && i.source.includes('ZeroByte')), true);
    // Single unmarked trailing-number PDF skipped
    assert.equal(res.items.some((i) => i.kind === 'skip' && i.source.includes('SomeBook')), true);
    // Typo detected and skipped
    assert.equal(res.items.some((i) => i.kind === 'skip' && i.source.includes('TheGreatSwordmastor')), true);
    // Nameless 181.zip uses --name
    assert.ok(
      res.items.some(
        (i) => i.kind === 'rename' && i.source === 'Solo/181.zip' && i.target === 'Solo/@AniPlus_Solo_Leveling_Ch181.zip'
      )
    );
  });

  it('handles ampersand folders in fixnames, ignores year inside titles in sort, and routes explicit seasons in move', async () => {
    const { runLocalMovePreview } = await import('./localEngine.ts');
    const mixed: LocalFileRef[] = [
      { relPath: 'MySeries&کانال تلگرام ما [2024]/Ep01.mkv', name: 'Ep01.mkv', size: 500 },
      { relPath: 'Blade Runner 2049/movie.mkv', name: 'movie.mkv', size: 500 },
      { relPath: 'Solo Leveling/Ep01.mkv', name: 'Ep01.mkv', size: 500 },
      { relPath: 'Solo.Leveling.S02E03.1080p.mkv', name: 'Solo.Leveling.S02E03.1080p.mkv', size: 500 },
      { relPath: 'Solo.Leveling.S02E04.part', name: 'Solo.Leveling.S02E04.part', size: 500 },
    ];

    const fixRes = runLocalFixnames(mixed, 'preview');
    assert.equal(fixRes.items.length, 1);
    assert.equal(fixRes.items[0].target, 'MySeries [2024]');

    const sortRes = runLocalSort(mixed, 'preview');
    assert.equal(sortRes.items.some((i) => i.source === 'Blade Runner 2049'), false);

    const moveRes = runLocalMovePreview(mixed, 'preview', 'move');
    assert.equal(moveRes.items.length, 1);
    assert.equal(moveRes.items[0].target, 'Solo Leveling/Season 2/Solo.Leveling.S02E03.1080p.mkv');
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
