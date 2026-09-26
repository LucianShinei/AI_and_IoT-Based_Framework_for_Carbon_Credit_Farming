import ee


def initialize_gee():
    """
    Initialize Google Earth Engine.

    Authentication will be configured separately for the backend.
    """
    project_id = "project-7cd0b04b-ee8a-4193-a72"

    ee.Initialize(project=project_id)


def get_earth_engine_features(latitude: float, longitude: float):
    """
    Fetch the 13 raw environmental features required by the SOC model.
    """

    point = ee.Geometry.Point([longitude, latitude])
    region = point.buffer(125)

    # =========================================================
    # 1. SENTINEL-2
    # =========================================================

    def mask_s2(image):
        scl = image.select("SCL")

        mask = (
            scl.neq(3)
            .And(scl.neq(8))
            .And(scl.neq(9))
        )

        return image.updateMask(mask)

    s2 = (
        ee.ImageCollection("COPERNICUS/S2_SR")
        .filterBounds(region)
        .filterDate("2022-01-01", "2022-12-31")
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40))
        .map(mask_s2)
        .select(["B4", "B8", "B11"])
    )

    ndvi_col = s2.map(
        lambda image:
            image
            .normalizedDifference(["B8", "B4"])
            .rename("NDVI")
    )

    ndmi_col = s2.map(
        lambda image:
            image
            .normalizedDifference(["B8", "B11"])
            .rename("NDMI")
    )

    ndvi_mean = ndvi_col.mean().rename("NDVI_mean")

    ndvi_std = (
        ndvi_col
        .reduce(ee.Reducer.stdDev())
        .rename("NDVI_std")
    )

    ndmi_mean = ndmi_col.mean().rename("NDMI_mean")

    # =========================================================
    # 2. THREE-YEAR NDVI
    # =========================================================

    ndvi_3yr = (
        ee.ImageCollection("COPERNICUS/S2_SR")
        .filterBounds(region)
        .filterDate("2020-01-01", "2022-12-31")
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40))
        .map(mask_s2)
        .select(["B4", "B8"])
        .map(
            lambda image:
                image
                .normalizedDifference(["B8", "B4"])
                .rename("NDVI")
        )
    )

    ndvi_mean_3yr = (
        ndvi_3yr
        .mean()
        .rename("NDVI_mean_3yr")
    )

    # =========================================================
    # 3. TERRAIN
    # =========================================================

    elevation = (
        ee.Image("USGS/SRTMGL1_003")
        .rename("elevation")
    )

    slope = (
        ee.Terrain.slope(elevation)
        .rename("slope")
    )

    # =========================================================
    # 4. SOILGRIDS
    # =========================================================

    clay = (
        ee.Image("projects/soilgrids-isric/clay_mean")
        .select("clay_0-5cm_mean")
        .divide(10)
        .rename("Clay")
    )

    sand = (
        ee.Image("projects/soilgrids-isric/sand_mean")
        .select("sand_0-5cm_mean")
        .divide(10)
        .rename("Sand")
    )

    bulk = (
        ee.Image("projects/soilgrids-isric/bdod_mean")
        .select("bdod_0-5cm_mean")
        .divide(100)
        .rename("BulkDensity")
    )

    # =========================================================
    # 5. CLIMATE
    # =========================================================

    climate = ee.Image("WORLDCLIM/V1/BIO")

    rainfall = (
        climate
        .select("bio12")
        .rename("Rainfall")
    )

    temperature = (
        climate
        .select("bio01")
        .divide(10)
        .rename("Temperature")
    )

    # =========================================================
    # 6. LULC
    # =========================================================

    lulc = (
        ee.ImageCollection("ESA/WorldCover/v100")
        .first()
        .select("Map")
        .rename("LULC")
    )

    # =========================================================
    # 7. WATER
    # =========================================================

    water = (
        ee.Image("JRC/GSW1_4/GlobalSurfaceWater")
        .select("occurrence")
        .unmask(0)
        .rename("Water")
    )

    # =========================================================
    # 8. CONTINUOUS FEATURES
    # =========================================================

    continuous_stack = ee.Image.cat([
        ndvi_mean,
        ndvi_std,
        ndmi_mean,
        ndvi_mean_3yr,
        elevation,
        slope,
        clay,
        sand,
        bulk,
        rainfall,
        temperature,
        water,
    ])

    raw = continuous_stack.reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=region,
        scale=250,
        bestEffort=True,
        maxPixels=1e8,
    ).getInfo()

    # =========================================================
    # 9. LULC
    # =========================================================

    lulc_result = lulc.reduceRegion(
        reducer=ee.Reducer.mode(),
        geometry=region,
        scale=10,
        bestEffort=True,
        maxPixels=1e8,
    ).getInfo()

    raw["LULC"] = lulc_result.get("LULC")

    return raw