"""Independently re-count predictions and compare with the Colab reports; no TF needed."""
import csv, json, math, zipfile, collections
from pathlib import Path

root = Path(__file__).resolve().parent / "artifacts"
def read_json(filename):
    return json.loads((root/filename).read_text(encoding="utf-8"))
def rows(filename):
    with (root/filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
classes = read_json("class_names.json")
meta = read_json("model_metadata.json")
summary = read_json("audit_summary.json")
assert meta["classes"] == classes
assert sum(summary["split_counts"].values()) == 6999
manifest = rows("dataset_bersih.csv")
assert len(manifest)==6999
assert len(set(r["pixel_hash"] for r in manifest))==6999
assert collections.Counter(r["split"] for r in manifest)==summary["split_counts"]
metrics = {r["Model"]:r for r in rows("hasil_evaluasi.csv")}
truth_sequences=[]
for name,key in [("CNN Scratch","cnn_scratch"),("MobileNetV2","mobilenetv2")]:
    preds=rows(f"test_predictions_{key}.csv")
    assert len(preds)==1000
    truth_sequences.append([r["aktual"] for r in preds])
    assert collections.Counter(truth_sequences[-1])=={k:200 for k in classes}
    cm={k:collections.Counter() for k in classes}
    for r in preds:
        probs=[float(r[f"prob_{k}"]) for k in classes]
        assert all(0 <= p <= 1 for p in probs)
        assert math.isclose(sum(probs),1,abs_tol=1e-6)
        assert classes[max(range(len(classes)),key=probs.__getitem__)]==r["prediksi"]
        assert math.isclose(max(probs),float(r["confidence"]),abs_tol=1e-6)
        cm[r["aktual"]][r["prediksi"]]+=1
    saved=rows(f"confusion_matrix_{key}.csv")
    for r in saved:
        assert [cm[r[""]][c] for c in classes]==[int(r[c]) for c in classes]
    p_list=[]; r_list=[]; f_list=[]
    for c in classes:
        tp=cm[c][c]
        pred_n=sum(cm[actual][c] for actual in classes)
        actual_n=sum(cm[c].values())
        p=tp/pred_n if pred_n else 0; r=tp/actual_n if actual_n else 0
        p_list.append(p); r_list.append(r); f_list.append(2*p*r/(p+r) if p+r else 0)
    acc=sum(cm[c][c] for c in classes)/len(preds)
    calculated={"Accuracy":acc,"Precision Macro":sum(p_list)/5,"Recall Macro":sum(r_list)/5,"Macro F1":sum(f_list)/5}
    for k,v in calculated.items():
        assert math.isclose(float(metrics[name][k]),v,abs_tol=1e-8), (name,k)
    config=meta["models"][name]
    with zipfile.ZipFile(root/config["file"]) as archive:
        assert archive.testzip() is None
        keras_config=json.loads(archive.read("config.json"))
        names={l["config"]["name"] for l in keras_config["config"]["layers"]}
        assert {config["gradcam_layer"],config["logits_layer"]}<=names
        assert "model.weights.h5" in archive.namelist()
    print(f"PASS {name}: {acc:.2%} accuracy, {calculated['Macro F1']:.4%} macro F1; prediction CSV, matrix, model ZIP consistent.")
assert truth_sequences[0]==truth_sequences[1]
print("PASS dataset, label mapping, and all evaluation artifacts.")
