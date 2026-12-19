import pandas as pd
import numpy as np
from pathlib import Path

TRAINING_DATA_PATH = Path(__file__).resolve().parent.parent / "SOC_HYBRID_DATASET - SOC_HYBRID_DATASET.csv"


FEATURE_ORDER = [
    "system_index",
    "BulkDensity",
    "Clay",
    "LULC",
    "NDMI_mean",
    "NDVI_mean",
    "NDVI_mean_3yr",
    "NDVI_std",
    "Rainfall",
    "Sand",
    "Temperature",
    "Water",
    "elevation",
    "slope",
    "Soil_Index",
    "Moisture_Index",
    "Veg_Climate",
    "Elev_Slope",
    "Clay_Sand_Ratio",
    "NDVI_norm",
    "Rainfall_bin",
    "Temp_bin",
]


def prepare_model_features(raw_features):

    df_live = pd.DataFrame([raw_features])

    numeric_columns = [
    "BulkDensity",
    "Clay",
    "Sand",
    "NDMI_mean",
    "NDVI_mean",
    "NDVI_mean_3yr",
    "NDVI_std",
    "Rainfall",
    "Temperature",
    "Water",
    "elevation",
    "slope",
    "LULC",
    ]

    for column in numeric_columns:
        df_live[column] = pd.to_numeric(
            df_live[column],
            errors="coerce"
        )

    # Same feature engineering as training
    df_live["Soil_Index"] = (
        df_live["Clay"] + df_live["Sand"]
    )

    df_live["Moisture_Index"] = (
        df_live["NDMI_mean"] * df_live["Rainfall"]
    )

    df_live["Veg_Climate"] = (
        df_live["NDVI_mean"] * df_live["Temperature"]
    )

    df_live["Elev_Slope"] = (
        df_live["elevation"] * df_live["slope"]
    )

    df_live["Clay_Sand_Ratio"] = (
        df_live["Clay"] /
        (df_live["Sand"] + 5)
    )

    df_live["NDVI_norm"] = (
        df_live["NDVI_mean"] /
        (df_live["NDVI_std"] + 0.1)
    )

    # Load original training data to reproduce qcut boundaries
    training_df = pd.read_csv(TRAINING_DATA_PATH)

    training_df.columns = training_df.columns.str.replace(
        "[^A-Za-z0-9_]",
        "_",
        regex=True,
    )

    rainfall_bins = pd.qcut(
        training_df["Rainfall"],
        5,
        retbins=True,
        duplicates="drop",
    )[1]

    temp_bins = pd.qcut(
        training_df["Temperature"],
        5,
        retbins=True,
        duplicates="drop",
    )[1]

    rainfall_value = df_live["Rainfall"].iloc[0]
    temp_value = df_live["Temperature"].iloc[0]

    rainfall_bin = np.searchsorted(
        rainfall_bins[1:-1],
        rainfall_value,
        side="right",
    )

    temp_bin = np.searchsorted(
        temp_bins[1:-1],
        temp_value,
        side="right",
    )

    df_live["Rainfall_bin"] = rainfall_bin
    df_live["Temp_bin"] = temp_bin

    # Required by the trained model
    df_live["system_index"] = 0

    # Exact order expected by the joblib model
    X_live = df_live[FEATURE_ORDER].copy()

    return X_live