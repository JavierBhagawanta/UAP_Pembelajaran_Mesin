"""Flask route contract test with stubs. Actual inference: verify_validator.py + verify_models.py."""
import io
from unittest.mock import patch

import numpy as np
from PIL import Image
import app as web

def png_bytes():
    buff = io.BytesIO()
    Image.new("RGB", (32, 32), (30, 150, 70)).save(buff, format="PNG")
    return buff.getvalue()

def stub_predict(_bundle, _image):
    rgb = np.zeros((160, 160, 3), dtype=np.uint8)
    return dict(label=web.LABELS[0], confidence=0.6,
                probabilities=[0.6,0.1,0.1,0.1,0.1],
                image=rgb, overlay=rgb, heat_nonzero=False)

def main():
    web.app.config["TESTING"]=True
    with web.app.test_client() as client:
        def post():
            return client.post("/api/predict", data={"image": (io.BytesIO(png_bytes()), "valid.png")})
        assert client.get("/api/health").json["classes"] == web.LABELS
        assert client.get("/api/health").json["validator_configured"] is True
        assert client.post("/api/predict").status_code == 400
        bad=client.post("/api/predict",data={"image":(io.BytesIO(b"no image"),"bad.png")})
        assert bad.status_code==400
        huge=client.post("/api/predict",data={"image":(io.BytesIO(b"x"*(11*1024*1024)),"big.png")})
        assert huge.status_code==413
        try:
            with patch.object(web,"load_validator",return_value=object()), patch.object(web,"validate_image", return_value={"accepted":False,"score":.1,"threshold":.5}), patch.object(web,"load_model_bundle") as load, patch.object(web,"predict_and_explain") as predict:
                rejected=post()
                assert rejected.status_code==200 and rejected.json["validation"]["accepted"] is False
                assert rejected.json["validation"]["threshold"] == .5
                assert rejected.json["models"]==[] and rejected.headers["Cache-Control"]=="no-store"
                load.assert_not_called()
                predict.assert_not_called()
            web._validator_bundle=None
            with patch.object(web,"load_validator",return_value=object()), patch.object(web,"validate_image",return_value={"accepted":True,"score":.8,"threshold":.5}), patch.object(web,"load_model_bundle",return_value=object()), patch.object(web,"predict_and_explain",side_effect=stub_predict) as predict:
                accepted=post()
                assert accepted.status_code==200 and accepted.json["validation"]["accepted"] is True
                assert accepted.json["validation"]["threshold"] == .5
                assert accepted.headers["Cache-Control"]=="no-store"
                models=accepted.json["models"]
                assert [m["name"] for m in models]==list(web.MODEL_NAMES)
                assert predict.call_count==2
                for m in models:
                    assert len(m["probabilities"])==5
                    assert m["input"].startswith("data:image/png;base64,")
                    assert m["gradcam"].startswith("data:image/png;base64,")
            web._validator_bundle=None
            with patch.object(web,"load_validator",side_effect=RuntimeError("test error")),patch.object(web,"predict_and_explain") as predict:
                failure=post()
                assert failure.status_code==500 and "error" in failure.json
                predict.assert_not_called()
        finally:
            web._bundles.clear()
            web._validator_bundle=None
    print("PASS API contract: reject, accept, fail-closed, file errors (model inference stubbed).")
if __name__=="__main__":
    main()
