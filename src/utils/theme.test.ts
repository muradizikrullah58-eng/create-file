import assert from 'node:assert/strict';
import test from 'node:test';
import {
  PRESET_THEMES,
  clampTheme,
  contrastRatio,
  defaultTheme,
  evaluateReadability,
  loadStoredTheme,
  normalizeHex,
  themeFromPreset,
} from './theme.ts';

test('defines all 6 exact preset themes', () => {
  assert.equal(PRESET_THEMES.length, 6);
  const byId = Object.fromEntries(PRESET_THEMES.map((p) => [p.id, p]));
  assert.deepEqual(
    [byId.galaxy.nameFa, byId.galaxy.bgStart, byId.galaxy.bgEnd, byId.galaxy.accentColor],
    ['شب کهکشانی', '#0F1029', '#3B1D6E', '#22D3EE']
  );
  assert.deepEqual(
    [byId.sakura.nameFa, byId.sakura.bgStart, byId.sakura.bgEnd, byId.sakura.accentColor],
    ['ساکورا', '#2A1030', '#7A2E5D', '#FF8FC7']
  );
  assert.deepEqual(
    [byId.ocean.nameFa, byId.ocean.bgStart, byId.ocean.bgEnd, byId.ocean.accentColor],
    ['اقیانوس', '#06202F', '#0E5A6B', '#5EEAD4']
  );
  assert.deepEqual(
    [byId.sunset.nameFa, byId.sunset.bgStart, byId.sunset.bgEnd, byId.sunset.accentColor],
    ['غروب', '#2B1220', '#8A3B24', '#FFB454']
  );
  assert.deepEqual(
    [byId.forest.nameFa, byId.forest.bgStart, byId.forest.bgEnd, byId.forest.accentColor],
    ['جنگل', '#0B1F17', '#1F5A40', '#A3E635']
  );
  assert.deepEqual(
    [byId.ice_light.nameFa, byId.ice_light.bgStart, byId.ice_light.bgEnd, byId.ice_light.accentColor],
    ['روشن یخی', '#EEF4FF', '#DCE6FF', '#4F46E5']
  );
});

test('all preset themes pass WCAG AA readability', () => {
  for (const preset of PRESET_THEMES) {
    const rep = evaluateReadability(themeFromPreset(preset.id));
    assert.equal(rep.ok, true, `Preset ${preset.id} failed: ${rep.warningsEn.join('; ')}`);
    assert.ok(rep.cardContrast >= 4.5);
    assert.ok(rep.buttonContrast >= 4.5);
  }
});

test('warns on unreadable text and suggests readable auto-fix', () => {
  const bad = defaultTheme();
  bad.textColor = '#111827';
  const rep = evaluateReadability(bad);
  assert.equal(rep.ok, false);
  assert.ok(rep.warningsFa.length >= 1);

  const fixed = { ...bad, textColor: rep.suggestedTextColor };
  assert.equal(evaluateReadability(fixed).ok, true);
});

test('normalizes hex and clamps invalid values safely', () => {
  assert.equal(normalizeHex('22d3ee'), '#22D3EE');
  assert.equal(normalizeHex('xyz'), null);
  assert.ok(contrastRatio([0, 0, 0], [255, 255, 255]) > 20.9);

  const clamped = clampTheme({
    ...defaultTheme(),
    presetId: 'custom',
    bgStart: 'bad',
    cardOpacity: 200,
    cornerRadius: 1,
    shadowIntensity: -10,
  });
  assert.equal(clamped.cardOpacity, 95);
  assert.equal(clamped.cornerRadius, 6);
  assert.equal(clamped.shadowIntensity, 0);
  assert.equal(clamped.bgStart, '#0F1029');
  assert.equal(loadStoredTheme('not-json').presetId, 'galaxy');
});
