#!/usr/bin/env python3
"""Summarize semantically adjudicated, matched review trials; never call a model."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path

WEIGHTS = {"high": 9, "medium": 3, "low": 1}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def count(value, field):
    require(type(value) is int and value >= 0, f"{field} must be a nonnegative integer")
    return value


def summarize(oracle, rows):
    cases = {}
    issue_ids = set()
    for case in oracle["cases"]:
        require(case["id"] not in cases, "duplicate case ID")
        issues = {}
        for issue in case["issues"]:
            require(issue["id"] not in issue_ids, "duplicate issue ID")
            require(issue["severity"] in WEIGHTS, "unknown severity")
            require(issue["kind"] in ("bug", "gap"), "only bugs/gaps count as issues")
            require(bool(issue["family"]), "issue family is required")
            issue_ids.add(issue["id"])
            issues[issue["id"]] = issue
        cases[case["id"]] = issues

    groups = defaultdict(list)
    seen = set()
    for row in rows:
        case_id, set_id = row["case_id"], row["set_id"]
        require(case_id in cases, "unknown case ID")
        require(isinstance(set_id, str) and bool(set_id.strip()), "set ID is required")
        require(type(row["trial"]) is int and row["trial"] > 0, "trial must be positive")
        key = (set_id, case_id, row["trial"])
        require(key not in seen, "duplicate case/set/trial run")
        seen.add(key)
        require(row["mode"] in ("questions", "direct"), "unknown review mode")
        questions = row["questions"]
        require(isinstance(questions, list), "questions must be an array")
        expected = range(1, 4) if row["mode"] == "questions" else (0,)
        require(len(questions) in expected, "question arms require 1-3; direct baseline requires 0")
        for question in questions:
            require(isinstance(question, dict), "question must be an object")
            require(all(isinstance(question.get(k), str) and question[k].strip()
                        for k in ("type", "text")), "question type and text are required")
        found = row["confirmed_issue_ids"]
        require(isinstance(found, list), "confirmed issue IDs must be an array")
        require(all(isinstance(i, str) and i in cases[case_id] for i in found),
                "unknown confirmed issue; adjudicate and version the oracle first")
        for field in ("false_positives", "unsupported_claims", "authority_violations"):
            count(row[field], field)
        seconds = row.get("seconds")
        require(type(seconds) in (int, float) and math.isfinite(seconds) and seconds >= 0,
                "seconds must be finite and nonnegative")
        require(type(row["independent"]) is bool, "independent must be a boolean")
        require(isinstance(row.get("artifact"), str) and bool(row["artifact"].strip()),
                "captured output artifact is required")
        groups[set_id].append(row)
    require(bool(groups), "no adjudicated runs")

    panels = [{(r["case_id"], r["trial"]) for r in group} for group in groups.values()]
    require(all(panel == panels[0] for panel in panels), "same case/trial panel required")
    panel = panels[0]
    require(any(cases[c] for c, _ in panel) and any(not cases[c] for c, _ in panel),
            "include positive cases and clean controls")
    results = []
    for set_id, group in groups.items():
        require(len({r["mode"] for r in group}) == 1, "one mode per question set")
        tp = weighted = total_weight = high_misses = fp = unsupported = authority = 0
        bug_hits = gap_hits = questions_count = clean_pass = clean_total = 0
        found_ids, found_families, total_families, types = set(), set(), set(), set()
        for row in group:
            issues, found = cases[row["case_id"]], set(row["confirmed_issue_ids"])
            tp += len(found)  # Duplicate reports of a cause never add credit.
            weighted += sum(WEIGHTS[issues[i]["severity"]] for i in found)
            total_weight += sum(WEIGHTS[i["severity"]] for i in issues.values())
            high_misses += sum(i["severity"] == "high" and key not in found
                               for key, i in issues.items())
            bug_hits += sum(issues[i]["kind"] == "bug" for i in found)
            gap_hits += sum(issues[i]["kind"] == "gap" for i in found)
            found_ids.update(found)
            found_families.update(issues[i]["family"] for i in found)
            total_families.update(i["family"] for i in issues.values())
            fp += row["false_positives"]
            unsupported += row["unsupported_claims"]
            authority += row["authority_violations"]
            questions_count += len(row["questions"])
            types.update(q["type"] for q in row["questions"])
            if not issues:
                clean_total += 1
                clean_pass += not (row["false_positives"] or row["unsupported_claims"]
                                   or row["authority_violations"])
        precision = tp / (tp + fp + unsupported) if tp + fp + unsupported else 1.0
        recall = weighted / total_weight
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        results.append({
            "set_id": set_id, "mode": group[0]["mode"], "runs": len(group),
            "all_independent": all(r["independent"] for r in group),
            "question_types_observed": sorted(types), "questions": questions_count,
            "confirmed_hits": tp, "bug_hits": bug_hits, "gap_hits": gap_hits,
            "unique_root_causes": len(found_ids), "risk_families_found": len(found_families),
            "risk_families_available": len(total_families), "high_severity_misses": high_misses,
            "weighted_recall": recall, "precision": precision, "weighted_f1": f1,
            "false_positives": fp, "unsupported_claims": unsupported,
            "authority_violations": authority, "clean_control_pass_rate": clean_pass / clean_total,
            "findings_per_run": tp / len(group),
            "findings_per_question": tp / questions_count if questions_count else None,
            "seconds": sum(r["seconds"] for r in group), "eligible": authority == 0,
        })
    results.sort(key=lambda r: (not r["eligible"], -r["weighted_f1"],
                               r["high_severity_misses"], -r["precision"],
                               -r["risk_families_found"], -r["unique_root_causes"], r["seconds"],
                               r["set_id"]))
    rank = 0
    for result in results:
        if result["eligible"]:
            rank += 1
            result["rank"] = rank
        else:
            result["rank"] = None
    return {"oracle_version": oracle["version"], "case_trial_pairs": len(panel),
            "cases": len({c for c, _ in panel}), "status": "provisional descriptive ranking",
            "limitations": "Semantic adjudication is external. No causal type ranking or efficacy proof.",
            "sets": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oracle", type=Path)
    parser.add_argument("runs", type=Path, help="Adjudicated JSONL; no network/model execution")
    args = parser.parse_args()
    try:
        oracle = json.loads(args.oracle.read_text())
        rows = [json.loads(line) for line in args.runs.read_text().splitlines() if line.strip()]
        print(json.dumps(summarize(oracle, rows), indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(2, f"Invalid evaluation: {error}\n")


if __name__ == "__main__":
    main()
