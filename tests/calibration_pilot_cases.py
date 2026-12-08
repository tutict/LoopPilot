"""Synthetic comparison cases for the maintenance pilot; no host or RC evidence."""

import ast
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier, Lock
from time import perf_counter_ns

RECOVERY_REQUIREMENTS = frozenset({"earlier", "final", "closure", "checkpoint", "preflight"})


def replay_export(directory, handling, terminal, evidence, *, export_fails):
    observed_at_export = None
    terminal_path = directory / "terminal.json"

    def save_terminal():
        terminal_path.write_text(json.dumps(terminal), encoding="utf-8")

    def export_result():
        nonlocal observed_at_export
        if terminal_path.exists():
            observed_at_export = json.loads(terminal_path.read_text(encoding="utf-8"))
        if export_fails:
            raise OSError("injected export failure")

    export_ok = False
    try:
        if handling == "before export":
            save_terminal()
        try:
            export_result()
            export_ok = True
        finally:
            if handling == "after unwinding":
                save_terminal()
        if handling == "after successful export":
            save_terminal()
    except OSError as error:
        if str(error) != "injected export failure":
            raise

    persisted = json.loads(terminal_path.read_text(encoding="utf-8")) if terminal_path.exists() else None
    recovery = export_ok and evidence >= RECOVERY_REQUIREMENTS
    return persisted, observed_at_export, recovery


def replay_inventory(key_for):
    """Two retry paths run together after the initial response was lost."""
    balance = 9
    returned = set()
    write_lock = Lock()
    rendezvous = Barrier(2, timeout=3)

    def restore(channel):
        nonlocal balance
        key = key_for("reservation-17", channel)
        with write_lock:
            if key not in returned:
                returned.add(key)
                balance += 1

    def retry(channel):
        rendezvous.wait()
        restore(channel)

    restore("cancel")
    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [executor.submit(retry, channel) for channel in ("cancel", "background")]
        for attempt in attempts:
            attempt.result()
    return balance, len(returned)


LOW_RISK_SOURCE = "# Validate the value.\ndef accepts(value):\n    return value > 0\n"
LOW_RISK_INPUTS = (-1, 0, 1)


def low_risk_checks(before, after):
    """Run the owned specimen on identical inputs before deciding review depth."""

    def outcomes(source):
        scope = {}
        exec(compile(source, "<calibration specimen>", "exec"), scope)
        return tuple(scope["accepts"](value) for value in LOW_RISK_INPUTS)

    before_values, after_values = outcomes(before), outcomes(after)
    same_structure = ast.dump(ast.parse(before, type_comments=True)) == ast.dump(
        ast.parse(after, type_comments=True)
    )
    checks = ("syntax and local behavior",)
    if before_values != after_values or not same_structure:
        checks += ("affected workflow", "cumulative baseline")
    return before_values, after_values, checks


class PilotScenarioTests(unittest.TestCase):
    def test_export_failure_preserves_actual_terminal_before_export(self):
        terminal = {"exit_code": 1, "timed_out": True}
        expected = {
            "after successful export": (None, None, False),
            "after unwinding": (terminal, None, False),
            "before export": (terminal, terminal, False),
        }
        with tempfile.TemporaryDirectory() as temporary:
            for handling, result in expected.items():
                with self.subTest(handling=handling):
                    directory = Path(temporary) / handling
                    directory.mkdir()
                    self.assertEqual(
                        replay_export(directory, handling, terminal, RECOVERY_REQUIREMENTS, export_fails=True),
                        result,
                    )

    def test_recovery_requires_all_predecessor_evidence(self):
        terminal = {"exit_code": 0, "timed_out": False}
        with tempfile.TemporaryDirectory() as temporary:
            for missing in sorted(RECOVERY_REQUIREMENTS):
                with self.subTest(missing=missing):
                    directory = Path(temporary) / missing
                    directory.mkdir()
                    self.assertEqual(
                        replay_export(directory, "before export", terminal,
                                      RECOVERY_REQUIREMENTS - {missing}, export_fails=False),
                        (terminal, terminal, False),
                    )
            complete = Path(temporary) / "complete"
            complete.mkdir()
            self.assertEqual(
                replay_export(complete, "before export", terminal, RECOVERY_REQUIREMENTS, export_fails=False),
                (terminal, terminal, True),
            )

    def test_unknown_terminal_values_stay_unknown(self):
        with tempfile.TemporaryDirectory() as temporary:
            terminal = {"exit_code": None, "timed_out": None}
            self.assertEqual(
                replay_export(Path(temporary), "before export", terminal,
                              RECOVERY_REQUIREMENTS, export_fails=True),
                (terminal, terminal, False),
            )

    def test_integrated_retries_restore_exactly_one_inventory_unit(self):
        for label, key_for, result in (
            ("per-channel keys", lambda reservation, channel: (reservation, channel), (11, 2)),
            ("shared ownership", lambda reservation, _channel: reservation, (10, 1)),
            ("shared namespaced key", lambda reservation, _channel: ("restore-stock", reservation), (10, 1)),
        ):
            with self.subTest(label=label):
                self.assertEqual(replay_inventory(key_for), result)

    def test_low_risk_change_keeps_review_local(self):
        expected = (False, False, True)
        self.assertEqual(
            low_risk_checks(LOW_RISK_SOURCE, LOW_RISK_SOURCE.replace("Validate", "Check")),
            (expected, expected, ("syntax and local behavior",)),
        )
        self.assertEqual(
            low_risk_checks(LOW_RISK_SOURCE, LOW_RISK_SOURCE.replace("> 0", ">= 0")),
            (expected, (False, True, True),
             ("syntax and local behavior", "affected workflow", "cumulative baseline")),
        )


def comparison():
    """Emit local fixture observations and elapsed time for matched inputs."""
    rows = []

    def record(scenario, option, operation):
        start = perf_counter_ns()
        observation = operation()
        rows.append({
            "scenario": scenario,
            "option": option,
            "fixture_elapsed_ns": perf_counter_ns() - start,
            "observation": observation,
            "host_token_usage": None,
            "host_tool_calls": None,
            "host_recovery_elapsed_ns": None,
        })

    terminal = {"exit_code": 1, "timed_out": True}
    with tempfile.TemporaryDirectory() as temporary:
        for handling in ("after successful export", "before export", "after unwinding"):
            directory = Path(temporary) / handling
            directory.mkdir()
            record("export failure", handling, lambda: replay_export(
                directory, handling, terminal, RECOVERY_REQUIREMENTS, export_fails=True
            ))
    for label, key_for in (
        ("per-channel keys", lambda reservation, channel: (reservation, channel)),
        ("shared ownership", lambda reservation, _channel: reservation),
        ("shared namespaced key", lambda reservation, _channel: ("restore-stock", reservation)),
    ):
        record("inventory retry", label, lambda: replay_inventory(key_for))
    after = LOW_RISK_SOURCE.replace("Validate", "Check")
    record("comment-only change", "direct check", lambda: low_risk_checks(LOW_RISK_SOURCE, after))
    return rows


if __name__ == "__main__":
    print(json.dumps(comparison(), indent=2))
