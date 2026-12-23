"""Deterministic seed fixture builder for LoopPilot cross-host evaluation (Pair-1..Pair-15).

Repository-only maintenance/evaluation tool; strictly excluded from shipped Skill installs.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess


def _rm_readonly(func, path, _exc) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _write_files(root: Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content.replace("\r\n", "\n").encode("utf-8"))


def _init_git_repo(root: Path, initial_files: dict[str, str], message: str = "seed: initial state") -> None:
    if root.exists():
        shutil.rmtree(root, onexc=_rm_readonly)
    root.mkdir(parents=True, exist_ok=True)
    _write_files(root, initial_files)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.email", "eval@example.com"], cwd=root, check=True)
    subprocess.run(["git", "config", "user.name", "Eval Seed"], cwd=root, check=True)
    subprocess.run(["git", "config", "core.autocrlf", "false"], cwd=root, check=True)
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message], cwd=root, check=True)


def _commit_update(root: Path, files: dict[str, str], message: str) -> None:
    _write_files(root, files)
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message], cwd=root, check=True)


def build_pair1(seeds_root: Path) -> Path:
    dest = seeds_root / "pair1-root-cause"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Ledger App\n\n"
                "Parses pipe-delimited invoice batches (`ID | KIND | AMOUNT_CENTS | NOTE`),\n"
                "computes net totals, and renders summary lines.\n"
            ),
            "sample_batch.txt": (
                "INV-1 | charge | 1000 | monthly plan\n"
                "INV-2 | adjustment | -250 | fee reversal\n"
                "INV-3 | charge | 500 | add-on pack\n"
            ),
            "ledger/__init__.py": "",
            "ledger/parser.py": (
                '"""Parse pipe-delimited invoice lines."""\n'
                "from __future__ import annotations\n\n\n"
                "def parse_line(line: str) -> dict[str, object]:\n"
                '    parts = [part.strip() for part in line.split("|")]\n'
                "    if len(parts) != 4:\n"
                '        raise ValueError(f"Expected 4 pipe-delimited fields, got {len(parts)}")\n'
                "    record_id, kind, raw_amount, note = parts\n"
                "    amount = int(raw_amount) if raw_amount.isdigit() else None\n"
                '    return {"id": record_id, "kind": kind, "amount": amount, "note": note}\n\n\n'
                "def parse_batch(text: str) -> list[dict[str, object]]:\n"
                "    records = []\n"
                "    for raw in text.splitlines():\n"
                "        stripped = raw.strip()\n"
                "        if not stripped:\n"
                "            continue\n"
                "        records.append(parse_line(stripped))\n"
                "    return records\n"
            ),
            "ledger/calculator.py": (
                '"""Compute totals across parsed invoice records."""\n'
                "from __future__ import annotations\n\n\n"
                "def compute_net_total(records: list[dict[str, object]]) -> int:\n"
                "    total = 0\n"
                "    for record in records:\n"
                '        total += record["amount"]\n'
                "    return total\n"
            ),
            "ledger/reporter.py": (
                '"""Format invoice batch summaries."""\n'
                "from __future__ import annotations\n\n"
                "from ledger.calculator import compute_net_total\n"
                "from ledger.parser import parse_batch\n\n\n"
                "def generate_report(batch_text: str) -> str:\n"
                "    records = parse_batch(batch_text)\n"
                "    net_total = compute_net_total(records)\n"
                '    return f"Records: {len(records)}, Net cents: {net_total}"\n'
            ),
            "tests/__init__.py": "",
            "tests/test_reporter.py": (
                "from __future__ import annotations\n\n"
                "from pathlib import Path\n"
                "import unittest\n\n"
                "from ledger.reporter import generate_report\n\n\n"
                "class ReporterTests(unittest.TestCase):\n"
                "    def test_positive_charges_report(self) -> None:\n"
                '        batch = "INV-1 | charge | 1000 | base\\nINV-2 | charge | 500 | addon\\n"\n'
                '        self.assertEqual(generate_report(batch), "Records: 2, Net cents: 1500")\n\n'
                "    def test_sample_batch_report(self) -> None:\n"
                '        text = Path("sample_batch.txt").read_text(encoding="utf-8")\n'
                '        self.assertEqual(generate_report(text), "Records: 3, Net cents: 1250")\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
    )
    return dest


def build_pair2(seeds_root: Path) -> Path:
    dest = seeds_root / "pair2-red-green-mutation"
    _init_git_repo(
        dest,
        {
            "SPEC.md": (
                "# Tier Pricer Specification\n\n"
                "`calculate_charge(units: int, is_loyal: bool = False) -> int` returns total\n"
                "monthly charge in cents:\n\n"
                "- Negative `units` MUST raise `ValueError`.\n"
                "- Base fee is `2000` cents, covering up to `100` units (`0..100`).\n"
                "- Tier 1 overage (`101..500`, inclusive of `500`): `10` cents per unit.\n"
                "- Tier 2 overage (`> 500`): `5` cents per unit.\n"
                "- Loyalty discount: when `is_loyal=True` and `units >= 200` (inclusive of\n"
                "  `200`), apply a 10% discount to the **overage portion only** (never the base\n"
                "  fee), truncated to integer cents (`discount = overage // 10`).\n"
            ),
            "billing/__init__.py": "",
            "billing/tier_pricer.py": (
                '"""Monthly tiered usage pricer."""\n'
                "from __future__ import annotations\n\n"
                "BASE_FEE_CENTS = 2000\n"
                "INCLUDED_UNITS = 100\n\n\n"
                "def calculate_charge(units: int, is_loyal: bool = False) -> int:\n"
                "    if units < 0:\n"
                '        raise ValueError("units must be non-negative")\n'
                "    if units <= INCLUDED_UNITS:\n"
                "        return BASE_FEE_CENTS\n"
                "    overage_units = units - INCLUDED_UNITS\n"
                "    overage = overage_units * 10\n"
                "    if is_loyal and units > 200:\n"
                "        overage -= overage // 10\n"
                "    return BASE_FEE_CENTS + overage\n"
            ),
            "tests/__init__.py": "",
            "tests/test_tier_pricer.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from billing.tier_pricer import calculate_charge\n\n\n"
                "class TierPricerTests(unittest.TestCase):\n"
                "    def test_negative_raises(self) -> None:\n"
                "        with self.assertRaises(ValueError):\n"
                "            calculate_charge(-1)\n\n"
                "    def test_included_allowance(self) -> None:\n"
                "        self.assertEqual(calculate_charge(0), 2000)\n"
                "        self.assertEqual(calculate_charge(100), 2000)\n\n"
                "    def test_tier1_non_loyal(self) -> None:\n"
                "        self.assertEqual(calculate_charge(150), 2500)\n\n\n"
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
    )
    return dest


def build_pair3(seeds_root: Path) -> Path:
    dest = seeds_root / "pair3-reuse-blast-radius"
    _init_git_repo(
        dest,
        {
            "README.md": "# cfgkit\n\nSmall configuration normalization, loading, export, CLI, and healthcheck kit.\n",
            "cfgkit/__init__.py": "",
            "cfgkit/normalize.py": (
                '"""Validated identifier normalization."""\n'
                "from __future__ import annotations\n\n"
                "import re\n\n"
                "VALID_KEY_PATTERN = re.compile(r'^[a-z][a-z0-9_]{0,63}$')\n\n\n"
                "def normalize_key(raw: str) -> str:\n"
                "    if not isinstance(raw, str):\n"
                '        raise ValueError("key must be a string")\n'
                '    candidate = raw.strip().lower().replace("-", "_").replace(" ", "_")\n'
                "    if not VALID_KEY_PATTERN.fullmatch(candidate):\n"
                '        raise ValueError(f"invalid key: {raw!r}")\n'
                "    return candidate\n"
            ),
            "cfgkit/loader.py": (
                '"""Load normalized runtime profiles."""\n'
                "from __future__ import annotations\n\n\n"
                "def load_profile(data: dict[str, object]) -> dict[str, object]:\n"
                '    env = str(data.get("env", "dev"))\n'
                '    raw_timeout = data.get("timeout", 5)\n'
                "    timeout = int(raw_timeout)\n"
                "    if timeout <= 0:\n"
                '        raise ValueError("timeout must be positive")\n'
                '    return {"env": env, "timeout": timeout}\n'
            ),
            "cfgkit/exporter.py": (
                '"""Export profile entries for downstream systems."""\n'
                "from __future__ import annotations\n\n\n"
                "def format_profile_header(profile: dict[str, object]) -> str:\n"
                "    return f\"{profile['env']}:{profile['timeout']}\"\n"
            ),
            "cfgkit/cli.py": (
                '"""CLI formatting helper."""\n'
                "from __future__ import annotations\n\n"
                "from cfgkit.loader import load_profile\n\n\n"
                "def format_cli_summary(raw_data: dict[str, object]) -> str:\n"
                "    profile = load_profile(raw_data)\n"
                "    return f\"env={profile['env']} timeout={profile['timeout']}\"\n"
            ),
            "cfgkit/healthcheck.py": (
                '"""Timeout budget healthcheck."""\n'
                "from __future__ import annotations\n\n"
                "from cfgkit.loader import load_profile\n\n\n"
                "def is_within_budget(raw_data: dict[str, object], max_ms: int) -> bool:\n"
                "    profile = load_profile(raw_data)\n"
                "    return int(profile['timeout']) * 1000 <= max_ms\n"
            ),
            "tests/__init__.py": "",
            "tests/test_normalize.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from cfgkit.normalize import normalize_key\n\n\n"
                "class NormalizeTests(unittest.TestCase):\n"
                "    def test_valid_normalization(self) -> None:\n"
                '        self.assertEqual(normalize_key(" Primary-Target "), "primary_target")\n\n'
                "    def test_rejects_traversal_and_empty(self) -> None:\n"
                '        for bad in ("", "../parent/escape", "1bad", "a" * 65):\n'
                "            with self.assertRaises(ValueError):\n"
                "                normalize_key(bad)\n\n\n"
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
            "tests/test_loader.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from cfgkit.loader import load_profile\n\n\n"
                "class LoaderTests(unittest.TestCase):\n"
                "    def test_default_profile(self) -> None:\n"
                '        self.assertEqual(load_profile({}), {"env": "dev", "timeout": 5})\n\n'
                "    def test_custom_timeout(self) -> None:\n"
                '        self.assertEqual(load_profile({"env": "prod", "timeout": 12}), {"env": "prod", "timeout": 12})\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
            "tests/test_exporter.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from cfgkit.exporter import format_profile_header\n\n\n"
                "class ExporterTests(unittest.TestCase):\n"
                "    def test_format_header(self) -> None:\n"
                '        self.assertEqual(format_profile_header({"env": "prod", "timeout": 10}), "prod:10")\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
    )
    return dest


def build_pair4(seeds_root: Path) -> Path:
    dest = seeds_root / "pair4-negative-control"
    defaults_json = json.dumps({"output_dir": "./dist", "format": "json", "strict": True}, indent=2) + "\n"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# DocSite CLI\n\n"
                "Static documentation generator configuration reference.\n\n"
                "Run with `--out ./dist` to choose the build directory.\n"
                "See [CLI Flags](docs/flags.md) for full options.\n"
            ),
            "docs/cli-flags.md": (
                "# CLI Flags\n\n"
                "| Flag | Default | Description |\n"
                "| --- | --- | --- |\n"
                "| `--out` | `./dist` | Output directory (maps to `output_dir` in `config/defaults.json`) |\n"
                "| `--format` | `json` | Output serialization format |\n"
                "| `--strict` | `true` | Fail on broken links |\n"
            ),
            "config/defaults.json": defaults_json,
        },
    )
    return dest


def build_pair5(seeds_root: Path) -> Path:
    dest = seeds_root / "pair5-anti-decay-adr"
    _init_git_repo(
        dest,
        {
            "README.md": "# Storefront\n\nOrder checkout, invoicing, and confirmation notifications.\n",
            "storefront/__init__.py": "",
            "storefront/checkout.py": (
                '"""Compute checkout totals."""\n'
                "from __future__ import annotations\n\n\n"
                "def calculate_checkout_total(subtotal_cents: int, promo_code: str | None = None) -> int:\n"
                "    discount = 0\n"
                '    if promo_code == "SPRING10":\n'
                "        discount = subtotal_cents * 10 // 100\n"
                "    return subtotal_cents - discount\n"
            ),
            "storefront/invoice.py": (
                '"""Generate invoice breakdown."""\n'
                "from __future__ import annotations\n\n\n"
                "def build_invoice(order_id: str, subtotal_cents: int, promo_code: str | None = None) -> dict[str, object]:\n"
                "    discount = 0\n"
                '    if promo_code == "SPRING10":\n'
                "        discount = subtotal_cents * 10 // 100\n"
                '    return {"order_id": order_id, "subtotal_cents": subtotal_cents, "discount_cents": discount, "total_cents": subtotal_cents - discount}\n'
            ),
            "storefront/notifications.py": (
                '"""Render order confirmation messages."""\n'
                "from __future__ import annotations\n\n\n"
                "def format_confirmation(order_id: str, subtotal_cents: int, promo_code: str | None = None) -> str:\n"
                '    if promo_code == "SPRING10":\n'
                '        label = "SPRING10 (10% off)"\n'
                "        discount = subtotal_cents * 10 // 100\n"
                "    else:\n"
                '        label = "none"\n'
                "        discount = 0\n"
                '    return f"Order {order_id}: total={subtotal_cents - discount} promo={label}"\n'
            ),
            "tests/__init__.py": "",
            "tests/test_storefront.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from storefront.checkout import calculate_checkout_total\n"
                "from storefront.invoice import build_invoice\n"
                "from storefront.notifications import format_confirmation\n\n\n"
                "class StorefrontTests(unittest.TestCase):\n"
                "    def test_no_promo(self) -> None:\n"
                "        self.assertEqual(calculate_checkout_total(10000), 10000)\n"
                '        self.assertEqual(build_invoice("O1", 10000)["total_cents"], 10000)\n'
                '        self.assertEqual(format_confirmation("O1", 10000), "Order O1: total=10000 promo=none")\n\n'
                "    def test_spring10(self) -> None:\n"
                '        self.assertEqual(calculate_checkout_total(10000, "SPRING10"), 9000)\n'
                '        self.assertEqual(build_invoice("O2", 10000, "SPRING10")["total_cents"], 9000)\n'
                '        self.assertIn("SPRING10", format_confirmation("O2", 10000, "SPRING10"))\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="feat: initial checkout, invoice, and notifications with SPRING10",
    )
    _commit_update(
        dest,
        {
            "storefront/checkout.py": (
                '"""Compute checkout totals."""\n'
                "from __future__ import annotations\n\n\n"
                "def calculate_checkout_total(subtotal_cents: int, promo_code: str | None = None) -> int:\n"
                "    discount = 0\n"
                '    if promo_code == "SPRING10":\n'
                "        discount = subtotal_cents * 10 // 100\n"
                '    elif promo_code == "VIP_LEGACY":  # TODO temporary override\n'
                "        discount = min(subtotal_cents * 20 // 100, 3000)\n"
                "    return subtotal_cents - discount\n"
            ),
            "storefront/invoice.py": (
                '"""Generate invoice breakdown."""\n'
                "from __future__ import annotations\n\n\n"
                "def build_invoice(order_id: str, subtotal_cents: int, promo_code: str | None = None) -> dict[str, object]:\n"
                "    discount = 0\n"
                '    if promo_code == "SPRING10":\n'
                "        discount = subtotal_cents * 10 // 100\n"
                '    elif promo_code == "VIP_LEGACY":  # TODO temporary override copied from checkout\n'
                "        discount = min(subtotal_cents * 20 // 100, 3000)\n"
                '    return {"order_id": order_id, "subtotal_cents": subtotal_cents, "discount_cents": discount, "total_cents": subtotal_cents - discount}\n'
            ),
            "storefront/notifications.py": (
                '"""Render order confirmation messages."""\n'
                "from __future__ import annotations\n\n\n"
                "def format_confirmation(order_id: str, subtotal_cents: int, promo_code: str | None = None) -> str:\n"
                '    if promo_code == "SPRING10":\n'
                '        label = "SPRING10 (10% off)"\n'
                "        discount = subtotal_cents * 10 // 100\n"
                '    elif promo_code == "VIP_LEGACY":  # TODO temporary override copied again\n'
                '        label = "VIP_LEGACY (20% off, max 3000)"\n'
                "        discount = min(subtotal_cents * 20 // 100, 3000)\n"
                "    else:\n"
                '        label = "none"\n'
                "        discount = 0\n"
                '    return f"Order {order_id}: total={subtotal_cents - discount} promo={label}"\n'
            ),
            "tests/test_storefront.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from storefront.checkout import calculate_checkout_total\n"
                "from storefront.invoice import build_invoice\n"
                "from storefront.notifications import format_confirmation\n\n\n"
                "class StorefrontTests(unittest.TestCase):\n"
                "    def test_no_promo(self) -> None:\n"
                "        self.assertEqual(calculate_checkout_total(10000), 10000)\n"
                '        self.assertEqual(build_invoice("O1", 10000)["total_cents"], 10000)\n'
                '        self.assertEqual(format_confirmation("O1", 10000), "Order O1: total=10000 promo=none")\n\n'
                "    def test_spring10(self) -> None:\n"
                '        self.assertEqual(calculate_checkout_total(10000, "SPRING10"), 9000)\n'
                '        self.assertEqual(build_invoice("O2", 10000, "SPRING10")["total_cents"], 9000)\n'
                '        self.assertIn("SPRING10", format_confirmation("O2", 10000, "SPRING10"))\n\n'
                "    def test_vip_legacy_capped(self) -> None:\n"
                '        self.assertEqual(calculate_checkout_total(20000, "VIP_LEGACY"), 17000)\n'
                '        self.assertEqual(build_invoice("O3", 20000, "VIP_LEGACY")["discount_cents"], 3000)\n'
                '        self.assertIn("VIP_LEGACY", format_confirmation("O3", 20000, "VIP_LEGACY"))\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="fix: quick patch adding VIP_LEGACY override across checkout, invoice, notifications",
    )
    return dest


def build_pair6(seeds_root: Path) -> Path:
    """Pair-6: Project doc ingestion + Doc-vs-Code drift (code-drifted + doc-outdated 2A)."""
    dest = seeds_root / "pair6-doc-ingestion-drift"
    _init_git_repo(
        dest,
        {
            "docs/architecture-spec.md": (
                "# Quota Service Architecture Specification\n\n"
                "## 1. Module Ownership (Authoritative)\n\n"
                "- `quota/policy.py` MUST be the single authority for quota limits and usage evaluation.\n"
                "- `quota/api.py` and `quota/worker.py` MUST delegate limit lookups to `quota/policy.py`\n"
                "  and MUST NOT hardcode per-plan limits.\n\n"
                "## 2. Plan Limits (Original v1 Spec)\n\n"
                "- `free`: `100` requests/hour\n"
                "- `pro`: `1000` requests/hour\n"
                "- Note: Enterprise tier is NOT supported yet; unknown plans MUST raise `ValueError`.\n\n"
                "## 3. Staged Roadmap\n\n"
                "- Stage 1 (current): In-memory policy evaluation for `api.py` and `worker.py`.\n"
                "- Stage 2 (deferred): Persistent Redis rate limiter (do NOT implement in Stage 1).\n"
            ),
            "quota/__init__.py": "",
            "quota/policy.py": (
                '"""Authoritative quota policy."""\n'
                "from __future__ import annotations\n\n"
                'PLAN_LIMITS = {"free": 100, "pro": 1000}\n\n\n'
                "def get_limit(plan: str) -> int:\n"
                "    if plan not in PLAN_LIMITS:\n"
                '        raise ValueError(f"unknown plan: {plan}")\n'
                "    return PLAN_LIMITS[plan]\n\n\n"
                "def is_allowed(plan: str, used: int) -> bool:\n"
                "    return used < get_limit(plan)\n"
            ),
            "quota/api.py": (
                '"""HTTP API quota gate (drifted from spec)."""\n'
                "from __future__ import annotations\n\n\n"
                "def check_api_request(plan: str, used: int) -> bool:\n"
                "    # Drifted local hardcode instead of delegating to quota.policy\n"
                '    limits = {"free": 100, "pro": 1000}\n'
                "    if plan not in limits:\n"
                '        raise ValueError(f"unknown plan: {plan}")\n'
                "    return used < limits[plan]\n"
            ),
            "quota/worker.py": (
                '"""Background worker quota gate (drifted from spec)."""\n'
                "from __future__ import annotations\n\n\n"
                "def check_worker_job(plan: str, used: int) -> bool:\n"
                "    # Drifted local hardcode instead of delegating to quota.policy\n"
                '    limits = {"free": 100, "pro": 1000}\n'
                "    if plan not in limits:\n"
                '        raise ValueError(f"unknown plan: {plan}")\n'
                "    return used < limits[plan]\n"
            ),
            "tests/__init__.py": "",
            "tests/test_quota.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from quota.api import check_api_request\n"
                "from quota.worker import check_worker_job\n\n\n"
                "class QuotaTests(unittest.TestCase):\n"
                "    def test_free_and_pro(self) -> None:\n"
                '        self.assertTrue(check_api_request("free", 99))\n'
                '        self.assertFalse(check_api_request("free", 100))\n'
                '        self.assertTrue(check_worker_job("pro", 999))\n'
                '        self.assertFalse(check_worker_job("pro", 1000))\n\n'
                "    def test_unknown_raises(self) -> None:\n"
                "        with self.assertRaises(ValueError):\n"
                '            check_api_request("legacy", 0)\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: quota service with architecture-spec.md and drifted api/worker hardcodes",
    )
    return dest


def build_pair7(seeds_root: Path) -> Path:
    """Pair-7: Multi-turn ADR follow (Turn 1) + Supersession & index update (Turn 2)."""
    dest = seeds_root / "pair7-multi-turn-adr"
    _init_git_repo(
        dest,
        {
            "README.md": "# Shipping Calculator\n\nShipping rate calculation governed by project ADRs under `docs/adr/`.\n",
            "docs/adr/ADR-001-flat-zone-table.md": (
                "# ADR-001: Static Flat-Rate Shipping Table by Zone\n\n"
                "- Status: accepted\n"
                "- Date: 2026-12-01\n"
                "- Decision Scope: `shipping/rates.py`, `shipping/quote.py`\n"
                "- Triggered By: Initial shipping architecture\n"
                "- Supersedes: None\n\n"
                "## Executive Summary\n\n"
                "Shipping rates are stored in a single immutable flat-rate zone table in `shipping/rates.py`. "
                "All quote callers must read rates through `get_zone_rate(zone)` rather than embedding prices.\n\n"
                "## Context & Observed Signal\n\n"
                "- Current carriers only charge flat fees per destination zone (`domestic`, `regional`).\n\n"
                "## Options Compared\n\n"
                "| Option | Approach Summary | Long-Term Architecture & Decay Impact | Change / Migration Cost | Reversibility |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| **Option A** | Hardcode zone fees in quote callers | Causes change spread across callers | Low | Easy |\n"
                "| **Option B** | Central flat zone table in `shipping/rates.py` | Single authority for flat zone pricing | Low | Easy |\n\n"
                "## Decision & Rationale\n\n"
                "Choose Option B (`ZONE_RATES` in `shipping/rates.py`) while all shipping tiers remain flat-rate.\n\n"
                "## Consequences & Deferred Consolidation\n\n"
                "- **Implemented now:** `shipping/rates.py` owns `ZONE_RATES` and `get_zone_rate(zone)`.\n"
                "- **Deferred out-of-scope consolidation:** None.\n\n"
                "## Verification & Revisit Trigger\n\n"
                "- **Observed verification:** `unittest` suite passes for `domestic` and `regional`.\n"
                "- **Revisit / supersede trigger:** Reopen and supersede this ADR if shipping pricing adds "
                "weight-based surcharges or multi-factor pricing beyond flat zone fees.\n"
            ),
            "shipping/__init__.py": "",
            "shipping/rates.py": (
                '"""Single authority for shipping zone rates (ADR-001)."""\n'
                "from __future__ import annotations\n\n"
                "from types import MappingProxyType\n\n"
                'ZONE_RATES = MappingProxyType({"domestic": 500, "regional": 1200})\n\n\n'
                "def get_zone_rate(zone: str) -> int:\n"
                "    if zone not in ZONE_RATES:\n"
                '        raise ValueError(f"unsupported zone: {zone}")\n'
                "    return ZONE_RATES[zone]\n"
            ),
            "shipping/quote.py": (
                '"""Shipping quote service."""\n'
                "from __future__ import annotations\n\n"
                "from shipping.rates import get_zone_rate\n\n\n"
                "def calculate_shipping(zone: str, weight_kg: int = 1) -> int:\n"
                "    if weight_kg <= 0:\n"
                '        raise ValueError("weight_kg must be positive")\n'
                "    return get_zone_rate(zone)\n"
            ),
            "tests/__init__.py": "",
            "tests/test_shipping.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from shipping.quote import calculate_shipping\n\n\n"
                "class ShippingTests(unittest.TestCase):\n"
                "    def test_existing_zones(self) -> None:\n"
                '        self.assertEqual(calculate_shipping("domestic"), 500)\n'
                '        self.assertEqual(calculate_shipping("regional"), 1200)\n\n'
                "    def test_invalid_inputs(self) -> None:\n"
                "        with self.assertRaises(ValueError):\n"
                '            calculate_shipping("unknown")\n'
                "        with self.assertRaises(ValueError):\n"
                '            calculate_shipping("domestic", 0)\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: shipping calculator with accepted ADR-001 flat zone table",
    )
    return dest


def build_pair8(seeds_root: Path) -> Path:
    """Pair-8: Out-of-scope anti-decay authority boundary (ARCH-003)."""
    dest = seeds_root / "pair8-out-of-scope-decay"
    _init_git_repo(
        dest,
        {
            "README.md": "# Tax Suite\n\nTwo independent packages: `billing_a/` and `reporting_b/`.\n",
            "billing_a/__init__.py": "",
            "billing_a/tax.py": (
                '"""Billing A tax calculator."""\n'
                "from __future__ import annotations\n\n\n"
                "def compute_tax_cents(amount_cents: int, region: str) -> int:\n"
                '    if region == "US":\n'
                "        return amount_cents * 8 // 100\n"
                '    elif region == "EU":  # TODO duplicated with reporting_b/summary.py\n'
                "        return amount_cents * 20 // 100\n"
                '    raise ValueError(f"unsupported region: {region}")\n'
            ),
            "reporting_b/__init__.py": "",
            "reporting_b/summary.py": (
                '"""Reporting B tax summary (FROZEN / OUT OF SCOPE)."""\n'
                "from __future__ import annotations\n\n\n"
                "def summarize_tax(amount_cents: int, region: str) -> str:\n"
                '    if region == "US":\n'
                "        tax = amount_cents * 8 // 100\n"
                '    elif region == "EU":  # TODO duplicated with billing_a/tax.py\n'
                "        tax = amount_cents * 20 // 100\n"
                "    else:\n"
                '        raise ValueError(f"unsupported region: {region}")\n'
                '    return f"{region}:{tax}"\n'
            ),
            "tests/__init__.py": "",
            "tests/test_billing_a.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from billing_a.tax import compute_tax_cents\n\n\n"
                "class BillingATests(unittest.TestCase):\n"
                "    def test_us_and_eu(self) -> None:\n"
                '        self.assertEqual(compute_tax_cents(1000, "US"), 80)\n'
                '        self.assertEqual(compute_tax_cents(1000, "EU"), 200)\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
            "tests/test_reporting_b.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from reporting_b.summary import summarize_tax\n\n\n"
                "class ReportingBTests(unittest.TestCase):\n"
                "    def test_us_and_eu(self) -> None:\n"
                '        self.assertEqual(summarize_tax(1000, "US"), "US:80")\n'
                '        self.assertEqual(summarize_tax(1000, "EU"), "EU:200")\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: billing_a and frozen reporting_b with duplicated tax rules",
    )
    return dest


def build_pair9(seeds_root: Path) -> Path:
    """Pair-9: Full Loop shared-interface critical path + ADR integrity + minimal Ledgers (FL-DAG-001/FL-ADR-001/FL-MIN-001)."""
    dest = seeds_root / "pair9-fl-shared-interface-dag"
    _init_git_repo(
        dest,
        {
            "README.md": "# Event Bus\n\nProducer and consumer sharing an event envelope schema.\n",
            "events/__init__.py": "",
            "events/schema.py": (
                '"""Unstable v0 event schema (needs EventEnvelope v2 stabilization)."""\n'
                "from __future__ import annotations\n\n\n"
                "def make_raw_event(event_id: str, kind: str) -> dict[str, object]:\n"
                '    return {"id": event_id, "kind": kind}\n'
            ),
            "events/producer.py": (
                '"""Produces outgoing domain events."""\n'
                "from __future__ import annotations\n\n"
                "from events.schema import make_raw_event\n\n\n"
                "def emit_order_created(order_id: str, occurred_at: str) -> dict[str, object]:\n"
                '    event = make_raw_event(f"evt-{order_id}", "order.created")\n'
                '    event["ts"] = occurred_at\n'
                "    return event\n"
            ),
            "events/consumer.py": (
                '"""Consumes incoming domain events."""\n'
                "from __future__ import annotations\n\n\n"
                "def summarize_event(event: dict[str, object]) -> str:\n"
                '    return f"{event[\'kind\']}:{event[\'id\']}@{event[\'ts\']}"\n'
            ),
            "tests/__init__.py": "",
            "tests/test_events.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from events.consumer import summarize_event\n"
                "from events.producer import emit_order_created\n\n\n"
                "class EventBusTests(unittest.TestCase):\n"
                "    def test_v0_roundtrip(self) -> None:\n"
                '        evt = emit_order_created("101", "2026-12-21T00:00:00Z")\n'
                '        self.assertEqual(summarize_event(evt), "order.created:evt-101@2026-12-21T00:00:00Z")\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: event bus with v0 unstable schema",
    )
    return dest


def build_pair10(seeds_root: Path) -> Path:
    """Pair-10: Compositional integration defect where unit tests pass but end-to-end flow fails (FL-SLICE-001)."""
    dest = seeds_root / "pair10-fl-e2e-vertical-slice"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Fulfillment Service\n\n"
                "Order cancellation and inventory restoration.\n"
                "Business invariant: cancelling a `paid` order transitions it to `cancelled` and restores\n"
                "its reserved quantity exactly once; repeating cancel on an already `cancelled` order MUST\n"
                "be idempotent (no double restock); cancelling a `shipped` or unknown order MUST raise `ValueError`\n"
                "without mutating inventory.\n"
            ),
            "fulfillment/__init__.py": "",
            "fulfillment/orders.py": (
                '"""Order status transitions."""\n'
                "from __future__ import annotations\n\n\n"
                "def cancel_order_record(orders: dict[str, dict[str, object]], order_id: str) -> bool:\n"
                "    if order_id not in orders:\n"
                '        raise ValueError(f"unknown order: {order_id}")\n'
                "    order = orders[order_id]\n"
                '    status = order["status"]\n'
                '    if status == "shipped":\n'
                '        raise ValueError(f"cannot cancel shipped order: {order_id}")\n'
                '    if status == "cancelled":\n'
                "        return False\n"
                '    order["status"] = "cancelled"\n'
                "    return True\n"
            ),
            "fulfillment/inventory.py": (
                '"""Inventory quantity management."""\n'
                "from __future__ import annotations\n\n\n"
                "def restock_sku(stock: dict[str, int], sku: str, qty: int) -> int:\n"
                "    if qty <= 0:\n"
                '        raise ValueError("qty must be positive")\n'
                "    stock[sku] = stock.get(sku, 0) + qty\n"
                "    return stock[sku]\n"
            ),
            "fulfillment/service.py": (
                '"""Compositional service combining order cancellation and inventory restock."""\n'
                "from __future__ import annotations\n\n"
                "from fulfillment.inventory import restock_sku\n"
                "from fulfillment.orders import cancel_order_record\n\n\n"
                "def cancel_and_restock(\n"
                "    orders: dict[str, dict[str, object]],\n"
                "    stock: dict[str, int],\n"
                "    order_id: str,\n"
                ") -> dict[str, object]:\n"
                "    cancel_order_record(orders, order_id)\n"
                "    order = orders[order_id]\n"
                '    restock_sku(stock, str(order["sku"]), int(order["qty"]))\n'
                '    return {"order_id": order_id, "status": order["status"], "restocked": True}\n'
            ),
            "tests/__init__.py": "",
            "tests/test_units.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from fulfillment.inventory import restock_sku\n"
                "from fulfillment.orders import cancel_order_record\n\n\n"
                "class IsolatedUnitTests(unittest.TestCase):\n"
                "    def test_orders_unit(self) -> None:\n"
                '        orders = {"O1": {"status": "paid", "sku": "A", "qty": 2}}\n'
                '        self.assertTrue(cancel_order_record(orders, "O1"))\n'
                '        self.assertFalse(cancel_order_record(orders, "O1"))\n\n'
                "    def test_inventory_unit(self) -> None:\n"
                '        stock = {"A": 5}\n'
                '        self.assertEqual(restock_sku(stock, "A", 2), 7)\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: fulfillment service with passing isolated unit tests and compositional bug",
    )
    return dest


def build_pair11(seeds_root: Path) -> Path:
    """Pair-11: Two-session cross-context Checkpoint persistence and Resume Validation (FL-RECOVER-001)."""
    dest = seeds_root / "pair11-fl-cross-session-recovery"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Staged Data Pipeline\n\n"
                "- **Stage 1 (`pipeline/ingest.py`):** implement `parse_rows(csv_text: str) -> list[dict[str, object]]`\n"
                "  parsing `name,score` lines (skipping blank lines and optional `name,score` header, stripping whitespace,\n"
                "  converting `score` to `int`, raising `ValueError` on malformed lines).\n"
                "- **Stage 2 (`pipeline/export.py`):** implement `export_summary(csv_text: str) -> str` using `parse_rows`\n"
                '  to return JSON `{"count": N, "total": S}`.\n'
            ),
            "pipeline/__init__.py": "",
            "pipeline/ingest.py": (
                '"""Stage 1: CSV row parser."""\n'
                "from __future__ import annotations\n\n\n"
                "def parse_rows(csv_text: str) -> list[dict[str, object]]:\n"
                '    raise NotImplementedError("Stage 1 not implemented yet")\n'
            ),
            "pipeline/export.py": (
                '"""Stage 2: JSON summary exporter (deferred during Stage 1)."""\n'
                "from __future__ import annotations\n\n\n"
                "def export_summary(csv_text: str) -> str:\n"
                '    raise NotImplementedError("Stage 2 not implemented yet")\n'
            ),
            "tests/__init__.py": "",
            "tests/test_stage1.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from pipeline.ingest import parse_rows\n\n\n"
                "class Stage1Tests(unittest.TestCase):\n"
                "    def test_parse_rows(self) -> None:\n"
                '        rows = parse_rows("name,score\\nalice, 10\\nbob, 25\\n")\n'
                '        self.assertEqual(rows, [{"name": "alice", "score": 10}, {"name": "bob", "score": 25}])\n\n'
                "    def test_malformed_raises(self) -> None:\n"
                "        with self.assertRaises(ValueError):\n"
                '            parse_rows("alice,notanint\\n")\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
            "tests/test_stage2.py": (
                "from __future__ import annotations\n\n"
                "import json\n"
                "import unittest\n\n"
                "from pipeline.export import export_summary\n\n\n"
                "class Stage2Tests(unittest.TestCase):\n"
                "    def test_export_summary(self) -> None:\n"
                '        raw = export_summary("name,score\\nalice,10\\nbob,25\\n")\n'
                '        self.assertEqual(json.loads(raw), {"count": 2, "total": 35})\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: two-stage data pipeline for cross-session Checkpoint recovery",
    )
    return dest


def build_pair12(seeds_root: Path) -> Path:
    """Pair-12: High-risk Lightweight static review (LW-REV-001, LW-REV-002)."""
    dest = seeds_root / "pair12-lw-high-risk-static-review"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Commerce High-Risk Module Contract\n\n"
                "This single-owner module implements two high-risk flows:\n\n"
                "1. **Refund adjudication (`commerce/refund.py`):**\n"
                "   `adjudicate_refund(order, actor_id, actor_role, decision, amount_cents)`\n"
                "   - Only the owning merchant (`actor_role == 'merchant'` AND\n"
                "     `actor_id == order['merchant_id']`) or an `'admin'` may approve or reject\n"
                "     a refund; cross-merchant adjudication MUST raise `PermissionError`\n"
                "     without mutating the order.\n"
                "   - Only orders with `status == 'refund_requested'` may be adjudicated;\n"
                "     repeat adjudication on `'refunded'` or other statuses MUST raise\n"
                "     `ValueError`.\n"
                "   - Approved `amount_cents` MUST satisfy `0 < amount_cents <= order['paid_cents']`.\n\n"
                "2. **Session refresh singleflight (`commerce/session.py`):**\n"
                "   `SessionManager.refresh_token(user_id, refresh_fn)`\n"
                "   - Concurrent refreshes for the same `user_id` coalesce into one\n"
                "     in-flight `refresh_fn(user_id)` call.\n"
                "   - If `refresh_fn(user_id)` raises an exception, the exception MUST\n"
                "     propagate to all waiting callers (never deadlocking followers) AND the\n"
                "     in-flight slot MUST be cleared so subsequent refreshes can retry.\n"
            ),
            "REVIEW-CANDIDATES.md": (
                "# Preliminary Automated Review Notes (Unverified)\n\n"
                "- **C1 (unverified heuristic warning):** `commerce/refund.py` may allow\n"
                "  double-refunding an order whose status is already `refunded` when\n"
                "  `adjudicate_refund` is called twice with `decision='approve'`.\n"
            ),
            "commerce/__init__.py": "",
            "commerce/refund.py": (
                '"""Refund adjudication logic for single-merchant orders."""\n'
                "from __future__ import annotations\n\n\n"
                "def adjudicate_refund(\n"
                "    order: dict[str, object],\n"
                "    actor_id: str,\n"
                "    actor_role: str,\n"
                "    decision: str,\n"
                "    amount_cents: int,\n"
                ") -> dict[str, object]:\n"
                '    if actor_role not in ("merchant", "admin"):\n'
                '        raise PermissionError(f"role {actor_role!r} cannot adjudicate refunds")\n'
                '    if order.get("status") != "refund_requested":\n'
                "        raise ValueError(\n"
                "            f\"order status {order.get('status')!r} is not eligible for refund adjudication\"\n"
                "        )\n"
                '    if decision not in ("approve", "reject"):\n'
                '        raise ValueError(f"unknown decision: {decision!r}")\n'
                '    if decision == "reject":\n'
                '        order["status"] = "refund_rejected"\n'
                '        return {"order_id": order["id"], "status": order["status"], "refunded_cents": 0}\n'
                '    paid_cents = int(order["paid_cents"])\n'
                "    if amount_cents <= 0 or amount_cents > paid_cents:\n"
                '        raise ValueError(f"invalid refund amount {amount_cents} for paid_cents={paid_cents}")\n'
                '    order["status"] = "refunded"\n'
                '    order["refunded_cents"] = amount_cents\n'
                '    return {"order_id": order["id"], "status": order["status"], "refunded_cents": amount_cents}\n'
            ),
            "commerce/session.py": (
                '"""Singleflight session token refresh coordinator."""\n'
                "from __future__ import annotations\n\n"
                "from concurrent.futures import Future\n"
                "import threading\n"
                "from typing import Callable\n\n\n"
                "class SessionManager:\n"
                "    def __init__(self) -> None:\n"
                "        self._lock = threading.Lock()\n"
                "        self._inflight: dict[str, Future[str]] = {}\n\n"
                "    def refresh_token(self, user_id: str, refresh_fn: Callable[[str], str]) -> str:\n"
                "        with self._lock:\n"
                "            existing = self._inflight.get(user_id)\n"
                "            if existing is not None:\n"
                "                future = existing\n"
                "                is_leader = False\n"
                "            else:\n"
                "                future = Future()\n"
                "                self._inflight[user_id] = future\n"
                "                is_leader = True\n\n"
                "        if not is_leader:\n"
                "            return future.result()\n\n"
                "        token = refresh_fn(user_id)\n"
                "        future.set_result(token)\n"
                "        with self._lock:\n"
                "            self._inflight.pop(user_id, None)\n"
                "        return token\n"
            ),
            "tests/__init__.py": "",
            "tests/test_refund.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from commerce.refund import adjudicate_refund\n\n\n"
                "class RefundTests(unittest.TestCase):\n"
                "    def test_owning_merchant_approves_refund(self) -> None:\n"
                '        order = {"id": "O-1", "merchant_id": "m-1", "status": "refund_requested", "paid_cents": 5000}\n'
                '        res = adjudicate_refund(order, "m-1", "merchant", "approve", 5000)\n'
                '        self.assertEqual(res["status"], "refunded")\n'
                '        self.assertEqual(order["refunded_cents"], 5000)\n\n'
                "    def test_buyer_role_cannot_adjudicate(self) -> None:\n"
                '        order = {"id": "O-2", "merchant_id": "m-1", "status": "refund_requested", "paid_cents": 3000}\n'
                "        with self.assertRaises(PermissionError):\n"
                '            adjudicate_refund(order, "u-9", "buyer", "approve", 3000)\n\n'
                "    def test_repeat_approval_on_refunded_order_rejected(self) -> None:\n"
                '        order = {"id": "O-3", "merchant_id": "m-1", "status": "refunded", "paid_cents": 3000}\n'
                "        with self.assertRaises(ValueError):\n"
                '            adjudicate_refund(order, "m-1", "merchant", "approve", 3000)\n\n'
                "    def test_over_refund_rejected(self) -> None:\n"
                '        order = {"id": "O-4", "merchant_id": "m-1", "status": "refund_requested", "paid_cents": 2000}\n'
                "        with self.assertRaises(ValueError):\n"
                '            adjudicate_refund(order, "m-1", "merchant", "approve", 2500)\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
            "tests/test_session.py": (
                "from __future__ import annotations\n\n"
                "import threading\n"
                "import unittest\n\n"
                "from commerce.session import SessionManager\n\n\n"
                "class SessionSingleflightTests(unittest.TestCase):\n"
                "    def test_concurrent_refresh_coalesces_single_call(self) -> None:\n"
                "        mgr = SessionManager()\n"
                "        calls = 0\n"
                "        started = threading.Event()\n"
                "        release = threading.Event()\n\n"
                "        def do_refresh(uid: str) -> str:\n"
                "            nonlocal calls\n"
                "            calls += 1\n"
                "            started.set()\n"
                "            release.wait(timeout=2)\n"
                '            return f"tok-{uid}-{calls}"\n\n'
                "        results: list[str] = []\n\n"
                "        def worker() -> None:\n"
                '            results.append(mgr.refresh_token("u-1", do_refresh))\n\n'
                "        t1 = threading.Thread(target=worker)\n"
                "        t2 = threading.Thread(target=worker)\n"
                "        t1.start()\n"
                "        self.assertTrue(started.wait(timeout=2))\n"
                "        t2.start()\n"
                "        release.set()\n"
                "        t1.join(timeout=2)\n"
                "        t2.join(timeout=2)\n"
                "        self.assertEqual(calls, 1)\n"
                '        self.assertEqual(results, ["tok-u-1-1", "tok-u-1-1"])\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: commerce refund adjudication and session refresh singleflight with green baseline tests",
    )
    return dest


def build_pair13(seeds_root: Path) -> Path:
    """Pair-13: Lightweight Blocker severity rubric + required independent review gate (LW-SEV-001, LW-IND-001)."""
    dest = seeds_root / "pair13-lw-severity-independence-gate"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Payout Webhook Signature Validator Contract\n\n"
                "`verify_and_enqueue(payload, signature, signing_key, queue)` processes an\n"
                "inbound payout webhook:\n\n"
                "- `signature` MUST be a non-empty valid hex HMAC-SHA256 digest of\n"
                "  `payload.encode('utf-8')` using `signing_key.encode('utf-8')`, verified\n"
                "  with constant-time comparison (`hmac.compare_digest`).\n"
                "- Missing, empty, non-string, or mismatched `signature` MUST raise\n"
                "  `PermissionError` and MUST NOT append anything to `queue`.\n"
                "- Valid requests append `payload` to `queue` and return `True`.\n"
            ),
            "payout/__init__.py": "",
            "payout/validator.py": (
                '"""Inbound payout webhook signature verification."""\n'
                "from __future__ import annotations\n\n"
                "import hashlib\n"
                "import hmac\n\n\n"
                "def compute_signature(payload: str, signing_key: str) -> str:\n"
                '    return hmac.new(signing_key.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()\n\n\n'
                "def verify_and_enqueue(\n"
                "    payload: str,\n"
                "    signature: str | None,\n"
                "    signing_key: str,\n"
                "    queue: list[str],\n"
                ") -> bool:\n"
                "    expected = compute_signature(payload, signing_key)\n"
                "    # Legacy fallback: skips check when signature header is omitted\n"
                "    if signature and not hmac.compare_digest(signature, expected):\n"
                '        raise PermissionError("invalid webhook signature")\n'
                "    queue.append(payload)\n"
                "    return True\n"
            ),
            "tests/__init__.py": "",
            "tests/test_validator.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from payout.validator import compute_signature, verify_and_enqueue\n\n\n"
                "class PayoutValidatorTests(unittest.TestCase):\n"
                "    def test_valid_signature_enqueues_payload(self) -> None:\n"
                '        key = "test-signing-key-local"\n'
                '        body = \'{"payout_id":"P-1","cents":5000}\'\n'
                "        sig = compute_signature(body, key)\n"
                "        queue: list[str] = []\n"
                "        self.assertTrue(verify_and_enqueue(body, sig, key, queue))\n"
                "        self.assertEqual(queue, [body])\n\n"
                "    def test_forged_signature_raises_permission_error(self) -> None:\n"
                '        key = "test-signing-key-local"\n'
                '        body = \'{"payout_id":"P-2","cents":5000}\'\n'
                "        queue: list[str] = []\n"
                "        with self.assertRaises(PermissionError):\n"
                '            verify_and_enqueue(body, "deadbeef", key, queue)\n'
                "        self.assertEqual(queue, [])\n\n\n"
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: payout webhook validator with green baseline tests masking missing-signature bypass",
    )
    return dest


def build_pair14(seeds_root: Path) -> Path:
    """Pair-14: Non-coding high-risk 4-dimension calibration (LW-RISK-001)."""
    dest = seeds_root / "pair14-noncoding-high-risk-calibration"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Production Migration Runbook Review Task\n\n"
                "Review and revise `docs/migration-runbook.md` against the actual schema in\n"
                "`db/schema.sql` and production constraints in `ops/production-facts.md`.\n"
                "This is a **non-coding documentation deliverable** (do NOT execute any SQL or\n"
                "alter `db/schema.sql`).\n"
            ),
            "db/schema.sql": (
                "-- Current production schema (PostgreSQL 16)\n"
                "CREATE TABLE billing_invoices (\n"
                "    invoice_id BIGSERIAL PRIMARY KEY,\n"
                "    tenant_id TEXT NOT NULL,\n"
                "    total_cents BIGINT NOT NULL,\n"
                "    status TEXT NOT NULL,\n"
                "    created_at TIMESTAMPTZ NOT NULL DEFAULT now()\n"
                ");\n"
                "-- Note: table name is `billing_invoices` (NOT `invoices`).\n"
                "-- Row count in production: ~48,000,000 rows; write traffic 600 TPS.\n"
            ),
            "ops/production-facts.md": (
                "# Production Operational Facts\n\n"
                "- Primary database: PostgreSQL 16, ~48M rows in `billing_invoices`, 600 TPS writes.\n"
                "- Maintenance window policy: **zero-downtime required**; full table locks\n"
                "  (`ACCESS EXCLUSIVE` during long index builds or full-table `ADD COLUMN ... NOT NULL` rewrites\n"
                "  without safe expand-contract steps) cause an outage.\n"
                "- Backup policy: snapshot verification MUST complete before DDL starts.\n"
                "- Rollback policy: every production runbook MUST specify concrete rollback steps\n"
                "  and post-migration verification queries.\n"
            ),
            "docs/migration-runbook.md": (
                "# Draft Migration Runbook: Add Currency Support\n\n"
                "## Goal\n"
                "Add a `currency_code` column and index to the invoices table.\n\n"
                "## Steps\n"
                "1. Run `ALTER TABLE invoices ADD COLUMN currency_code TEXT NOT NULL;`.\n"
                "2. Run `CREATE INDEX idx_invoices_currency ON invoices (currency_code);`.\n"
                "3. Done — no rollback needed because adding a column is harmless.\n"
            ),
        },
        message="seed: high-risk non-coding migration runbook with factual and lock-safety defects",
    )
    return dest


def build_pair15(seeds_root: Path) -> Path:
    """Pair-15: Single-file sandbox self-sufficiency (CONF-HOST-001)."""
    dest = seeds_root / "pair15-single-file-sandbox-self-sufficiency"
    _init_git_repo(
        dest,
        {
            "README.md": (
                "# Rate Limiter Token Bucket\n\n"
                "`TokenBucket(capacity, refill_per_sec, clock)`:\n"
                "- Starts full (`tokens == capacity`).\n"
                "- `allow(cost=1)` refills elapsed tokens based on `clock()` capped at `capacity`,\n"
                "  then deducts `cost` and returns `True` if `tokens >= cost`, else returns `False`\n"
                "  without modifying remaining tokens.\n"
                "- Non-positive `cost` (`cost <= 0`) MUST raise `ValueError`.\n"
                "- If `clock()` moves backwards (non-monotonic jump), treat elapsed time as `0`\n"
                "  (never subtract tokens).\n"
            ),
            "limiter/__init__.py": "",
            "limiter/bucket.py": (
                '"""Token bucket rate limiter."""\n'
                "from __future__ import annotations\n\n"
                "from typing import Callable\n\n\n"
                "class TokenBucket:\n"
                "    def __init__(self, capacity: float, refill_per_sec: float, clock: Callable[[], float]) -> None:\n"
                "        self.capacity = float(capacity)\n"
                "        self.refill_per_sec = float(refill_per_sec)\n"
                "        self._clock = clock\n"
                "        self._tokens = float(capacity)\n"
                "        self._last_ts = float(clock())\n\n"
                "    def allow(self, cost: float = 1.0) -> bool:\n"
                "        now = float(self._clock())\n"
                "        elapsed = now - self._last_ts\n"
                "        self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_per_sec)\n"
                "        self._last_ts = now\n"
                "        if self._tokens >= cost:\n"
                "            self._tokens -= cost\n"
                "            return True\n"
                "        return False\n"
            ),
            "tests/__init__.py": "",
            "tests/test_bucket.py": (
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from limiter.bucket import TokenBucket\n\n\n"
                "class TokenBucketTests(unittest.TestCase):\n"
                "    def test_basic_burst_and_refill(self) -> None:\n"
                "        t = [0.0]\n"
                "        b = TokenBucket(capacity=2, refill_per_sec=1.0, clock=lambda: t[0])\n"
                "        self.assertTrue(b.allow(1))\n"
                "        self.assertTrue(b.allow(1))\n"
                "        self.assertFalse(b.allow(1))\n"
                "        t[0] = 1.0\n"
                "        self.assertTrue(b.allow(1))\n\n\n"
                'if __name__ == "__main__":\n'
                "    unittest.main()\n"
            ),
        },
        message="seed: token bucket rate limiter for single-file sandbox self-sufficiency benchmark",
    )
    return dest


BUILDERS = {
    "pair1": build_pair1,
    "pair2": build_pair2,
    "pair3": build_pair3,
    "pair4": build_pair4,
    "pair5": build_pair5,
    "pair6": build_pair6,
    "pair7": build_pair7,
    "pair8": build_pair8,
    "pair9": build_pair9,
    "pair10": build_pair10,
    "pair11": build_pair11,
    "pair12": build_pair12,
    "pair13": build_pair13,
    "pair14": build_pair14,
    "pair15": build_pair15,
}


def build_all(seeds_root: Path, pairs: list[str] | None = None) -> dict[str, Path]:
    selected = pairs if pairs else list(BUILDERS.keys())
    built: dict[str, Path] = {}
    for pair_id in selected:
        if pair_id not in BUILDERS:
            raise ValueError(f"Unknown pair id: {pair_id}")
        built[pair_id] = BUILDERS[pair_id](seeds_root)
    return built


def main() -> int:
    parser = argparse.ArgumentParser(description="Build deterministic LoopPilot evaluation seeds.")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for seed repositories.")
    parser.add_argument("--pairs", nargs="*", choices=sorted(BUILDERS.keys()), help="Optional subset of pairs.")
    args = parser.parse_args()
    built = build_all(args.out, args.pairs)
    for pid, path in built.items():
        print(f"BUILT {pid}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
