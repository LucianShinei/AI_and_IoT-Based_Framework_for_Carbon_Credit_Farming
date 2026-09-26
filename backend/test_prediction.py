from gee_features import (
    initialize_gee,
    get_earth_engine_features,
)

from predictor import predict_soc


initialize_gee()

# Same Test Farm coordinates
latitude = 12.9716
longitude = 77.5946

# GEE
features = get_earth_engine_features(
    latitude,
    longitude,
)

print("\nRaw GEE features:")
for key, value in features.items():
    print(f"{key:20} -> {value}")

# Model
soc = predict_soc(features)

print("\n==============================")
print(f"Predicted SOC: {soc:.6f}")
print("==============================")