"""Build the React display data from the ORIGINAL Colab artifacts; no training."""
import collections
import csv
import json
import shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"
PUBLIC = ROOT / "frontend" / "public"

def read_json(name):
    return json.loads((ARTIFACTS / name).read_text(encoding="utf-8"))

def rows(name):
    with (ARTIFACTS / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def main():
    labels = read_json("class_names.json")
    names = dict(zip(labels, ["Brokoli", "Wortel", "Mentimun", "Kentang", "Tomat"]))
    audit = read_json("audit_summary.json")
    config = read_json("training_config.json")
    metadata = read_json("model_metadata.json")
    counts = collections.Counter((r["kelas"], r["split"]) for r in rows("dataset_bersih.csv"))
    raw_metrics = {r["Model"]: r for r in rows("hasil_evaluasi.csv")}
    models = []
    for name, slug in (("CNN Scratch", "cnn_scratch"), ("MobileNetV2", "mobilenetv2")):
        row = raw_metrics[name]
        report = {r[""]: r for r in rows(f"classification_report_{slug}.csv")}
        matrix = {r[""]: r for r in rows(f"confusion_matrix_{slug}.csv")}
        models.append({
            "name": name, "key": slug, "metadata": metadata["models"][name],
            "accuracy": float(row["Accuracy"]), "precision": float(row["Precision Macro"]),
            "recall": float(row["Recall Macro"]), "f1": float(row["Macro F1"]),
            "loss": float(row["Test Loss"]), "testSamples": int(row["Test Samples"]),
            "parameters": int(row["Parameters"]), "size": float(row["Model Size (MiB)"]),
            "matrix": [[int(matrix[a][p]) for p in labels] for a in labels],
            "report": [dict(label=c, **{metric: float(report[c][metric]) for metric in
                             ("precision", "recall", "f1-score", "support")}) for c in labels],
        })
    specimens = PUBLIC / "specimens"
    specimens.mkdir(parents=True, exist_ok=True)
    with Image.open(ARTIFACTS / "contoh_dataset.png") as source:
        sheet = source.convert("RGB")
    assert sheet.size == (2250, 900), "Unexpected original specimen sheet shape"
    # Exact visible crop from the exported original training-photo grid.
    coords = [(50,509), (495,98), (941,98), (1386,509), (1832,98)]
    for name, (x, y) in zip(labels, coords):
        sheet.crop((x, y, x + 369, y + 369)).save(specimens / f"{name.lower()}.webp", quality=93)
    figure_dir = PUBLIC / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)
    for name in ["grafik_training.png", "gradcam_perbandingan.png", "confusion_matrix_perbandingan.png", "hasil_evaluasi.csv"]:
        shutil.copy2(ARTIFACTS / name, figure_dir / name)
    data = {
        "classes": [{"key": c, "name": names[c], "photo": f"/specimens/{c.lower()}.webp",
                     **{s: counts[c, s] for s in ["train", "validation", "test"]}} for c in labels],
        "audit": audit, "config": config, "models": models, "training": rows("ringkasan_training.csv"),
    }
    path = ROOT / "frontend" / "src" / "experiment.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Generated {path.name} and authentic specimen crops.")
if __name__ == "__main__":
    main()
