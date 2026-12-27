"""Inference + Grad-CAM using trained Keras models from the UAP notebook."""
from __future__ import annotations

import io
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"
META = json.loads((ARTIFACTS / "model_metadata.json").read_text(encoding="utf-8"))
LABELS = json.loads((ARTIFACTS / "class_names.json").read_text(encoding="utf-8"))
SIZE = tuple(META["input_shape"][:2])
MODEL_NAMES = tuple(META["models"])
if LABELS != META["classes"] or SIZE != (160, 160):
    raise ValueError("Metadata model tidak konsisten.")
INDONESIAN = {
    "Broccoli": "Brokoli",
    "Carrot": "Wortel",
    "Cucumber": "Mentimun",
    "Potato": "Kentang",
    "Tomato": "Tomat",
}

def decode_upload(payload: bytes) -> Image.Image:
    """Check image format and size; display corrected EXIF orientation for user photos."""
    if not payload or len(payload) > 10 * 1024 * 1024:
        raise ValueError("Ukuran berkas maksimum 10 MB.")
    with Image.open(io.BytesIO(payload)) as image:
        if image.format not in {"JPEG", "PNG", "WEBP"}:
            raise ValueError("Format yang didukung: JPEG, PNG, WEBP.")
        if image.width * image.height > 20_000_000:
            raise ValueError("Resolusi gambar terlalu besar (maksimum 20 megapiksel).")
        image.verify()
    with Image.open(io.BytesIO(payload)) as image:
        return ImageOps.exif_transpose(image).convert("RGB")

def resize_image(image: Image.Image):
    """TensorFlow bilinear resize; Keras model itself performs pixel normalization."""
    import tensorflow as tf

    rgb = np.asarray(image.convert("RGB"), dtype=np.uint8)
    return tf.image.resize(rgb, SIZE, method=META["resize_method"])

def load_model_bundle(model_name: str):
    """Load the original model weights (no training / network downloads)."""
    import tensorflow as tf

    cfg = META["models"][model_name]
    model = tf.keras.models.load_model(ARTIFACTS / cfg["file"], compile=False, safe_mode=True)
    assert tuple(model.input_shape[1:]) == tuple(META["input_shape"])
    assert model.output_shape[-1] == len(LABELS)
    grad_model = tf.keras.Model(
        model.inputs,
        [model.get_layer(cfg["gradcam_layer"]).output,
         model.get_layer(cfg["logits_layer"]).output],
    )
    return model, grad_model

def predict_and_explain(bundle, image: Image.Image) -> dict:
    """Compute softmax + Grad-CAM over the predicted class logit, as in the notebook."""
    import tensorflow as tf
    from matplotlib import colormaps

    model, grad_model = bundle
    resized = resize_image(image)
    batch = tf.expand_dims(tf.cast(resized, tf.float32), 0)

    with tf.GradientTape() as tape:
        tape.watch(batch)
        features, logits = grad_model(batch, training=False)
        predicted = int(tf.argmax(logits[0]).numpy())
        score = logits[:, predicted]
    gradients = tape.gradient(score, features)
    if gradients is None:
        raise RuntimeError("Gradien tidak tersedia untuk model ini.")
    weights = tf.reduce_mean(gradients, axis=(1, 2), keepdims=True)
    heat = tf.reduce_sum(weights * features, axis=-1)[0]
    heat = tf.maximum(heat, 0)
    heat = tf.math.divide_no_nan(heat, tf.reduce_max(heat))
    heat = tf.image.resize(heat[..., None], SIZE, method="bilinear")[..., 0].numpy()
    probabilities = model(batch, training=False)[0].numpy().astype(float)
    if (probabilities.shape != (len(LABELS),) or not np.isfinite(probabilities).all()
            or not np.isfinite(heat).all()):
        raise RuntimeError("Output model atau heatmap tidak valid.")
    np.testing.assert_allclose(probabilities.sum(), 1.0, atol=1e-5)
    np.testing.assert_allclose(probabilities, tf.nn.softmax(logits[0]).numpy(), atol=1e-5)
    if int(np.argmax(probabilities)) != predicted:
        raise RuntimeError("Kelas Grad-CAM dan prediksi model tidak konsisten.")
    rgb = np.clip(resized.numpy() / 255.0, 0, 1)
    heat = np.clip(heat, 0, 1)
    colors = colormaps["jet"](heat)[..., :3]
    blend = 0.4 * heat[..., None]
    overlay = np.clip(rgb * (1-blend) + colors * blend, 0, 1)
    return {
        "label": LABELS[predicted],
        "confidence": float(probabilities[predicted]),
        "probabilities": probabilities.tolist(),
        "image": np.uint8(np.rint(rgb * 255)),
        "overlay": np.uint8(np.rint(overlay * 255)),
        "heat_nonzero": bool(np.any(heat > 0)),
    }
