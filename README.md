# Traffic AI Platform

A Python and Streamlit computer vision project combining YOLOv8 vehicle tracking/counting, rule-based license plate detection with OCR, and color/shape-based traffic sign detection.

![Vehicle Analytics Demo](docs/demo/vehicle_analytics_demo.gif)

| Vehicle Analytics (annotated frame, plate areas blurred) | ANPR (synthetic plate test) | Traffic Signs (synthetic shape test) |
|---|---|---|
| ![Vehicle Analytics Frame](docs/demo/vehicle_analytics_frame.jpg) | ![ANPR Synthetic Demo](docs/demo/anpr_synthetic_demo.jpg) | ![Traffic Signs Synthetic Demo](docs/demo/traffic_signs_synthetic_demo.jpg) |

*Real plate/bumper regions in the Vehicle Analytics demo media are Gaussian-blurred. ANPR and Traffic Signs screenshots use synthetic inputs because no suitable close-up plate or road-sign footage was available in the sample videos.*

---

## What Works

### 1. Vehicle Analytics (`pages/1_Vehicle_Analytics.py`)
- Detects and tracks `car`, `motorcycle`, `bus`, and `truck` using **YOLOv8n** (`ml_models/yolov8n.pt`) and Ultralytics BoT-SORT tracking (`lapx`).
- Counts vehicles crossing user-defined lines (1-way or 2-way).
- Reads the video's real FPS from OpenCV metadata (with a fallback warning to `30.0` FPS if unreadable).
- Estimates vehicle speed from pixel displacement divided by a user-supplied `pixels_per_meter` calibration value. **Speeds are uncalibrated estimates** unless `pixels_per_meter` matches the camera perspective.
- Throttles live UI metric updates to every 10 frames during processing.
- Re-encodes processed output videos to H.264 (`libx264`, `yuv420p`, `+faststart`) via `ffmpeg` so they play in the browser inside `st.video()`.
- Exports both a **vehicle count summary CSV** (`*_counts.csv`) and a **speed violations CSV** (`*.csv`).
- Surfaces detection/tracking exceptions instead of silently returning empty detections.

**Tested result on `cars.mp4` (1280×720, 30 FPS, 368 frames, CPU-only):**
- Processed all 368 frames in ~2m 17s (~2.7 FPS on CPU).
- Full clip system count: `64` (`car: 61, truck: 2, bus: 1, motorcycle: 0`).
- **Spot-check manual count (frames 0–90, 3.0s, line `y=480`):**
  - Manual visual count: **17–18 vehicles** (including 1 motorcycle near frame 24 and 1 partially occluded SUV on the right edge at frame 0).
  - System count: **14 vehicles** (`car: 14, motorcycle: 0`).
  - Known misses on this clip: a fast motorcycle, some vehicles near the right tree occlusion, and occasional missed detections across frames (e.g., white SUV at frame 180, dark minivan at frame 255, red hatchback at frame 285).
- Uncalibrated speed estimates (`20.0 px/m`) reported unrealistic values (up to ~180–195 km/h) because perspective changes pixel scale from the top to the bottom of the frame.

### 2. ANPR (`pages/2_ANPR.py`) — Experimental
- Rule-based candidate plate region detection (HSV yellow/white color segmentation + Canny edge rectangle contours; ML plate detector is not implemented and `ml_models/license_plate_detector.pt` is empty).
- OCR via **EasyOCR** (tested on CPU with `Pillow<10.0`), with PaddleOCR and Tesseract options (Tesseract requires the OS `tesseract-ocr` binary, which is not installed here).
- Auto-detects CUDA availability instead of hardcoding GPU mode.
- Position-aware OCR digit correction (`O→0`, `I→1`, `S→5` only in digit slots of anchored plate patterns, preserving letters in letter slots).
- Normalized blacklist/whitelist matching (ignores case and spaces).
- Supports **image uploads** and **sampled video scans** (every Nth frame on CPU), with **CSV download** of detections.
- **Test status:** Verified end-to-end on a synthetic plate image (`DL01AB1234` detected at `0.65` confidence and flagged as `BLACKLIST`), and all 8 position-aware OCR cleaning cases passed. Real video frames tested (`cars.mp4`, `motorbikes-1.mp4`) produced no readable OCR hits because plates were too small/distant/blurry for the contour heuristic.

### 3. Traffic Signs (`pages/3_Traffic_Signs.py`) — Experimental
- Rule-based HSV color segmentation + contour shape analysis for:
  - Red octagon → `stop`
  - Red triangle → `yield`
  - Yellow triangle → `warning`
  - Red circle → `red circle sign (unclassified)`
- Supports **image uploads** and **sampled video scans** (every Nth frame on CPU), with **CSV download** of detections.
- **Test status:** Verified on synthetic geometric shapes (note: the heuristic polygon approximation `0.04 * perimeter` and circularity `> 0.7` overlap, so both the synthetic red circle and red octagon produced both `stop` and `red circle sign (unclassified)`). On real sample footage without close-up road signs (`bikes.mp4`), yellow tree foliage triggered false `warning` detections.

### Not Implemented / Unfinished
- **Pages 4–6** (`Parking Monitor`, `Violations`, `Analytics Dashboard`) are **Coming Soon** placeholders. Hardcoded mock metrics on `Analytics Dashboard` were removed.
- **Speed limit reading** (`_extract_speed_limit` in `sign_detector.py`) always returns `None`; red circles are labeled `red circle sign (unclassified)`.
- **FastAPI backend** (`backend/api/`) is **unfinished and out of scope** for this Streamlit revival (`dependencies.py` does not define the helpers imported by routes, several routes return mock data, and `ml_models/traffic_sign_classifier.h5` is empty).
- Several modules in `backend/` and `frontend/streamlit_app/components/` are empty (0-byte) placeholders.

---

## Setup (Tested on Linux, Python 3.10.12)

### Prerequisites
- **Python 3.10 or 3.11** (`torch==2.0.1` is incompatible with Python 3.12+ and NumPy 2.x).
- **`ffmpeg`** on `PATH` (for browser-playable H.264 output in Vehicle Analytics).
- *(Optional)* `tesseract-ocr` OS package if you want to use the `tesseract` OCR backend.

### Install
```bash
# Create a fresh virtual environment with Python 3.10
python3.10 -m venv .venv
source .venv/bin/activate

# Install pinned dependencies (includes numpy<2, Pillow<10 for EasyOCR, and lapx for tracking)
pip install -r requirements.txt
```

> **Note:** On CPU-only machines, installing `torch==2.0.1` from default PyPI downloads large CUDA 11.7 runtime wheels. Everything still runs on CPU, or you can install CPU-only PyTorch wheels from `https://download.pytorch.org/whl/cpu` first if you want a smaller environment.

### Model Weights
Place `yolov8n.pt` in `ml_models/yolov8n.pt` (ignored by git via `*.pt`). Ultralytics will provide YOLOv8n weights on demand if downloaded separately (`from ultralytics import YOLO; YOLO('yolov8n.pt')`). EasyOCR downloads its English recognition model automatically on first run.

### Run the App
```bash
cd frontend/streamlit_app
streamlit run Home.py
```
Open `http://localhost:8501` in your browser.

### Run Tests
```bash
pytest tests/ -v
```

Latest verified test output:
```
tests/test_anpr.py::test_plate_detection SKIPPED (OCR backend required)
tests/test_anpr.py::test_plate_validation PASSED
tests/test_vehicle_detection.py::test_detector_initialization PASSED
tests/test_vehicle_detection.py::test_detection_on_empty_frame PASSED
tests/test_vehicle_detection.py::test_detection_accuracy SKIPPED (Requires test video)
3 passed, 2 skipped, 4 warnings in 10.94s
```

---

## Limitations Summary

- **CPU throughput:** Vehicle Analytics ran at ~2.7 FPS on 720p footage on CPU.
- **Speed estimation:** Single scalar `pixels_per_meter` without perspective homography produces inaccurate speeds across depth.
- **Vehicle counting:** YOLOv8n misses small/fast motorcycles and partially occluded vehicles near frame edges or trees.
- **ANPR:** Heuristic contour/color plate localization only; not evaluated on a real license plate dataset. `ml_models/license_plate_detector.pt` is empty.
- **Traffic signs:** Color/shape rules produce false positives on similarly colored background objects (e.g., yellow leaves), cannot read speed limit numbers, and do not detect blue/pedestrian/school-zone signs. `ml_models/traffic_sign_classifier.h5` is empty.
- **Removed unused backend deps:** Unused FastAPI/worker/storage packages (`psycopg2-binary`, `celery`, `redis`, `boto3`, `minio`, `python-dotenv`, `loguru`, `tqdm`, `PyYAML`, `prometheus-client`, `pytest-cov`) were pruned from `requirements.txt` (any needed as transitive dependencies by `ultralytics` or `easyocr` install automatically).
- **OpenCV wheel overlap:** `paddleocr==2.7.3` pins `opencv-python==4.6.0.66` while `easyocr==1.7.0` installs `opencv-python-headless==4.11.0.86`; in the current `.venv`, `cv2.__version__` resolves to `4.11.0` and works with `numpy==1.26.4`.

---

## License Notice

The previous README listed MIT, but this repository currently has **no `LICENSE` file**, and it depends on **Ultralytics YOLOv8 (`ultralytics==8.0.200`)**, which is licensed under **AGPL-3.0** by default (including its pretrained COCO weights).

Key dependency licenses checked in `.venv`:
- `ultralytics==8.0.200`: **AGPL-3.0**
- `torch==2.0.1` / `torchvision==0.15.2`: BSD-3 / BSD
- `lapx==0.13.1`, `opencv-python==4.6.0.66`, `fastapi==0.104.1`, `sqlalchemy==2.0.23`: MIT
- `easyocr==1.7.0`, `paddleocr==2.7.3`, `pytesseract==0.3.10`, `streamlit==1.28.1`, `opencv-python-headless==4.11.0.86`: Apache 2.0
- `Pillow==9.5.0`: HPND

If you publish this project with Ultralytics YOLOv8, review AGPL-3.0 compliance (or purchase an Ultralytics enterprise license / switch to a permissively licensed detector).
