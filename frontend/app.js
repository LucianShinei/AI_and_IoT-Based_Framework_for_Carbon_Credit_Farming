const API_URL = "http://127.0.0.1:8000";

const predictButton = document.getElementById("predictButton");
const farmIdInput = document.getElementById("farmId");

const loading = document.getElementById("loading");
const error = document.getElementById("error");
const result = document.getElementById("result");

const farmName = document.getElementById("farmName");
const socValue = document.getElementById("socValue");


predictButton.addEventListener("click", async () => {

    const farmId = farmIdInput.value.trim();

    if (!farmId) {
        showError("Please enter a farm ID.");
        return;
    }

    loading.classList.remove("hidden");
    error.classList.add("hidden");
    result.classList.add("hidden");

    predictButton.disabled = true;

    try {

        const response = await fetch(
            `${API_URL}/predict-soc/${farmId}`,
            {
                method: "POST",
                headers: {
                    "Accept": "application/json"
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Prediction failed."
            );
        }

        farmName.textContent = data.farm_name;

        socValue.textContent =
            Number(data.soc_prediction).toFixed(2);

        result.classList.remove("hidden");

    } catch (err) {

        showError(err.message);

    } finally {

        loading.classList.add("hidden");
        predictButton.disabled = false;
    }
});


function showError(message) {

    error.textContent = message;
    error.classList.remove("hidden");
    result.classList.add("hidden");
}