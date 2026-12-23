"""Rebuild data/measurements.json deterministically from committed evidence."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
FILES = ["analysis.json", "protocol.json", "oracle-checks.json"]
def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main() -> None:
    payload = {
        "study": "23",
        "title": "Auctions and preference discovery",
        "derived": {"goods": 3, "bidders": 2, "bundles_per_bidder": 7, "instances": 192,
                    "instances_per_family": 64, "fixed_budgets": 8, "query_budget": 14,
                    "splits": 8, "assignments": 27, "tolerance_fraction": 0.02,
                    "confidence_level": 0.95, "prior_item_sd": 60.0, "observation_sd": 12.0,
                    "regret_sd_multiplier": 1.96, "tests": 24},
        "evidence_manifest_sha256": sha(EVIDENCE / "manifest.json"),
        "evidence_files_sha256": {name: sha(EVIDENCE / name) for name in FILES},
        "evidence": {name: json.loads((EVIDENCE / name).read_text(encoding="utf-8")) for name in FILES},
    }
    (ROOT / "data").mkdir(parents=True, exist_ok=True)
    (ROOT / "data" / "measurements.json").write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
if __name__ == "__main__":
    main()
