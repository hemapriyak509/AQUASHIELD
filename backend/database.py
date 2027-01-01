
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os
import hashlib
import secrets
import hmac
from datetime import datetime, timedelta

load_dotenv(override=True)


# 1. MySQL Connection
def get_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
    except Error as e:
        print("Database connection failed:", e)
        return None


# 2. Create Users Table + OTP Columns
def create_users_table():
    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                password_salt VARCHAR(64) NOT NULL,
                reset_otp_hash VARCHAR(64) DEFAULT NULL,
                reset_otp_salt VARCHAR(64) DEFAULT NULL,
                reset_otp_expiry DATETIME DEFAULT NULL,
                reset_otp_attempts INT DEFAULT 0,
                reset_otp_sent_at DATETIME DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add columns to existing users table
        cursor.execute("SHOW COLUMNS FROM users")
        existing_columns = {row[0] for row in cursor.fetchall()}

        new_columns = {
            "reset_otp_hash": "VARCHAR(64) DEFAULT NULL",
            "reset_otp_salt": "VARCHAR(64) DEFAULT NULL",
            "reset_otp_expiry": "DATETIME DEFAULT NULL",
            "reset_otp_attempts": "INT DEFAULT 0",
            "reset_otp_sent_at": "DATETIME DEFAULT NULL"
        }

        for column, definition in new_columns.items():
            if column not in existing_columns:
                cursor.execute(
                    f"ALTER TABLE users ADD COLUMN {column} {definition}"
                )

        connection.commit()
        print("Users table and OTP columns ready")
        return True

    except Error as e:
        print("Table creation failed:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


# 3. Secure Password Hashing
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()

    return password_hash, salt


# 4. User Registration
def register_user(full_name, email, password):
    connection = get_connection()

    if connection is None:
        return False, "Database connection failed"

    cursor = None

    try:
        cursor = connection.cursor()

        password_hash, salt = hash_password(password)

        cursor.execute("""
            INSERT INTO users
            (full_name, email, password_hash, password_salt)
            VALUES (%s, %s, %s, %s)
        """, (full_name, email.lower().strip(), password_hash, salt))

        connection.commit()
        return True, "Registration successful"

    except mysql.connector.IntegrityError:
        return False, "Email already registered"

    except Error as e:
        print("Registration error:", e)
        return False, "Registration failed"

    finally:
        if cursor:
            cursor.close()
        connection.close()


# 5. User Login Verification
def verify_user(email, password):
    connection = get_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, full_name, email, password_hash, password_salt
            FROM users
            WHERE email = %s
        """, (email.lower().strip(),))

        user = cursor.fetchone()

        if user is None:
            return None

        entered_hash, _ = hash_password(
            password, user["password_salt"]
        )

        if secrets.compare_digest(
            entered_hash, user["password_hash"]
        ):
            return {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"]
            }

        return None

    except Error as e:
        print("Login verification error:", e)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


# 6. Save Password Reset OTP
def save_reset_otp(email, otp):
    connection = get_connection()

    if connection is None:
        return False, "Database connection failed"

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, reset_otp_sent_at
            FROM users
            WHERE email = %s
        """, (email.lower().strip(),))

        user = cursor.fetchone()

        if user is None:
            return False, "User not found"

        # Minimum 60 seconds between OTP requests
        sent_at = user["reset_otp_sent_at"]

        if sent_at and datetime.now() - sent_at < timedelta(seconds=60):
            return False, "Please wait before requesting another OTP"

        salt = secrets.token_hex(16)

        otp_hash = hashlib.sha256(
            (salt + otp).encode("utf-8")
        ).hexdigest()

        cursor.execute("""
            UPDATE users
            SET reset_otp_hash = %s,
                reset_otp_salt = %s,
                reset_otp_expiry = %s,
                reset_otp_attempts = 0,
                reset_otp_sent_at = %s
            WHERE id = %s
        """, (
            otp_hash,
            salt,
            datetime.now() + timedelta(minutes=5),
            datetime.now(),
            user["id"]
        ))

        connection.commit()
        return True, "OTP saved"

    except Error as e:
        print("OTP save error:", e)
        connection.rollback()
        return False, "Could not save OTP"

    finally:
        if cursor:
            cursor.close()
        connection.close()


# 7. Verify OTP and Update Password
def reset_password_with_otp(email, otp, new_password):
    connection = get_connection()

    if connection is None:
        return False, "Database connection failed"

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        connection.start_transaction()

        cursor.execute("""
            SELECT id, reset_otp_hash, reset_otp_salt,
                   reset_otp_expiry, reset_otp_attempts
            FROM users
            WHERE email = %s
            FOR UPDATE
        """, (email.lower().strip(),))

        user = cursor.fetchone()

        if user is None or not user["reset_otp_hash"]:
            connection.rollback()
            return False, "Invalid or expired OTP"

        if user["reset_otp_expiry"] < datetime.now():
            connection.rollback()
            return False, "OTP expired. Request a new OTP"

        if user["reset_otp_attempts"] >= 5:
            connection.rollback()
            return False, "Too many attempts. Request a new OTP"

        entered_hash = hashlib.sha256(
            (user["reset_otp_salt"] + otp).encode("utf-8")
        ).hexdigest()

        if not hmac.compare_digest(
            entered_hash, user["reset_otp_hash"]
        ):
            cursor.execute("""
                UPDATE users
                SET reset_otp_attempts = reset_otp_attempts + 1
                WHERE id = %s
            """, (user["id"],))

            connection.commit()
            return False, "Incorrect OTP"

        password_hash, password_salt = hash_password(new_password)

        cursor.execute("""
            UPDATE users
            SET password_hash = %s,
                password_salt = %s,
                reset_otp_hash = NULL,
                reset_otp_salt = NULL,
                reset_otp_expiry = NULL,
                reset_otp_attempts = 0,
                reset_otp_sent_at = NULL
            WHERE id = %s
        """, (
            password_hash,
            password_salt,
            user["id"]
        ))

        connection.commit()
        return True, "Password reset successful"

    except Error as e:
        print("Password reset error:", e)
        connection.rollback()
        return False, "Password reset failed"

    finally:
        if cursor:
            cursor.close()
        connection.close()
