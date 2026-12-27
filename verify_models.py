"""CPU smoke test: synthetic RGB sample only, not measurement of accuracy."""
from PIL import Image
import numpy as np
from core import MODEL_NAMES, LABELS, load_model_bundle, predict_and_explain

# Gradient image (not a real vegetable; output class is intentionally not asserted).
rng = np.random.default_rng(42)
img = Image.fromarray(rng.integers(0, 256, (160, 160, 3), dtype=np.uint8), 'RGB')
for name in MODEL_NAMES:
    result = predict_and_explain(load_model_bundle(name), img)
    assert result["label"] in LABELS
    assert result["overlay"].shape == (160,160,3)
    assert len(result["probabilities"]) == len(LABELS)
    print(f"PASS {name}: reload, inference, Grad-CAM; output shape valid.")
print("Semua model lolos smoke test. Ini bukan evaluasi data test.")
