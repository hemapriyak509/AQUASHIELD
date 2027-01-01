
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from pathlib import Path
from datetime import datetime
import random
import os
import hmac
import hashlib
import base64
import time
import re

from backend.database import (
    get_connection,
    create_users_table,
    register_user,
    verify_user
)

from ai.anomaly_detection import detect_anomaly


# ==========================================
# AQUASHIELD APPLICATION
# ==========================================

app = FastAPI(
    title="AQUASHIELD",
    description="Automated Water Quality Protection System",
    version="2.0.0"
)


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


# ==========================================
# AUTHENTICATION CONFIGURATION
# ==========================================

AUTH_SECRET = os.getenv("AUTH_SECRET")

if not AUTH_SECRET:
    raise RuntimeError(
        "AUTH_SECRET is missing in the root .env file"
    )


@app.on_event("startup")
def startup_event():

    if not create_users_table():
        raise RuntimeError("Users table creation failed")


# ==========================================
# REQUEST MODELS
# ==========================================

class RegisterRequest(BaseModel):

    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):

    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=1, max_length=128)


# ==========================================
# TOKEN GENERATION
# ==========================================

def create_token(user_id):

    expiry = int(time.time()) + (7 * 24 * 60 * 60)

    payload = f"{user_id}:{expiry}"

    signature = hmac.new(
        AUTH_SECRET.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    token_data = f"{payload}:{signature}"

    return base64.urlsafe_b64encode(
        token_data.encode("utf-8")
    ).decode("utf-8").rstrip("=")


def verify_token(token):

    try:

        padded_token = token + "=" * (-len(token) % 4)

        decoded = base64.urlsafe_b64decode(
            padded_token
        ).decode("utf-8")

        user_id, expiry, signature = decoded.split(":")

        payload = f"{user_id}:{expiry}"

        expected_signature = hmac.new(
            AUTH_SECRET.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(
            signature,
            expected_signature
        ):
            return None

        if int(expiry) < int(time.time()):
            return None

        return int(user_id)

    except Exception:
        return None


# ==========================================
# FRONTEND PAGES
# ==========================================

@app.get("/")
def home():

    return FileResponse(
        FRONTEND_DIR / "login.html"
    )


@app.get("/login")
def login_page():

    return FileResponse(
        FRONTEND_DIR / "login.html"
    )


@app.get("/dashboard")
def dashboard(request: Request):

    token = request.cookies.get("aquashield_session")

    if not token or verify_token(token) is None:

        from fastapi.responses import RedirectResponse

        return RedirectResponse(
            url="/login",
            status_code=303
        )

    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


# ==========================================
# USER REGISTRATION API
# ==========================================

@app.post("/api/register")
def api_register(data: RegisterRequest):

    full_name = data.full_name.strip()
    email = data.email.strip().lower()

    if len(full_name) < 2:

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid name"
        )

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):

        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address"
        )

    success, message = register_user(
        full_name,
        email,
        data.password
    )

    if not success:

        raise HTTPException(
            status_code=400,
            detail=message
        )

    return {
        "status": "success",
        "message": "Registration successful. Please login."
    }


# ==========================================
# USER LOGIN API
# ==========================================

@app.post("/api/login")
def api_login(data: LoginRequest, response: Response):

    email = data.email.strip().lower()

    user = verify_user(
        email,
        data.password
    )

    if user is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_token(user["id"])

    response.set_cookie(
        key="aquashield_session",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/"
    )

    return {
        "status": "success",
        "message": "Login successful",
        "user": user
    }


# ==========================================
# CURRENT USER API
# ==========================================

@app.get("/api/me")
def current_user(request: Request):

    token = request.cookies.get("aquashield_session")

    if not token:

        raise HTTPException(
            status_code=401,
            detail="Please login"
        )

    user_id = verify_token(token)

    if user_id is None:

        raise HTTPException(
            status_code=401,
            detail="Session expired"
        )

    connection = get_connection()

    if connection is None:

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

    cursor = None

    try:

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, full_name, email
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:

            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return {
            "status": "success",
            "user": user
        }

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ==========================================
# USER LOGOUT API
# ==========================================

@app.post("/api/logout")
def api_logout(response: Response):

    response.delete_cookie(
        key="aquashield_session",
        path="/"
    )

    return {
        "status": "success",
        "message": "Logout successful"
    }


# ==========================================
# SAVE WATER READINGS
# ==========================================

def save_reading(ph, turbidity, temperature, timestamp):

    connection = get_connection()

    if connection is None:
        return False

    cursor = None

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

        return True

    except Exception as error:

        print("Database save error:", error)

        connection.rollback()

        return False

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ==========================================
# SAVE AI ALERTS
# ==========================================

def save_ai_alerts(ai_result, timestamp):

    if not ai_result.get("is_anomaly"):
        return 0

    connection = get_connection()

    if connection is None:
        return 0

    cursor = None

    try:

        cursor = connection.cursor()

        all_alerts = (
            ai_result.get("alerts", []) +
            ai_result.get("critical_alerts", [])
        )

        saved_count = 0

        for alert in all_alerts:

            if alert == "No abnormal readings detected":
                continue

            severity = ai_result.get("severity", "LOW")
            status = ai_result.get("status", "WARNING")

            check_query = """
            SELECT id
            FROM ai_alert_history
            WHERE alert_message = %s
            AND severity = %s
            AND status = %s
            AND recorded_at >= DATE_SUB(%s, INTERVAL 1 MINUTE)
            LIMIT 1
            """

            cursor.execute(
                check_query,
                (
                    alert,
                    severity,
                    status,
                    timestamp
                )
            )

            existing_alert = cursor.fetchone()

            if existing_alert:
                continue

            insert_query = """
            INSERT INTO ai_alert_history
            (alert_message, severity, status, recorded_at)
            VALUES (%s, %s, %s, %s)
            """

            cursor.execute(
                insert_query,
                (
                    alert,
                    severity,
                    status,
                    timestamp
                )
            )

            saved_count += 1

        connection.commit()

        return saved_count

    except Exception as error:

        print("AI alert save error:", error)

        connection.rollback()

        return 0

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ==========================================
# WATER QUALITY API
# ==========================================

@app.get("/api/water-quality")
def water_quality():

    ph = round(random.uniform(6.0, 9.0), 2)

    turbidity = round(
        random.uniform(0.5, 8.0), 2
    )

    temperature = round(
        random.uniform(20.0, 35.0), 2
    )

    timestamp = datetime.now()

    ai_result = detect_anomaly(
        ph,
        turbidity,
        temperature
    )

    saved = save_reading(
        ph,
        turbidity,
        temperature,
        timestamp
    )

    alerts_saved = save_ai_alerts(
        ai_result,
        timestamp
    )

    return {
        "pH": ph,
        "turbidity": turbidity,
        "temperature": temperature,
        "timestamp": timestamp.isoformat(),
        "source": "Simulated sensor data",
        "database_saved": saved,
        "ai_alerts_saved": alerts_saved,
        "ai_detection": ai_result
    }


# ==========================================
# WATER READING HISTORY API
# ==========================================

@app.get("/api/history")
def reading_history():

    connection = get_connection()

    if connection is None:

        return {
            "status": "error",
            "message": "Database connection failed"
        }

    cursor = None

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

        return {
            "status": "success",
            "total_records": len(records),
            "readings": records
        }

    except Exception as error:

        print("History error:", error)

        return {
            "status": "error",
            "message": "Could not retrieve reading history"
        }

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ==========================================
# AI ALERT HISTORY API
# ==========================================

@app.get("/api/ai-alert-history")
def ai_alert_history():

    connection = get_connection()

    if connection is None:

        return {
            "status": "error",
            "message": "Database connection failed"
        }

    cursor = None

    try:

        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT id, alert_message, severity,
               status, recorded_at
        FROM ai_alert_history
        ORDER BY recorded_at DESC
        LIMIT 50
        """

        cursor.execute(query)

        records = cursor.fetchall()

        return {
            "status": "success",
            "total_alerts": len(records),
            "alerts": records
        }

    except Exception as error:

        print("AI alert history error:", error)

        return {
            "status": "error",
            "message": "Could not retrieve AI alert history"
        }

    finally:

        if cursor:
            cursor.close()

        connection.close()

