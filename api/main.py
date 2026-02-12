"""
FastAPI backend for license plate detection.
Upload images, process only uploaded ones, return results with annotated images.
"""

import os
import base64
import uuid
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add parent dir to path so we can import license_plate_detector
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from license_plate_detector import LicensePlateDetector

app = FastAPI(title="Kudale - License Plate Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://[::1]:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths relative to project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = PROJECT_ROOT / "images"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Lazy-load detector (heavy初始化)
_detector = None

def get_detector():
    global _detector
    if _detector is None:
        _detector = LicensePlateDetector()
    return _detector


class PlateResult(BaseModel):
    text: str
    confidence: float


class ImageResult(BaseModel):
    filename: str
    plates: List[PlateResult]
    imageBase64: str  # Annotated image, or original if no plates


@app.post("/api/upload-and-process")
async def upload_and_process(files: List[UploadFile] = File(...)):
    """
    Upload images, save to images folder, process ONLY the uploaded images,
    return results with annotated images as base64.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    saved_paths = []
    for f in files:
        if not f.filename:
            continue
        ext = Path(f.filename).suffix or ".jpg"
        unique_name = f"{uuid.uuid4().hex[:8]}_{Path(f.filename).stem}{ext}"
        path = IMAGES_DIR / unique_name
        content = await f.read()
        with open(path, "wb") as out:
            out.write(content)
        saved_paths.append((path, unique_name))

    if not saved_paths:
        raise HTTPException(status_code=400, detail="No valid files saved")

    detector = get_detector()
    results = []

    for path, unique_name in saved_paths:
        plates_data = detector.process_image(str(path), str(OUTPUT_DIR))
        output_path = OUTPUT_DIR / f"result_{unique_name}"

        # Read annotated image (or original if no plates)
        if output_path.exists():
            with open(output_path, "rb") as img:
                img_b64 = base64.b64encode(img.read()).decode()
        else:
            import cv2
            img = cv2.imread(str(path))
            _, buf = cv2.imencode(".jpg", img)
            img_b64 = base64.b64encode(buf).decode()

        results.append({
            "filename": unique_name,
            "plates": [{"text": p["text"], "confidence": round(p["confidence"], 3)} for p in (plates_data or [])],
            "imageBase64": f"data:image/jpeg;base64,{img_b64}"
        })

    return {"results": results}
