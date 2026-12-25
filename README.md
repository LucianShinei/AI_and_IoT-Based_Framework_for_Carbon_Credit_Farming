# AI and IoT-Based Framework for Carbon Credit Farming

A research prototype for estimating soil organic carbon (SOC) from environmental data. The project combines an ESP32 soil-monitoring node, Google Earth Engine (GEE), a trained machine-learning model, Supabase, a FastAPI backend, and a browser frontend.

> **Important:** This is not a verified carbon-credit system. The frontend's carbon estimate relies on demonstration assumptions and a single model prediction. It is not evidence of measured sequestration or an issued credit. Confirm model units and validate the baseline, measurements, and accounting methodology before interpreting any estimate.

## What the project does

The repository contains two related data paths:

1. **SOC prediction:** The browser obtains the user's location and sends its coordinates and a farm ID to the FastAPI backend. The backend reads the farm from Supabase, updates its coordinates, retrieves environmental features from GEE, predicts SOC, and records the result in Supabase. The frontend then displays the prediction and calculates a preliminary carbon estimate using the entered area, bulk density, and uncertainty deduction.
2. **IoT sensor readings:** The ESP32 firmware reads soil temperature, air temperature, humidity, and soil moisture. It displays readings locally and posts them directly to the Supabase `sensor_readings` REST endpoint.

The SOC model uses 13 raw environmental features from satellite, soil, terrain, climate, land-cover, and surface-water datasets. Backend feature engineering prepares the 22 input features expected by the saved stacking model.

## Repository layout

```text
.
├── Arduino/
│   ├── arduinoproject1.ino
│   └── README.md
├── backend/
│   ├── app.py
│   ├── gee_features.py
│   ├── model_features.py
│   ├── predictor.py
│   ├── requirements.txt
│   ├── test_gee.py
│   ├── test_prediction.py
│   └── model/
│       └── soc_stacking_model.joblib
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── style.css
├── ML_Model_Training.ipynb
├── SOC_HYBRID_DATASET - SOC_HYBRID_DATASET.csv
└── .gitignore
```

## Requirements

- Python 3.10 or later
- A Google Earth Engine account and an accessible Google Cloud project
- A Supabase project with the tables and permissions described below
- For the sensor node: an ESP32 and the components listed in [Arduino/README.md](Arduino/README.md)

## Backend setup

Run these commands from the repository root.

### 1. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install Python dependencies

```bash
python -m pip install -r backend/requirements.txt
```

### 3. Configure local credentials

Create a `.env` file in the repository root. Do not commit this file or share its private values.

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_ROLE_KEY=your_server_side_service_role_key
GEE_PROJECT_ID=your_google_cloud_project_id
```

The `.gitignore` excludes `.env`. The backend needs a Supabase `farms` table with at least `id`, `farm_name`, `latitude`, and `longitude` fields, and a `model_predictions` table that accepts the fields inserted by `backend/app.py`. The Arduino firmware separately writes to `sensor_readings`. Configure Supabase policies and permissions for the intended clients and operations.

**Never put the Supabase service-role key in the frontend or Arduino firmware.** The backend uses it server-side; keep the API server private unless you have added suitable authentication and access controls.

### 4. Authenticate Google Earth Engine

Authenticate on the machine that runs the backend:

```bash
earthengine authenticate
earthengine set_project YOUR_GOOGLE_CLOUD_PROJECT_ID
```

Use the same project ID for `GEE_PROJECT_ID` in `.env`. The project must be enabled and authorized to use Earth Engine.

### 5. Start the application

From the repository root, with the virtual environment active and `.env` configured:

```bash
python -m uvicorn backend.app:app --reload
```

Open the application at <http://127.0.0.1:8000>. FastAPI serves the frontend and API from the same origin; do not open `frontend/index.html` directly or use a separate static server with the current `app.js` configuration. Browser geolocation requires permission and a secure context; `localhost` is supported for local development.

Interactive API documentation is available at <http://127.0.0.1:8000/docs>.

## Request an SOC prediction

The endpoint requires a farm ID in the URL and latitude/longitude in the JSON body:

```http
POST /predict-soc/{farm_id}
Content-Type: application/json

{"latitude": 12.9716, "longitude": 77.5946}
```

In Windows PowerShell, replace the example farm ID with one that exists in your Supabase `farms` table:

```powershell
$farmId = "YOUR_FARM_ID"
Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8000/predict-soc/$farmId" `
  -ContentType "application/json" `
  -Body '{"latitude":12.9716,"longitude":77.5946}'
```

The backend uses the submitted coordinates for GEE extraction and updates the farm's stored latitude and longitude. It saves the prediction in `model_predictions` and returns the farm name, coordinates, SOC prediction, and prediction ID.

## Frontend carbon estimate

On the application page:

1. Enter a farm ID that exists in Supabase.
2. Enter the farm area and choose acres or hectares.
3. Enter bulk density and an uncertainty deduction.
4. Select **Get My Location**, allow browser location access, then select **Predict SOC & Calculate Estimate**.

The frontend estimates the change from a fixed baseline SOC concentration of 18 g C/kg, a fixed soil depth of 30 cm, and a 0% coarse-fragment fraction. It converts the estimated carbon stock change to CO₂ using 44/12 and applies the entered uncertainty deduction. Bulk density, area, and uncertainty are user inputs.

These are demonstration calculations, not a validated carbon-accounting methodology. The trained model's SOC target unit must be confirmed before treating its output as g C/kg. The current calculation does not establish a measured baseline or account for project emissions or leakage.

## Arduino soil-monitoring node

The ESP32 sketch is in `Arduino/arduinoproject1.ino`. It uses a DS18B20 soil-temperature sensor, DHT22 temperature/humidity sensor, analog soil-moisture sensor, and SSD1306 OLED. It prints and displays readings, then attempts to post sensor records to Supabase every three seconds.

See [Arduino/README.md](Arduino/README.md) for wiring, Arduino IDE libraries, calibration, and the expected `sensor_readings` columns.

**Credential and transport warning:** The checked-in sketch currently contains hard-coded Wi-Fi and Supabase connection values. Replace them with non-sensitive placeholders before sharing changes; if a real Wi-Fi password was committed, change it. Never place a service-role key in device firmware. The sketch also disables TLS certificate verification, which is for development only and is not suitable for production deployment.

## Model training and data

`ML_Model_Training.ipynb` documents data exploration, preprocessing, feature engineering, model training, and evaluation using the `SOC_HYBRID_DATASET - SOC_HYBRID_DATASET.csv` dataset. The trained model used by the backend is `backend/model/soc_stacking_model.joblib`.

The notebook currently uses Google Colab paths such as `/content/...`. When running it outside Colab, update the dataset and model output paths. If you retrain the model, ensure its features and their order remain compatible with `backend/model_features.py`, and place the exported model at the path expected by `backend/predictor.py`.

## Tests and diagnostics

The scripts below make live Google Earth Engine requests; they are not offline unit tests. First activate the virtual environment, install dependencies, and complete GEE authentication. The test scripts read `GEE_PROJECT_ID` from the process environment rather than loading `.env` themselves.

**Windows PowerShell, from the repository root:**

```powershell
$env:GEE_PROJECT_ID = "YOUR_GOOGLE_CLOUD_PROJECT_ID"
Set-Location backend
python test_gee.py
python test_prediction.py
```

`test_gee.py` prints the extracted raw environmental features. `test_prediction.py` extracts features for its sample coordinates and passes them through the trained model.
