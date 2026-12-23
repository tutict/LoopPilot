"""Regression tests for v1.3.2 cross-platform Skill & Plugin marketplace manifests."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import struct
import subprocess
import unittest

from test_distribution import _expand_official_manifest

ROOT = Path(__file__).resolve().parents[1]


class V132PlatformManifestTests(unittest.TestCase):
    def test_claude_and_codex_manifests_parse_and_match_version(self) -> None:
        version = (ROOT / "distribution" / "version.txt").read_text(encoding="utf-8").strip()
        claude_plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        claude_market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        codex_plugin = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        codex_market = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))

        self.assertEqual(claude_plugin["name"], "loop-pilot")
        self.assertEqual(claude_plugin["version"], version)
        self.assertEqual(claude_plugin["skills"], ["./"])

        self.assertEqual(claude_market["name"], "looppilot")
        self.assertEqual(claude_market["metadata"]["version"], version)
        self.assertEqual(len(claude_market["plugins"]), 1)
        entry = claude_market["plugins"][0]
        self.assertEqual(entry["name"], "loop-pilot")
        self.assertEqual(entry["version"], version)
        self.assertEqual(entry["source"], "./")
        # Must not duplicate skills with strict=false alongside .claude-plugin/plugin.json
        self.assertNotIn("skills", entry)
        self.assertNotIn("strict", entry)

        self.assertEqual(codex_plugin["name"], "loop-pilot")
        self.assertEqual(codex_plugin["version"], version)
        self.assertEqual(codex_plugin["skills"], "./")
        self.assertEqual(codex_plugin["interface"]["displayName"], "LoopPilot")

        self.assertEqual(codex_market["name"], "looppilot")
        self.assertEqual(codex_market["plugins"][0]["name"], "loop-pilot")
        self.assertEqual(codex_market["plugins"][0]["source"], {"source": "local", "path": "./"})

    def test_plugin_icon_is_valid_square_png_within_directory_bounds(self) -> None:
        icon_path = ROOT / ".claude-plugin" / "icon.png"
        self.assertTrue(icon_path.is_file())
        data = icon_path.read_bytes()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertLess(len(data), 2 * 1024 * 1024)
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual(width, height)
        self.assertGreaterEqual(width, 512)
        self.assertLessEqual(width, 2048)

    def test_marketplace_manifests_stay_excluded_from_79_file_native_payload(self) -> None:
        payload = set(_expand_official_manifest())
        self.assertEqual(len(payload), 77)
        self.assertIn("docs/protocol-constitution.md", payload)
        for rel in (
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            ".claude-plugin/icon.png",
            ".codex-plugin/plugin.json",
            ".agents/plugins/marketplace.json",
            "INSTALLATION-VALIDATION.md",
            "docs/project-closure.md",
            "docs/v1-migration.md",
        ):
            self.assertNotIn(rel, payload)

    def test_readmes_include_one_command_installers_and_referral_note(self) -> None:
        en = (ROOT / "README.md").read_text(encoding="utf-8")
        zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        for text in (en, zh):
            self.assertIn("npx skills add tutict/LoopPilot", text)
            self.assertIn("/plugin install loop-pilot --marketplace tutict/LoopPilot", text)
            self.assertIn("claude plugin marketplace add tutict/LoopPilot", text)
        self.assertIn("如果skill对你的项目有帮助的话，欢迎给我介绍工作", zh)
        self.assertIn("如果这个 Skill 对你的项目有帮助的话，欢迎给我介绍工作", en)

    def test_claude_plugin_validate_passes_when_cli_available(self) -> None:
        claude_exe = shutil.which("claude")
        if not claude_exe:
            self.skipTest("claude CLI not installed on this runner")
        for args in (
            [claude_exe, "plugin", "validate", "--strict", str(ROOT)],
            [claude_exe, "plugin", "validate", "--profile", "directory", "--strict", str(ROOT / ".claude-plugin" / "plugin.json")],
        ):
            proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            self.assertEqual(0, proc.returncode, f"Command {args} failed:\n{proc.stdout}\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
