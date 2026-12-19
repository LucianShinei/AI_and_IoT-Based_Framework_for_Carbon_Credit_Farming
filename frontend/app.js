
const API_URL = window.location.origin; // Same-origin when served by FastAPI
const predictButton = document.getElementById("predictButton");
const locationButton = document.getElementById("locationButton");
const farmIdInput = document.getElementById("farmId");
const locationStatus = document.getElementById("locationStatus");

const areaInput = document.getElementById("areaValue");
const areaUnitInput = document.getElementById("areaUnit");
const bulkDensityInput = document.getElementById("bulkDensity");
const uncertaintyInput = document.getElementById("uncertaintyPercent");

const loading = document.getElementById("loading");
const error = document.getElementById("error");
const result = document.getElementById("result");

const farmName = document.getElementById("farmName");
const socValue = document.getElementById("socValue");
const resultLatitude = document.getElementById("resultLatitude");
const resultLongitude = document.getElementById("resultLongitude");

const bulkDensityOutput = document.getElementById("bulkDensityOutput");
const baselineStockOutput = document.getElementById("baselineStock");
const laterStockOutput = document.getElementById("laterStock");
const deltaSOCOutput = document.getElementById("deltaSOC");
const fieldCarbonOutput = document.getElementById("fieldCarbon");
const grossRemovalOutput = document.getElementById("grossRemoval");
const netCreditsOutput = document.getElementById("netCredits");
const creditStatus = document.getElementById("creditStatus");
const assumptionsSummary = document.getElementById("assumptionsSummary");

// Hardcoded demonstration assumptions.
// Confirm the model's SOC concentration unit before using these calculations.
const BASELINE_SOC_CONCENTRATION = 18; // g C/kg
const SOIL_DEPTH_CM = 30;              // cm
const COARSE_FRAGMENT_FRACTION = 0;    // 0 = 0%

let coordinates = null;

locationButton.addEventListener("click", () => {
    hideError();

    if (!navigator.geolocation) {
        showError("Geolocation is not supported by this browser.");
        return;
    }

    locationStatus.textContent = "Getting your location…";
    locationButton.disabled = true;

    navigator.geolocation.getCurrentPosition(
        (position) => {
            coordinates = {
                latitude: position.coords.latitude,
                longitude: position.coords.longitude
            };

            locationStatus.textContent =
                `Location detected: ${coordinates.latitude.toFixed(6)}, ${coordinates.longitude.toFixed(6)}`;

            predictButton.disabled = false;
            locationButton.disabled = false;
        },
        (err) => {
            locationStatus.textContent = "";
            showError("Could not get your location: " + err.message);
            locationButton.disabled = false;
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
});

predictButton.addEventListener("click", async () => {
    hideError();

    const farmId = farmIdInput.value.trim();
    const area = Number(areaInput.value);
    const bulkDensity = Number(bulkDensityInput.value);
    const uncertaintyPercent = Number(uncertaintyInput.value);

    if (!farmId) {
        return showError("Please enter a farm ID.");
    }

    if (!coordinates) {
        return showError("Please get your location first.");
    }

    if (areaInput.value === "" || !Number.isFinite(area) || area <= 0) {
        return showError("Enter a valid farm area greater than zero.");
    }

    if (
        bulkDensityInput.value === "" ||
        !Number.isFinite(bulkDensity) ||
        bulkDensity <= 0 ||
        bulkDensity > 2.65
    ) {
        return showError("Enter a valid bulk density greater than zero and no more than 2.65 g/cm³.");
    }

    if (
        uncertaintyInput.value === "" ||
        !Number.isFinite(uncertaintyPercent) ||
        uncertaintyPercent < 0 ||
        uncertaintyPercent > 100
    ) {
        return showError("Uncertainty must be between 0 and 100 percent.");
    }

    loading.classList.remove("hidden");
    result.classList.add("hidden");
    predictButton.disabled = true;

    try {
        // Keep the existing API call and payload unchanged.
        const response = await fetch(`${API_URL}/predict-soc/${encodeURIComponent(farmId)}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify({
                latitude: coordinates.latitude,
                longitude: coordinates.longitude
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "SOC prediction failed.");
        }

        const socConcentration = Number(data.soc_prediction);

        if (!Number.isFinite(socConcentration) || socConcentration < 0) {
            throw new Error("The API returned an invalid SOC prediction.");
        }

        // Convert farm area to hectares.
        const areaHa =
            areaUnitInput.value === "acres"
                ? area * 0.40468564224
                : area;

        // SOC stock equation:
        // Stock (t C/ha) = C_SOC (g/kg) * BD (g/cm³) * depth (cm)
        //                  * (1 - coarse-fragment fraction) * 0.1
        const baselineStock =
            BASELINE_SOC_CONCENTRATION *
            bulkDensity *
            SOIL_DEPTH_CM *
            (1 - COARSE_FRAGMENT_FRACTION) *
            0.1;

        const laterStock =
            socConcentration *
            bulkDensity *
            SOIL_DEPTH_CM *
            (1 - COARSE_FRAGMENT_FRACTION) *
            0.1;

        // Change in stock, t C/ha.
        const deltaSOC = laterStock - baselineStock;

        // Field carbon change, t C.
        const fieldCarbon = areaHa * deltaSOC;

        // Convert carbon to CO₂ using molecular-weight ratio 44/12.
        const grossRemoval = fieldCarbon * (44 / 12);

        // Apply uncertainty as a fractional deduction.
        const uncertaintyFraction = uncertaintyPercent / 100;
        const adjustedEstimate =
            grossRemoval * (1 - uncertaintyFraction);

        // Displayed estimate cannot be negative.
        const netCredits = Math.max(0, adjustedEstimate);

        farmName.textContent = data.farm_name || "Farm";
        socValue.textContent = `${socConcentration.toFixed(2)} g C/kg*`;

        resultLatitude.textContent = Number(data.latitude).toFixed(6);
        resultLongitude.textContent = Number(data.longitude).toFixed(6);

        bulkDensityOutput.textContent = bulkDensity.toFixed(3);
        baselineStockOutput.textContent = `${baselineStock.toFixed(4)} t C/ha`;
        laterStockOutput.textContent = `${laterStock.toFixed(4)} t C/ha`;
        deltaSOCOutput.textContent = `${deltaSOC.toFixed(4)} t C/ha`;
        fieldCarbonOutput.textContent = `${fieldCarbon.toFixed(4)} t C`;
        grossRemovalOutput.textContent = `${grossRemoval.toFixed(4)} t CO₂e`;
        netCreditsOutput.textContent = `${netCredits.toFixed(4)} t CO₂e`;

        assumptionsSummary.textContent =
            `Baseline concentration: ${BASELINE_SOC_CONCENTRATION} g C/kg; ` +
            `soil depth: ${SOIL_DEPTH_CM} cm; ` +
            `coarse-fragment fraction: ${COARSE_FRAGMENT_FRACTION}; ` +
            `bulk density: ${bulkDensity} g/cm³; ` +
            `uncertainty deduction: ${uncertaintyPercent}%; ` +
            `area used: ${areaHa.toFixed(4)} ha.`;

        if (deltaSOC < 0) {
            creditStatus.textContent =
                "The calculated SOC stock change is negative, indicating a modeled stock decrease under the stated assumptions. The displayed positive removal estimate is zero; this is not evidence that carbon losses can be ignored.";
        } else if (grossRemoval < 0) {
            creditStatus.textContent =
                "The calculated gross estimate is negative, so the displayed removal estimate is zero. The modeled stock decrease must not be treated as a removal.";
        } else {
            creditStatus.textContent =
                `Preliminary uncertainty-adjusted estimate using a ${uncertaintyPercent}% deduction. Not a verified or issued carbon credit. *The model output is assumed to be g C/kg; confirm the trained target's unit before interpreting this result.`;
        }

        result.classList.remove("hidden");
    } catch (err) {
        showError(err.message || "An unexpected error occurred.");
    } finally {
        loading.classList.add("hidden");
        predictButton.disabled = false;
    }
});

function showError(message) {
    error.textContent = message;
    error.classList.remove("hidden");
}

function hideError() {
    error.textContent = "";
    error.classList.add("hidden");
}
