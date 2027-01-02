
let phChart = null;
let turbidityChart = null;
let temperatureChart = null;
// AQUASHIELD Dark Theme Chart Settings
Chart.defaults.color = "#b8d8c3";
Chart.defaults.borderColor = "rgba(145, 190, 160, 0.15)";
Chart.defaults.font.family = "Segoe UI";
let phLabels = [];
let phValues = [];

let turbidityLabels = [];
let turbidityValues = [];

let temperatureLabels = [];
let temperatureValues = [];

// 1. Initialize pH Chart
function initializePHChart() {
    const ctx = document.getElementById("phChart");

    phChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: phLabels,
            datasets: [{
                label: "pH Level",
                data: phValues,
                borderWidth: 2,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    min: 0,
                    max: 14
                }
            }
        }
    });
}

// 2. Initialize Turbidity Chart
function initializeTurbidityChart() {
    const ctx = document.getElementById("turbidityChart");

    turbidityChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: turbidityLabels,
            datasets: [{
                label: "Turbidity (NTU)",
                data: turbidityValues,
                borderWidth: 2,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 3. Initialize Temperature Chart
function initializeTemperatureChart() {
    const ctx = document.getElementById("temperatureChart");

    temperatureChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: temperatureLabels,
            datasets: [{
                label: "Temperature (°C)",
                data: temperatureValues,
                borderWidth: 2,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// 4. Update All Graphs
function updateGraphs(ph, turbidity, temperature, timestamp) {
    const time = new Date(timestamp).toLocaleTimeString();

    phLabels.push(time);
    phValues.push(ph);

    turbidityLabels.push(time);
    turbidityValues.push(turbidity);

    temperatureLabels.push(time);
    temperatureValues.push(temperature);

    if (phLabels.length > 20) {
        phLabels.shift();
        phValues.shift();

        turbidityLabels.shift();
        turbidityValues.shift();

        temperatureLabels.shift();
        temperatureValues.shift();
    }

    phChart.update();
    turbidityChart.update();
    temperatureChart.update();
}

// 5. Get Live Water Quality Data
async function getWaterQuality() {
    try {
        const response = await fetch("/api/water-quality");

        if (!response.ok) {
            throw new Error("API request failed");
        }

        const data = await response.json();

        const ph = data.pH;
        const turbidity = data.turbidity;
        const temperature = data.temperature;

        document.getElementById("phValue").textContent = ph;

        document.getElementById("turbidityValue").textContent =
            turbidity;

        document.getElementById("temperatureValue").textContent =
            temperature + " °C";

        document.getElementById("lastUpdated").textContent =
            new Date(data.timestamp).toLocaleTimeString();

        document.getElementById("connectionStatus").textContent =
            "Connected";

        updateGraphs(ph, turbidity, temperature, data.timestamp);

        const waterStatus = document.getElementById("waterStatus");
        const alertBox = document.getElementById("alertBox");

if (data.ai_detection) {

    const ai = data.ai_detection;

    waterStatus.textContent =
        ai.status + " | Severity: " + ai.severity;

    waterStatus.className = "status-message";

    if (ai.status === "NORMAL") {
        waterStatus.classList.add("safe");
    } else if (ai.status === "WARNING") {
        waterStatus.classList.add("warning");
    } else {
        waterStatus.classList.add("critical");
    }

    const allAlerts = [
        ...(ai.alerts || []),
        ...(ai.critical_alerts || [])
    ];

    alertBox.innerHTML = "";

    allAlerts.forEach(alert => {
        const p = document.createElement("p");
        p.textContent = alert;
        alertBox.appendChild(p);
    });
}


    } catch (error) {
        console.error("Water Quality Error:", error);

        document.getElementById("connectionStatus").textContent =
            "Disconnected";
    }
}

// 6. Load Water Reading History
async function loadReadingHistory() {
    try {
        const response = await fetch("/api/history");

        if (!response.ok) {
            throw new Error("History API failed");
        }

        const result = await response.json();

        // API returns readings inside result.readings
        const data = result.readings;

        const tableBody =
            document.getElementById("historyTableBody");

        const historyStatus =
            document.getElementById("historyStatus");

        tableBody.innerHTML = "";

        if (!data || data.length === 0) {
            tableBody.innerHTML =
                '<tr><td colspan="5">No readings available.</td></tr>';

            historyStatus.textContent =
                "No reading history found.";

            return;
        }

        data.forEach(reading => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${reading.id}</td>
                <td>${reading.ph}</td>
                <td>${reading.turbidity}</td>
                <td>${reading.temperature} °C</td>
                <td>${new Date(reading.recorded_at).toLocaleString()}</td>
            `;

            tableBody.appendChild(row);
        });

        historyStatus.textContent =
            `Total readings: ${result.total_records}`;

    } catch (error) {
        console.error("History Error:", error);

        document.getElementById("historyStatus").textContent =
            "Unable to load reading history.";
    }
}

// Load AI Alert History
async function loadAIAlertHistory() {
    try {
        const response = await fetch("/api/ai-alert-history");

        if (!response.ok) {
            throw new Error("AI Alert History API failed");
        }

        const result = await response.json();

        const tableBody =
            document.getElementById("aiHistoryTableBody");

        const historyStatus =
            document.getElementById("aiHistoryStatus");

        tableBody.innerHTML = "";

        const alerts = result.alerts || [];

        if (alerts.length === 0) {
            tableBody.innerHTML =
                '<tr><td colspan="4">No AI alerts available.</td></tr>';

            historyStatus.textContent = "No abnormal readings detected.";

            return;
        }

        alerts.forEach(alert => {
            const row = document.createElement("tr");

            const idCell = document.createElement("td");
            idCell.textContent = alert.id;

            const messageCell = document.createElement("td");
            messageCell.textContent = alert.alert_message;

            const severityCell = document.createElement("td");
severityCell.textContent = alert.severity;

const severity = alert.severity.toLowerCase();

severityCell.classList.add("severity-" + severity);
            const dateCell = document.createElement("td");
            dateCell.textContent =
                new Date(alert.recorded_at).toLocaleString();
 
            row.append(
                idCell,
                messageCell,
                severityCell,
                dateCell
            );

            tableBody.appendChild(row);
        });

        historyStatus.textContent =
            "Total AI alerts: " + result.total_alerts;

    } catch (error) {
        console.error("AI Alert History Error:", error);

        document.getElementById("aiHistoryStatus").textContent =
            "Unable to load AI alert history.";
    }
}

// 7. Initialize Dashboard
initializePHChart();
initializeTurbidityChart();
initializeTemperatureChart();

// 8. Load Data
getWaterQuality();
loadReadingHistory();
loadAIAlertHistory();
// 9. Automatic Live Updates
setInterval(getWaterQuality, 3000);

// 10. Automatic History Updates
setInterval(loadReadingHistory, 15000);
// 11. Automatic AI Alert History Updates
setInterval(loadAIAlertHistory, 15000);

// Register AQUASHIELD Service Worker
if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
        navigator.serviceWorker
            .register("/static/service-worker.js")
            .then((registration) => {
                console.log(
                    "AQUASHIELD App Ready:",
                    registration.scope
                );
            })
            .catch((error) => {
                console.error("Service Worker Error:", error);
            });
    });
}
