import os
import logging
from datetime import datetime, timezone
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import mysql.connector
from mysql.connector import pooling
import psutil
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# 1. Improved Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# 2. Database Connection Pooling
db_config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "system_monitoring")
}

try:
    db_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="mypool",
        pool_size=int(os.getenv("DB_POOL_SIZE", 5)),
        **db_config
    )
    logger.info("Database connection pool created successfully.")
except Exception as e:
    logger.error(f"Failed to create database pool: {e}")
    db_pool = None

# Helper for Standardized API Responses
def api_response(status="success", data=None, message=None, code=200):
    response = {"status": status}
    if data is not None: response["data"] = data
    if message is not None: response["message"] = message
    return jsonify(response), code

# ML Prediction Function
def predict(cpu, memory, disk, network):
    prediction = 0.4*cpu + 0.3*memory + 0.2*disk + 0.1*network
    risk = "Low" if prediction < 40 else "Medium" if prediction <= 70 else "High"
    return prediction, risk

# 3. Health Check Endpoint
@app.route("/health")
def health():
    if db_pool:
        return api_response(message="Service and Database Pool are Healthy")
    return api_response(status="error", message="Database connection pool unavailable", code=503)

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/add", methods=["POST"])
def add_data():
    conn = None
    cursor = None
    try:
        data = request.json
        if not data:
            return api_response(status="error", message="Missing request body", code=400)

        # 4. Strict Input Validation
        required = ["cpu", "memory", "disk", "network"]
        for field in required:
            if field not in data or not isinstance(data[field], (int, float)):
                return api_response(status="error", message=f"Invalid or missing field: {field}", code=400)
            if not (0 <= data[field] <= 1000000): # Logical bounds
                return api_response(status="error", message=f"Value out of bounds for field: {field}", code=400)

        cpu, memory, disk, network = data["cpu"], data["memory"], data["disk"], data["network"]
        prediction, risk = predict(cpu, memory, disk, network)

        if not db_pool:
            return api_response(status="error", message="Database connection unavailable", code=500)
        
        conn = db_pool.get_connection()
        cursor = conn.cursor()
        
        # 5. UTC Timezone Handling
        now_utc = datetime.now(timezone.utc)
        
        sql = """INSERT INTO system_logs 
                 (timestamp, cpu, memory, disk, network, prediction, risk_level) 
                 VALUES (%s,%s,%s,%s,%s,%s,%s)"""
        values = (now_utc, cpu, memory, disk, network, prediction, risk)
        
        cursor.execute(sql, values)
        conn.commit()
        
        return api_response(
            data={"prediction": round(prediction, 2), "risk": risk},
            message="Data log stored successfully"
        )

    except Exception as e:
        logger.error(f"Error in /add: {e}")
        return api_response(status="error", message="An internal error occurred", code=500)
    finally:
        if cursor: cursor.close()
        if conn: conn.close() # Connection returned to pool

@app.route("/logs")
def view_logs():
    conn = None
    cursor = None
    try:
        if not db_pool:
            return "Database unavailable", 500
            
        conn = db_pool.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, timestamp, cpu, memory, disk, network, prediction, risk_level FROM system_logs ORDER BY id DESC")
        rows = cursor.fetchall()
        return render_template("logs.html", logs=rows)
    except Exception as e:
        logger.error(f"Error in /logs: {e}")
        return "Internal server error", 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

@app.route("/auto")
def auto_detect():
    conn = None
    cursor = None
    try:
        cpu = psutil.cpu_percent(interval=0.1) # Shorter interval for responsiveness
        memory = psutil.virtual_memory().percent
        # Use current drive for Windows compatibility
        drive = os.path.splitdrive(os.getcwd())[0] or 'C:'
        disk = psutil.disk_usage(drive + '/').percent
        network = psutil.net_io_counters().bytes_sent / 1024 / 1024 # MB

        prediction, risk = predict(cpu, memory, disk, network)

        if not db_pool:
            return api_response(status="error", message="Database unavailable", code=500)
            
        conn = db_pool.get_connection()
        cursor = conn.cursor()
        now_utc = datetime.now(timezone.utc)
        
        sql = """INSERT INTO system_logs 
                 (timestamp, cpu, memory, disk, network, prediction, risk_level) 
                 VALUES (%s,%s,%s,%s,%s,%s,%s)"""
        values = (now_utc, cpu, memory, disk, network, prediction, risk)

        cursor.execute(sql, values)
        conn.commit()

        return api_response(
            data={
                "cpu": cpu, "memory": memory, "disk": disk, 
                "network": round(network, 2), "prediction": round(prediction, 2), 
                "risk": risk
            },
            message="Auto-detection complete"
        )
    except Exception as e:
        logger.error(f"Error in /auto: {e}")
        return api_response(status="error", message=f"Auto-detection failed: {str(e)}", code=500)
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# 6. Simplified Production Entry Point
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    # Local fallback to waitress
    try:
        from waitress import serve
        logger.info(f"Serving with Waitress on port {port}...")
        serve(app, host="0.0.0.0", port=port)
    except ImportError:
        logger.info("Waitress not found, falling back to Flask dev server...")
        app.run(host="0.0.0.0", port=port, debug=True)