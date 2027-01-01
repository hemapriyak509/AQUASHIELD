
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os
import hashlib
import secrets

load_dotenv(override=True)


# 1. MySQL Connection
def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        return connection

    except Error as e:
        print("Database connection failed:", e)
        return None


# 2. Create Users Table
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
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()
        print("Users table created successfully")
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

        query = """
            INSERT INTO users
            (full_name, email, password_hash, password_salt)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (full_name, email.lower().strip(), password_hash, salt)
        )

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

        cursor.execute(
            """
            SELECT id, full_name, email,
                   password_hash, password_salt
            FROM users
            WHERE email = %s
            """,
            (email.lower().strip(),)
        )

        user = cursor.fetchone()

        if user is None:
            return None

        entered_hash, _ = hash_password(
            password,
            user["password_salt"]
        )

        if secrets.compare_digest(
            entered_hash,
            user["password_hash"]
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
