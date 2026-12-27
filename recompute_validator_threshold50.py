"""Re-evaluate V1 stored scores; no training or inference. Reproducible on original or revised CSV."""
import csv
import json
from pathlib import Path
from collections import defaultdict
import math
import hashlib
import shutil

ROOT = Path(__file__).resolve().parent
GATE = ROOT / "artifacts" / "validator"
FRONT = ROOT / "frontend"
THRESHOLD = 0.5

def read_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def evaluate(rows, threshold):
    decisions = []
    for row in rows:
        score = float(row["valid_score"])
        label = int(row["label"])
        assert row["status"] == "ok" and math.isfinite(score) and 0 <= score <= 1 and label in (0,1)
        accepted = int(score >= threshold)
        decisions.append(dict(row, threshold=threshold, accepted=accepted, correct_gate=int(accepted==label)))
    def summarize(keys):
        groups = defaultdict(list)
        for row in decisions:
            groups[tuple(row[k] for k in keys)].append(row)
        result = []
        for key, items in sorted(groups.items()):
            n, a, c = len(items), sum(r["accepted"] for r in items), sum(r["correct_gate"] for r in items)
            result.append(dict(zip(keys,key), samples=n, accepted=a, correct=c, gate_correct_rate=c/n, rejected=n-a))
        return result
    groups = summarize(("split","source","label"))
    categories = summarize(("split","source","category","label"))
    matrix = [[0,0],[0,0]]
    for row in decisions:
        if row["split"] == "test":
            matrix[int(row["label"])][row["accepted"]] += 1
    def minimum(source, use_categories=False):
        return min(g["gate_correct_rate"] for g in (categories if use_categories else groups) if g["source"] == source)
    review = {
        "valid_acceptance_min": minimum("vegetable_valid"),
        "valid_per_class_min": minimum("vegetable_valid", True),
        "known_vegetable_rejection_min": minimum("vegetable_known"),
        "known_cifar_rejection_min": minimum("cifar_known"),
        "unseen_vegetable_rejection_min": minimum("vegetable_unseen"),
        "unseen_cifar_rejection_min": minimum("cifar_unseen"),
    }
    return decisions, groups, categories, matrix, review

def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    original = json.loads((GATE/"validator_metadata_original.json").read_text(encoding="utf-8"))
    rows = read_rows(GATE/"prediksi_validator.csv")
    assert len(rows)==7600 and len({r["id"] for r in rows})==len(rows)
    model = GATE/"validator.keras"
    if model.exists():
        assert hashlib.sha256(model.read_bytes()).hexdigest() == original["model_sha256"]
    prev, prev_groups, prev_categories, prev_matrix, prev_review = evaluate(rows, original["threshold"])
    decisions, groups, categories, matrix, review = evaluate(rows, THRESHOLD)
    assert prev_review == original["review_results"] and prev_matrix == [[2399,1],[19,981]]
    assert matrix == [[2397,3],[0,1000]]
    write_rows(GATE/"prediksi_validator.csv",decisions)
    write_rows(GATE/"evaluasi_validator.csv",groups)
    write_rows(GATE/"evaluasi_per_kategori.csv",categories)
    with (GATE/"confusion_matrix_validator.csv").open("w",encoding="utf-8",newline="") as f:
        csv.writer(f).writerows([["","Invalid","Valid"],["Invalid",*matrix[0]],["Valid",*matrix[1]]])
    criteria = original["review_criteria"]
    review_rows = [dict(kriteria=k,target=v,hasil=review[k],lolos=review[k]>=v) for k,v in criteria.items()]
    write_rows(GATE/"review_validator.csv",review_rows)
    comparison = []
    for a,b in zip(prev_groups,groups):
        assert (a["split"],a["source"],a["samples"]) == (b["split"],b["source"],b["samples"])
        comparison.append(dict(split=b["split"],source=b["source"],samples=b["samples"],correct_original=a["correct"],rate_original=a["gate_correct_rate"],correct_threshold50=b["correct"],rate_threshold50=b["gate_correct_rate"]))
    write_rows(GATE/"perbandingan_threshold_validator.csv",comparison)
    meta = dict(original, threshold=THRESHOLD,
        threshold_source="manual local adjustment following qualitative photo tests; not independent calibration",
        deployment_status="local_demo_only_threshold_adjusted",
        offline_review_pass=all(r["lolos"] for r in review_rows),
        review_results=review,
        historical_review={"threshold":original["threshold"],"threshold_source":original["threshold_source"],"offline_review_pass":original["offline_review_pass"],"review_results":original["review_results"]},
        manual_photo_observations=11)
    (GATE/"validator_metadata.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
    def summary_rows(items):
        return [dict({k:v for k,v in r.items() if k not in ("gate_correct_rate","label")},label=int(r["label"]),rate=r["gate_correct_rate"]) for r in items]
    summary = dict(threshold=THRESHOLD,testAccuracy=(matrix[0][0]+matrix[1][1])/3400,testSamples=3400,
        bestEpoch=original["best_epoch"],parameters=original["parameters"],size=original["model_size_mib"],
        test=summary_rows([g for g in groups if g["split"]=="test"]),
        challenge=summary_rows([g for g in groups if g["split"]=="challenge"]),
        unseenVegetables=summary_rows([g for g in categories if g["source"]=="vegetable_unseen"]),
        baselineThreshold=original["threshold"],baselineTestAccuracy=(prev_matrix[0][0]+prev_matrix[1][1])/3400,
        comparison=comparison,offlineReviewPass=meta["offline_review_pass"])
    (FRONT/"src"/"validator_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    # Confusion matrix: rows true labels, columns predicted gate classes.
    fig,ax=plt.subplots(figsize=(6.4,4.6),layout="constrained")
    im=ax.imshow(matrix,cmap="Greens",vmin=0,vmax=max(map(max,matrix)))
    for i in range(2):
        for j in range(2):
            ax.text(j,i,str(matrix[i][j]),ha="center",va="center",fontsize=18,fontweight="bold",color="white" if matrix[i][j]>1300 else "#203c31")
    ax.set(xticks=[0,1],yticks=[0,1],xticklabels=["Ditolak","Diterima"],yticklabels=["Non-target","Target"],xlabel="Keputusan validator",ylabel="Label aktual",title="Confusion matrix test • threshold 50%")
    fig.colorbar(im,ax=ax,shrink=.8,label="Jumlah citra")
    fig.savefig(GATE/"confusion_matrix_validator.png",dpi=150,facecolor="white")
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.4,4.6),layout="constrained")
    test=[r for r in rows if r["split"]=="test"]
    bins=[i/40 for i in range(41)]
    for lab,color,name in [(0,"#a87b51","Non-target (2.400)"),(1,"#477759","Target (1.000)")]:
        ax.hist([float(r["valid_score"]) for r in test if int(r["label"])==lab],bins=bins,alpha=.70,color=color,label=name)
    ax.axvline(THRESHOLD,color="#203c31",linestyle="--",linewidth=2,label="Ambang 50%")
    ax.axvline(original["threshold"],color="#81918a",linestyle=":",linewidth=2,label="Ambang awal 99,31%")
    ax.set(xlim=(0,1),yscale="log",xlabel="Skor valid",ylabel="Jumlah citra (skala log)",title="Distribusi skor validator pada test")
    ax.legend(fontsize=9)
    fig.savefig(GATE/"distribusi_skor_validator.png",dpi=150,facecolor="white")
    plt.close(fig)
    for name in ("evaluasi_validator.csv","confusion_matrix_validator.png","distribusi_skor_validator.png","perbandingan_threshold_validator.csv"):
        shutil.copyfile(GATE/name,FRONT/"public"/"figures"/name)
    print("V1: skor lama, bobot tetap.")
    for g in comparison:
        print(f"{g['split']:10} {g['source']:19} {g['correct_original']}/{g['samples']} -> {g['correct_threshold50']}/{g['samples']}")
    print(f"Test accuracy: {summary['baselineTestAccuracy']:.2%} -> {summary['testAccuracy']:.2%}")
    print("Review awal pada 50%: tidak semua kriteria lulus.", [k for k,v in criteria.items() if review[k]<v])

if __name__ == "__main__":
    main()
