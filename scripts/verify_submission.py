#!/usr/bin/env python3
"""
Submission Integrity & Metrics Verifier for Day 16 - Track B
Checks schema compliance, referential integrity, verification consistency,
rights/sharing rules, scene group counts, and computes Precision@K.
"""

import csv
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]


def main() -> None:
    sub_path = ROOT_DIR / "submission.json"
    manifest_path = ROOT_DIR / "data_manifest.csv"
    selected_path = ROOT_DIR / "evidence" / "selected.csv"

    assert sub_path.exists(), f"Missing {sub_path}"
    assert manifest_path.exists(), f"Missing {manifest_path}"
    assert selected_path.exists(), f"Missing {selected_path}"

    sub = json.loads(sub_path.read_text(encoding="utf-8"))
    assert sub["schema"] == "day16-codex-v1", f"Unexpected schema: {sub['schema']}"
    assert sub["track"] == "B", f"Unexpected track: {sub['track']}"
    assert sub["status"] in {"completed", "partial"}, f"Unexpected status: {sub['status']}"
    assert sub["group_id"].strip(), "group_id in submission.json must not be empty"

    k = sub["protocol"]["k"]
    assert isinstance(k, int) and k > 0, f"Invalid k: {k}"
    assert sub["protocol"]["evaluation_unit"] in {"image", "clip"}, "evaluation_unit must be 'image' or 'clip'"

    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        manifest_rows = list(csv.DictReader(f))

    manifest_by_id = {}
    for r in manifest_rows:
        sid = r["sample_id"]
        assert sid not in manifest_by_id, f"Duplicate sample_id in manifest: {sid}"
        assert r["rights_status"] in {"allowed", "review", "blocked"}, f"Invalid rights_status: {r['rights_status']}"
        assert r["share_allowed"] in {"yes", "no", "review"}, f"Invalid share_allowed: {r['share_allowed']}"
        assert r["role"] in {"train", "dev", "pool", "test", "excluded"}, f"Invalid role: {r['role']}"
        manifest_by_id[sid] = r

    with selected_path.open("r", encoding="utf-8", newline="") as f:
        selected_rows = list(csv.DictReader(f))

    by_method = {"baseline": [], "proposed": []}
    verified_consistency = {}

    for r in selected_rows:
        m = r["method"]
        assert m in by_method, f"Invalid method in selected.csv: {m}"
        sid = r["sample_id"]
        assert sid in manifest_by_id, f"sample_id {sid} missing from data_manifest.csv"
        m_row = manifest_by_id[sid]
        assert m_row["role"] == "pool", f"Selected sample {sid} must have role='pool', got {m_row['role']}"
        assert m_row["rights_status"] == "allowed", f"Selected sample {sid} must have rights_status='allowed'"

        ver = r["verified"]
        assert ver in {"true", "false"}, f"verified must be 'true' or 'false', got {ver}"
        if sid in verified_consistency:
            assert verified_consistency[sid] == ver, (
                f"Inconsistent verification for {sid}: {verified_consistency[sid]} vs {ver}"
            )
        verified_consistency[sid] = ver

        ref_path = ROOT_DIR / r["reference"]
        assert ref_path.exists(), f"Reference path does not exist: {r['reference']}"
        if r["reference"].startswith("evidence/") and r["reference"].endswith(".jpg"):
            assert m_row["share_allowed"] == "yes", (
                f"Shared image {r['reference']} for {sid} violates share_allowed={m_row['share_allowed']}"
            )

        by_method[m].append(r)

    print("=== DAY 16 · TRACK B SUBMISSION VERIFICATION PASSED ===")
    print(f"Group ID        : {sub['group_id']}")
    print(f"Status          : {sub['status']}")
    print(f"Pool            : {sub['protocol']['pool']} ({len(manifest_rows)} rows in data_manifest.csv)")
    print(f"Evaluation Unit : {sub['protocol']['evaluation_unit']}")
    print(f"Scenario        : {sub['protocol']['scenario']}")
    print(f"Top-K           : {k}\n")

    for method in ["baseline", "proposed"]:
        rows = sorted(by_method[method], key=lambda x: int(x["rank"]))
        ranks = [int(x["rank"]) for x in rows]
        assert ranks == list(range(1, k + 1)), f"Expected ranks 1..{k} for {method}, got {ranks}"
        tp = sum(1 for x in rows if x["verified"] == "true")
        scenes = {manifest_by_id[x["sample_id"]]["group_id"] for x in rows}
        pos_scenes = {manifest_by_id[x["sample_id"]]["group_id"] for x in rows if x["verified"] == "true"}
        p_at_k = tp / k
        print(
            f"[{method.upper():8s}] Precision@{k} = {tp}/{k} ({p_at_k:.1%}) | "
            f"Distinct scene groups in top-{k}: {len(scenes)} (positive scenes: {len(pos_scenes)})"
        )

    all_selected_ids = {r["sample_id"] for r in selected_rows}
    overlap_ids = {r["sample_id"] for r in by_method["baseline"]} & {r["sample_id"] for r in by_method["proposed"]}
    print(f"\nUnique samples inspected across both methods : {len(all_selected_ids)}")
    print(f"Overlapping samples (verified identically)   : {len(overlap_ids)} -> {sorted(overlap_ids)}")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as err:
        print(f"VERIFICATION FAILED: {err}", file=sys.stderr)
        sys.exit(1)
