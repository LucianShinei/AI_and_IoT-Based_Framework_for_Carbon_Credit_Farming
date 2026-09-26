# Capstone Pipeline

A Soil Organic Carbon (SOC) prediction system using Google Earth Engine, a trained stacking ML model, Supabase, FastAPI, and a simple frontend.

## Current Pipeline

Farm → Supabase → Coordinates → Google Earth Engine → Feature Engineering → SOC Model → Supabase → Frontend

## Project Structure

```text
capstone-pipeline/
├── .env
├── .gitignore
├── SOC_HYBRID_DATASET - SOC_HYBRID_DATASET.csv
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
└── backend/
    ├── __init__.py
    ├── app.py
    ├── gee_features.py
    ├── model_features.py
    ├── predictor.py
    ├── requirements.txt
    ├── test_gee.py
    ├── test_prediction.py
    └── model/
        └── soc_stacking_model.joblib
```

## Setup

### 1. Clone the repository

```bash
git clone <REPOSITORY_URL>
cd capstone-pipeline
```

### 2. Create and activate virtual environment

**Windows**

```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

## Environment Variables

Create `.env` in the project root:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
GEE_PROJECT_ID=your_gee_project_id
```

Do not commit `.env` or service-role credentials.

## Google Earth Engine

Authenticate locally:

```bash
earthengine authenticate
```

Set the Earth Engine project:

```bash
earthengine set_project <YOUR_GEE_PROJECT_ID>
```

### Test Google Earth Engine

From the project root:

```bash
cd backend
python test_gee.py
```

The test should return the 13 raw environmental features.

### Test the ML Pipeline

From the `backend` directory:

```bash
python test_prediction.py
```

This runs:

GEE → Feature Engineering → SOC Model


## Start the Backend

From the project root:

```bash
uvicorn backend.app:app --reload
```

Backend: `http://127.0.0.1:8000`

API documentation: `http://127.0.0.1:8000/docs`

### Test SOC Prediction API

Use the existing farm ID:

2f328a3a-2003-43e8-a20a-b33c14b92811


Endpoint:

POST /predict-soc/{farm_id}


Example:

```bash
curl -X POST "http://127.0.0.1:8000/predict-soc/2f328a3a-2003-43e8-a20a-b33c14b92811"
```

The API runs:

Supabase Farm
→ Coordinates
→ Google Earth Engine
→ Feature Engineering
→ SOC Model
→ model_predictions


## Start the Frontend

Open another terminal:

```bash
cd frontend
python -m http.server 5500
```

Open: `http://127.0.0.1:5500`

Enter the farm ID and click **Predict SOC**.

## Current Status

- [x] Google Earth Engine integration
- [x] Live environmental feature extraction
- [x] 22-feature model preprocessing
- [x] Existing stacking model integration
- [x] Supabase farm integration
- [x] SOC prediction API
- [x] Prediction storage in Supabase
- [x] Basic frontend
- [ ] Carbon estimation (not implemented yet)