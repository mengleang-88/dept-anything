# Depth Anything V2 – Local Playground

A small web app for trying out [Depth Anything V2](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf) on your own images.
Upload a photo in the browser and get its estimated depth map back. The model runs on your NVIDIA GPU.

## Requirements

- **[uv](https://docs.astral.sh/uv/)**: installs Python 3.14 and all the dependencies for you.
- **An NVIDIA GPU with a recent driver.** Run `nvidia-smi`: the `CUDA Version` shown in the top right should be **13.2 or higher**. If it's lower, update your driver from [nvidia.com/drivers](https://www.nvidia.com/drivers).

If you don't have uv yet, install it (Windows PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then open a new terminal so that `uv` is on your PATH.

## 1. Install

From the project folder:

```powershell
uv sync
```

This creates `.venv` and installs the **CUDA build of PyTorch** (`torch==…+cu132`).
`pyproject.toml` already points torch at PyTorch's CUDA 13.2 package source, so you don't need any extra flags.

## 2. Check that the GPU is detected

```powershell
uv run python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Expected output (your GPU name will differ):

```
2.15.0+cu132 True NVIDIA GeForce RTX 4060 Ti
```

If it prints `False`, or the version ends in `+cpu`, see [Troubleshooting](#troubleshooting).

## 3. Start the service

```powershell
uv run dept-anything
```

Then open **http://127.0.0.1:8000** in your browser.

The terminal shows which device each model is loaded on:

```
Loading depth-anything/Depth-Anything-V2-Small-hf on GPU: NVIDIA GeForce RTX 4060 Ti
```

## 4. Use it

- Upload an image by clicking the upload box, dragging an image onto it, or pasting with **Ctrl+V**. **Try sample image** loads a test photo.
- **Model**: Small (fastest), Base or Large (most detailed). The first time you use a model, its weights are downloaded from Hugging Face (about 100 MB to 1.3 GB), so that first run is slower.
- **Colormap**: changes the colours of the depth map without running the model again. Bright or warm colours are near; dark or cool colours are far.
- **Compare**: drag across the image to slide between the photo and the depth map.
- **Download depth PNG**: saves the coloured depth map.

The line under the result shows the device, for example `cuda:0 · inference 0.04s`. If it says `cpu`, the GPU isn't being used.

## 5. Stop the service

Press **Ctrl+C** in the terminal where it's running.

If it was started in the background, or you've lost the terminal, stop whatever is using port 8000:

```powershell
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000 -State Listen).OwningProcess -Force
```

## Troubleshooting

**`torch.cuda.is_available()` is `False`, or the version ends in `+cpu`.**
A CPU-only build of torch got installed. Reinstall the CUDA build:

```powershell
uv sync --reinstall-package torch
```

If it's still `False`, check `nvidia-smi`. If the CUDA version shown there is lower than 13.2, update your NVIDIA driver.

**Port 8000 is already in use.**
Stop the old instance (see [Stop the service](#5-stop-the-service)), or run on another port:

```powershell
uv run uvicorn dept_anything.server:app --port 8001
```

**CUDA out of memory with the Large model.**
Close other programs that use the GPU, or switch to Small or Base.

## Project layout

```
src/dept_anything/
├── __init__.py        # `dept-anything` command: starts the server on port 8000
├── server.py          # FastAPI app: loads the model and serves the /api/depth endpoint
└── static/index.html  # the web page
```
