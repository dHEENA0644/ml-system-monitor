import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Dheena@mysql",
        database="system_monitoring"
    )

    if db.is_connected():
        print("Connected to MySQL successfully!")

except Exception as e:
    print("Error:", e)