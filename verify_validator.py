"""Validate exported evidence; optionally reload the real Keras model for smoke tests."""
import argparse
import csv
import hashlib
import json
import math
import zipfile
from collections import defaultdict
from pathlib import Path

from PIL import Image
from recompute_validator_threshold50 import evaluate
from validator import GATE_DIR, MODEL_PATH, read_metadata, load_validator, validate_image

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts-only", action="store_true")
    parser.add_argument("--image", type=Path, action="append", default=[])
    args = parser.parse_args()
    meta = read_metadata()
    assert hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest() == meta["model_sha256"]
    with zipfile.ZipFile(MODEL_PATH) as z:
        assert z.testzip() is None
    with (GATE_DIR/"prediksi_validator.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    totals = defaultdict(lambda: [0,0,0,0])
    ids = set()
    for row in rows:
        assert row["id"] not in ids
        ids.add(row["id"])
        score = float(row["valid_score"])
        label, accept = int(row["label"]), int(row["accepted"])
        assert math.isfinite(score) and 0 <= score <= 1 and label in (0,1)
        assert accept == int(score >= meta["threshold"])
        assert int(row["correct_gate"]) == int(accept == label)
        key = (row["split"],row["source"],label)
        t = totals[key]
        t[0] += 1
        t[1] += accept
        t[2] += int(accept == label)
        t[3] += 1-accept
    with (GATE_DIR/"evaluasi_validator.csv").open(encoding="utf-8") as f:
        groups = list(csv.DictReader(f))
    assert len(groups)==len(totals)
    for g in groups:
        key=(g["split"],g["source"],int(g["label"]))
        counts=totals[key]
        assert counts == [int(g[k]) for k in ("samples","accepted","correct","rejected")]
        assert math.isclose(counts[2]/counts[0], float(g["gate_correct_rate"]), abs_tol=1e-12)
        print(f"PASS {key[0]}/{key[1]}: {counts[2]}/{counts[0]} ({counts[2]/counts[0]:.2%})")
    # Recompute the test accuracy and ensure public summary uses the true aggregate.
    test = [v for k,v in totals.items() if k[0]=="test"]
    n=sum(v[0] for v in test); correct=sum(v[2] for v in test)
    summary=json.loads((GATE_DIR.parents[1]/"frontend/src/validator_summary.json").read_text(encoding="utf-8"))
    assert n==summary["testSamples"] and math.isclose(correct/n, summary["testAccuracy"], abs_tol=1e-12)
    assert summary["threshold"] == meta["threshold"] == .5
    assert len(rows) == 7600
    orig = json.loads((GATE_DIR/"validator_metadata_original.json").read_text(encoding="utf-8"))
    _, original_groups, _, original_matrix, original_review = evaluate(rows, orig["threshold"])
    _, new_groups, categories, matrix, review = evaluate(rows, meta["threshold"])
    assert original_review == orig["review_results"] == meta["historical_review"]["review_results"]
    assert original_matrix == [[2399,1],[19,981]] and matrix == [[2397,3],[0,1000]]
    assert review == meta["review_results"]
    assert not meta["offline_review_pass"] and not summary["offlineReviewPass"]
    with (GATE_DIR/"evaluasi_per_kategori.csv").open(encoding="utf-8") as f:
        saved = list(csv.DictReader(f))
    assert len(saved) == len(categories)
    assert all(a == {k: str(v) for k,v in b.items()} for a,b in zip(saved,categories))
    with (GATE_DIR/"review_validator.csv").open(encoding="utf-8") as f:
        review_rows = list(csv.DictReader(f))
    assert len(review_rows) == len(review)
    for r in review_rows:
        k = r["kriteria"]
        assert float(r["target"]) == meta["review_criteria"][k]
        assert float(r["hasil"]) == review[k]
        assert r["lolos"] == str(review[k]>=meta["review_criteria"][k])
    with (GATE_DIR/"confusion_matrix_validator.csv").open(encoding="utf-8") as f:
        assert list(csv.reader(f)) == [["","Invalid","Valid"],["Invalid",*map(str,matrix[0])],["Valid",*map(str,matrix[1])]]
    for name in ("evaluasi_validator.csv","perbandingan_threshold_validator.csv","confusion_matrix_validator.png","distribusi_skor_validator.png"):
        assert (GATE_DIR/name).read_bytes() == (GATE_DIR.parents[1]/"frontend/public/figures"/name).read_bytes()
    print("PASS original and active review evidence. Note: threshold 50% fails the original unseen-vegetable rejection criterion.")
    print(f"PASS metadata, threshold, model SHA256 and evaluation evidence: accuracy {correct/n:.2%}")
    if args.artifacts_only:
        return
    bundle=load_validator()
    paths=args.image or sorted((GATE_DIR.parents[1]/"frontend/public/specimens").glob("*.webp"))
    for path in paths:
        with Image.open(path) as im:
            result=validate_image(bundle,im)
        print(f"{path.name}: {'LOLOS' if result['accepted'] else 'DITOLAK'}; skor={result['score']:.6f}, threshold={result['threshold']:.6f}")
    print("PASS model berhasil dimuat dan inferensi valid. Bukan evaluasi eksternal independen.")

if __name__ == "__main__":
    main()
