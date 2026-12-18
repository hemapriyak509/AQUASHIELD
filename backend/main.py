
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from datetime import datetime
import random

from backend.database import get_connection

app = FastAPI(
    title="AQUASHIELD",
    description="Automated Water Quality Protection System",
    version="1.0.0"
)

# Frontend folder location
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Connect CSS and JavaScript files
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)

# Display dashboard
@app.get("/")
def dashboard():
    return FileResponse(FRONTEND_DIR / "index.html")


# Save readings into MySQL
def save_reading(ph, turbidity, temperature, timestamp):

    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        query = """
        INSERT INTO water_readings
        (ph, turbidity, temperature, recorded_at, data_source)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            ph,
            turbidity,
            temperature,
            timestamp,
            "Simulated sensor data"
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return True

    except Exception as error:
        print("Database save error:", error)

        connection.close()
        return False


# Water quality API
@app.get("/api/water-quality")
def water_quality():

    ph = round(random.uniform(6.0, 9.0), 2)
    turbidity = round(random.uniform(0.5, 8.0), 2)
    temperature = round(random.uniform(20.0, 35.0), 2)

    timestamp = datetime.now()

    saved = save_reading(
        ph,
        turbidity,
        temperature,
        timestamp
    )

    return {
        "pH": ph,
        "turbidity": turbidity,
        "temperature": temperature,
        "timestamp": timestamp.isoformat(),
        "source": "Simulated sensor data",
        "database_saved": saved
    }


# View previous water quality readings
@app.get("/api/history")
def reading_history():

    connection = get_connection()

    if connection is None:
        return {
            "status": "error",
            "message": "Database connection failed"
        }

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT id, ph, turbidity, temperature,
               recorded_at, data_source
        FROM water_readings
        ORDER BY recorded_at DESC
        LIMIT 50
        """

        cursor.execute(query)
        records = cursor.fetchall()

        cursor.close()
        connection.close()

        return {
            "status": "success",
            "total_records": len(records),
            "readings": records
        }

    except Exception as error:
        print("History error:", error)
        connection.close()

        return {
            "status": "error",
            "message": "Could not retrieve reading history"
        }
