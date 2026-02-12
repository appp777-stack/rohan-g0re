# Kudale – License Plate Detection

AI-powered license plate detection with a Next.js web interface and FastAPI backend.

## Structure

- `api/` – FastAPI backend (wraps the license plate detector)
- `web/` – Next.js frontend
- `license_plate_detector.py` – Core detection logic
- `images/` – Uploaded images
- `output/` – Processed/annotated images

## Setup

### 1. Python backend (FastAPI)

```bash
cd api
pip install -r requirements.txt
# From project root: install main deps too
pip install ultralytics easyocr opencv-python
# Run API
uvicorn main:app --reload --app-dir api
```

Or from project root:

```bash
pip install -r requirements.txt
pip install fastapi uvicorn python-multipart
uvicorn api.main:app --reload
```

### 2. Next.js frontend

```bash
cd web
npm install
npm run dev
```

### 3. Environment

Create `web/.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Usage

1. Start the API: `uvicorn api.main:app --reload --host 0.0.0.0 --port 8000` (from project root)
2. Start the web app: `cd web && npm run dev`
3. Open http://localhost:3000
4. Upload images → they are saved to `images/` and only those are processed
5. Results show annotated images with detected plate numbers and confidence
