import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  buildAutopilotBat,
  buildAutopilotCommand,
  buildAutopilotJson,
  buildAutopilotSteps,
  scanFolderEntries,
} from './autopilot.ts';

describe('scanFolderEntries', () => {
  it('detects loose root media, missing covers/icons, incomplete files, standard episodes, and @handles', () => {
    const report = scanFolderEntries([
      { relativePath: 'MyAnime/@AnimotionArt_Frieren_Ep01.mkv', size: 1000 },
      { relativePath: 'MyAnime/loose.part', size: 50 },
      { relativePath: 'MyAnime/@AniPlus_Solo_1080p_سافت‌ساب_Ep02.mkv', size: 2000 },
      { relativePath: 'MyAnime/Frieren/Ep01.mkv', size: 3000 },
      { relativePath: 'MyAnime/Frieren/cover.jpg', size: 500 },
      { relativePath: 'MyAnime/SoloLeveling/Ch01.cbz', size: 800 },
      { relativePath: 'MyAnime/SoloLeveling/folder.ico', size: 200 },
    ]);

    assert.equal(report.rootName, 'MyAnime');
    assert.equal(report.videoCount, 3);
    assert.equal(report.bookCount, 1);
    assert.equal(report.incompleteCount, 1);
    assert.equal(report.alreadyStandardCount, 1);
    assert.equal(report.needsRenameCount, 2);
    assert.deepEqual(report.rootMediaFiles, [
      '@AnimotionArt_Frieren_Ep01.mkv',
      '@AniPlus_Solo_1080p_سافت‌ساب_Ep02.mkv',
    ]);
    assert.deepEqual(report.seriesFolders, ['Frieren', 'SoloLeveling']);
    assert.deepEqual(report.foldersMissingCover, ['SoloLeveling']);
    assert.deepEqual(report.foldersMissingIcon, ['Frieren']);
    assert.deepEqual(report.detectedHandles, ['AnimotionArt', 'aniplus']);
  });
});

describe('buildAutopilotCommand & buildAutopilotBat & JSON', () => {
  const settings = {
    folderPath: 'D:\\Anime\\Airing',
    newIn: 'در حال پخش',
    auto: true,
    fixnames: false,
    dupes: false,
    covers: true,
    episodes: true,
    fetch: true,
    clean: false,
    includeRename: true,
  };

  it('builds exact preview and --go CLI commands with overrides', () => {
    const preview = buildAutopilotCommand(settings, false);
    assert.equal(
      preview,
      'python anime_all.py autopilot "D:\\Anime\\Airing" --new-in "در حال پخش" --no-dupes --fetch'
    );
    const go = buildAutopilotCommand(settings, true);
    assert.ok(go.includes('--go'));
    assert.ok(go.includes('--no-dupes'));
    assert.ok(go.includes('--fetch'));
  });

  it('builds UTF-8 CRLF batch launcher with smart EXE/script lookup, goto safety, and no secrets', () => {
    const parenSettings = {
      ...settings,
      folderPath: 'D:\\انیمه\\New folder (2)\\New folder (2)',
    };
    const bat = buildAutopilotBat(parenSettings, true, [
      { id: 'AnimotionArt', enabled: true, source: 'default', isNumeric: false },
    ]);
    assert.ok(bat.includes('chcp 65001 >nul'));
    assert.ok(bat.includes('\r\n'));
    assert.ok(bat.includes('anime_all-CLI.exe'));
    assert.ok(bat.includes('anime_all_4cd1b0bc.py'));
    assert.ok(bat.includes('%LOCALAPPDATA%\\Programs\\anime_all\\'));
    assert.ok(bat.includes('%USERPROFILE%\\Downloads\\'));
    assert.ok(bat.includes('"%RUN_RENAME%" "D:\\انیمه\\New folder (2)\\New folder (2)"'));
    assert.ok(bat.includes('"%RUN_ANIME%" autopilot "D:\\انیمه\\New folder (2)\\New folder (2)" --go'));
    assert.ok(bat.includes('goto :RUN_ANIME_EXE'));
    assert.equal(bat.includes('if not exist "anime_all.py" ('), false);
    assert.equal(bat.includes('api_hash'), false);
    assert.equal(bat.includes('api_id'), false);
  });

  it('matches anime_all.py autopilot.json schema', () => {
    const parsed = JSON.parse(buildAutopilotJson(settings));
    assert.deepEqual(parsed, {
      new_in: 'در حال پخش',
      dupes: false,
      fetch: true,
    });
  });

  it('disables toggled-off steps and FETCH when no active Telegram channels exist, and supports English', () => {
    const steps = buildAutopilotSteps(settings, 0, 'en');
    assert.equal(steps.find((s) => s.id === 'fetch')?.enabled, false);
    assert.equal(steps.find((s) => s.id === 'dupes')?.enabled, false);
    assert.equal(steps.find((s) => s.id === 'fixnames')?.enabled, false);
    assert.equal(steps.find((s) => s.id === 'clean')?.enabled, false);
    assert.equal(steps.find((s) => s.id === 'auto')?.enabled, true);
    assert.equal(steps.find((s) => s.id === 'auto')?.title, 'Move & organize files');
  });
});
