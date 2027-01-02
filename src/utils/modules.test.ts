import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import {
  ALL_MODULES,
  buildModuleArgs,
  buildModuleBat,
  buildModuleCommandString,
  getDefaultOptionValues,
} from './modules.ts';

describe('ALL_MODULES registry and command builders', () => {
  it('covers all core anime_all and rename_episodes modules', () => {
    const ids = new Set(ALL_MODULES.map((m) => m.id));
    for (const required of [
      'autopilot', 'auto', 'sort', 'move', 'newfolders', 'fixnames',
      'dupes', 'clean', 'covers', 'icons', 'episodes', 'fetch',
      'airing', 'missing', 'marveldc', 'sites', 'rename_episodes',
    ]) {
      assert.ok(ids.has(required), `Missing module: ${required}`);
    }
  });

  it('builds autopilot args respecting inverted --no-dupes and --no-fetch flags', () => {
    const mod = ALL_MODULES.find((m) => m.id === 'autopilot')!;
    const vals = { ...getDefaultOptionValues(mod), new_in: 'در حال پخش', dupes: false, fetch: true };
    const args = buildModuleArgs(mod, 'D:\\Anime', vals, { go: true });
    assert.deepEqual(args, ['autopilot', 'D:\\Anime', '--go', '--new-in', 'در حال پخش', '--no-dupes']);
  });

  it('builds missing command with positional year before folder', () => {
    const mod = ALL_MODULES.find((m) => m.id === 'missing')!;
    const vals = { ...getDefaultOptionValues(mod), upcoming: true };
    const cmd = buildModuleCommandString(mod, 'D:\\Anime', vals, { positional: '2026' });
    assert.equal(cmd, 'python anime_all.py missing 2026 "D:\\Anime" --upcoming');
  });

  it('builds rename_episodes undo, console go, and preview launchers cleanly', () => {
    const mod = ALL_MODULES.find((m) => m.id === 'rename_episodes')!;
    assert.deepEqual(buildModuleArgs(mod, 'D:\\Anime', {}, { undo: true }), ['D:\\Anime', '--undo']);
    assert.deepEqual(buildModuleArgs(mod, 'D:\\Anime', {}, { go: true }), ['D:\\Anime', '--console', '--yes']);
    assert.deepEqual(
      buildModuleArgs(mod, 'D:\\Anime', { sub: 'هاردساب', name: 'Frieren', pad: '2' }, { go: false }),
      ['D:\\Anime', '--preview', '--sub', 'هاردساب', '--name', 'Frieren', '--pad', '2']
    );
    const bat = buildModuleBat(mod, 'D:\\انیمه\\New folder (2)', {}, { go: false });
    assert.ok(bat.includes('chcp 65001 >nul'));
    assert.ok(bat.includes('PREVIEW (no changes)'));
    assert.ok(bat.includes('--preview'));
    assert.ok(bat.includes('rename_episodes.exe'));
    assert.ok(bat.includes('rename_episodes.py'));
    assert.ok(bat.includes('rename_episodes_45d13645.py'));
    assert.ok(bat.includes('goto :RUN_TOOL_EXE'));
    assert.ok(bat.includes('"D:\\انیمه\\New folder (2)"'));
  });
});
