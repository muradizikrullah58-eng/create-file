"""Unit tests for pure-Python theme engine, contrast checker, and core logic."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from qt_gui.core_logic import (
    LRI,
    PDI,
    PreviewRow,
    build_anime_command_args,
    export_rows_csv,
    filter_preview_rows,
    load_autopilot_settings,
    load_channels_safe,
    ltr_isolate,
    normalize_channel_input,
    parse_script_output_to_rows,
    redact_sensitive_line,
    save_autopilot_settings,
    save_channels_preserve_secrets,
    validate_channel,
)
from qt_gui.theme_engine import (
    PRESET_MAP,
    PRESET_THEMES,
    ThemeConfig,
    build_stylesheet,
    contrast_ratio,
    default_theme,
    evaluate_readability,
    hex_to_rgb,
    load_theme,
    normalize_hex,
    save_theme,
    theme_from_preset,
)


class ThemeEngineTests(unittest.TestCase):
    def test_six_exact_preset_themes(self) -> None:
        self.assertEqual(len(PRESET_THEMES), 6)
        expected = {
            "galaxy": ("شب کهکشانی", "#0F1029", "#3B1D6E", "#22D3EE"),
            "sakura": ("ساکورا", "#2A1030", "#7A2E5D", "#FF8FC7"),
            "ocean": ("اقیانوس", "#06202F", "#0E5A6B", "#5EEAD4"),
            "sunset": ("غروب", "#2B1220", "#8A3B24", "#FFB454"),
            "forest": ("جنگل", "#0B1F17", "#1F5A40", "#A3E635"),
            "ice_light": ("روشن یخی", "#EEF4FF", "#DCE6FF", "#4F46E5"),
        }
        for pid, (name, bg1, bg2, acc) in expected.items():
            p = PRESET_MAP[pid]
            self.assertEqual((p.name, p.bg_start, p.bg_end, p.accent_color), (name, bg1, bg2, acc))

    def test_all_presets_pass_wcag_aa(self) -> None:
        for preset in PRESET_THEMES:
            t = theme_from_preset(preset.id)
            rep = evaluate_readability(t)
            self.assertTrue(rep.ok, f"Preset {preset.id} failed readability: {rep.warnings}")
            self.assertGreaterEqual(rep.card_contrast, 4.5)
            self.assertGreaterEqual(rep.button_contrast, 4.5)

    def test_unreadable_text_triggers_warning_and_autofix(self) -> None:
        bad = default_theme()
        bad.text_color = "#111827"  # dark text on dark galaxy card
        rep = evaluate_readability(bad)
        self.assertFalse(rep.ok)
        self.assertLess(rep.card_contrast, 4.5)
        self.assertTrue(len(rep.warnings) >= 1)

        bad.text_color = rep.suggested_text_color
        fixed_rep = evaluate_readability(bad)
        self.assertTrue(fixed_rep.ok)
        self.assertGreaterEqual(fixed_rep.card_contrast, 4.5)

    def test_contrast_ratio_black_white(self) -> None:
        self.assertAlmostEqual(contrast_ratio((0, 0, 0), (255, 255, 255)), 21.0, places=1)

    def test_theme_clamping_and_hex_norm(self) -> None:
        self.assertEqual(normalize_hex("22d3ee"), "#22D3EE")
        self.assertIsNone(normalize_hex("zzzzzz"))
        t = ThemeConfig(
            preset_id="custom",
            bg_start="bad",
            card_opacity=150,
            corner_radius=2,
            shadow_intensity=-20,
        ).clamped()
        self.assertEqual(t.card_opacity, 95)
        self.assertEqual(t.corner_radius, 6)
        self.assertEqual(t.shadow_intensity, 0)
        self.assertEqual(t.bg_start, "#0F1029")

    def test_save_load_and_stylesheet_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "appearance.json"
            t = theme_from_preset("sakura")
            t.corner_radius = 20
            save_theme(t, p)
            loaded = load_theme(p)
            self.assertEqual(loaded.preset_id, "sakura")
            self.assertEqual(loaded.corner_radius, 20)
            qss = build_stylesheet(loaded)
            self.assertIn("Vazirmatn", qss)
            self.assertIn("QPushButton#HeroButton", qss)
            self.assertIn("#22C55E", qss)  # semantic green
            self.assertIn("#F59E0B", qss)  # semantic amber
            self.assertIn("#EF4444", qss)  # semantic red
            self.assertIn("20px", qss)
            self.assertEqual(hex_to_rgb("#FFFFFF"), (255, 255, 255))


class CoreLogicTests(unittest.TestCase):
    def test_ltr_isolate(self) -> None:
        self.assertEqual(ltr_isolate(""), "")
        wrapped = ltr_isolate("@AniPlus_Solo_Leveling_Ch05.zip")
        self.assertTrue(wrapped.startswith(LRI) and wrapped.endswith(PDI))

    def test_preview_row_never_prechecks_error_or_unchanged(self) -> None:
        err = PreviewRow("a.mkv", "b.mkv", status="error", checked=True)
        same = PreviewRow("a.mkv", "a.mkv", status="unchanged", checked=True)
        ok = PreviewRow("a.mkv", "b.mkv", status="ready", checked=True)
        self.assertFalse(err.checked)
        self.assertFalse(same.checked)
        self.assertTrue(ok.checked)

    def test_filter_preview_rows(self) -> None:
        rows = [
            PreviewRow("Naruto_01.mkv", "@AniPlus_Naruto_1080p_HardSub_Ep01.mkv", status="ready"),
            PreviewRow("OnePiece_01.mkv", "OnePiece_01.mkv", status="unchanged"),
            PreviewRow("bad_file.zip", "—", status="error", detail="0 byte"),
            PreviewRow("Solo_05.zip", "@AniPlus_Solo_Ch05.zip", status="warning"),
        ]
        self.assertEqual(filter_preview_rows(rows, "", "all"), [0, 1, 2, 3])
        self.assertEqual(filter_preview_rows(rows, "", "changed"), [0])
        self.assertEqual(filter_preview_rows(rows, "", "error"), [2])
        self.assertEqual(filter_preview_rows(rows, "solo", "all"), [3])

    def test_channel_validation_and_normalization(self) -> None:
        self.assertEqual(normalize_channel_input("https://t.me/s/AnimotionArt/"), "AnimotionArt")
        self.assertEqual(normalize_channel_input("-۱۰۰۱۲۳۴۵۶۷۸۹۰"), "-1001234567890")
        ok, norm, kind = validate_channel("@NewAnimeChannel", ["AnimotionArt"])
        self.assertTrue(ok)
        self.assertEqual((norm, kind), ("NewAnimeChannel", "username"))

        ok_bot, _, code_bot = validate_channel("MyHelperBot", [])
        self.assertFalse(ok_bot)
        self.assertEqual(code_bot, "bot")

        ok_dup, _, code_dup = validate_channel("animotionart", ["AnimotionArt"])
        self.assertFalse(ok_dup)
        self.assertEqual(code_dup, "duplicate")

    def test_save_channels_preserves_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "telegram_config.json"
            cfg_path.write_text(
                json.dumps({
                    "api_id": 123456,
                    "api_hash": "super_secret_hash",
                    "proxy": {"host": "127.0.0.1", "port": 1080},
                    "channels": ["AnimotionArt", "ChanA"],
                    "custom_flag": True,
                }),
                encoding="utf-8",
            )
            items, has_auth = load_channels_safe(cfg_path, defaults=["AnimotionArt", "ChanB"])
            self.assertTrue(has_auth)
            self.assertNotIn("api_hash", json.dumps(items))
            items[1]["enabled"] = False
            items.append({"id": "ChanC", "enabled": True})
            active, disabled = save_channels_preserve_secrets(items, cfg_path)
            self.assertEqual((active, disabled), (2, 1))
            saved = json.loads(cfg_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["api_id"], 123456)
            self.assertEqual(saved["api_hash"], "super_secret_hash")
            self.assertEqual(saved["proxy"], {"host": "127.0.0.1", "port": 1080})
            self.assertTrue(saved["custom_flag"])
            self.assertEqual(saved["channels"], ["AnimotionArt", "ChanC"])
            self.assertEqual(saved["disabled_channels"], ["ChanA"])

    def test_autopilot_settings_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "autopilot.json"
            save_autopilot_settings({"new_in": "D:/DL", "clean": True, "covers": False}, p)
            loaded = load_autopilot_settings(p)
            self.assertEqual(loaded["new_in"], "D:/DL")
            self.assertTrue(loaded["clean"])
            self.assertFalse(loaded["covers"])

    def test_redact_sensitive_line(self) -> None:
        self.assertIn("مخفی شد", redact_sensitive_line("api_hash = abcdef123456"))
        self.assertEqual(redact_sensitive_line("Moving file A -> B"), "Moving file A -> B")

    def test_parse_output_and_commands_and_csv(self) -> None:
        lines = [
            "Solo.05.zip",
            "  -> @AniPlus_Solo_Ch05.zip",
            "broken_file.mkv (0 byte)",
            "warning: duplicate name found",
            "old.mkv -> new.mkv",
        ]
        rows = parse_script_output_to_rows(lines, kind="unify")
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0].new_name, "@AniPlus_Solo_Ch05.zip")
        self.assertEqual(rows[1].status, "error")
        self.assertEqual(rows[2].status, "warning")
        self.assertEqual(rows[3].status, "ready")

        args = build_anime_command_args(
            "autopilot", "D:/Anime", go=False, options={"new_in": "D:/New", "clean": True, "fetch": False}
        )
        self.assertEqual(args[0], "autopilot")
        self.assertNotIn("--go", args)
        self.assertIn("--new-in", args)
        self.assertIn("--clean", args)
        self.assertIn("--no-fetch", args)

        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "report.csv"
            count = export_rows_csv(rows, csv_path)
            self.assertEqual(count, 4)
            self.assertTrue(csv_path.read_text(encoding="utf-8-sig").startswith("نام قدیم"))


if __name__ == "__main__":
    unittest.main()
