
async function getWaterQuality() {

    const connectionStatus =
        document.getElementById("connectionStatus");

    const statusDot =
        document.getElementById("statusDot");

    const waterStatus =
        document.getElementById("waterStatus");

    const alertBox =
        document.getElementById("alertBox");

    try {
        const response = await fetch("/api/water-quality");

        if (!response.ok) {
            throw new Error("API request failed");
        }

        const data = await response.json();

        const ph = Number(data.pH);
        const turbidity = Number(data.turbidity);
        const temperature = Number(data.temperature);

        // Display readings
        document.getElementById("phValue").textContent = ph;

        document.getElementById("turbidityValue").textContent =
            turbidity + " NTU";

        document.getElementById("temperatureValue").textContent =
            temperature + " °C";

        // Display time
        document.getElementById("lastUpdated").textContent =
            new Date(data.timestamp).toLocaleTimeString();

        // Connection status
        connectionStatus.textContent = "Connected";
        statusDot.style.background = "#16a36a";

        // Check demo thresholds
        let alerts = [];

        if (ph < 6.5 || ph > 8.5) {
            alerts.push("pH level is outside the configured demo range.");
        }

        if (turbidity > 5) {
            alerts.push("Turbidity is above the configured demo threshold.");
        }

        if (temperature > 35) {
            alerts.push("Temperature is above the configured demo threshold.");
        }

        // Display alerts
        if (alerts.length > 0) {
            waterStatus.textContent =
                "Warning: Unusual readings detected";

            waterStatus.className = "status-message warning";

            alertBox.innerHTML = "";

            alerts.forEach(function(message) {
                const item = document.createElement("div");
                item.className = "alert-item";
                item.textContent = "⚠ " + message;
                alertBox.appendChild(item);
            });

        } else {
            waterStatus.textContent =
                "No configured threshold alerts detected";

            waterStatus.className = "status-message";

            alertBox.innerHTML =
                '<div class="no-alert">✓ No demo threshold alerts detected.</div>';
        }

        // Load saved database history
        await loadReadingHistory();

    } catch (error) {
        connectionStatus.textContent = "Disconnected";
        statusDot.style.background = "#e74c3c";

        waterStatus.textContent =
            "Unable to connect to backend";

        waterStatus.className = "status-message warning";

        alertBox.textContent =
            "Please check whether the backend server is running.";

        console.error("Error:", error);
    }
}


// Load water reading history
async function loadReadingHistory() {

    const tableBody =
        document.getElementById("historyTableBody");

    const historyStatus =
        document.getElementById("historyStatus");

    try {
        const response = await fetch("/api/history");

        if (!response.ok) {
            throw new Error("History API request failed");
        }

        const data = await response.json();

        if (data.status !== "success") {
            throw new Error("Unable to retrieve history");
        }

        tableBody.innerHTML = "";

        if (data.readings.length === 0) {
            tableBody.innerHTML =
                '<tr><td colspan="5">No readings available.</td></tr>';

            historyStatus.textContent = "No saved records yet.";
            return;
        }

        data.readings.forEach(function(reading) {

            const row = document.createElement("tr");

            const recordedTime =
                new Date(reading.recorded_at).toLocaleString();

            row.innerHTML = `
                <td>${reading.id}</td>
                <td>${reading.ph}</td>
                <td>${reading.turbidity} NTU</td>
                <td>${reading.temperature} °C</td>
                <td>${recordedTime}</td>
            `;

            tableBody.appendChild(row);
        });

        historyStatus.textContent =
            "Total saved readings: " + data.total_records;

    } catch (error) {
        historyStatus.textContent =
            "Unable to load reading history.";

        console.error("History error:", error);
    }
}


// First reading
getWaterQuality();

// Refresh every 3 seconds
setInterval(getWaterQuality, 3000);
