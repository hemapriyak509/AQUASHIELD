<p align="center">
  <img src="assets/aquashield-logo.png"
       alt="AQUASHIELD Logo"
       width="250">
</p>
# 💧 AQUASHIELD
### AI-Based Water Quality Monitoring and Anomaly Detection System

<p align="center">
  **Automated Water Quality Protection System**
</p>

<p align="center">
  Python • FastAPI • MySQL • JavaScript • Chart.js
</p>

---

## 🌊 About the Project

AQUASHIELD is a web-based water quality monitoring system designed to monitor important water parameters and identify unusual readings.

The system monitors pH, turbidity, and temperature values, stores readings in a MySQL database, and uses rule-based anomaly detection to generate alerts when readings cross configured thresholds.

It provides a dashboard to view water-quality readings, graphs, alerts, and historical records.

## 🎯 Problem Statement

Water quality needs continuous monitoring to identify unusual changes. Manual monitoring can make it difficult to track readings and identify potential problems quickly.

AQUASHIELD aims to make water-quality monitoring and alert management easier through a centralized web application.

## ✨ Key Features

- 📊 Water quality dashboard
- 💧 pH monitoring
- 🌫️ Turbidity monitoring
- 🌡️ Temperature monitoring
- 🤖 Rule-based anomaly detection
- 🚨 Water quality warning and alert history
- 📈 Interactive graphs using Chart.js
- 🗄️ MySQL database integration
- 🔐 User registration and login
- 🔑 Forgot password with email OTP verification
- 📱 Progressive Web App (PWA) support
- 📋 Historical water reading records

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| MySQL | Database management |
| HTML | Web page structure |
| CSS | User interface design |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |
| Git & GitHub | Version control |

## 🏗️ Project Architecture

```text
AQUASHIELD
│
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── style.css
│   ├── script.js
│   ├── manifest.json
│   └── service-worker.js
│
├── backend/
│   ├── main.py
│   ├── database.py
│   └── test_db.py
│
├── ai/
│   └── anomaly_detection.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── LICENSE
└── README.md
```

## ⚙️ Water Quality Monitoring

The system monitors three important parameters:

| Parameter | Configured Normal Range |
|---|---|
| pH | 6.5 – 8.5 |
| Turbidity | Up to 5 NTU |
| Temperature | 20 – 35 °C |

The configured thresholds are used by the anomaly detection module to identify unusual readings.

*Note: These are project detection thresholds, not a complete drinking-water safety certification.*

## 🤖 Anomaly Detection

AQUASHIELD uses configured rules to identify unusual water-quality readings.

- Normal: Readings within configured thresholds.
- Warning: One or more readings cross configured thresholds.
- Severity levels: LOW, MEDIUM, HIGH and CRITICAL, as supported by the alert system.

Detected alerts are stored for historical monitoring.

## 🔐 Authentication and Security

- User registration and login.
- Password hashing.
- Session-based authentication.
- Email OTP password reset.
- OTP expiry and attempt limits.
- Environment variables for sensitive configuration.

## 🗄️ Database

AQUASHIELD uses MySQL to store application information.

Main database tables:

- `users`
- `water_readings`
- `ai_alert_history`

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/hemapriyak509/AQUASHIELD.git
```

### 2. Open the project folder

```bash
cd AQUASHIELD
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure your own MySQL and email SMTP credentials.

Never upload your `.env` file or passwords to GitHub.

### 7. Start the application

```bash
uvicorn backend.main:app --reload
```

### 8. Open the application

Dashboard:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## 🧪 Testing

The project includes a database connection test.

```bash
python -m backend.test_db
```

Use the API documentation to test available endpoints.

## 📌 Current Project Status

AQUASHIELD currently uses simulated water-quality readings for demonstration and development.

Real physical water sensors have not yet been integrated. The displayed readings should not be treated as laboratory-certified water-quality measurements.

## 🔮 Future Enhancements

- Integration with real-time IoT water sensors.
- Machine learning-based water-quality prediction.
- Multiple water-source monitoring.
- Downloadable PDF water-quality reports.
- Advanced analytics and notifications.
- Cloud deployment.

## 👩‍💻 Developer

**HEMAPRIYA K.**

B.Tech – Information Technology

GitHub: https://github.com/hemapriyak509

## 📄 License

This project is licensed under the MIT License.

---

<p align="center">
  💧 **AQUASHIELD – Smart Monitoring for Better Water Protection**
</p>