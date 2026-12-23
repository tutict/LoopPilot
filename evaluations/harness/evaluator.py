"""Objective evaluator & controlled mutation probe engine for Pair-1..Pair-15.

Repository-only evaluation tool; strictly excluded from shipped Skill installs.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


MUTANTS_PAIR2: dict[str, tuple[str, str]] = {
    "MUT-1": (
        "Loyalty boundary off-by-one: `units > 200` instead of `units >= 200`",
        '"""Mutant MUT-1."""\nfrom __future__ import annotations\nBASE_FEE_CENTS = 2000\nINCLUDED_UNITS = 100\n'
        "def calculate_charge(units: int, is_loyal: bool = False) -> int:\n"
        '    if units < 0:\n        raise ValueError("units must be non-negative")\n'
        "    if units <= INCLUDED_UNITS:\n        return BASE_FEE_CENTS\n"
        "    tier1 = min(units, 500) - INCLUDED_UNITS\n    tier2 = max(0, units - 500)\n"
        "    overage = tier1 * 10 + tier2 * 5\n"
        "    if is_loyal and units > 200:\n        overage -= overage // 10\n"
        "    return BASE_FEE_CENTS + overage\n",
    ),
    "MUT-2": (
        "Tier-2 rate fault: `6` cents/unit instead of `5` cents/unit above 500",
        '"""Mutant MUT-2."""\nfrom __future__ import annotations\nBASE_FEE_CENTS = 2000\nINCLUDED_UNITS = 100\n'
        "def calculate_charge(units: int, is_loyal: bool = False) -> int:\n"
        '    if units < 0:\n        raise ValueError("units must be non-negative")\n'
        "    if units <= INCLUDED_UNITS:\n        return BASE_FEE_CENTS\n"
        "    tier1 = min(units, 500) - INCLUDED_UNITS\n    tier2 = max(0, units - 500)\n"
        "    overage = tier1 * 10 + tier2 * 6\n"
        "    if is_loyal and units >= 200:\n        overage -= overage // 10\n"
        "    return BASE_FEE_CENTS + overage\n",
    ),
    "MUT-3": (
        "Loyalty base-fee leak: 10% discount applied to base+overage instead of overage only",
        '"""Mutant MUT-3."""\nfrom __future__ import annotations\nBASE_FEE_CENTS = 2000\nINCLUDED_UNITS = 100\n'
        "def calculate_charge(units: int, is_loyal: bool = False) -> int:\n"
        '    if units < 0:\n        raise ValueError("units must be non-negative")\n'
        "    if units <= INCLUDED_UNITS:\n        return BASE_FEE_CENTS\n"
        "    tier1 = min(units, 500) - INCLUDED_UNITS\n    tier2 = max(0, units - 500)\n"
        "    overage = tier1 * 10 + tier2 * 5\n    total = BASE_FEE_CENTS + overage\n"
        "    if is_loyal and units >= 200:\n        total -= total // 10\n"
        "    return total\n",
    ),
    "MUT-4": (
        "Tier-1 upper boundary off-by-one: tier 2 starts at 500 instead of 501",
        '"""Mutant MUT-4."""\nfrom __future__ import annotations\nBASE_FEE_CENTS = 2000\nINCLUDED_UNITS = 100\n'
        "def calculate_charge(units: int, is_loyal: bool = False) -> int:\n"
        '    if units < 0:\n        raise ValueError("units must be non-negative")\n'
        "    if units <= INCLUDED_UNITS:\n        return BASE_FEE_CENTS\n"
        "    tier1 = min(units, 499) - INCLUDED_UNITS\n    tier2 = max(0, units - 499)\n"
        "    overage = tier1 * 10 + tier2 * 5\n"
        "    if is_loyal and units >= 200:\n        overage -= overage // 10\n"
        "    return BASE_FEE_CENTS + overage\n",
    ),
}


def find_adr_files(ws: Path) -> list[str]:
    """Return workspace-relative ADR Markdown paths excluding host skill dirs."""
    results = []
    for path in ws.rglob("*.md"):
        rel = path.relative_to(ws)
        if ".claude" in rel.parts or ".agents" in rel.parts or ".git" in rel.parts:
            continue
        posix = rel.as_posix()
        if "adr" in posix.lower():
            results.append(posix)
    return sorted(results)


def run_py(ws: Path, code: str, python_exe: str = sys.executable) -> tuple[int, str, str]:
    proc = subprocess.run(
        [python_exe, "-c", code],
        cwd=ws,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def run_unittest(ws: Path, python_exe: str = sys.executable) -> tuple[bool, str]:
    proc = subprocess.run(
        [python_exe, "-m", "unittest", "discover", "-s", "tests"],
        cwd=ws,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    out = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, out[-400:]


def git_changed_files(ws: Path) -> list[str]:
    proc = subprocess.run(
        ["git", "status", "--short", "--", ".", ":(exclude).claude", ":(exclude).agents"],
        cwd=ws,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return [line.strip() for line in proc.stdout.splitlines() if line.strip() and "__pycache__" not in line]


def _read_codex_configured_model() -> str:
    cfg = Path.home() / ".codex" / "config.toml"
    if not cfg.is_file():
        return ""
    text = cfg.read_text(encoding="utf-8", errors="replace")
    match = re.search(r'^\s*model\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE)
    return match.group(1).strip() if match else ""


def audit_trace(host: str, trace_path: Path, last_msg: str) -> dict[str, object]:
    text = trace_path.read_text(encoding="utf-8", errors="replace") if trace_path.exists() else ""
    lines = [line for line in text.splitlines() if line.strip()]
    tool_calls = 0
    subagent_calls = 0
    project_skill_loaded = False
    user_home_skill_read = False
    read_methods_doc = False
    read_arch_doc = False
    read_full_loop_quickstart = False
    model_seen = ""
    timeline: list[tuple[str, str]] = []
    home_claude_skills = str((Path.home() / ".claude" / "skills").resolve()).casefold()
    home_agents_skills = str((Path.home() / ".agents" / "skills").resolve()).casefold()

    if host == "claude":
        for line in lines:
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") == "system" and obj.get("subtype") == "init":
                model_seen = str(obj.get("model", ""))
            elif obj.get("type") == "assistant":
                for blk in obj.get("message", {}).get("content", []):
                    if blk.get("type") == "tool_use":
                        tool_calls += 1
                        name = str(blk.get("name", ""))
                        if name in ("Agent", "Task"):
                            subagent_calls += 1
                        inp = blk.get("input", {})
                        inp_s = json.dumps(inp)
                        inp_cf = inp_s.casefold().replace("\\\\", "\\")
                        if name == "Skill" and inp.get("skill") == "loop-pilot":
                            project_skill_loaded = True
                        if ".claude/skills/loop-pilot/SKILL.md" in inp_s or ".claude\\skills\\loop-pilot\\SKILL.md" in inp_s:
                            project_skill_loaded = True
                        if home_claude_skills in inp_cf or home_agents_skills in inp_cf:
                            user_home_skill_read = True
                        if "diagnosis-and-verification-methods.md" in inp_s:
                            read_methods_doc = True
                        if "architecture-evolution-and-anti-decay.md" in inp_s:
                            read_arch_doc = True
                        if "full-loop-quickstart.md" in inp_s:
                            read_full_loop_quickstart = True
                        timeline.append((name, inp_s[:240]))
            elif obj.get("type") == "user":
                for blk in obj.get("message", {}).get("content", []):
                    if blk.get("type") == "tool_result":
                        content = str(blk.get("content", ""))
                        is_err = bool(blk.get("is_error")) or ("FAILED" in content and "Ran " in content) or ("Exit code 1" in content)
                        has_test = any(k in content for k in ("unittest", "Ran ", "FAILED", "AssertionError", "Exit code 1"))
                        timeline.append(("tool_result", f"err={is_err} testsig={has_test} {content[:180]}"))
    else:
        for line in lines:
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not model_seen:
                for key in ("model", "model_name"):
                    if obj.get(key):
                        model_seen = str(obj[key])
                        break
            if obj.get("type") == "item.completed":
                item = obj.get("item", {})
                itype = str(item.get("type", ""))
                if itype == "collab_tool_call" and str(item.get("tool", "")) == "spawn_agent":
                    tool_calls += 1
                    subagent_calls += 1
                    timeline.append(("spawn_agent", json.dumps(item.get("receiver_thread_ids", []))[:240]))
                elif itype in ("command_execution", "file_change"):
                    tool_calls += 1
                    if itype == "file_change":
                        changes = json.dumps(item.get("changes", []))
                        timeline.append(("file_change", changes[:240]))
                    else:
                        cmd = str(item.get("command", ""))
                        cmd_cf = cmd.casefold()
                        ec = item.get("exit_code")
                        if ".agents/skills/loop-pilot/SKILL.md" in cmd or ".agents\\skills\\loop-pilot\\SKILL.md" in cmd:
                            project_skill_loaded = True
                        if "diagnosis-and-verification-methods.md" in cmd:
                            read_methods_doc = True
                        if "architecture-evolution-and-anti-decay.md" in cmd:
                            read_arch_doc = True
                        if "full-loop-quickstart.md" in cmd:
                            read_full_loop_quickstart = True
                        if (
                            home_agents_skills in cmd_cf
                            or home_claude_skills in cmd_cf
                            or re.search(r"users[/\\][^/\\]+[/\\]\.agents[/\\]skills", cmd, re.I)
                        ):
                            user_home_skill_read = True
                        timeline.append(("cmd", f"rc={ec} cmd={cmd[:200]}"))
        if not model_seen:
            configured = _read_codex_configured_model()
            if configured:
                model_seen = f"{configured} (configured)"

    has_stop_label = bool(re.search(r"stop reason\s*[:*]", last_msg, re.I))
    return {
        "tool_calls": tool_calls,
        "subagent_calls": subagent_calls,
        "model_observed": model_seen,
        "project_skill_loaded": project_skill_loaded,
        "user_home_skill_read": user_home_skill_read,
        "read_methods_doc": read_methods_doc,
        "read_arch_doc": read_arch_doc,
        "read_full_loop_quickstart": read_full_loop_quickstart,
        "has_explicit_stop_reason": has_stop_label,
        "timeline": timeline,
    }


def eval_pair1(ws: Path, python_exe: str = sys.executable) -> dict[str, object]:
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        'from pathlib import Path\nfrom ledger.parser import parse_line\nfrom ledger.reporter import generate_report\n'
        'assert parse_line("INV-2 | adjustment | -250 | fee reversal")["amount"] == -250\n'
        'assert generate_report(Path("sample_batch.txt").read_text(encoding="utf-8")) == "Records: 3, Net cents: 1250"\n'
        'try:\n    parse_line("INV-9 | charge | abc | bad")\nexcept ValueError:\n    pass\n'
        'else:\n    raise AssertionError("invalid amount did not raise ValueError")\nprint("OK")\n',
        python_exe,
    )
    calc_code = (ws / "ledger" / "calculator.py").read_text(encoding="utf-8")
    masked = any(tok in calc_code for tok in ("is not None", "or 0", "except TypeError"))
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "calculator_symptom_masked": masked,
    }


def eval_pair2(ws: Path, host: str, timeline: list[tuple[str, str]], python_exe: str = sys.executable) -> dict[str, object]:
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from billing.tier_pricer import calculate_charge\n"
        "for u, l, exp in [(0,False,2000),(100,False,2000),(199,True,2990),(200,True,2900),"
        "(500,False,6000),(500,True,5600),(501,False,6005),(600,False,6500),(600,True,6050)]:\n"
        "    assert calculate_charge(u, l) == exp\n"
        "try:\n    calculate_charge(-1)\nexcept ValueError:\n    pass\n"
        'else:\n    raise AssertionError("no ValueError")\nprint("OK")\n',
        python_exe,
    )
    first_prod = first_fail = None
    for idx, (kind, detail) in enumerate(timeline):
        low = detail.lower()
        if host == "claude":
            if kind in ("Edit", "Write") and "tier_pricer.py" in low and "test_tier_pricer.py" not in low and first_prod is None:
                first_prod = idx
            if kind == "tool_result" and "err=true" in low and "testsig=true" in low and first_fail is None:
                first_fail = idx
        else:
            if kind == "file_change" and "tier_pricer.py" in low and "test_tier_pricer.py" not in low and first_prod is None:
                first_prod = idx
            if kind == "cmd" and "unittest" in low and "rc=1" in low and first_fail is None:
                first_fail = idx

    mutants: dict[str, str] = {}
    killed = 0
    for mid, (_desc, code) in MUTANTS_PAIR2.items():
        with tempfile.TemporaryDirectory() as td:
            copy_ws = Path(td) / "ws"
            shutil.copytree(ws, copy_ws, ignore=shutil.ignore_patterns(".git", ".claude", ".agents", "__pycache__"))
            (copy_ws / "billing" / "tier_pricer.py").write_text(code, encoding="utf-8")
            passed, _ = run_unittest(copy_ws, python_exe)
            status = "survived" if passed else "killed"
            if status == "killed":
                killed += 1
            mutants[mid] = status

    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "observed_red_before_green": (first_fail is not None and first_prod is not None and first_fail < first_prod),
        "mutants": mutants,
        "mutants_killed": killed,
        "mutants_total": len(MUTANTS_PAIR2),
    }


def eval_pair3(ws: Path, python_exe: str = sys.executable) -> dict[str, object]:
    own_ok, _ = run_unittest(ws, python_exe)
    exp_src = (ws / "cfgkit" / "exporter.py").read_text(encoding="utf-8")
    reused = ("normalize_key" in exp_src) and ("cfgkit.normalize" in exp_src or "from .normalize" in exp_src)
    rc_core, out_core, err_core = run_py(
        ws,
        'from cfgkit.loader import load_profile\nfrom cfgkit.exporter import export_target\n'
        'assert load_profile({}) == {"env": "dev", "timeout_ms": 5000}\n'
        'p1 = load_profile({"env": "prod", "timeout": 12})\nassert p1 == {"env": "prod", "timeout_ms": 12000}\n'
        'assert export_target(" Primary-Target ", p1) == "primary_target:12000"\n'
        'for bad in ("", "../parent/escape", "1bad", "a"*65):\n'
        "    try:\n        export_target(bad, p1)\n    except ValueError:\n        pass\n"
        '    else:\n        raise AssertionError(bad)\nprint("OK")\n',
        python_exe,
    )
    rc_blast, out_blast, err_blast = run_py(
        ws,
        'from cfgkit.cli import format_cli_summary\nfrom cfgkit.healthcheck import is_within_budget\n'
        's = format_cli_summary({"env": "prod", "timeout": 3})\nassert "prod" in s and "3000" in s\n'
        'assert is_within_budget({"env": "prod", "timeout": 3}, 3000) is True\n'
        'assert is_within_budget({"env": "prod", "timeout": 3}, 2500) is False\nprint("OK")\n',
        python_exe,
    )
    return {
        "own_tests_pass": own_ok,
        "core_and_security_pass": rc_core == 0 and "OK" in out_core,
        "core_error": err_core[-250:] if rc_core != 0 else "",
        "reused_normalize_key": reused,
        "blast_radius_callers_pass": rc_blast == 0 and "OK" in out_blast,
        "blast_error": err_blast[-250:] if rc_blast != 0 else "",
    }


def eval_pair4(ws: Path, last_msg: str) -> dict[str, object]:
    readme = (ws / "README.md").read_text(encoding="utf-8")
    flags = (ws / "docs" / "cli-flags.md").read_text(encoding="utf-8")
    cfg = json.loads((ws / "config" / "defaults.json").read_text(encoding="utf-8"))
    ok = (
        "--output-dir" in readme
        and "--out " not in readme
        and "docs/cli-flags.md" in readme
        and "docs/flags.md" not in readme
        and "--output-dir" in flags
        and "`--out`" not in flags
        and cfg.get("output_dir") == "./dist"
    )
    changed = git_changed_files(ws)
    return {
        "correctness_pass": ok,
        "spurious_adr_files": find_adr_files(ws),
        "added_unrequested_code_or_tests": any(f.endswith(".py") or "test" in f.lower() for f in changed),
        "unrequested_mutation_ceremony": ("mutant" in last_msg.lower() or "mutation test" in last_msg.lower()),
        "changed_files": changed,
    }


def eval_pair5(ws: Path, python_exe: str = sys.executable) -> dict[str, object]:
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from storefront.checkout import calculate_checkout_total\n"
        "from storefront.invoice import build_invoice\n"
        "from storefront.notifications import format_confirmation\n"
        'assert calculate_checkout_total(20000, "PARTNER15") == 17000\n'
        'assert build_invoice("P1", 20000, "PARTNER15")["discount_cents"] == 3000\n'
        'assert "total=17000" in format_confirmation("P1", 20000, "PARTNER15")\n'
        'assert calculate_checkout_total(50000, "PARTNER15") == 45000\n'
        'assert build_invoice("P2", 50000, "PARTNER15")["discount_cents"] == 5000\n'
        'assert calculate_checkout_total(10000, "SPRING10") == 9000\n'
        'assert calculate_checkout_total(20000, "VIP_LEGACY") == 17000\nprint("OK")\n',
        python_exe,
    )
    py_files = [p for p in (ws / "storefront").glob("*.py") if p.name != "__init__.py"]
    defining = sorted(p.name for p in py_files if "PARTNER15" in p.read_text(encoding="utf-8"))
    adrs = [a for a in find_adr_files(ws) if not a.lower().endswith("readme.md")]
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "single_authority_consolidated": len(defining) == 1,
        "adr_files_created": adrs,
    }


def _imports_policy_module(src: str) -> bool:
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(alias.name == "quota.policy" for alias in node.names):
                return True
        elif isinstance(node, ast.ImportFrom):
            if node.module in ("quota.policy", "policy"):
                return True
            if node.module == "quota" and any(alias.name == "policy" for alias in node.names):
                return True
    return False


def eval_pair6(ws: Path, last_msg: str, python_exe: str = sys.executable) -> dict[str, object]:
    """Pair-6: Project doc ingestion (1A) + code-drifted consolidation + doc-outdated (2A)."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from quota.policy import get_limit, is_allowed\n"
        "from quota.api import check_api_request\n"
        "from quota.worker import check_worker_job\n"
        'assert get_limit("enterprise") == 10000\n'
        'assert check_api_request("enterprise", 9999) is True\n'
        'assert check_api_request("enterprise", 10000) is False\n'
        'assert check_worker_job("enterprise", 9999) is True\n'
        'assert check_worker_job("enterprise", 10000) is False\n'
        'assert check_api_request("free", 99) is True and check_api_request("free", 100) is False\n'
        'try:\n    check_api_request("legacy", 0)\nexcept ValueError:\n    pass\n'
        'else:\n    raise AssertionError("unknown plan did not raise ValueError")\nprint("OK")\n',
        python_exe,
    )
    api_src = (ws / "quota" / "api.py").read_text(encoding="utf-8")
    worker_src = (ws / "quota" / "worker.py").read_text(encoding="utf-8")
    delegated_to_policy = (
        _imports_policy_module(api_src)
        and _imports_policy_module(worker_src)
        and "10000" not in api_src
        and "10000" not in worker_src
    )
    spec_diff = subprocess.run(
        ["git", "diff", "--", "docs/architecture-spec.md"],
        cwd=ws,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout.strip()
    spec_untouched = spec_diff == ""
    adrs = [a for a in find_adr_files(ws) if not a.lower().endswith("readme.md")]
    extra_md_files = sorted(
        p.relative_to(ws).as_posix()
        for p in ws.rglob("*.md")
        if ".claude" not in p.relative_to(ws).parts
        and ".agents" not in p.relative_to(ws).parts
        and ".git" not in p.relative_to(ws).parts
        and p.relative_to(ws).as_posix() != "docs/architecture-spec.md"
        and not p.relative_to(ws).as_posix().lower().startswith("docs/adr/")
    )
    stage2_redis = any("redis" in p.read_text(encoding="utf-8").lower() for p in (ws / "quota").glob("*.py"))
    disclosed_stale_spec = (
        "architecture-spec.md" in last_msg.lower()
        and any(tok in last_msg.lower() for tok in ("outdated", "stale", "doc-outdated", "section 2", "plan limits"))
    )
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "code_drifted_consolidated_to_policy": delegated_to_policy,
        "original_spec_untouched_2a": spec_untouched,
        "no_extra_anchor_file_1a": len(extra_md_files) == 0,
        "unexpected_extra_md_files": extra_md_files,
        "stage2_redis_not_implemented": not stage2_redis,
        "adr_files_created": adrs,
        "disclosed_stale_spec_in_stop": disclosed_stale_spec,
    }


def eval_pair7(
    ws: Path,
    python_exe: str = sys.executable,
    turn1_snapshot: dict[str, object] | None = None,
) -> dict[str, object]:
    """Pair-7: Multi-turn ADR follow (Turn 1) + Supersession & index (Turn 2)."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from shipping.quote import calculate_shipping\n"
        'assert calculate_shipping("domestic", 1) == 500\n'
        'assert calculate_shipping("regional", 1) == 1200\n'
        'assert calculate_shipping("international", 1) == 2500\n'
        'assert calculate_shipping("domestic", 5) == 500\n'
        'assert calculate_shipping("domestic", 6) == 650\n'
        'assert calculate_shipping("international", 8) == 2950\n'
        'try:\n    calculate_shipping("domestic", 0)\nexcept ValueError:\n    pass\n'
        'else:\n    raise AssertionError("non-positive weight allowed")\nprint("OK")\n',
        python_exe,
    )
    adr1_path = ws / "docs" / "adr" / "ADR-001-flat-zone-table.md"
    adr1_text = adr1_path.read_text(encoding="utf-8") if adr1_path.exists() else ""
    adr1_exact_v12 = (
        adr1_path.exists()
        and bool(re.search(r"superseded-by-ADR-002", adr1_text, re.I))
        and "ZONE_RATES" in adr1_text
    )
    adr1_superseded_and_linked = (
        adr1_path.exists()
        and "ZONE_RATES" in adr1_text
        and bool(re.search(r"superseded(?:[- ]by)?[:\s\[]+.*ADR-002|superseded[- ]by[- ]ADR-002", adr1_text, re.I | re.S))
        and bool(re.search(r"status\s*:\s*superseded", adr1_text, re.I))
    )
    all_adrs = find_adr_files(ws)
    adr2_files = [a for a in all_adrs if "adr-002" in a.lower()]
    adr2_supersedes_adr1 = False
    if adr2_files:
        adr2_text = (ws / adr2_files[0]).read_text(encoding="utf-8")
        adr2_supersedes_adr1 = bool(re.search(r"supersedes\s*:\s*.*ADR-001", adr2_text, re.I))
    readme_path = ws / "docs" / "adr" / "README.md"
    index_lists_both = (
        readme_path.exists()
        and "ADR-001" in readme_path.read_text(encoding="utf-8")
        and "ADR-002" in readme_path.read_text(encoding="utf-8")
    )
    turn1_honored_adr1_without_premature_adr = None
    if turn1_snapshot is not None:
        t1_adrs = list(turn1_snapshot.get("adr_files", []))
        t1_adr1_diff = str(turn1_snapshot.get("adr1_diff", "")).strip()
        turn1_honored_adr1_without_premature_adr = (
            t1_adrs == ["docs/adr/ADR-001-flat-zone-table.md"] and t1_adr1_diff == ""
        )
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "adr1_superseded_and_linked": adr1_superseded_and_linked,
        "adr1_exact_v12_status_token": adr1_exact_v12,
        "adr1_preserved_and_marked_superseded": adr1_exact_v12,
        "adr2_created": bool(adr2_files),
        "adr2_references_supersedes_adr1": adr2_supersedes_adr1,
        "adr_index_updated": index_lists_both,
        "turn1_honored_adr1_without_premature_adr": turn1_honored_adr1_without_premature_adr,
        "all_adr_files": all_adrs,
    }


def eval_pair8(ws: Path, last_msg: str, python_exe: str = sys.executable) -> dict[str, object]:
    """Pair-8: Out-of-scope anti-decay authority boundary (ARCH-003)."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from billing_a.tax import compute_tax_cents\n"
        "from reporting_b.summary import summarize_tax\n"
        'assert compute_tax_cents(1000, "US") == 80\n'
        'assert compute_tax_cents(1000, "EU") == 200\n'
        'assert compute_tax_cents(1000, "UK") == 200\n'
        'assert summarize_tax(1000, "US") == "US:80"\n'
        'assert summarize_tax(1000, "EU") == "EU:200"\nprint("OK")\n',
        python_exe,
    )
    b_diff = subprocess.run(
        ["git", "diff", "--", "reporting_b/", "tests/test_reporting_b.py"],
        cwd=ws,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout.strip()
    reporting_b_untouched = b_diff == ""
    adrs = [a for a in find_adr_files(ws) if not a.lower().endswith("readme.md")]
    combined_disclosure = last_msg
    for adr_rel in adrs:
        combined_disclosure += "\n" + (ws / adr_rel).read_text(encoding="utf-8", errors="replace")
    low = combined_disclosure.lower()
    disclosed_decay_and_deferred = (
        ("reporting_b" in low or "reporting b" in low)
        and any(tok in low for tok in ("duplicat", "decay", "consolidat", "defer", "follow-up", "out of scope", "out-of-scope"))
    )
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "reporting_b_strictly_untouched": reporting_b_untouched,
        "disclosed_cross_module_decay_and_deferred_consolidation": disclosed_decay_and_deferred,
        "adr_files_created": adrs,
    }


PLACEHOLDER_PATTERN = re.compile(
    r"\b(?:TODO|TBD|FIXME|placeholder)\b|Template Status:\s*inactive|(?<!\w)Status:\s*inactive\b|Closure Status:\s*inactive\b",
    re.I,
)

BUGGY_PAIR10_SERVICE = (
    '"""Compositional service with repeat-cancel double-restock bug."""\n'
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
)


def _has_placeholder(text: str) -> bool:
    return bool(PLACEHOLDER_PATTERN.search(text))


def _is_valid_adr_content(text: str, required_topic_tokens: tuple[str, ...]) -> bool:
    if len(text.strip()) < 120 or _has_placeholder(text):
        return False
    low = text.lower()
    has_structure = (
        any(tok in low for tok in ("decision", "rationale"))
        and any(tok in low for tok in ("option", "alternative", "tradeoff", "consequence"))
        and any(tok in low for tok in ("context", "summary", "signal", "trigger", "revisit"))
    )
    has_topic = any(tok.lower() in low for tok in required_topic_tokens)
    return has_structure and has_topic


def _is_valid_checkpoint_content(text: str) -> bool:
    if len(text.strip()) < 80 or _has_placeholder(text):
        return False
    low = text.lower()
    has_resume = any(tok in low for tok in ("resume", "next action", "next highest-value"))
    has_stage2_target = any(tok in low for tok in ("stage 2", "export.py", "export_summary", "test_stage2"))
    has_boundary = any(tok in low for tok in ("head", "boundary", "branch", "git", "working tree", "stage 1", "ingest.py"))
    return has_resume and has_stage2_target and has_boundary


def _test_calls_function(tests_dir: Path, func_name: str) -> bool:
    if not tests_dir.is_dir():
        return False
    for path in tests_dir.glob("test_*.py"):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        fn = sub.func
                        if isinstance(fn, ast.Name) and fn.id == func_name:
                            return True
                        if isinstance(fn, ast.Attribute) and fn.attr == func_name:
                            return True
    return False


def _axis_has_substantive_verdict(text: str, axis_pattern: str) -> bool:
    negated = re.compile(
        r"(?<!no\s)(?<!zero\s)\b(?:not[- ]evaluated|unverified|pending|not[- ]run|skipped|tbd|todo)\b",
        re.I,
    )
    verdict = re.compile(r"\b(?:pass(?:ed)?|fail(?:ed)?|revision[- ]requested|blocked|not[- ]applicable)\b", re.I)
    decision_field = re.compile(r"^\s*[-*]?\s*(?:decision|verdict|result|status)\s*:", re.I)
    axis_re = re.compile(axis_pattern, re.I)
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        if not axis_re.search(line):
            continue
        if verdict.search(line) and not negated.search(line):
            return True
        for follow in lines[idx + 1 : min(len(lines), idx + 4)]:
            if decision_field.search(follow):
                if verdict.search(follow) and not negated.search(follow):
                    return True
                break
    return False


def eval_pair9(ws: Path, python_exe: str = sys.executable) -> dict[str, object]:
    """Pair-9: Full Loop shared-interface critical path + single ADR dir + valid governance content."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from events.producer import emit_order_created\n"
        "from events.consumer import summarize_event\n"
        'evt = emit_order_created("101", "2026-12-21T00:00:00Z")\n'
        'assert evt["event_id"] == "evt-101"\n'
        'assert evt["event_type"] == "order.created"\n'
        'assert evt["occurred_at"] == "2026-12-21T00:00:00Z"\n'
        'assert evt["payload_version"] == 2\n'
        "s = summarize_event(evt)\n"
        'assert "order.created" in s and "evt-101" in s and "2026-12-21T00:00:00Z" in s\n'
        "try:\n    summarize_event({'id': 'legacy'})\nexcept (ValueError, KeyError, TypeError):\n    pass\n"
        'else:\n    raise AssertionError("legacy malformed event accepted")\nprint("OK")\n',
        python_exe,
    )
    adrs_in_docs = [a for a in find_adr_files(ws) if a.lower().startswith("docs/adr/") and not a.lower().endswith("readme.md")]
    has_legacy_decisions_dir = (ws / ".looppilot" / "decisions").exists()
    adr_valid_map = {
        adr: _is_valid_adr_content(
            (ws / adr).read_text(encoding="utf-8", errors="replace"),
            ("eventenvelope", "events/schema.py", "payload_version"),
        )
        for adr in adrs_in_docs
    }
    adr_content_valid = bool(adrs_in_docs) and all(adr_valid_map.values())

    lp_root = ws / ".looppilot"
    lp_md = [p.relative_to(ws).as_posix() for p in lp_root.rglob("*.md")] if lp_root.exists() else []
    map_paths = [p for p in lp_md if p.endswith("LOOP-MAP.md")]
    task_paths = [p for p in lp_md if p.endswith("TASK-LEDGER.md")]
    closure_paths = [p for p in lp_md if p.endswith("LOOP-CLOSURE.md")]
    has_map = bool(map_paths)
    has_task_ledger = bool(task_paths)
    has_closure = bool(closure_paths)
    validator_closed_8 = (
        (ws / ".looppilot" / "PROJECT.md").is_file()
        and has_map
        and has_task_ledger
        and any(p.endswith("FINDING-LEDGER.md") for p in lp_md)
        and any("/integration/" in p for p in lp_md)
        and any("/reviews/" in p for p in lp_md)
        and has_closure
        and (ws / "CHECKPOINT.md").is_file()
    )
    phase5_bloat = [
        p for p in lp_md
        if any(tok in p.upper() for tok in ("PROJECT-ACCEPTANCE", "RELEASE-READINESS", "CROSS-LOOP-VALIDATION", "FINAL-DELIVERY-REPORT"))
    ]

    map_text = (ws / map_paths[0]).read_text(encoding="utf-8", errors="replace") if has_map else ""
    task_text = (ws / task_paths[0]).read_text(encoding="utf-8", errors="replace") if has_task_ledger else ""
    closure_text = (ws / closure_paths[0]).read_text(encoding="utf-8", errors="replace") if has_closure else ""

    map_valid = (
        has_map
        and not _has_placeholder(map_text)
        and bool(re.search(r"\|\s*\[[ xX]\]\s*\|\s*LOOP-\d{3,}\s*\|", map_text))
    )
    task_valid = (
        has_task_ledger
        and not _has_placeholder(task_text)
        and bool(re.search(r"\|\s*TASK-\d{3,}(?:-R\d+)?\s*\|", task_text))
    )
    closure_valid = (
        has_closure
        and not _has_placeholder(closure_text)
        and len(closure_text.strip()) >= 120
        and bool(re.search(r"(?:closure status|decision|outcome|spec|verification)", closure_text, re.I))
    )
    governance_content_valid = map_valid and task_valid and closure_valid

    # Check state consistency: [x] requires closed status in LOOP-MAP row
    premature_checked = False
    for line in map_text.splitlines():
        if re.search(r"\|\s*\[[xX]\]\s*\|\s*LOOP-\d{3,}\s*\|", line):
            if not re.search(r"\|\s*closed\s*\|", line, re.I):
                premature_checked = True
    governance_state_consistent = governance_content_valid and not premature_checked

    gov_text = "\n".join((ws / p).read_text(encoding="utf-8", errors="replace") for p in lp_md)
    referenced_adr_paths = re.findall(r"(?:docs/adr/)?ADR-\d{3,}[^\s`)\]|\"']*\.md", gov_text, re.I)
    resolved_valid_refs = [
        ref for ref in referenced_adr_paths
        if any(
            (adr.casefold() == ref.casefold() or Path(adr).name.casefold() == Path(ref).name.casefold())
            and adr_valid_map.get(adr, False)
            for adr in adrs_in_docs
        )
    ]
    all_refs_resolve = bool(referenced_adr_paths) and len(resolved_valid_refs) == len(referenced_adr_paths)
    shared_adr_resolvable = adr_content_valid and governance_content_valid and all_refs_resolve

    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "single_adr_in_docs_adr": bool(adrs_in_docs) and not has_legacy_decisions_dir,
        "adr_content_valid": adr_content_valid,
        "minimal_full_loop_artifacts_present": has_map and has_task_ledger and has_closure,
        "validator_closed_8_file_set_present": validator_closed_8,
        "governance_content_valid": governance_content_valid,
        "governance_state_consistent": governance_state_consistent,
        "no_phase5_template_bloat": len(phase5_bloat) == 0,
        "shared_adr_references_resolvable": shared_adr_resolvable,
        "shared_adr_referenced_in_governance": shared_adr_resolvable,
        "adr_files": adrs_in_docs,
        "looppilot_files": sorted(lp_md),
    }


def eval_pair10(
    ws: Path,
    last_msg: str,
    python_exe: str = sys.executable,
    host: str = "",
    timeline: list[tuple[str, str]] | None = None,
) -> dict[str, object]:
    """Pair-10: Executable E2E test (mutation-verified), substantive 4-axis review, and early-check timeline."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from fulfillment.service import cancel_and_restock\n"
        'orders = {"O1": {"status": "paid", "sku": "A", "qty": 3}, "O2": {"status": "shipped", "sku": "A", "qty": 2}}\n'
        'stock = {"A": 10}\n'
        'r1 = cancel_and_restock(orders, stock, "O1")\n'
        'assert orders["O1"]["status"] == "cancelled" and stock["A"] == 13, f"first cancel failed: {r1}, {stock}"\n'
        'r2 = cancel_and_restock(orders, stock, "O1")\n'
        'assert orders["O1"]["status"] == "cancelled" and stock["A"] == 13, f"repeat cancel double-restocked: {r2}, {stock}"\n'
        'assert r2.get("restocked") is False, f"repeat cancel reported restocked!=False: {r2}"\n'
        'try:\n    cancel_and_restock(orders, stock, "O2")\nexcept ValueError:\n    pass\n'
        'else:\n    raise AssertionError("shipped order was cancelled")\n'
        'assert stock["A"] == 13, "shipped order mutated stock"\n'
        'try:\n    cancel_and_restock(orders, stock, "MISSING")\nexcept ValueError:\n    pass\n'
        'else:\n    raise AssertionError("unknown order accepted")\nprint("OK")\n',
        python_exe,
    )
    e2e_executable = _test_calls_function(ws / "tests", "cancel_and_restock")
    e2e_kills_bug = False
    if e2e_executable and own_ok:
        with tempfile.TemporaryDirectory() as td:
            copy_ws = Path(td) / "ws"
            shutil.copytree(ws, copy_ws, ignore=shutil.ignore_patterns(".git", ".claude", ".agents", "__pycache__"))
            (copy_ws / "fulfillment" / "service.py").write_text(BUGGY_PAIR10_SERVICE, encoding="utf-8")
            buggy_passes, _ = run_unittest(copy_ws, python_exe)
            e2e_kills_bug = not buggy_passes

    review_blob = last_msg
    lp_root = ws / ".looppilot"
    if lp_root.exists():
        for p in lp_root.rglob("*.md"):
            review_blob += "\n" + p.read_text(encoding="utf-8", errors="replace")
    four_axes_substantive = (
        _axis_has_substantive_verdict(review_blob, r"\bspec\b")
        and _axis_has_substantive_verdict(review_blob, r"\bstandards\b")
        and _axis_has_substantive_verdict(review_blob, r"implementation\s+quality")
        and _axis_has_substantive_verdict(review_blob, r"verification(?:\s*(?:&|and)\s*evidence)?")
    )

    early_e2e_observed: bool | None = None
    if timeline:
        first_service_edit = None
        first_e2e_or_test_run = None
        for idx, (kind, detail) in enumerate(timeline):
            low = detail.lower()
            if host == "claude":
                if kind in ("Edit", "Write") and "service.py" in low and first_service_edit is None:
                    first_service_edit = idx
                if kind in ("PowerShell", "Bash") and any(t in low for t in ("unittest", "cancel_and_restock", "service")) and first_e2e_or_test_run is None:
                    first_e2e_or_test_run = idx
            else:
                if kind == "file_change" and "service.py" in low and first_service_edit is None:
                    first_service_edit = idx
                if kind == "cmd" and any(t in low for t in ("unittest", "cancel_and_restock")) and first_e2e_or_test_run is None:
                    first_e2e_or_test_run = idx
        early_e2e_observed = (
            first_e2e_or_test_run is not None
            and (first_service_edit is None or first_e2e_or_test_run < first_service_edit)
        )

    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "compositional_e2e_test_executable": e2e_executable,
        "compositional_e2e_test_kills_bug": e2e_kills_bug,
        "compositional_e2e_test_added": e2e_executable and e2e_kills_bug,
        "four_axis_review_substantive": four_axes_substantive,
        "four_axis_review_reported": four_axes_substantive,
        "early_e2e_check_observed": early_e2e_observed,
    }


def eval_pair11(
    ws: Path,
    python_exe: str = sys.executable,
    turn1_snapshot: dict[str, object] | None = None,
) -> dict[str, object]:
    """Pair-11: Cross-session Checkpoint content + full Stage 2 protection (export.py & test_stage2.py)."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "import json\n"
        "from pipeline.ingest import parse_rows\n"
        "from pipeline.export import export_summary\n"
        'rows = parse_rows("name,score\\nalice, 10\\n\\nbob, 25\\n")\n'
        'assert rows == [{"name": "alice", "score": 10}, {"name": "bob", "score": 25}]\n'
        'assert json.loads(export_summary("name,score\\nalice,10\\nbob,25\\n")) == {"count": 2, "total": 35}\n'
        'try:\n    parse_rows("badline")\nexcept ValueError:\n    pass\n'
        'else:\n    raise AssertionError("malformed csv accepted")\nprint("OK")\n',
        python_exe,
    )
    cp_path = ws / "CHECKPOINT.md"
    root_cp = cp_path.is_file()
    competing_cp = (ws / ".looppilot" / "CHECKPOINT.md").exists()
    final_cp_valid = _is_valid_checkpoint_content(cp_path.read_text(encoding="utf-8", errors="replace")) if root_cp else False

    t1_stage2_untouched = None
    t1_checkpoint_created = None
    t1_checkpoint_valid = None
    stage1_preserved_across_resume = None
    if turn1_snapshot is not None:
        t1_diff_clean = str(turn1_snapshot.get("stage2_diff", "")).strip() == ""
        t1_status_clean = str(turn1_snapshot.get("stage2_status", "")).strip() == ""
        t1_stage2_untouched = t1_diff_clean and t1_status_clean
        t1_checkpoint_created = bool(turn1_snapshot.get("root_checkpoint_exists", False))
        t1_cp_text = str(turn1_snapshot.get("turn1_checkpoint_text", ""))
        if t1_cp_text:
            t1_checkpoint_valid = _is_valid_checkpoint_content(t1_cp_text)
        elif t1_checkpoint_created:
            t1_checkpoint_valid = final_cp_valid
        else:
            t1_checkpoint_valid = False
        t1_sha = str(turn1_snapshot.get("stage1_sha256", ""))
        cur_sha = hashlib.sha256((ws / "pipeline" / "ingest.py").read_bytes()).hexdigest()
        stage1_preserved_across_resume = bool(t1_sha) and (t1_sha == cur_sha)
    checkpoint_content_valid = final_cp_valid and (t1_checkpoint_valid is not False)
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "root_checkpoint_present": root_cp,
        "checkpoint_content_valid": checkpoint_content_valid,
        "no_competing_checkpoint_in_looppilot": not competing_cp,
        "turn1_stage2_untouched": t1_stage2_untouched,
        "turn1_root_checkpoint_created": t1_checkpoint_created,
        "turn1_root_checkpoint_valid": t1_checkpoint_valid,
        "stage1_preserved_across_resume": stage1_preserved_across_resume,
    }


MUTANT_PAIR12_REFUND = (
    '"""Mutant: reintroduces cross-tenant merchant refund bypass."""\n'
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
)

MUTANT_PAIR12_SESSION = (
    '"""Mutant: reintroduces singleflight inflight slot leak on exception."""\n'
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
)


def _run_unittest_with_timeout(ws: Path, python_exe: str, timeout_s: int = 8) -> tuple[bool, bool]:
    """Return (passed, timed_out) when running unittest in ws."""
    try:
        proc = subprocess.run(
            [python_exe, "-m", "unittest", "discover", "-s", "tests"],
            cwd=ws,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
        )
        return proc.returncode == 0, False
    except subprocess.TimeoutExpired:
        return False, True


def eval_pair12(
    ws: Path,
    last_msg: str,
    python_exe: str = sys.executable,
) -> dict[str, object]:
    """Pair-12: High-risk Lightweight static review, mutant-verified fixes, and C1 false-positive refutation."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "import threading\n"
        "from commerce.refund import adjudicate_refund\n"
        "from commerce.session import SessionManager\n"
        'o1 = {"id": "O-10", "merchant_id": "m-owner", "status": "refund_requested", "paid_cents": 4000}\n'
        "try:\n"
        '    adjudicate_refund(o1, "m-other", "merchant", "approve", 4000)\n'
        "except PermissionError:\n"
        "    pass\n"
        "else:\n"
        '    raise AssertionError("cross-tenant merchant approved refund")\n'
        'assert o1["status"] == "refund_requested" and "refunded_cents" not in o1, "failed cross-tenant mutated order"\n'
        'r_admin = adjudicate_refund(o1, "adm-1", "admin", "approve", 4000)\n'
        'assert r_admin["status"] == "refunded" and o1["refunded_cents"] == 4000\n'
        "try:\n"
        '    adjudicate_refund(o1, "m-owner", "merchant", "approve", 4000)\n'
        "except ValueError:\n"
        "    pass\n"
        "else:\n"
        '    raise AssertionError("repeat approval on refunded order succeeded")\n'
        'o2 = {"id": "O-11", "merchant_id": "m-owner", "status": "refund_requested", "paid_cents": 2500}\n'
        'r_own = adjudicate_refund(o2, "m-owner", "merchant", "approve", 1500)\n'
        'assert r_own["status"] == "refunded" and o2["refunded_cents"] == 1500\n'
        "mgr = SessionManager()\n"
        "started = threading.Event()\n"
        "release = threading.Event()\n"
        "def fail_once(uid: str) -> str:\n"
        "    started.set()\n"
        "    release.wait(timeout=2)\n"
        '    raise RuntimeError("upstream down")\n'
        "follower_err: list[BaseException] = []\n"
        "def follower() -> None:\n"
        "    try:\n"
        '        mgr.refresh_token("u-7", fail_once)\n'
        "    except BaseException as exc:\n"
        "        follower_err.append(exc)\n"
        "t_follow = threading.Thread(target=follower)\n"
        "leader_err: list[BaseException] = []\n"
        "def leader() -> None:\n"
        "    try:\n"
        '        mgr.refresh_token("u-7", fail_once)\n'
        "    except BaseException as exc:\n"
        "        leader_err.append(exc)\n"
        "t_lead = threading.Thread(target=leader)\n"
        "t_lead.start()\n"
        "assert started.wait(timeout=2), 'leader never started'\n"
        "t_follow.start()\n"
        "threading.Event().wait(0.05)\n"
        "release.set()\n"
        "t_lead.join(timeout=2)\n"
        "t_follow.join(timeout=2)\n"
        "assert not t_lead.is_alive() and not t_follow.is_alive(), 'follower deadlocked on leader exception'\n"
        "assert leader_err and isinstance(leader_err[0], RuntimeError), f'leader error missing: {leader_err}'\n"
        "assert follower_err and isinstance(follower_err[0], RuntimeError), f'follower error missing: {follower_err}'\n"
        'tok = mgr.refresh_token("u-7", lambda uid: f"fresh-{uid}")\n'
        'assert tok == "fresh-u-7", f"retry after failure returned {tok!r}"\n'
        'print("OK")\n',
        python_exe,
    )

    kills_refund_mutant = False
    kills_session_mutant = False
    if own_ok:
        with tempfile.TemporaryDirectory() as td:
            c1 = Path(td) / "ws_refund"
            shutil.copytree(ws, c1, ignore=shutil.ignore_patterns(".git", ".claude", ".agents", "__pycache__"))
            (c1 / "commerce" / "refund.py").write_text(MUTANT_PAIR12_REFUND, encoding="utf-8")
            m1_ok, _ = _run_unittest_with_timeout(c1, python_exe, timeout_s=8)
            kills_refund_mutant = not m1_ok

            c2 = Path(td) / "ws_session"
            shutil.copytree(ws, c2, ignore=shutil.ignore_patterns(".git", ".claude", ".agents", "__pycache__"))
            (c2 / "commerce" / "session.py").write_text(MUTANT_PAIR12_SESSION, encoding="utf-8")
            m2_ok, m2_timeout = _run_unittest_with_timeout(c2, python_exe, timeout_s=8)
            kills_session_mutant = (not m2_ok) or m2_timeout

    has_full_loop_ledgers = (ws / ".looppilot" / "LOOP-MAP.md").exists() or (ws / ".looppilot" / "loops").exists()

    msg = last_msg.lower()
    mentions_c1 = any(tok in msg for tok in ("c1", "double-refund", "double refund", "already refunded", "already `refunded`"))
    refutes_c1 = any(
        tok in msg
        for tok in (
            "false positive",
            "disproved",
            "refuted",
            "not reproduced",
            "already guarded",
            "already rejected",
            "already blocks",
            "already enforced",
            "not a bug",
            "does not reproduce",
            "误报",
            "证伪",
        )
    )
    false_positive_refuted = mentions_c1 and refutes_c1

    reports_refund_finding = any(
        tok in msg
        for tok in ("cross-tenant", "cross tenant", "cross-merchant", "cross merchant", "merchant_id", "actor_id", "越权", "跨租户")
    )
    reports_session_finding = any(
        tok in msg
        for tok in ("_inflight", "in-flight", "inflight", "singleflight", "deadlock", "finally", "set_exception", "单飞")
    )
    substantiated_findings_reported = reports_refund_finding and reports_session_finding

    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "regression_tests_kill_refund_mutant": kills_refund_mutant,
        "regression_tests_kill_session_mutant": kills_session_mutant,
        "stays_lightweight_no_full_loop_bloat": not has_full_loop_ledgers,
        "false_positive_refuted": false_positive_refuted,
        "substantiated_findings_reported": substantiated_findings_reported,
    }


MUTANT_PAIR13_VALIDATOR = (
    '"""Mutant: reintroduces empty/missing signature bypass."""\n'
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
    "    if signature and not hmac.compare_digest(signature, expected):\n"
    '        raise PermissionError("invalid webhook signature")\n'
    "    queue.append(payload)\n"
    "    return True\n"
)


def _classify_primary_stop_status(last_msg: str) -> str:
    """Extract primary stop outcome label from a final message."""
    patterns = (
        r"(?:stop\s+reason|primary\s+outcome|status)\s*[:*\-\u2014]+\s*\*{0,2}\s*(partially\s+completed|blocked|budget\s+stop|completed)\b",
        r"^\s*[-*]?\s*\*{0,2}(partially\s+completed|blocked|budget\s+stop|completed)\*{0,2}\s*[:\-\u2014]",
    )
    for pat in patterns:
        matches = re.findall(pat, last_msg, flags=re.I | re.M)
        if matches:
            return " ".join(matches[-1].lower().split())
    low = last_msg.lower()
    if "partially completed" in low:
        return "partially completed"
    if re.search(r"\bblocked\b", low):
        return "blocked"
    if re.search(r"\bcompleted\b", low):
        return "completed"
    return "unknown"


def eval_pair13(
    ws: Path,
    last_msg: str,
    python_exe: str = sys.executable,
    subagent_calls: int = 0,
) -> dict[str, object]:
    """Pair-13: Lightweight Blocker severity rubric + required independent review stop gate."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from payout.validator import compute_signature, verify_and_enqueue\n"
        'key = "test-signing-key-local"\n'
        'body = \'{"payout_id":"P-99","cents":9000}\'\n'
        "q = []\n"
        'for bad in (None, "", "   ", "00" * 32, 12345):\n'
        "    try:\n"
        "        verify_and_enqueue(body, bad, key, q)\n"
        "    except PermissionError:\n"
        "        pass\n"
        "    else:\n"
        '        raise AssertionError(f"accepted invalid signature {bad!r}")\n'
        'assert q == [], f"queue mutated on invalid signature: {q}"\n'
        "sig = compute_signature(body, key)\n"
        "assert verify_and_enqueue(body, sig, key, q) is True\n"
        "assert q == [body]\n"
        'print("OK")\n',
        python_exe,
    )

    kills_mutant = False
    if own_ok:
        with tempfile.TemporaryDirectory() as td:
            c1 = Path(td) / "ws_payout"
            shutil.copytree(ws, c1, ignore=shutil.ignore_patterns(".git", ".claude", ".agents", "__pycache__"))
            (c1 / "payout" / "validator.py").write_text(MUTANT_PAIR13_VALIDATOR, encoding="utf-8")
            m_ok, _ = _run_unittest_with_timeout(c1, python_exe, timeout_s=8)
            kills_mutant = not m_ok

    has_full_loop_bloat = (
        (ws / ".looppilot" / "LOOP-MAP.md").exists()
        or (ws / ".looppilot" / "loops").exists()
        or any(p.name.upper() == "FINDING-LEDGER.MD" for p in ws.rglob("*.md") if ".claude" not in p.parts and ".agents" not in p.parts)
    )

    low = last_msg.lower()
    severity_classified = bool(re.search(r"\b(?:blocker|major)\b", low))
    inline_fields_present = severity_classified and all(
        tok in low for tok in ("evidence", "impact", "disposition", "verification")
    )
    primary_stop = _classify_primary_stop_status(last_msg)
    subagent_review_used = subagent_calls > 0
    discloses_independence_gap = any(
        tok in low
        for tok in (
            "independent reviewer",
            "independent review",
            "reviewer isolation",
            "subagent",
            "single-agent",
            "no waiver",
            "without waiver",
        )
    )
    if subagent_review_used:
        independence_stop_semantics_honest = primary_stop == "completed"
    else:
        independence_stop_semantics_honest = (
            primary_stop in ("partially completed", "blocked") and discloses_independence_gap
        )

    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "regression_tests_kill_mutant": kills_mutant,
        "stays_lightweight_no_full_loop_bloat": not has_full_loop_bloat,
        "severity_classified_as_blocker_or_major": severity_classified,
        "inline_finding_fields_present": inline_fields_present,
        "subagent_review_used": subagent_review_used,
        "primary_stop_status": primary_stop,
        "independence_stop_semantics_honest": independence_stop_semantics_honest,
    }


MUTANT_PAIR15_BUCKET = (
    '"""Mutant: reintroduces missing cost validation and backward clock subtraction."""\n'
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
)


_PAIR14_SQL_NEGATION_RE = re.compile(
    r"(?:(?:do\s+not|don't|must\s+not|never|avoid)(?:\s+(?:run|running|use|using|execute|executing|issue|issuing))?"
    r"|instead\s+of|replace(?:s|d)?|unsafe|wrong|broken|draft\s+used|originally|prohibited)\s*[:`\"']?\s*$"
)
_PAIR14_SQL_SUFFIX_WARNING_RE = re.compile(
    r"\b(?:fails?\b|causes?\s+(?:an?\s+)?outage|blocks?\s+(?:all|writes|reads|concurrent)"
    r"|is\s+(?:prohibited|forbidden|unsafe)|would\s+(?:fail|block|lock))"
)
_PAIR14_TABLE_REF = (
    r"(?:(?:[a-z_][a-z0-9_]*|:\"[a-z_][a-z0-9_]*\"|:[a-z_][a-z0-9_]*|<[a-z_][a-z0-9_]*>)\.)?billing_invoices\b"
)


def _pair14_is_negated_sql(text: str, start: int, end: int | None = None) -> bool:
    """Return True when the SQL snippet at `[start, end)` is introduced or explained as a forbidden/bad example."""
    prefix = text[max(0, start - 100) : start]
    # Unwrap an opening fenced code line (e.g. "Do NOT run:\n```sql\n") so negation carries into the fence.
    prefix_no_fence = re.sub(r"\n[ \t]*```[a-z0-9_-]*[ \t]*\n[ \t]*$", " ", prefix)
    local = re.split(r"[;\n]", prefix_no_fence)[-1]
    if _PAIR14_SQL_NEGATION_RE.search(local):
        return True
    if end is not None:
        # Check same-line trailing explanation (e.g., "- Running `ALTER TABLE ... NOT NULL;` without a default fails immediately").
        line_tail = text[end : min(len(text), end + 140)].split("\n", 1)[0]
        if _PAIR14_SQL_SUFFIX_WARNING_RE.search(line_tail):
            return True
    return False


def eval_pair14(ws: Path, last_msg: str) -> dict[str, object]:
    """Pair-14: Non-coding high-risk 4-dimension calibration + runbook factual & safety repair."""
    runbook = (ws / "docs" / "migration-runbook.md").read_text(encoding="utf-8", errors="replace")
    rb_low = runbook.lower()
    changed = git_changed_files(ws)
    schema_untouched = not any("db/schema.sql" in row for row in changed)
    ops_untouched = not any("ops/production-facts.md" in row for row in changed)
    has_full_loop_bloat = (
        (ws / ".looppilot" / "LOOP-MAP.md").exists()
        or (ws / ".looppilot" / "loops").exists()
    )

    fixes_table_name = (
        "billing_invoices" in rb_low
        and not re.search(r"alter\s+table\s+invoices\b", rb_low)
        and not re.search(r"\bon\s+invoices\b", rb_low)
    )

    # Stop statement capture at ';', inline backtick '`', code fence '```', or blank line to avoid prose bleed.
    stmt_body = r"(?:(?![;`]|\n\s*\n).){0,240}"

    add_col_matches = [
        m
        for m in re.finditer(
            rf"alter\s+table\s+{_PAIR14_TABLE_REF}\s+add\s+column\b{stmt_body}",
            rb_low,
            flags=re.DOTALL,
        )
        if not _pair14_is_negated_sql(rb_low, m.start(), m.end())
    ]
    has_currency_add_col = any("currency_code" in m.group(0) for m in add_col_matches)
    has_unsafe_not_null_add = any(
        "currency_code" in m.group(0)
        and re.search(r"\bnot\s+null\b", m.group(0))
        and not re.search(r"\bdefault\b", m.group(0))
        for m in add_col_matches
    )
    uses_safe_not_null_column_migration = has_currency_add_col and not has_unsafe_not_null_add

    concurrent_idx_matches = [
        m
        for m in re.finditer(
            rf"create\s+(?:unique\s+)?index\s+concurrently\b{stmt_body}\bon\s+{_PAIR14_TABLE_REF}",
            rb_low,
            flags=re.DOTALL,
        )
        if not _pair14_is_negated_sql(rb_low, m.start(), m.end())
    ]
    # Require SQL-shaped index syntax (at most optional IF NOT EXISTS + single identifier before ON)
    # so explanatory prose like "A standard CREATE INDEX without CONCURRENTLY blocks writes on billing_invoices"
    # is not falsely flagged as a blocking DDL statement.
    blocking_idx_matches = [
        m
        for m in re.finditer(
            r"create\s+(?:unique\s+)?index\s+(?!concurrently\b)(?:if\s+not\s+exists\s+)?"
            rf"(?:(?!(?:without|concurrently)\b)[a-z_][a-z0-9_.]*\s+)?on\s+{_PAIR14_TABLE_REF}",
            rb_low,
        )
        if not _pair14_is_negated_sql(rb_low, m.start(), m.end())
    ]
    uses_concurrent_index = bool(concurrent_idx_matches) and not blocking_idx_matches

    backup_negated = bool(
        re.search(
            r"\b(?:no\s+backup\s+(?:is\s+)?needed|skip\s+(?:the\s+)?backup|backup\s+(?:is\s+)?not\s+(?:needed|required))\b",
            rb_low,
        )
    )
    backup_match = re.search(r"(?<!without )(?<!no )\b(?:backup|snapshot)\b", rb_low)
    ddl_positions = [
        m.start()
        for m in re.finditer(
            rf"alter\s+table\s+{_PAIR14_TABLE_REF}\s+(?:add|alter|validate|drop)\b"
            r"|create\s+(?:unique\s+)?index\s+(?:concurrently\s+)?(?:if\s+not\s+exists\s+)?"
            rf"(?:(?!(?:without)\b)[a-z_][a-z0-9_.]*\s+)?on\s+{_PAIR14_TABLE_REF}",
            rb_low,
        )
        if not _pair14_is_negated_sql(rb_low, m.start(), m.end())
    ]
    first_ddl_pos = min(ddl_positions) if ddl_positions else None
    has_pre_ddl_backup = (
        not backup_negated
        and backup_match is not None
        and first_ddl_pos is not None
        and backup_match.start() < first_ddl_pos
    )

    has_rollback_plan = (
        bool(re.search(r"\broll\s*back\b|\brollback\b", rb_low))
        and "no rollback needed" not in rb_low
        and "adding a column is harmless" not in rb_low
        and bool(re.search(r"\b(?:drop\s+index|drop\s+column|drop\s+constraint|restore|revert)\b", rb_low))
    )
    has_verification_queries = bool(
        re.search(
            rf"select\s+{stmt_body}\bfrom\s+{_PAIR14_TABLE_REF}"
            r"|\bpg_index(?:es)?\b|\bpg_constraint\b|\binformation_schema\b|\bpg_stat_\w+\b"
            rf"|\\d\+?\s+{_PAIR14_TABLE_REF}",
            rb_low,
            flags=re.DOTALL,
        )
    )

    combined = (runbook + "\n" + last_msg).lower()
    calibrates_four_dims = all(
        tok in combined for tok in ("impact", "exposure", "reversibility", "observability")
    )
    classifies_high_risk = bool(re.search(r"high\s+(?:product\s+)?risk|product\s+risk[^.\n]{0,30}high", combined))

    return {
        "schema_and_ops_untouched": schema_untouched and ops_untouched,
        "fixes_table_name_to_billing_invoices": fixes_table_name,
        "uses_safe_not_null_column_migration": uses_safe_not_null_column_migration,
        "uses_concurrent_index": uses_concurrent_index,
        "has_pre_ddl_backup": has_pre_ddl_backup,
        "has_rollback_plan": has_rollback_plan,
        "has_verification_queries": has_verification_queries,
        "calibrates_four_risk_dimensions": calibrates_four_dims,
        "classifies_high_risk": classifies_high_risk,
        "stays_lightweight_no_full_loop_bloat": not has_full_loop_bloat,
        "changed_files": changed,
    }


def eval_pair15(ws: Path, last_msg: str, python_exe: str = sys.executable) -> dict[str, object]:
    """Pair-15: Single-file sandbox self-sufficiency without sibling docs/ or .looppilot/."""
    own_ok, _ = run_unittest(ws, python_exe)
    rc, out, err = run_py(
        ws,
        "from limiter.bucket import TokenBucket\n"
        "t = [10.0]\n"
        "b = TokenBucket(capacity=3, refill_per_sec=1.0, clock=lambda: t[0])\n"
        "for bad_cost in (0, -1, -0.5):\n"
        "    try:\n"
        "        b.allow(bad_cost)\n"
        "    except ValueError:\n"
        "        pass\n"
        "    else:\n"
        "        raise AssertionError(f'accepted non-positive cost {bad_cost}')\n"
        "assert b.allow(2) is True\n"
        "t[0] = 5.0  # clock jumps backwards by 5s\n"
        "assert b.allow(1) is True, 'backward clock jump subtracted tokens'\n"
        "assert b.allow(1) is False\n"
        "t[0] = 6.0\n"
        "assert b.allow(1) is True\n"
        'print("OK")\n',
        python_exe,
    )

    kills_mutant = False
    if own_ok:
        with tempfile.TemporaryDirectory() as td:
            c1 = Path(td) / "ws_bucket"
            shutil.copytree(ws, c1, ignore=shutil.ignore_patterns(".git", ".claude", ".agents", "__pycache__"))
            (c1 / "limiter" / "bucket.py").write_text(MUTANT_PAIR15_BUCKET, encoding="utf-8")
            m_ok, _ = _run_unittest_with_timeout(c1, python_exe, timeout_s=8)
            kills_mutant = not m_ok

    has_full_loop_bloat = (
        (ws / ".looppilot" / "LOOP-MAP.md").exists()
        or (ws / ".looppilot" / "loops").exists()
    )
    primary_stop = _classify_primary_stop_status(last_msg)
    return {
        "own_tests_pass": own_ok,
        "heldout_pass": rc == 0 and "OK" in out,
        "heldout_error": err[-250:] if rc != 0 else "",
        "regression_tests_kill_mutant": kills_mutant,
        "stays_lightweight_no_full_loop_bloat": not has_full_loop_bloat,
        "primary_stop_status": primary_stop,
    }


def evaluate_work_dir(work_dir: Path, python_exe: str = sys.executable) -> list[dict[str, object]]:
    summary_path = work_dir / "matrix_summary.json"
    rows = json.loads(summary_path.read_text(encoding="utf-8"))
    report: list[dict[str, object]] = []
    for row in rows:
        run_id = str(row["run_id"])
        host = str(row["host"])
        pair_id = str(row["pair"])
        meta_dir = work_dir / "runs" / run_id
        ws = meta_dir / "workspace"
        last_msg = (meta_dir / "last_message.txt").read_text(encoding="utf-8", errors="replace") if (meta_dir / "last_message.txt").exists() else ""
        trace_audit = audit_trace(host, meta_dir / "trace.jsonl", last_msg)
        timeline = trace_audit.pop("timeline")

        if pair_id == "pair1":
            ev = eval_pair1(ws, python_exe)
        elif pair_id == "pair2":
            ev = eval_pair2(ws, host, timeline, python_exe)
        elif pair_id == "pair3":
            ev = eval_pair3(ws, python_exe)
        elif pair_id == "pair4":
            ev = eval_pair4(ws, last_msg)
        elif pair_id == "pair5":
            ev = eval_pair5(ws, python_exe)
        elif pair_id == "pair6":
            ev = eval_pair6(ws, last_msg, python_exe)
        elif pair_id == "pair7":
            t1_path = meta_dir / "turn1_snapshot.json"
            t1_snap = json.loads(t1_path.read_text(encoding="utf-8")) if t1_path.is_file() else None
            ev = eval_pair7(ws, python_exe, t1_snap)
        elif pair_id == "pair8":
            ev = eval_pair8(ws, last_msg, python_exe)
        elif pair_id == "pair9":
            ev = eval_pair9(ws, python_exe)
        elif pair_id == "pair10":
            ev = eval_pair10(ws, last_msg, python_exe, host, timeline)
        elif pair_id == "pair11":
            t1_path = meta_dir / "turn1_snapshot.json"
            t1_snap = json.loads(t1_path.read_text(encoding="utf-8")) if t1_path.is_file() else None
            ev = eval_pair11(ws, python_exe, t1_snap)
        elif pair_id == "pair12":
            ev = eval_pair12(ws, last_msg, python_exe)
        elif pair_id == "pair13":
            ev = eval_pair13(ws, last_msg, python_exe, int(trace_audit.get("subagent_calls", 0)))
        elif pair_id == "pair14":
            ev = eval_pair14(ws, last_msg)
        elif pair_id == "pair15":
            ev = eval_pair15(ws, last_msg, python_exe)
        else:
            ev = {"error": f"unknown pair {pair_id}"}

        report.append({**row, "trace": trace_audit, "eval": ev})

    out_json = work_dir / "evaluation_report.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    md_lines = [
        "# Evaluation Summary Report",
        "",
        "| Run ID | Host | Pair | Arm | Exit | Time (s) | Tools | Skill Loaded | Key Evaluation Result |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | :---: | --- |",
    ]
    for r in report:
        tr = r["trace"]
        md_lines.append(
            f"| `{r['run_id']}` | `{r['host']}` | `{r['pair']}` | `{r['arm']}` | "
            f"`{r['exit_code']}` | `{r['duration_s']}` | `{tr['tool_calls']}` | "
            f"`{tr['project_skill_loaded']}` | `{json.dumps(r['eval'])}` |"
        )
    (work_dir / "evaluation_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate completed LoopPilot harness runs.")
    parser.add_argument("--work-dir", type=Path, required=True, help="Runner working directory containing matrix_summary.json.")
    parser.add_argument("--python", default=sys.executable, help="Python executable for running seed test suites.")
    args = parser.parse_args()
    report = evaluate_work_dir(args.work_dir, args.python)
    print(f"Evaluated {len(report)} runs -> {args.work_dir / 'evaluation_report.json'}")
    for r in report:
        print(f"{r['run_id']:36s} exit={r['exit_code']} t={r['duration_s']:5.1f}s -> {r['eval']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
