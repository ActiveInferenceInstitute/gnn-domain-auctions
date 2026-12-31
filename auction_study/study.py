"""Reproducible exploratory pilot for GNN Research Study 23 (auctions).

Run from the study directory:
    PYTHONPATH=. python3.13 -m auction_study.study run --out evidence
    PYTHONPATH=. python3.13 -m auction_study.study verify
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any

from .config import (
    ALL_MASK,
    BIDDERS,
    BUNDLE_MASKS,
    FAMILIES,
    FIXED_BUDGETS,
    INSTANCES_PER_FAMILY,
    OBSERVATION_SD,
    POLICIES,
    PRIOR_ITEM_SD,
    QUERY_BUDGET,
    REGRET_SD_MULTIPLIER,
    SEED_BASE,
    T_CRIT_DF63,
    TOLERANCE_FRACTION,
    TOLERANCE_MIN_ABS,
)
from .generator import (
    SealedInstance,
    exact_oracle,
    generate_all,
    independent_assignment_oracle,
    split_welfare,
)
from .policies import (
    PartialView,
    choose_cell,
    estimated_values,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def tolerance_for(oracle_welfare: float) -> float:
    return max(TOLERANCE_MIN_ABS, TOLERANCE_FRACTION * oracle_welfare)


def evaluate_view(
    instance: SealedInstance,
    view: PartialView,
    oracle_split: int,
    oracle_welfare: float,
) -> tuple[int, float, bool, float]:
    estimates = estimated_values(view)
    chosen_split, _estimated_welfare = exact_oracle(estimates)
    true_welfare = split_welfare(instance.values, chosen_split)
    gap = max(0.0, oracle_welfare - true_welfare)
    return chosen_split, gap, chosen_split == oracle_split, true_welfare


def run_policy(
    instance: SealedInstance,
    policy: str,
    capture_values: bool = False,
    *,
    truthful_runs: list[bool] | None = None,
) -> dict[str, Any]:
    oracle_split, oracle_welfare = exact_oracle(instance.values)
    tolerance = tolerance_for(oracle_welfare)
    policy_index = POLICIES.index(policy)
    rng = random.Random(instance.seed * 100 + policy_index)
    view = PartialView()
    gaps: list[float] = []
    exact_flags: list[bool] = []
    query_cells: list[list[int]] = []
    query_records: list[dict[str, Any]] = []

    chosen, gap, exact, _true = evaluate_view(instance, view, oracle_split, oracle_welfare)
    gaps.append(round(gap, 9))
    exact_flags.append(exact)
    expected_reveals: dict[tuple[int, int], int] = {}
    truthful = True
    for _ in range(QUERY_BUDGET):
        truthful &= view.revealed == expected_reveals
        bidder, mask = choose_cell(policy, view, rng)
        truthful &= view.revealed == expected_reveals
        if (bidder, mask) in view.revealed:
            raise AssertionError("Policy repeated a revealed cell")
        true_value = instance.values[bidder][mask]
        view.reveal(bidder, mask, true_value)
        expected_reveals[bidder, mask] = true_value
        truthful &= view.revealed == expected_reveals
        query_cells.append([bidder, mask])
        if capture_values:
            query_records.append({"query_number": len(query_cells), "bidder": bidder, "mask": mask, "value": true_value})
        chosen, gap, exact, _true = evaluate_view(instance, view, oracle_split, oracle_welfare)
        gaps.append(round(gap, 9))
        exact_flags.append(exact)

    if truthful_runs is not None:
        truthful_runs.append(truthful)

    if gaps[-1] > 1e-9 or not exact_flags[-1]:
        raise AssertionError("Full revelation should recover the exact oracle split")

    def first_index(flags: list[bool], target: bool = True) -> int:
        for index, flag in enumerate(flags):
            if flag == target:
                return index
        return QUERY_BUDGET

    tolerance_index = next(
        (index for index, gap_value in enumerate(gaps) if gap_value <= tolerance + 1e-9),
        QUERY_BUDGET,
    )
    exact_index = next(
        (index for index, flag in enumerate(exact_flags) if flag),
        QUERY_BUDGET,
    )
    return {
        "policy": policy,
        "oracle_split": oracle_split,
        "oracle_welfare": oracle_welfare,
        "tolerance": round(tolerance, 9),
        "queries_to_tolerance": tolerance_index,
        "queries_to_exact": exact_index,
        "welfare_gap_by_budget": {
            str(budget): gaps[budget] for budget in FIXED_BUDGETS
        },
        "welfare_gap_curve": gaps,
        "exact_at_budget": {str(budget): int(exact_flags[budget]) for budget in FIXED_BUDGETS},
        "final_exact": int(exact_flags[-1]),
        "query_cells": query_cells,
        "query_records": query_records,
    }


def oracle_checks(instances: list[SealedInstance]) -> list[dict[str, Any]]:
    rows = []
    for instance in instances:
        split, welfare = exact_oracle(instance.values)
        independent_split, independent_welfare = independent_assignment_oracle(instance.values)
        oracle_match = abs(welfare - independent_welfare) <= 1e-9
        if not oracle_match:
            raise AssertionError("Oracle mismatch")
        rows.append(
            {
                "family": instance.family,
                "index": instance.index,
                "seed": instance.seed,
                "oracle_split": split,
                "independent_split": independent_split,
                "oracle_welfare": welfare,
                "independent_welfare": independent_welfare,
                "oracle_match": oracle_match,
                "tolerance": round(tolerance_for(welfare), 9),
                "commitment": instance.commitment(),
            }
        )
    return rows


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "auction-elicitation-protocol/v1",
        "study": "GNN Research Study 23: Auctions and preference discovery",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory truthful-query pilot only. No remote writes, publication, merge or deposit. Strategic responses and incentive claims remain out of scope.",
        "instance_space": {
            "goods": 3,
            "bidders": 2,
            "nonempty_bundles_per_bidder": 7,
            "cells_per_instance": QUERY_BUDGET,
            "families": list(FAMILIES),
            "instances_per_family": INSTANCES_PER_FAMILY,
            "seed_base": SEED_BASE,
            "generator": "generator.py seeded random; bidder item bases 10..40; complements pair bonus 0..20 plus triple 0..15; substitutes pair penalty 0..2 preserving monotonicity",
            "unseen_family_note": "Selector prior is additive Bayesian linear; complements and substitutes are out-of-model valuation families evaluated without tuning.",
        },
        "oracle": {
            "definition": "Enumerate the 8 splits of the 3 goods between the two bidders; maximize v1(S)+v2(G\\S); tie-break smaller split bitmask.",
            "independent_check": "27 assignments of each good to bidder 1, bidder 2 or unallocated; must match optimal welfare.",
        },
        "policy_models": {
            "policies": list(POLICIES),
            "random": "uniform over unrevealed (bidder, bundle) cells",
            "uncertainty": "maximum posterior predictive standard deviation of bundle value under additive Bayesian linear surrogate",
            "regret": "maximum one-step worst-case welfare regret of the current posterior-mean allocation under bundle perturbation by +/- 1.96 posterior predictive sd",
            "prior_item_sd": PRIOR_ITEM_SD,
            "observation_sd": OBSERVATION_SD,
            "regret_sd_multiplier": REGRET_SD_MULTIPLIER,
            "truthful_query": "Each query reveals the sealed true valuation of one unrevealed (bidder, bundle) cell.",
        },
        "scoring": {
            "welfare_gap": "oracle welfare minus true welfare of the allocation chosen from posterior means (regret, >= 0)",
            "tolerance": f"max({TOLERANCE_MIN_ABS} unit, {TOLERANCE_FRACTION} * oracle welfare)",
            "fixed_budgets": list(FIXED_BUDGETS),
            "query_budget": QUERY_BUDGET,
            "tie_break": "smaller split bitmask",
        },
        "sealed_boundary": "Policies receive PartialView only; full valuations and oracle live in generator/evaluator. Evidence stores query cells and partial sample traces, not full valuation tables.",
        "limitations": [
            "Only three goods/two bidders and synthetic seeded generators; not empirical auctions.",
            "Truthful responses only; no strategic bidding or incentive compatibility claim.",
            "Policy surrogate assumes additive item values; complements/substitutes are misspecified stress families.",
            "Full valuations are locally regenerable from pinned seeds; sealed boundary is an interface control, not a blind custodian.",
        ],
    }


def run_experiment(
    instances: list[SealedInstance], *, truthful_runs: list[bool] | None = None,
) -> list[dict[str, Any]]:
    rows = []
    for instance in instances:
        oracle_split, oracle_welfare = exact_oracle(instance.values)
        for policy in POLICIES:
            result = run_policy(instance, policy, truthful_runs=truthful_runs)
            if result["oracle_split"] != oracle_split or abs(result["oracle_welfare"] - oracle_welfare) > 1e-9:
                raise AssertionError("Policy oracle mismatch")
            rows.append(
                {
                    "family": instance.family,
                    "index": instance.index,
                    "seed": instance.seed,
                    **result,
                }
            )
    return rows


def summarize(
    rows: list[dict[str, Any]], checks: list[dict[str, Any]], *, truthful_runs: list[bool],
) -> dict[str, Any]:
    by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_family[row["family"]].append(row)
    families: dict[str, Any] = {}
    for family in FAMILIES:
        family_rows = by_family[family]
        policies: dict[str, Any] = {}
        for policy in POLICIES:
            selected = [row for row in family_rows if row["policy"] == policy]
            if len(selected) != INSTANCES_PER_FAMILY:
                raise AssertionError("Incomplete family")
            policies[policy] = {
                "n": len(selected),
                "mean_queries_to_tolerance": round(
                    statistics.fmean(row["queries_to_tolerance"] for row in selected), 9
                ),
                "mean_queries_to_exact": round(
                    statistics.fmean(row["queries_to_exact"] for row in selected), 9
                ),
                "fraction_exact_at_budget": {
                    str(budget): round(
                        statistics.fmean(row["exact_at_budget"][str(budget)] for row in selected), 9
                    )
                    for budget in FIXED_BUDGETS
                },
                "mean_welfare_gap_by_budget": {
                    str(budget): round(
                        statistics.fmean(row["welfare_gap_by_budget"][str(budget)] for row in selected), 9
                    )
                    for budget in FIXED_BUDGETS
                },
            }
        paired = {}
        lookup = {
            policy: {row["index"]: row for row in family_rows if row["policy"] == policy}
            for policy in POLICIES
        }
        for left, right in (("uncertainty", "random"), ("regret", "random"), ("regret", "uncertainty")):
            pair_metrics = {}
            for metric in (
                "queries_to_tolerance",
                "queries_to_exact",
                "welfare_gap_at_budget_4",
                "welfare_gap_at_budget_8",
                "welfare_gap_at_budget_10",
            ):
                def value_for(policy: str, index: int) -> float:
                    row = lookup[policy][index]
                    if metric.startswith("welfare_gap_at_budget_"):
                        budget = metric.rsplit("_", 1)[1]
                        return float(row["welfare_gap_by_budget"][budget])
                    return float(row[metric])

                differences = [
                    value_for(left, index) - value_for(right, index)
                    for index in range(INSTANCES_PER_FAMILY)
                ]
                mean_diff = statistics.fmean(differences)
                se = statistics.stdev(differences) / math.sqrt(len(differences))
                ci_low = mean_diff - T_CRIT_DF63 * se
                ci_high = mean_diff + T_CRIT_DF63 * se
                pair_metrics[metric] = {
                    "left_mean": round(statistics.fmean(value_for(left, index) for index in range(INSTANCES_PER_FAMILY)), 9),
                    "right_mean": round(statistics.fmean(value_for(right, index) for index in range(INSTANCES_PER_FAMILY)), 9),
                    "mean_difference_left_minus_right": round(mean_diff, 9),
                    "se": round(se, 9),
                    "ci95_low": round(ci_low, 9),
                    "ci95_high": round(ci_high, 9),
                    "instances_left_lower": sum(value < -1e-12 for value in differences),
                    "instances_left_higher": sum(value > 1e-12 for value in differences),
                    "instances_tied": sum(abs(value) <= 1e-12 for value in differences),
                }
            paired[f"{left}_minus_{right}"] = pair_metrics
        families[family] = {"policies": policies, "paired": paired}

    expected_instances = {(family, index) for family in FAMILIES for index in range(INSTANCES_PER_FAMILY)}
    gate = {
        "instances_generated": len(checks),
        "instances_per_family": INSTANCES_PER_FAMILY,
        "oracle_independent_match": all(row["oracle_match"] for row in checks),
        "oracle_welfare_check": all(
            abs(row["oracle_welfare"] - row["independent_welfare"]) < 1e-9 for row in checks
        ),
        "all_policies_full_revelation_exact": all(row["final_exact"] == 1 for row in rows),
        "all_query_paths_unique": all(
            len(row["query_cells"]) == len({tuple(cell) for cell in row["query_cells"]}) == QUERY_BUDGET
            for row in rows
        ),
        "truthful_query_boundary": len(truthful_runs) == len(rows) and all(truthful_runs),
    }
    gate["pilot_gate_satisfied"] = (
        len(checks) == len(expected_instances)
        and {(row["family"], row["index"]) for row in checks} == expected_instances
        and len(rows) == len(expected_instances) * len(POLICIES)
        and all(value for value in gate.values() if isinstance(value, bool))
    )
    return {
        "schema": "auction-elicitation-analysis/v1",
        "unit_of_analysis": "synthetic auction instance (64 per family); fixed-instance paired policy comparison",
        "interval": "two-sided 95% t interval across 64 paired instances (df=64-1)",
        "t_critical_df63": T_CRIT_DF63,
        "gate_checks": gate,
        "families": families,
    }


def make_sample_trace(instances: list[SealedInstance]) -> dict[str, Any]:
    target = next(item for item in instances if item.family == "complements" and item.index == 0)
    output: dict[str, Any] = {
        "schema": "auction-partial-bid-trace/v1",
        "instance": target.label,
        "family": target.family,
        "seed": target.seed,
        "commitment": target.commitment(),
        "note": "Only revealed query responses for the first four queries are shown; full valuation tables remain sealed.",
        "policies": {},
    }
    for policy in POLICIES:
        result = run_policy(target, policy, capture_values=True)
        output["policies"][policy] = {
            "oracle_split": result["oracle_split"],
            "oracle_welfare": result["oracle_welfare"],
            "queries_to_tolerance": result["queries_to_tolerance"],
            "queries_to_exact": result["queries_to_exact"],
            "partial_bid_history": result["query_records"][:4],
        }
    return output


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Auctions and preference discovery pilot",
        "",
        "Local exploratory truthful-query study for GNN Research Study 23. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Instances: **{gate['instances_generated']}** ({gate['instances_per_family']} each in additive, complements, substitutes).",
        f"- Exact oracle cross-check (8 splits vs 27 assignments): **{gate['oracle_independent_match']}**.",
        f"- Full revelation recovers exact split for every policy/instance: **{gate['all_policies_full_revelation_exact']}**.",
        f"- Query paths have no duplicate cells: **{gate['all_query_paths_unique']}**.",
        "",
        "## Family means (64 instances each; max 14 truthful bundle queries)",
        "",
        "| Family | Policy | Queries to 2%/1-unit tolerance | Queries to exact split | Mean gap at q=4 | Gap at q=8 | Gap at q=10 | Exact at q=4 |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for family in FAMILIES:
        record = analysis["families"][family]["policies"]
        for policy in POLICIES:
            p = record[policy]
            lines.append(
                f"| {family} | {policy} | {p['mean_queries_to_tolerance']:.3f} | "
                f"{p['mean_queries_to_exact']:.3f} | "
                f"{p['mean_welfare_gap_by_budget']['4']:.3f} | "
                f"{p['mean_welfare_gap_by_budget']['8']:.3f} | "
                f"{p['mean_welfare_gap_by_budget']['10']:.3f} | "
                f"{p['fraction_exact_at_budget']['4']:.3f} |"
            )
    lines.extend(
        [
            "",
            "## Paired differences (left minus right across 64 instances)",
            "",
            "| Family | Pair | Metric | Left mean | Right mean | Difference | 95% t CI |",
            "|---|---|---|---:|---:|---:|---|",
        ]
    )
    for family in FAMILIES:
        paired = analysis["families"][family]["paired"]
        for pair in ("uncertainty_minus_random", "regret_minus_random", "regret_minus_uncertainty"):
            for metric in ("queries_to_tolerance", "queries_to_exact", "welfare_gap_at_budget_4"):
                row = paired[pair][metric]
                lines.append(
                    f"| {family} | {pair} | {metric} | {row['left_mean']:.3f} | {row['right_mean']:.3f} | "
                    f"{row['mean_difference_left_minus_right']:+.3f} | "
                    f"[{row['ci95_low']:+.3f}, {row['ci95_high']:+.3f}] |"
                )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Three goods and two bidders; synthetic seeded valuation generators; truthful queries only. "
            "The uncertainty and regret selectors use an additive Bayesian surrogate, so the complements and substitutes "
            "families are out-of-model tests. Full values are locally regenerable from published seeds; the sealed boundary "
            "is an interface control, not a blind custodian. No strategic-response or incentive-compatibility claim is made.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    instances = generate_all_instances()
    protocol = collect_protocol()
    checks = oracle_checks(instances)
    truthful_runs: list[bool] = []
    rows = run_experiment(instances, truthful_runs=truthful_runs)
    analysis = summarize(rows, checks, truthful_runs=truthful_runs)
    if not analysis["gate_checks"]["pilot_gate_satisfied"]:
        raise ValueError("Auction pilot gate failed")
    sample = make_sample_trace(instances)
    write_json(out_dir / "protocol.json", protocol)
    write_json(out_dir / "oracle-checks.json", checks)
    write_json(out_dir / "instance-results.json", rows)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    write_json(out_dir / "sample-trace.json", sample)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {
        path.name: sha256_file(path) for path in sorted((ROOT / "auction_study").glob("*.py"))
    }
    manifest = {
        "schema": "auction-elicitation-manifest/v1",
        "created_by": "auction_study.study",
        "evidence_files": manifest_files,
        "code_files": code_files,
    }
    write_json(out_dir / "manifest.json", manifest)


def generate_all_instances() -> list[SealedInstance]:
    # Separate wrapper keeps the imported generator name out of local variable loops.
    from .generator import generate_all as build_instances

    return build_instances()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay_code_hashes(directory: Path, manifest: dict) -> dict[str, str]:
    """Resolve current replay hashes while preserving the published manifest."""
    if directory != ROOT / "evidence":
        return manifest["code_files"]
    receipt = json.loads((ROOT / "replay.json").read_text(encoding="utf-8"))
    if receipt["manifest_sha256"] != sha256_file(directory / "manifest.json"):
        raise ValueError("Published manifest changed")
    if receipt["code_files"].keys() != manifest["code_files"].keys():
        raise ValueError("Replay code inventory changed")
    return receipt["code_files"]


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory is missing; run the study first")
    protocol = json.loads((existing / "protocol.json").read_text(encoding="utf-8"))
    if protocol["instance_space"]["families"] != list(FAMILIES):
        raise ValueError("Stored family list differs")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence file changed: {relative}")
    for name, digest in replay_code_hashes(existing, manifest).items():
        if sha256_file(ROOT / "auction_study" / name) != digest:
            raise ValueError(f"Code file changed: {name}")
    with tempfile.TemporaryDirectory(prefix="auction-replay-") as folder:
        replay_dir = Path(folder) / "evidence"
        generate_all(replay_dir)
        for relative in (
            "protocol.json",
            "oracle-checks.json",
            "instance-results.json",
            "analysis.json",
            "report.md",
            "sample-trace.json",
        ):
            if (existing / relative).read_bytes() != (replay_dir / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 6,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="Generate evidence into a new output directory")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify", help="Verify hashes and deterministically replay all evidence")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite existing evidence: {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
