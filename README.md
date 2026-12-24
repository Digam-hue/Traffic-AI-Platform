# Traffic AI Platform

![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-123B70?style=flat-square&logo=python&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8n-BoT--SORT-2563EB?style=flat-square)
![OpenCV](https://img.shields.io/badge/OpenCV-FFmpeg%20H.264-06B6D4?style=flat-square&logo=opencv&logoColor=white)
![EasyOCR](https://img.shields.io/badge/OCR-EasyOCR-8B5CF6?style=flat-square)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-EF4444?style=flat-square&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/YOLOv8%20Weight%20License-AGPL--3.0-F59E0B?style=flat-square)

A Python and Streamlit computer vision platform for **YOLOv8 vehicle detection, tracking, and line counting**, alongside experimental **rule-based license plate OCR (ANPR)** and **color/shape traffic sign detection**.

> Originally built as an older prototype and systematically revived: dependency conflicts resolved, silent runtime bugs fixed, browser video playback repaired, CPU performance improved, and documented with measured results and honest limitations.

![Vehicle Analytics Demo](docs/demo/vehicle_analytics_demo.gif)

| Vehicle Analytics (annotated frame) | ANPR (synthetic plate test) | Traffic Signs (synthetic shape test) |
| :---: | :---: | :---: |
| ![Vehicle Analytics Frame](docs/demo/vehicle_analytics_frame.png) | ![ANPR Synthetic Demo](docs/demo/anpr_synthetic_demo.jpg) | ![Traffic Signs Synthetic Demo](docs/demo/traffic_signs_synthetic_demo.jpg) |

<sub>ANPR and Traffic Signs previews use synthetic inputs because no suitable close-up license plate or road-sign footage was present in the sample videos.</sub>

---

## Module Status

| Module | Status | Core Approach | Highlights |
| :--- | :---: | :--- | :--- |
| **Vehicle Analytics** (`1_Vehicle_Analytics.py`) | **Working** | YOLOv8n + BoT-SORT (`lapx`) | Auto-scaled 1-way/2-way counting lines, ROI mask upload, horizon filter, per-track class voting, live preview, H.264 playback, count & violation CSV exports |
| **ANPR System** (`2_ANPR.py`) | **Experimental** | HSV color + Canny contours + EasyOCR | Multi-color plate candidates (white/yellow/red/green/blue), scaled area bounds, position-aware OCR fixes, blacklist alerts, sampled video scan + CSV |
| **Traffic Signs** (`3_Traffic_Signs.py`) | **Experimental** | HSV color + polygon/circularity rules | Detects stop (`octagon`), yield (`triangle`), warning (`yellow triangle`), and unclassified red circles; sampled video scan + CSV |
| **Parking Monitor** (`4_Parking_Monitor.py`) | Planned | — | Placeholder UI (`Coming Soon`) |
| **Violations** (`5_Violations.py`) | Planned | — | Placeholder UI (`Coming Soon`) |
| **Analytics Dashboard** (`6_Analytics_Dashboard.py`) | Planned | — | Placeholder UI (`Coming Soon`); mock metrics removed |
| **FastAPI Backend** (`backend/api/`) | Unfinished | FastAPI | Out of scope for the Streamlit app; several routes are mocks |

---

## Engineering Decisions & Problem-Solving

Rather than rewriting the project from scratch, each failure was diagnosed in place and fixed with the smallest clean change:

1. **No Silent Failures**
   - `VehicleDetector.detect()` previously caught all exceptions and returned `[]`, masking a missing `lapx` dependency required by Ultralytics BoT-SORT tracking. Exceptions are now logged and raised so the UI reports the real cause.
2. **Browser-Playable Video Output**
   - OpenCV writes `mp4v` (`mpeg4`), which most browsers refuse to play in `st.video()`. Outputs are now transcoded via `ffmpeg` to **H.264 (`libx264`, `yuv420p`, `+faststart`)**.
3. **Handling Broken VFR / 1000-FPS Metadata**
   - Variable-frame-rate uploads caused OpenCV to report `1000.0 FPS` and tens of thousands of frames, distorting both progress bars and speed math. Added an `ffprobe` fallback (`avg_frame_rate`, `nb_frames`, `duration`) plus cheap `cap.grab()` frame skipping while keeping `effective_fps = fps / frame_step` consistent across `SpeedEstimator` and video export.
4. **Reliable Tracking & Counting Geometry**
   - **Segment intersection** (`p1 → p2` vs. counting line) avoids missing fast vehicles when skipping frames.
   - **ROI masking** runs on a copy for detection only (`cv2.bitwise_and`), keeping annotations on the clean original frame.
   - **Auto-scaled default lines** (at 65% frame height) and a **horizon filter** (`min_y_ratio`) adapt cleanly across video resolutions.
   - **Per-track majority voting** prevents bounding-box classes from flickering between `car` and `truck`, while a brief red line flash and tracked bottom-center dot make line placement easy to verify visually.
5. **Position-Aware OCR Correction**
   - Replacing every `O`, `I`, and `S` globally corrupted valid letters (e.g., `DL01OS1234 → DL01051234`). Corrections are now applied **only in digit slots** of anchored plate formats (`AA DD AA DDDD`, `AAA DDDD`, `DDD AAA DDDD`), verified with 8 unit cases.
   - Blacklist/whitelist matching normalizes whitespace and case, and leading Indian HSRP `IND` prefixes are stripped before matching.
6. **Streamlit Runtime Reliability**
   - Fixed `uploaded_file.read()` hitting EOF on Streamlit reruns (causing `cv2.imdecode → None` and `cvtColor` crashes) by switching to `uploaded_file.getvalue()` with explicit decode guards.
   - Added a read-only home fallback (`temp/easyocr/`) when `~/.EasyOCR` cannot be created, cached OCR reader initialization with `@st.cache_resource`, and throttled live metric updates.
   - Auto-detects CUDA vs. CPU instead of hardcoding `gpu=True`, and resolves `ml_models/` and `outputs/` relative to the repository root so behavior doesn't depend on the working directory.
7. **Pinned Dependency Compatibility**
   - `torch==2.0.1` requires **Python 3.10/3.11** and **`numpy<2`**.
   - `easyocr==1.7.0` requires **`Pillow<10`** (`Image.ANTIALIAS` was removed in Pillow 10).
   - `ultralytics==8.0.200` tracking requires **`lapx>=0.5.2`**.
   - Pruned 11 unused backend/worker/storage packages from `requirements.txt` and removed ~750 lines of commented-out legacy code.

---

## Measured Results & Honest Limitations

### Vehicle Analytics — `cars.mp4` (1280×720, 30 FPS, 368 frames, CPU-only)
- **Throughput:** ~2m 17s for 368 frames (~2.7 FPS on CPU with `frame_step=1`). Adding `frame_step=2` cuts runtime roughly in half on CPU.
- **Full-clip system count:** `64` (`car: 61, truck: 2, bus: 1, motorcycle: 0`).
- **Manual spot-check (frames 0–90, 3.0s, line `y=480`):**
  - Manual visual count: **17–18 vehicles** (including 1 fast motorcycle around frame 24 and 1 partially occluded SUV near the right edge at frame 0).
  - System count: **14 vehicles** (`car: 14, motorcycle: 0`).
  - Observed misses: fast motorcycle, vehicles partially occluded by trees on the right, and brief per-frame missed detections.
- **Speed estimation caveat:** Uses a single scalar `pixels_per_meter` with no perspective homography. On angled highway footage, uncalibrated values (`20.0 px/m`) produce inflated estimates (up to ~180–195 km/h). Treat speed output as a relative indicator unless calibrated on a flat, near-overhead view.

### ANPR & Traffic Signs — Current Limits
- **ANPR:** Verified end-to-end on a synthetic plate image (`DL01AB1234`, confidence `0.65`, flagged `BLACKLIST`; `0.93` after passing clean color crops instead of hard binary thresholding) and 8/8 position-aware OCR cleaning tests. Distant/low-res plates in real street videos produced unreliable reads without a dedicated ML plate detector (`ml_models/license_plate_detector.pt` is empty).
- **Traffic Signs:** Verified on synthetic geometric shapes (note: `0.04 * perimeter` polygon approximation and circularity `> 0.7` overlap, so both red circles and red octagons can trigger both `stop` and `red circle sign (unclassified)`). Yellow foliage triggered false `warning` detections in real footage without road signs. Speed limit number reading (`_extract_speed_limit`) is **not implemented**.
- **Tesseract backend:** Requires installing the OS `tesseract-ocr` binary separately.

---

## Project Structure

```text
Traffic-AI-Platform/
├── backend/
│   ├── modules/
│   │   ├── vehicle_analytics/   # YOLOv8 detector, BoT-SORT counter, speed estimator
│   │   ├── anpr/                # Multi-color/edge plate finder + EasyOCR/PaddleOCR/Tesseract
│   │   └── traffic_signs/       # HSV color + contour shape sign detector
│   ├── api/                     # FastAPI scaffolding (unfinished / out of scope)
│   ├── core/, models/, services/, utils/
├── frontend/
│   └── streamlit_app/
│       ├── Home.py              # Styled portfolio dashboard with live workspace status
│       └── pages/               # 1_Vehicle_Analytics, 2_ANPR, 3_Traffic_Signs, 4–6 placeholders
├── ml_models/                   # Drop .pt weights here (yolov8n.pt; gitignored)
├── docs/demo/                   # Demo GIF & screenshots
├── tests/                       # Unit & initialization tests (pytest)
├── configs/                     # Example YAML configs
├── requirements.txt             # Pinned Python 3.10/3.11 dependencies
└── .gitignore
```

---

## Quick Start

### Prerequisites
- **Python 3.10 or 3.11**
- **`ffmpeg`** and **`ffprobe`** on `PATH` (for H.264 browser playback and VFR metadata probing)
- *(Optional)* `tesseract-ocr` system package if selecting the Tesseract backend

### 1. Setup Environment
```bash
git clone https://github.com/Digam-hue/Traffic-AI-Platform.git
cd Traffic-AI-Platform

python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> **Tip (CPU-only machines):** Default PyPI `torch==2.0.1` includes CUDA 11.7 runtime wheels. For a much smaller install on CPU-only machines, install CPU wheels first from `https://download.pytorch.org/whl/cpu`.

### 2. Add Model Weights
Place `yolov8n.pt` (or custom `.pt` weights such as `best.pt` / `yolov8s.pt`) inside `ml_models/`. Model weights are gitignored via `*.pt`. EasyOCR downloads its English recognition model automatically on first run.

### 3. Run the Dashboard
```bash
cd frontend/streamlit_app
streamlit run Home.py
```
Open `http://localhost:8501` in your browser.

### 4. Run Tests
```bash
pytest tests/ -v
```

Latest verified test output:
```text
tests/test_anpr.py::test_plate_detection SKIPPED (OCR backend required)
tests/test_anpr.py::test_plate_validation PASSED
tests/test_vehicle_detection.py::test_detector_initialization PASSED
tests/test_vehicle_detection.py::test_detection_on_empty_frame PASSED
tests/test_vehicle_detection.py::test_detection_accuracy SKIPPED (Requires test video)
3 passed, 2 skipped, 4 warnings in 6.25s
```

---

## License Notice

This repository currently has **no `LICENSE` file**. It depends on **Ultralytics YOLOv8 (`ultralytics==8.0.200`)**, which is distributed under **AGPL-3.0** by default (including its pretrained COCO weights).

Key dependency licenses:
- `ultralytics==8.0.200`: **AGPL-3.0**
- `torch==2.0.1` / `torchvision==0.15.2`: BSD-3 / BSD
- `lapx==0.13.1`, `opencv-python==4.6.0.66`, `fastapi==0.104.1`, `sqlalchemy==2.0.23`: MIT
- `easyocr==1.7.0`, `paddleocr==2.7.3`, `pytesseract==0.3.10`, `streamlit==1.28.1`, `opencv-python-headless==4.11.0.86`: Apache 2.0
- `Pillow==9.5.0`: HPND

If deploying commercially or redistributing with Ultralytics YOLOv8, ensure compliance with AGPL-3.0 (or use an alternative license/detector).
