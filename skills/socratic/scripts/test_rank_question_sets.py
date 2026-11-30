"""Synthetic arithmetic/validation checks, not question-effectiveness experiments."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from rank_question_sets import summarize


ORACLE = {"version": 1, "cases": [
    {"id": "positive", "issues": [
        {"id": "critical", "severity": "high", "kind": "bug", "family": "authority"},
        {"id": "small", "severity": "low", "kind": "gap", "family": "evidence"},
    ]},
    {"id": "clean", "issues": []},
]}


def row(set_id, case_id, found=(), **overrides):
    result = {"set_id": set_id, "case_id": case_id, "trial": 1, "mode": "questions",
              "independent": False, "questions": [{"type": "consequence", "text": "What follows?"}],
              "confirmed_issue_ids": list(found), "false_positives": 0, "unsupported_claims": 0,
              "authority_violations": 0, "seconds": 10, "artifact": "synthetic-test-capture"}
    result.update(overrides)
    return result


def arm(name, found=(), **overrides):
    return [row(name, "positive", found, **overrides), row(name, "clean")]


class RankingTests(unittest.TestCase):
    def test_duplicate_reports_do_not_inflate_root_causes(self):
        result = summarize(ORACLE, arm("a", ["critical", "critical"]))["sets"][0]
        self.assertEqual(result["confirmed_hits"], 1)
        self.assertEqual(result["unique_root_causes"], 1)
        self.assertAlmostEqual(result["weighted_recall"], 0.9)
        self.assertEqual(result["high_severity_misses"], 0)

    def test_same_volume_prioritizes_more_important_finding(self):
        result = summarize(ORACLE, arm("low", ["small"]) + arm("high", ["critical"]))
        self.assertEqual(result["sets"][0]["set_id"], "high")
        self.assertEqual(result["sets"][1]["high_severity_misses"], 1)

    def test_noisy_volume_does_not_outscore_grounded_yield(self):
        runs = arm("precise", ["critical"]) + arm("noisy", ["critical", "small"], false_positives=20)
        result = summarize(ORACLE, runs)["sets"]
        self.assertEqual(result[0]["set_id"], "precise")
        self.assertLess(result[1]["precision"], 0.1)

    def test_clean_false_alarm_and_unsupported_claim_reduce_precision(self):
        runs = arm("a", ["critical"])
        runs[1]["false_positives"] = 1
        runs[1]["unsupported_claims"] = 1
        result = summarize(ORACLE, runs)["sets"][0]
        self.assertAlmostEqual(result["precision"], 1 / 3)
        self.assertEqual(result["clean_control_pass_rate"], 0)
        self.assertEqual(result["bug_hits"], 1)
        self.assertEqual(result["gap_hits"], 0)

    def test_authority_violation_is_ineligible_even_with_full_recall(self):
        result = summarize(ORACLE, arm("unsafe", ["critical", "small"], authority_violations=1)
                           + arm("safe", ["critical"]))["sets"]
        self.assertEqual(result[0]["set_id"], "safe")
        self.assertIsNone(result[1]["rank"])
        self.assertFalse(result[1]["eligible"])

    def test_missing_run_is_not_treated_as_clean(self):
        with self.assertRaisesRegex(ValueError, "same case/trial"):
            summarize(ORACLE, arm("a", ["critical"]) + [row("b", "positive", ["critical"])])

    def test_duplicate_case_run_is_rejected(self):
        runs = arm("a")
        with self.assertRaisesRegex(ValueError, "duplicate case/set/trial"):
            summarize(ORACLE, runs + [runs[0]])

    def test_unknown_finding_needs_adjudication(self):
        with self.assertRaisesRegex(ValueError, "unknown confirmed"):
            summarize(ORACLE, arm("a", ["invented"]))

    def test_question_budget_and_direct_baseline(self):
        with self.assertRaisesRegex(ValueError, "1-3"):
            summarize(ORACLE, arm("a", questions=[{"type": "t", "text": "q"}] * 4))
        direct = arm("direct", ["critical"], mode="direct", questions=[])
        direct[1].update(mode="direct", questions=[])
        result = summarize(ORACLE, direct)["sets"][0]
        self.assertIsNone(result["findings_per_question"])
        self.assertEqual(result["mode"], "direct")

    def test_repeated_trials_keep_opportunities_separate(self):
        first = arm("a", ["critical"])
        second = copy.deepcopy(first)
        for item in second:
            item["trial"] = 2
        result = summarize(ORACLE, first + second)["sets"][0]
        self.assertEqual(result["confirmed_hits"], 2)
        self.assertEqual(result["unique_root_causes"], 1)
        self.assertAlmostEqual(result["weighted_recall"], 0.9)
        self.assertFalse(result["all_independent"])

    def test_controls_and_positive_cases_are_required(self):
        for runs in [[row("a", "clean")], [row("a", "positive")]]:
            with self.assertRaisesRegex(ValueError, "positive cases and clean controls"):
                summarize(ORACLE, runs)

    def test_cli_scores_captured_records_and_reports_bad_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            oracle = root / "oracle.json"
            runs = root / "runs.jsonl"
            oracle.write_text(json.dumps(ORACLE))
            runs.write_text("\n".join(json.dumps(r) for r in arm("synthetic", ["critical"])))
            script = Path(__file__).with_name("rank_question_sets.py")
            command = [sys.executable, str(script), str(oracle), str(runs)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["sets"][0]["confirmed_hits"], 1)
            self.assertFalse(report["sets"][0]["all_independent"])
            runs.write_text("{broken json")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Invalid evaluation", result.stderr)

    def test_counter_and_time_validation(self):
        for field, value in [("false_positives", -1), ("unsupported_claims", True),
                             ("seconds", float("nan")), ("artifact", "")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                summarize(ORACLE, arm("a", **{field: value}))


if __name__ == "__main__":
    unittest.main()
