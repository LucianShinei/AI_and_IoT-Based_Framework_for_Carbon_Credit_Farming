from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from supabase import create_client
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os

from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .gee_features import initialize_gee, get_earth_engine_features
from .predictor import predict_soc

load_dotenv()

app = FastAPI(title="SOC Prediction API")
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)

initialize_gee()


class LocationData(BaseModel):
    latitude: float
    longitude: float


from fastapi.responses import FileResponse
@app.get("/")
def root():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.post("/predict-soc/{farm_id}")
def predict_soc_for_farm(
    farm_id: str,
    location: LocationData
):

    # 1. Get farm
    response = (
        supabase
        .table("farms")
        .select("*")
        .eq("id", farm_id)
        .single()
        .execute()
    )

    farm = response.data

    if not farm:
        raise HTTPException(
            status_code=404,
            detail="Farm not found"
        )

    # 2. Use coordinates received from phone GPS
    latitude = location.latitude
    longitude = location.longitude

    # 3. Update farm coordinates in Supabase
    supabase \
        .table("farms") \
        .update({
            "latitude": latitude,
            "longitude": longitude
        }) \
        .eq("id", farm_id) \
        .execute()

    # 4. Get GEE features at phone location
    features = get_earth_engine_features(
        latitude,
        longitude
    )

    # 5. Predict SOC
    soc_prediction = predict_soc(features)

    # 6. Save prediction
    prediction_response = (
        supabase
        .table("model_predictions")
        .insert({
            "farm_id": farm_id,
            "model_version": "soc_stacking_v1",
            "feature_version": "gee_features_v1",
            "prediction": soc_prediction
        })
        .execute()
    )

    prediction = prediction_response.data[0]

    return {
        "farm_id": farm_id,
        "farm_name": farm["farm_name"],
        "latitude": latitude,
        "longitude": longitude,
        "soc_prediction": soc_prediction,
        "prediction_id": prediction["id"]
    }



app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="frontend"
)