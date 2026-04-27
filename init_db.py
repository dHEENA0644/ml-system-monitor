import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def setup_database():
    try:
        # Connect to MySQL Server
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "")
        )
        cursor = conn.cursor()

        # Create Database
        db_name = os.getenv("DB_NAME", "system_monitoring")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        print(f"✅ Database '{db_name}' ready.")

        # Use Database
        cursor.execute(f"USE {db_name}")

        # Create Table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS system_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            cpu FLOAT,
            memory FLOAT,
            disk FLOAT,
            network FLOAT,
            prediction FLOAT,
            risk_level VARCHAR(20)
        )
        """
        cursor.execute(create_table_query)
        print("✅ Table 'system_logs' ready.")

        cursor.close()
        conn.close()
        print("\n🚀 Setup Complete! You can now run 'python app.py'")

    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        print("\nTIP: Make sure your MySQL server is running and your password in .env is correct.")

if __name__ == "__main__":
    setup_database()
