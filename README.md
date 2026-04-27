# System Monitoring & ML Risk Prediction

A professional Flask-based web application that monitors real-time system metrics (CPU, Memory, Disk, Network) and uses a predictive model to assess system health risk.

## 🚀 Features
- **Real-time Monitoring**: Tracks system performance using `psutil`.
- **ML Risk Assessment**: Predicts system failure/overload risks based on resource usage.
- **Database Integration**: Stores logs in MySQL with connection pooling.
- **Responsive Dashboard**: Clean UI to visualize current stats and historical logs.
- **Health Checks**: Built-in `/health` endpoint for production monitoring.

## 🛠️ Tech Stack
- **Backend**: Python (Flask, Gunicorn/Waitress)
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript
- **Deployment**: Prepared for Render/Heroku (includes `Procfile`)

## 📦 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd MLProject
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Setup environment variables:
   Create a `.env` file based on `.env.example`:
   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=system_monitoring
   ```

4. Run the application:
   ```bash
   python app.py
   ```

## 📊 API Endpoints
- `GET /`: Dashboard UI
- `POST /add`: Manually log system data
- `GET /auto`: Auto-detect and log current system stats
- `GET /logs`: View historical monitoring data
- `GET /health`: Service status check
