import os
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

app = FastAPI(title="Live2D Model API")

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Paths ---
BASE_DIR = Path(__file__).parent.resolve()
RESOURCES_DIR = BASE_DIR / "resources" / "Live_2d_Fantastic Days"

# model_name -> model_dir mapping, populated at startup
models: dict[str, Path] = {}


@app.on_event("startup")
async def startup():
    if not RESOURCES_DIR.is_dir():
        print(f"[WARN] Resources directory not found: {RESOURCES_DIR}")
        return
    for entry in sorted(RESOURCES_DIR.iterdir()):
        if entry.is_dir():
            model_json = entry / f"{entry.name}.model3.json"
            if model_json.is_file():
                models[entry.name] = entry
    print(f"[INFO] Loaded {len(models)} model(s): {list(models.keys())}")


# --- Routes ---

@app.get("/")
async def root():
    return {
        "service": "Live2D Model API",
        "models": list(models.keys()),
        "endpoints": {
            "list_models": "/live2d/list",
            "model_json": "/live2d/get/{name}.model3.json",
            "model_resource": "/live2d/get/{name}/{file_path}",
        },
    }


@app.get("/live2d/list")
async def list_models():
    return {"models": list(models.keys())}


@app.get("/live2d/get/{name}.model3.json")
async def get_model_json(name: str):
    if name not in models:
        raise HTTPException(status_code=404, detail=f"Model '{name}' not found")
    model_json_path = models[name] / f"{name}.model3.json"
    if not model_json_path.is_file():
        raise HTTPException(status_code=404, detail="model3.json not found")
    return FileResponse(model_json_path, media_type="application/json")


@app.get("/live2d/get/{name}/{path:path}")
async def get_model_resource(name: str, path: str):
    if name not in models:
        raise HTTPException(status_code=404, detail=f"Model '{name}' not found")

    model_dir = models[name].resolve()
    requested = (model_dir / path).resolve()

    # Path traversal protection
    if not str(requested).startswith(str(model_dir) + os.sep) and requested != model_dir:
        raise HTTPException(status_code=403, detail="Forbidden: path traversal detected")

    if not requested.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(requested)
