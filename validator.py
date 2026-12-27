"""Experimental binary input gate. This does not change the original two models."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageOps
from core import LABELS

ROOT = Path(__file__).resolve().parent
GATE_DIR = ROOT / "artifacts" / "validator"
MODEL_PATH = GATE_DIR / "validator.keras"
METADATA_PATH = GATE_DIR / "validator_metadata.json"
EXPECTED_PREPROCESS = "EXIF transpose, RGB, PIL bilinear resize; rescaling in model"

def read_metadata():
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    if (meta.get("schema_version") != 1
            or meta.get("model_file") != MODEL_PATH.name
            or meta.get("valid_classes") != LABELS
            or meta.get("input_shape") != [160,160,3]
            or meta.get("input_range") != [0,255]
            or meta.get("preprocessing") != EXPECTED_PREPROCESS
            or meta.get("accept_rule") != "valid_score >= threshold"):
        raise ValueError("Metadata validator tidak sesuai atau belum lolos review awal.")
    threshold = float(meta["threshold"])
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("Threshold validator tidak valid.")
    # Original model review is preserved; the only authorized exception is
    # the explicit local-demo threshold adjustment. A failed review is not
    # rewritten as a pass merely to run the application.
    if meta.get("deployment_status") == "local_demo_only_threshold_adjusted":
        historical = meta.get("historical_review", {})
        reference = json.loads((GATE_DIR / "validator_metadata_original.json").read_text(encoding="utf-8"))
        criteria = reference.get("review_criteria", {})
        results = meta.get("review_results", {})
        if (threshold != 0.5 or meta.get("offline_review_pass") is not False
                or reference.get("offline_review_pass") is not True
                or reference.get("model_sha256") != meta.get("model_sha256")
                or historical.get("offline_review_pass") is not True
                or historical.get("threshold") != reference.get("threshold")
                or historical.get("review_results") != reference.get("review_results")
                or meta.get("review_criteria") != criteria
                or set(results) != set(criteria)
                or {k for k, v in criteria.items() if results[k] < v} != {"unseen_vegetable_rejection_min"}):
            raise ValueError("Metadata penyesuaian threshold 50% tidak konsisten.")
    elif meta.get("offline_review_pass") is not True:
        raise ValueError("Metadata validator belum lolos review.")
    return meta

def load_validator():
    import tensorflow as tf
    meta = read_metadata()
    if hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest() != meta["model_sha256"]:
        raise ValueError("Hash model validator tidak sesuai metadata.")
    gate = tf.keras.models.load_model(MODEL_PATH, compile=False, safe_mode=True)
    if gate.input_shape != (None,160,160,3) or gate.output_shape != (None,1):
        raise ValueError("Dimensi validator salah.")
    return gate, float(meta["threshold"])

def preprocess_gate_image(image):
    """Same PIL preprocessing as the supplementary Colab notebook."""
    rgb = ImageOps.exif_transpose(image).convert("RGB")
    resized = rgb.resize((160,160), Image.Resampling.BILINEAR)
    return np.asarray(resized, dtype=np.float32)[None, ...]

def validate_image(bundle, image):
    model, threshold = bundle
    output = np.asarray(model(preprocess_gate_image(image), training=False))
    if output.shape != (1,1) or not np.isfinite(output).all():
        raise RuntimeError("Output validator tidak valid.")
    score = float(output[0,0])
    if not 0 <= score <= 1:
        raise RuntimeError("Skor validator di luar rentang.")
    return {"accepted": score >= threshold, "score": score, "threshold": threshold}
