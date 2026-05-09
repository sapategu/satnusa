# 🚀 Getting Started - Step-by-Step Setup Guide

This guide walks you through running the Predictive Maintenance system **locally** before Docker deployment.

---

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- [ ] Python 3.11+ installed
- [ ] Docker & Docker Compose installed
- [ ] Git installed
- [ ] Google API key (for Gemini AI)
- [ ] Terminal/command line access

---

## 🎯 STEP-BY-STEP SETUP

### **STEP 1: Clone and Navigate to Project**

```bash
cd /home/sptg/works/satnusa
# Or if cloning fresh:
# git clone <your-repo> && cd satnusa
```

**Verify you're in the right directory:**
```bash
ls -la
# Should see: src/, config/, docker-compose.yml, pyproject.toml, etc.
```

---

### **STEP 2: Create Python Virtual Environment**

```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate

# Verify activation (should show (.venv) in prompt)
which python
# Output: /home/sptg/works/satnusa/.venv/bin/python
```

---

### **STEP 3: Install Python Dependencies**

```bash
# Install in editable mode with all dependencies
pip install -e .

# Verify installation
pip list | grep -E "langchain|scikit-learn|influxdb|fastapi"
```

**Expected packages:**
- ✅ `langchain==1.0.5`
- ✅ `langchain-google-genai==3.0.2`
- ✅ `scikit-learn==1.5.2`
- ✅ `influxdb-client==1.48.0`
- ✅ `fastapi==0.115.5`
- ✅ `qdrant-client==1.12.1`

**If installation fails:**
```bash
# Upgrade pip first
pip install --upgrade pip

# Try again
pip install -e .
```

---

### **STEP 4: Configure Environment Variables**

```bash
# Copy example environment file
cp .env.example .env

# Edit the .env file
nano .env  # or use your preferred editor
```

**Required configuration in `.env`:**

```bash
# InfluxDB Configuration
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=your-influxdb-token
INFLUXDB_ORG=satnusa
INFLUXDB_BUCKET=predictive_maintenance

# Google Gemini Configuration
GOOGLE_API_KEY=your-google-api-key-here
GOOGLE_MODEL=gemini-1.5-flash

# Qdrant Configuration
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=  # Optional, leave empty for local

# MQTT Configuration
MQTT_BROKER=localhost
MQTT_PORT=1883
```

**Get your Google API key:**
1. Go to: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Paste into `.env` file

**Save and close the file** (Ctrl+X, then Y, then Enter if using nano)

---

### **STEP 5: Start Infrastructure Services (Docker)**

These services (InfluxDB, Grafana, MQTT, n8n, Qdrant) run in Docker, but Python code runs locally.

```bash
# Start all infrastructure services
docker-compose up -d

# Verify all services are running
docker-compose ps
```

**Expected output:**
```
NAME                    STATUS              PORTS
grafana                 Up 2 minutes        0.0.0.0:3000->3000/tcp
influxdb                Up 2 minutes        0.0.0.0:8086->8086/tcp
mosquitto               Up 2 minutes        0.0.0.0:1883->1883/tcp
n8n                     Up 2 minutes        0.0.0.0:5678->5678/tcp
portainer               Up 2 minutes        0.0.0.0:9000->9000/tcp
qdrant                  Up 2 minutes        0.0.0.0:6333->6333/tcp
```

**Check service health:**
```bash
# InfluxDB
curl http://localhost:8086/health
# Should return: {"status":"pass"}

# Qdrant
curl http://localhost:6333/
# Should return JSON with version info

# Grafana (in browser)
# Open: http://localhost:3000
# Login: admin / admin
```

---

### **STEP 6: Setup InfluxDB**

```bash
# Open InfluxDB UI
# Browser: http://localhost:8086

# First time setup:
# 1. Click "Get Started"
# 2. Username: admin
# 3. Password: adminpassword (or your choice)
# 4. Organization: satnusa
# 5. Bucket: predictive_maintenance
# 6. Click "Continue"

# Generate API token:
# 1. Click "Load Data" → "API Tokens"
# 2. Click "Generate API Token" → "All Access API Token"
# 3. Description: "Predictive Maintenance Token"
# 4. Copy the token
# 5. Update .env file with this token
```

**Or use CLI:**
```bash
docker exec -it influxdb influx setup \
  --username admin \
  --password adminpassword \
  --org satnusa \
  --bucket predictive_maintenance \
  --force
```

---

### **STEP 7: Populate Qdrant with Knowledge Base**

```bash
# Make sure virtual environment is active
source .venv/bin/activate

# Run population script
python populate_qdrant.py
```

**Expected output:**
```
🔧 Populating Qdrant Vector Store with Maintenance Knowledge

✅ Collection 'maintenance_knowledge' created/verified
📚 Loading 6 maintenance procedures...
✅ Procedure 1: bearing_failure (1200 chars)
✅ Procedure 2: overheating (1050 chars)
...
✅ Successfully stored 6 procedures in Qdrant

🎉 Qdrant population complete!
```

**Verify Qdrant:**
```bash
curl http://localhost:6333/collections/maintenance_knowledge
# Should show collection info with 6 points
```

---

### **STEP 8: Test Sensor Simulation**

```bash
# Test basic sensor reading
python -c "
from src.sensors.simulator import SensorSimulator
motor = SensorSimulator('TEST-01', 'motor')
data = motor.read_sensors()
print(f'Vibration: {data[\"vibration_rms\"]:.2f} mm/s')
print(f'Temperature: {data[\"temperature\"]:.1f}°C')
print(f'Health: {data[\"health_score\"]:.1f}%')
"
```

**Expected output:**
```
Vibration: 3.45 mm/s
Temperature: 65.2°C
Health: 98.5%
```

---

### **STEP 9: Test Database Connection**

```bash
# Test InfluxDB connection
python -c "
from src.database.influxdb_handler import InfluxDBHandler
db = InfluxDBHandler()
print('✅ Connected to InfluxDB')
db.close()
"
```

**If this fails:**
- Check InfluxDB is running: `docker-compose ps influxdb`
- Verify token in `.env` matches InfluxDB token
- Check InfluxDB logs: `docker-compose logs influxdb`

---

### **STEP 10: Generate Training Data**

```bash
# Run sensor simulation and store data
python -c "
from src.sensors.simulator import MultiEquipmentSimulator
from src.database.influxdb_handler import InfluxDBHandler
import time

# Setup
equipment_config = [
    {'id': 'MOTOR-01', 'type': 'motor'},
    {'id': 'PUMP-01', 'type': 'pump'},
]
simulator = MultiEquipmentSimulator(equipment_config)
db = InfluxDBHandler()

# Generate 100 readings
print('📊 Generating 100 sensor readings...')
for i in range(100):
    readings = simulator.read_all_sensors()
    for reading in readings:
        db.write_sensor_data(reading)
    if (i + 1) % 20 == 0:
        print(f'  ✓ {i + 1} readings generated')
    time.sleep(0.5)

print('✅ Data generation complete!')
db.close()
"
```

**This will take ~50 seconds**

---

### **STEP 11: Train ML Models**

```bash
# Run training pipeline
python main_pipeline.py --mode train --days 1
```

**Expected output:**
```
====================================================================
MODEL TRAINING MODE
====================================================================

Querying training data from last 1 days...
✅ Retrieved 200 data points

Equipment types found: ['motor', 'pump']
Data range: 2025-11-12 09:00:00 to 2025-11-12 10:00:00

Training Anomaly Detection Model...
✅ Anomaly Detection Model trained
   Accuracy: 0.950
   Model saved: models/anomaly_detection_model.pkl

Training RUL Prediction Model...
✅ RUL Prediction Model trained
   MAE: 12.34 hours
   Model saved: models/rul_prediction_model.pkl

Training Failure Classification Model...
✅ Failure Classification Model trained
   Accuracy: 0.876
   Model saved: models/failure_classification_model.pkl

====================================================================
✅ ALL MODELS TRAINED SUCCESSFULLY
====================================================================
```

**Verify models were saved:**
```bash
ls -lh models/
# Should see:
# anomaly_detection_model.pkl
# rul_prediction_model.pkl
# failure_classification_model.pkl
```

---

### **STEP 12: Start FastAPI Server**

```bash
# Start API in development mode
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected output:**
```
INFO:     Will watch for changes in these directories: ['/home/sptg/works/satnusa']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Open in browser:**
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

**Test prediction endpoint:**
```bash
# In another terminal
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "equipment_id": "MOTOR-01",
    "equipment_type": "motor",
    "vibration_rms": 5.5,
    "temperature": 70.0,
    "current": 12.0,
    "acoustic_db": 75.0
  }'
```

---

### **STEP 13: Setup Grafana Dashboard**

```bash
# 1. Open Grafana
# Browser: http://localhost:3000
# Login: admin / admin

# 2. Add InfluxDB data source
# - Go to: Configuration → Data Sources → Add data source
# - Select: InfluxDB
# - Query Language: Flux
# - URL: http://influxdb:8086
# - Organization: satnusa
# - Token: (paste from .env)
# - Default Bucket: predictive_maintenance
# - Click "Save & Test"

# 3. Import dashboard
# - Go to: Dashboards → Import
# - Upload file: config/grafana/dashboard.json
# - Click "Import"
```

**View dashboard:**
http://localhost:3000/d/predictive-maintenance

---

### **STEP 14: Setup n8n Workflows**

```bash
# 1. Open n8n
# Browser: http://localhost:5678

# 2. Import workflows (AUTOMATIC)
# Run the import script:
bash scripts/import_n8n_workflows.sh

# This will automatically import all 4 workflows:
#   ✅ workflow_mqtt_ingestion.json
#   ✅ workflow_scheduled_predictions.json
#   ✅ workflow_ai_agent_analysis.json
#   ✅ workflow_ai_agent_qa.json

# 3. Configure credentials
# - Go to: Credentials → Add Credential
# - Add:
#   - InfluxDB API (token from .env)
#   - Google Gemini API (key from .env)
#   - Qdrant API (http://qdrant:6333)
#   - HTTP Request (for FastAPI: http://host.docker.internal:8000)
```

---

### **STEP 15: Run Complete Pipeline Test**

```bash
# In new terminal, keep API running in another terminal
python main_pipeline.py --mode full --duration 5
```

**This will:**
1. ✅ Generate sensor data for 5 minutes
2. ✅ Store in InfluxDB
3. ✅ Train ML models
4. ✅ Run predictions
5. ✅ Display results

**Monitor in Grafana:**
- Open: http://localhost:3000/d/predictive-maintenance
- Watch real-time data flowing in

---

### **STEP 16: Run Interactive Workshop**

```bash
# Run the guided training
python workshop_training.py
```

**This will guide you through:**
- Module 1: Sensor data basics (15 min)
- Module 2: Database operations (15 min)
- Module 3: ML model training (20 min)
- Module 4: AI assistant (15 min)

---

## ✅ Verification Checklist

After completing all steps, verify everything works:

```bash
# Run system check
python check_installation.py
```

**Expected output:**
```
====================================================================
SYSTEM INSTALLATION CHECK
====================================================================

[1/10] Checking Python version... ✅ Python 3.11.x
[2/10] Checking dependencies... ✅ All packages installed
[3/10] Checking Docker services... ✅ 6/6 services running
[4/10] Checking InfluxDB... ✅ Connected
[5/10] Checking Qdrant... ✅ Connected, 6 documents
[6/10] Checking environment variables... ✅ All configured
[7/10] Checking model files... ✅ 3/3 models found
[8/10] Checking API... ✅ FastAPI responding
[9/10] Checking Grafana... ✅ Dashboard accessible
[10/10] Checking n8n... ✅ Workflows imported

====================================================================
✅ SYSTEM CHECK PASSED - ALL SYSTEMS OPERATIONAL
====================================================================
```

---

## 🎯 Quick Commands Reference

```bash
# Activate environment
source .venv/bin/activate

# Start infrastructure
docker-compose up -d

# Start API
uvicorn src.api.main:app --reload --port 8000

# Generate data
python main_pipeline.py --mode simulate --duration 10

# Train models
python main_pipeline.py --mode train --days 1

# Run predictions
python main_pipeline.py --mode predict

# Run complete pipeline
python main_pipeline.py --mode full --duration 5

# Stop services
docker-compose down
```

---

## 📊 Service URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| FastAPI | http://localhost:8000/docs | - |
| InfluxDB | http://localhost:8086 | admin / adminpassword |
| Grafana | http://localhost:3000 | admin / admin |
| n8n | http://localhost:5678 | - |
| Qdrant | http://localhost:6333 | - |
| Portainer | http://localhost:9000 | (setup on first visit) |

---

## 🐛 Troubleshooting

### Issue: "Module not found"
```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Reinstall dependencies
pip install -e .
```

### Issue: "InfluxDB connection failed"
```bash
# Check InfluxDB is running
docker-compose ps influxdb

# View logs
docker-compose logs influxdb

# Restart service
docker-compose restart influxdb

# Verify token
docker exec -it influxdb influx auth list
```

### Issue: "Qdrant connection failed"
```bash
# Check Qdrant is running
docker-compose ps qdrant

# Check collection exists
curl http://localhost:6333/collections/maintenance_knowledge

# Re-populate if needed
python populate_qdrant.py
```

### Issue: "API not responding"
```bash
# Check if port 8000 is already in use
lsof -i :8000

# Kill existing process
kill -9 <PID>

# Restart API
uvicorn src.api.main:app --reload --port 8000
```

### Issue: "No training data"
```bash
# Generate data first
python -c "
from src.sensors.simulator import MultiEquipmentSimulator
from src.database.influxdb_handler import InfluxDBHandler
import time

equipment_config = [{'id': 'MOTOR-01', 'type': 'motor'}]
simulator = MultiEquipmentSimulator(equipment_config)
db = InfluxDBHandler()

for i in range(50):
    readings = simulator.read_all_sensors()
    for reading in readings:
        db.write_sensor_data(reading)
    time.sleep(1)

db.close()
print('✅ Generated 50 readings')
"
```

---

## 🎉 Next Steps

After completing local setup:

1. **Explore API**: http://localhost:8000/docs
2. **Create custom dashboards** in Grafana
3. **Build n8n workflows** for automation
4. **Integrate with real sensors** (see README.md)
5. **Deploy to production** (Docker section)

---

## 📚 Additional Resources

- [README.md](README.md) - Complete documentation
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Command cheat sheet
- [SPEAKER_GUIDE.md](SPEAKER_GUIDE.md) - Presentation guide
- [GEMINI_SETUP.md](GEMINI_SETUP.md) - AI configuration

---

**Need help?** Check logs:
```bash
# Docker services
docker-compose logs -f

# API logs
uvicorn src.api.main:app --log-level debug

# Python errors
python -v
```

**Congratulations! Your system is running! 🎉**