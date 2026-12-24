# API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
```bash
curl -X POST /api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"pass"}'
```

## Endpoints

### Vehicle Analytics

**Process Video**
```
POST /vehicle-analytics/process
Content-Type: multipart/form-data

Parameters:
- file: video file
- confidence: 0.3 (optional)
- enable_tracking: true (optional)
```

**Get Task Status**
```
GET /vehicle-analytics/status/{task_id}

Response:
{
  "task_id": "uuid",
  "status": "completed",
  "progress": 1.0,
  "result": {...}
}
```

### ANPR

**Detect Plates**
```
POST /anpr/detect
Content-Type: multipart/form-data

Parameters:
- file: image file
- ocr_backend: easyocr
- confidence: 0.5
```

See full API documentation at `/docs` when server is running.
