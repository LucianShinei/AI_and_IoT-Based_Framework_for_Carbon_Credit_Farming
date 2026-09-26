from gee_features import initialize_gee, get_earth_engine_features


initialize_gee()

features = get_earth_engine_features(
    12.9716,
    77.5946
)

for key, value in features.items():
    print(f"{key:20} -> {value}")