"""Flask HTTP interface to the original SayurVision Keras inference and Grad-CAM."""
from __future__ import annotations
import base64
import io
import threading
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from PIL import Image, UnidentifiedImageError
from werkzeug.exceptions import RequestEntityTooLarge

from core import LABELS, INDONESIAN, MODEL_NAMES, decode_upload, load_model_bundle, predict_and_explain
from validator import MODEL_PATH, METADATA_PATH, load_validator, validate_image

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "frontend" / "dist"
MAX_FILE = 10 * 1024 * 1024
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 11 * 1024 * 1024
# Lazily cache three models; keep original classifier bundles separate.
_bundles = {}
_validator_bundle = None
_inference_lock = threading.Lock()

def image_data_url(array):
    output = io.BytesIO()
    Image.fromarray(array).save(output, format="PNG")
    return "data:image/png;base64," + base64.b64encode(output.getvalue()).decode("ascii")

def serialize_result(name, result):
    return {
        "name": name,
        "label": result["label"],
        "labelId": INDONESIAN[result["label"]],
        "confidence": result["confidence"],
        "probabilities": [
            {"label": label, "name": INDONESIAN[label], "value": float(value)}
            for label, value in zip(LABELS, result["probabilities"], strict=True)
        ],
        "input": image_data_url(result["image"]),
        "gradcam": image_data_url(result["overlay"]),
        "heatNonzero": result["heat_nonzero"],
    }

@app.get("/api/health")
def health():
    return jsonify(status="ok", classes=LABELS, models=list(MODEL_NAMES),
                   validator_configured=MODEL_PATH.is_file() and METADATA_PATH.is_file())

@app.errorhandler(RequestEntityTooLarge)
def oversized(_error):
    return jsonify(error="Ukuran foto maksimum 10 MB."), 413

@app.post("/api/predict")
def predict():
    global _validator_bundle
    upload = request.files.get("image")
    if upload is None or not upload.filename:
        return jsonify(error="Pilih satu foto terlebih dahulu."), 400
    payload = upload.stream.read(MAX_FILE + 1)
    if len(payload) > MAX_FILE:
        return jsonify(error="Ukuran foto maksimum 10 MB."), 413
    try:
        image = decode_upload(payload)
    except (ValueError, OSError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
        app.logger.info("Invalid uploaded image: %s", type(exc).__name__)
        return jsonify(error="Foto tidak valid. Gunakan JPEG, PNG, atau WEBP, maksimal 10 MB dan 20 megapiksel."), 400
    try:
        results = []
        with _inference_lock:
            # No fallback: if validation fails to run, return an error, not a prediction.
            if _validator_bundle is None:
                _validator_bundle = load_validator()
            validation = validate_image(_validator_bundle, image)
            if not validation["accepted"]:
                response = jsonify(validation=validation, models=[])
                response.headers["Cache-Control"] = "no-store"
                return response
            for name in MODEL_NAMES:
                if name not in _bundles:
                    _bundles[name] = load_model_bundle(name)
                result = predict_and_explain(_bundles[name], image)
                results.append(serialize_result(name, result))
        response = jsonify(validation=validation, models=results)
        response.headers["Cache-Control"] = "no-store"
        return response
    except Exception:
        app.logger.exception("Inference failed")
        return jsonify(error="Validasi atau prediksi belum berhasil. Periksa file model dan log terminal Flask, lalu coba lagi."), 500

@app.get("/")
def index():
    if not (DIST / "index.html").is_file():
        return "Frontend belum dibangun. Jalankan npm install dan npm run dev di folder frontend, atau npm run build.", 503
    return send_from_directory(DIST, "index.html")

@app.get("/<path:path>")
def static_file(path):
    return send_from_directory(DIST, path)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
