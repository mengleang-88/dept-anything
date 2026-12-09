import base64
import io
import time
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, ImageOps, UnidentifiedImageError

MODELS = {
    "small": "depth-anything/Depth-Anything-V2-Small-hf",
    "base": "depth-anything/Depth-Anything-V2-Base-hf",
    "large": "depth-anything/Depth-Anything-V2-Large-hf",
}

STATIC = Path(__file__).parent / "static"

app = FastAPI(title="Depth Anything V2 demo")


@lru_cache(maxsize=3)
def get_pipe(size: str):
    import torch
    from transformers import pipeline

    if torch.cuda.is_available():
        print(f"Loading {MODELS[size]} on GPU: {torch.cuda.get_device_name(0)}")
        return pipeline(
            task="depth-estimation", model=MODELS[size], device=0, dtype=torch.float16
        )
    print(f"Loading {MODELS[size]} on CPU (CUDA not available)")
    return pipeline(task="depth-estimation", model=MODELS[size], device=-1)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/sample")
def sample():
    from urllib.request import urlopen

    from fastapi.responses import Response

    with urlopen("http://images.cocodataset.org/val2017/000000039769.jpg", timeout=20) as r:
        return Response(r.read(), media_type="image/jpeg")


@app.post("/api/depth")
async def depth(file: UploadFile = File(...), model: str = "small"):
    if model not in MODELS:
        raise HTTPException(400, f"model must be one of {list(MODELS)}")
    try:
        image = Image.open(io.BytesIO(await file.read()))
        image = ImageOps.exif_transpose(image).convert("RGB")
    except UnidentifiedImageError:
        raise HTTPException(400, "Could not read that file as an image")

    pipe = get_pipe(model)
    start = time.perf_counter()
    depth_img = pipe(image)["depth"]  # PIL grayscale, brighter = closer
    elapsed = time.perf_counter() - start

    buf = io.BytesIO()
    depth_img.save(buf, format="PNG")
    return {
        "depth": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(),
        "width": depth_img.width,
        "height": depth_img.height,
        "model": MODELS[model],
        "seconds": round(elapsed, 3),
        "device": str(pipe.device),
    }
