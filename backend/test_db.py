
from backend.database import get_connection

connection = get_connection()

if connection and connection.is_connected():
    print("SUCCESS: MySQL Connected!")
    print("Database:", connection.database)
    connection.close()
else:
    print("ERROR: MySQL Connection Failed!")
