# 🚀 DEPLOYMENT GUIDE: 5-Step Launch
## Get Your System Running in 15 Minutes

---

## 📋 PREREQUISITES

### System Requirements:
- **OS:** Linux (Ubuntu 20.04+), macOS, or Windows with WSL2
- **RAM:** Minimum 8GB (16GB recommended)
- **CPU:** 4 cores minimum
- **Storage:** 20GB free space
- **Software:**
  - Docker 20.10+ & Docker Compose 2.0+
  - Python 3.12+
  - Git

### API Keys Needed:
- [ ] OpenAI API Key (https://platform.openai.com/api-keys)
  - Cost: ~$5/month for testing, ~$10-20/month production
  - Used for: AI Agent analysis and Q&A

---

## 🎯 STEP 1: CLONE & SETUP (2 minutes)

```bash
# Navigate to workspace
cd /home/sptg/works/satnusa

# Verify files
ls -la
# Should see: docker-compose.yml, pyproject.toml, src/, config/, etc.

# Copy environment template
cp .env.example .env

# Edit .env file
nano .env
# REQUIRED: Add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here

# Optional: Adjust other settings
# INFLUXDB_TOKEN=your-super-secret-auth-token
# MQTT_BROKER=localhost
```

**Verification:**
```bash
# Check .env file
cat .env | grep OPENAI_API_KEY
# Should show: OPENAI_API_KEY=sk-...
```

---

## 🐋 STEP 2: START DOCKER SERVICES (3 minutes)

```bash
# Pull all images (first time only)
docker-compose pull
# This downloads: influxdb, grafana, n8n, mosquitto, qdrant

# Start all services in background
docker-compose up -d

# Check status (wait ~30 seconds for all to be healthy)
docker-compose ps
# All should show: State = Up

# Expected services:
# ✅ satnusa_influxdb   - Port 8086
# ✅ satnusa_grafana    - Port 3000  
# ✅ satnusa_n8n        - Port 5678
# ✅ satnusa_mosquitto  - Port 1883, 9001
# ✅ satnusa_qdrant     - Port 6333, 6334
# ✅ satnusa_api        - Port 8000
```

**Verification:**
```bash
# Test each service
curl http://localhost:8086/health        # InfluxDB
curl http://localhost:3000/api/health    # Grafana
curl http://localhost:5678               # n8n (returns HTML)
curl http://localhost:6333/healthz       # Qdrant
curl http://localhost:8000/health        # API
```

**Troubleshooting:**
```bash
# If any service fails:
docker-compose logs [service-name]

# Common issues:
# - Port already in use: Change port in docker-compose.yml
# - Out of memory: Close other apps or increase Docker memory limit
# - Permission denied: Run with sudo or add user to docker group
```

---

## 🐍 STEP 3: INSTALL PYTHON DEPENDENCIES (2 minutes)

```bash
# Using uv (fast, recommended)
uv sync

# OR using pip (slower)
pip install -e .

# Verify installation
python -c "import fastapi, influxdb_client, qdrant_client, openai; print('✅ All packages installed')"
```

**Expected Output:**
```
Resolved 50 packages in 0.5s
Installed 45 packages in 2.3s
✅ All packages installed
```

---

## 🧠 STEP 4: POPULATE QDRANT & TRAIN MODELS (5 minutes)

### 4.1 Populate Qdrant Vector Database

```bash
# Load maintenance knowledge base
python populate_qdrant.py
```

**Expected Output:**
```
🗄️  Qdrant Population Script
================================

Step 1: Connecting to Qdrant...
✅ Connected to Qdrant at http://localhost:6333

Step 2: Creating collection...
✅ Collection 'maintenance_knowledge' created
   - Vector size: 1536 (OpenAI embeddings)
   - Distance: COSINE
   - Index: HNSW

Step 3: Loading maintenance procedures...
✅ 6 procedures loaded

Step 4: Generating embeddings...
✅ Embeddings generated (1536 dimensions each)

Step 5: Uploading to Qdrant...
✅ 6 points uploaded successfully

Step 6: Verification...
✅ Collection has 6 vectors

🎉 Qdrant populated successfully!
```

### 4.2 Generate Training Data & Train Models

```bash
# Full training pipeline (generates data + trains models)
python main_pipeline.py --mode full --duration 168 --num-equipment 5

# OR run workshop for guided training
python workshop_training.py
```

**Expected Output:**
```
🏭 Predictive Maintenance Training Pipeline
==========================================

📊 Step 1: Generating sensor data...
   Duration: 168 hours (7 days)
   Equipment: 5 units
   ✅ Generated 50,400 data points

💾 Step 2: Storing in InfluxDB...
   ✅ Stored 50,400 points

🧠 Step 3: Training ML models...
   📚 Fetched 50,400 training samples
   
   Model: Anomaly Detection
   ✅ Accuracy: 92.3%
   
   Model: RUL Prediction
   ✅ MAE: 12.5 hours
   ✅ RMSE: 18.2 hours
   
   Model: Failure Classification
   ✅ Accuracy: 87.6%

💾 Step 4: Saving models...
   ✅ models/anomaly_model.joblib (2.3 MB)
   ✅ models/rul_model.joblib (2.1 MB)
   ✅ models/failure_model.joblib (2.5 MB)

🎉 Training complete!
```

**Verification:**
```bash
# Check models exist
ls -lh models/
# Should show 3 .joblib files

# Test prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "equipment_id": "MOTOR-01",
    "vibration_rms": 5.0,
    "temperature": 60.0,
    "current": 11.0,
    "acoustic_db": 65.0
  }' | jq
```

---

## 🔗 STEP 5: CONFIGURE n8n WORKFLOWS (3 minutes)

### 5.1 Access n8n
```bash
# Open in browser
open http://localhost:5678
# Or: xdg-open http://localhost:5678 (Linux)
# Or: start http://localhost:5678 (Windows)

# First-time login:
# Email: admin@example.com
# Password: admin123
# (Change after first login!)
```

### 5.2 Configure Credentials

**Qdrant API:**
1. Settings → Credentials → Add Credential
2. Search: "Qdrant"
3. Fill in:
   - **Name:** Qdrant account
   - **URL:** http://qdrant:6333
   - **API Key:** (leave empty for local)
4. Click "Save"

**OpenAI API:**
1. Settings → Credentials → Add Credential
2. Search: "OpenAI"
3. Fill in:
   - **Name:** OpenAI account
   - **API Key:** sk-your-key-here (from .env)
4. Click "Save"

**SMTP (Email):**
1. Settings → Credentials → Add Credential
2. Search: "SMTP"
3. Fill in:
   - **Name:** SMTP account
   - **Host:** smtp.gmail.com (for Gmail)
   - **Port:** 587
   - **User:** your-email@gmail.com
   - **Password:** your-app-password
   - **SSL/TLS:** Enabled
4. Click "Save"

**Telegram (Optional):**
1. Settings → Credentials → Add Credential
2. Search: "Telegram"
3. Fill in:
   - **Name:** Telegram account
   - **Access Token:** Get from @BotFather
   - **Chat ID:** Your user/group ID
4. Click "Save"

**InfluxDB Token:**
1. Settings → Credentials → Add Credential
2. Search: "Header Auth"
3. Fill in:
   - **Name:** InfluxDB Token
   - **Name:** Authorization
   - **Value:** Token your-super-secret-auth-token
4. Click "Save"

**MQTT Broker:**
1. Settings → Credentials → Add Credential
2. Search: "MQTT"
3. Fill in:
   - **Name:** MQTT Broker
   - **Protocol:** mqtt://
   - **Host:** mosquitto
   - **Port:** 1883
   - **Username:** (leave empty)
   - **Password:** (leave empty)
4. Click "Save"

### 5.3 Import Workflows

```bash
# Workflows are in config/n8n/
ls config/n8n/
# workflow_ai_agent_analysis.json
# workflow_ai_agent_qa.json
# workflow_mqtt_ingestion.json
# workflow_scheduled_predictions.json
```

**In n8n UI:**
1. Click **Workflows** (top-left)
2. Click **Import from File**
3. Select: `config/n8n/workflow_mqtt_ingestion.json`
4. Click **Import**
5. Repeat for all 4 workflows

**Update Credentials in Each Workflow:**
1. Open workflow
2. Click each node with a credential icon (🔑)
3. Select the credential you created
4. Click **Save** (top-right)

### 5.4 Activate Workflows

For each workflow:
1. Open the workflow
2. Toggle **Active** switch (top-right)
3. Should turn green ✅

**Activated Workflows:**
- ✅ Sensor Data Ingestion from MQTT (always on)
- ✅ Scheduled Equipment Predictions (every 15 min)
- ✅ Intelligent Maintenance Analysis (every 30 min)
- ✅ Interactive Equipment Assistant (webhook)

---

## ✅ VERIFICATION: COMPLETE SYSTEM TEST

### Test 1: Health Checks
```bash
# All services should be healthy
docker-compose ps | grep Up
# Should show 6 services

# API endpoints
curl http://localhost:8000/health
# {"status":"healthy","timestamp":"..."}

# Qdrant collection
curl http://localhost:6333/collections/maintenance_knowledge | jq .result.vectors_count
# Should show: 6
```

### Test 2: MQTT Data Flow
```bash
# Terminal 1: Subscribe to MQTT
mosquitto_sub -h localhost -p 1883 -t "shopfloor/sensors/#" -v

# Terminal 2: Publish test data
mosquitto_pub -h localhost -p 1883 \
  -t "shopfloor/sensors/TEST-01" \
  -m '{"equipment_id":"TEST-01","equipment_type":"motor","vibration_rms":2.5,"temperature":45.0,"current":10.0,"acoustic_db":55.0,"health_score":95.0}'

# Should see message in Terminal 1
# Check n8n executions: http://localhost:5678/executions
# Should show "Sensor Data Ingestion from MQTT" execution
```

### Test 3: ML Prediction
```bash
# Get equipment summary (triggers prediction)
curl http://localhost:8000/equipment/summary | jq

# Should return array of equipment with predictions
# Example:
# [{
#   "equipment_id": "MOTOR-01",
#   "health_score": 85.5,
#   "is_anomaly": true,
#   "anomaly_probability": 0.78,
#   "rul_days": 12.3,
#   "failure_type": "bearing_failure",
#   "risk_level": "medium"
# }]
```

### Test 4: AI Q&A
```bash
# Test AI Agent Q&A webhook
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What maintenance is needed for bearing failure?",
    "equipment_id": "MOTOR-01"
  }' | jq

# Should return AI-generated answer with procedures
# Example:
# {
#   "answer": "For bearing failure, you should...",
#   "procedures": [...],
#   "confidence": 0.92,
#   "sources": ["bearing_failure.pdf"]
# }
```

### Test 5: Grafana Dashboard
```bash
# Open Grafana
open http://localhost:3000

# Login:
# Username: admin
# Password: admin

# Add InfluxDB datasource:
# 1. Configuration → Data Sources → Add data source
# 2. Select: InfluxDB
# 3. Query Language: Flux
# 4. URL: http://influxdb:8086
# 5. Organization: satnusa
# 6. Token: your-super-secret-auth-token
# 7. Default Bucket: predictive_maintenance
# 8. Click "Save & Test"

# Import dashboard:
# 1. Create → Import
# 2. Paste JSON from config/grafana/dashboard.json (if exists)
# 3. OR manually create panels with queries
```

### Test 6: End-to-End Simulation
```bash
# Run full simulation
python -c "
from src.sensors.simulator import SensorSimulator
import paho.mqtt.client as mqtt
import json
import time

# Setup
motor = SensorSimulator('DEMO-01', 'motor', seed=42)
client = mqtt.Client()
client.connect('localhost', 1883)

print('🎬 Running 5-minute end-to-end test...')
print('Watch:')
print('  - MQTT: mosquitto_sub -h localhost -t shopfloor/sensors/DEMO-01')
print('  - n8n: http://localhost:5678/executions')
print('  - Grafana: http://localhost:3000')
print()

for i in range(30):  # 30 readings over 5 minutes
    motor.update_state(time_delta=600)  # 10 min per reading
    data = motor.read_sensors()
    
    message = {
        'equipment_id': 'DEMO-01',
        'equipment_type': 'motor',
        'vibration_rms': data['vibration_rms'],
        'temperature': data['temperature'],
        'current': data['current'],
        'acoustic_db': data['acoustic_db'],
        'health_score': data['health_score'],
        'operating_hours': data['operating_hours']
    }
    
    client.publish('shopfloor/sensors/DEMO-01', json.dumps(message))
    print(f'Reading {i+1:02d}: Health={data[\"health_score\"]:.1f}%')
    time.sleep(10)  # 10 seconds between readings

print('✅ Test complete!')
print('Check n8n executions and Grafana dashboard')
"
```

---

## 🎓 COMMON WORKFLOWS

### Daily Operations

**Morning Routine:**
```bash
# 1. Check all services
docker-compose ps

# 2. Check recent alerts
curl http://localhost:8000/equipment/summary | jq '.[] | select(.risk_level=="high" or .risk_level=="critical")'

# 3. Review n8n executions
# Open: http://localhost:5678/executions
# Filter: Last 24 hours

# 4. Check Grafana dashboards
# Open: http://localhost:3000
```

**Respond to Alert:**
```bash
# 1. Get equipment details
curl http://localhost:8000/equipment/MOTOR-01/health?hours=24 | jq

# 2. Ask AI for recommendations
curl -X POST http://localhost:5678/webhook/equipment-assistant \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Detailed analysis and action plan for MOTOR-01",
    "equipment_id": "MOTOR-01"
  }' | jq

# 3. Review maintenance procedures
# Check email or Telegram for full report
```

**Weekly Maintenance:**
```bash
# 1. Retrain models with new data
python main_pipeline.py --mode train

# 2. Review false positives/negatives
# (Requires manual review of maintenance logs)

# 3. Backup data
docker exec satnusa_influxdb influx backup /backup
docker cp satnusa_influxdb:/backup ./backups/$(date +%Y%m%d)

# 4. Update Qdrant knowledge base (if procedures changed)
python populate_qdrant.py --update
```

---

## 🔧 CONFIGURATION TUNING

### Adjust Prediction Sensitivity

**Lower false positives (more conservative):**
```python
# Edit: src/models/predictive_models.py
# Line ~250: Change threshold
ANOMALY_THRESHOLD = 0.8  # Default: 0.7 (higher = fewer alerts)
```

**Faster predictions (less data):**
```python
# Edit: src/config.py
# Line ~40: Reduce rolling window
ROLLING_WINDOW_SIZE = 3  # Default: 10 (smaller = faster, less accurate)
```

### Adjust Alert Frequency

**n8n Schedules:**
```javascript
// Edit workflow: Scheduled Equipment Predictions
// Change cron: */15 * * * * (every 15 min)
// To: */30 * * * * (every 30 min)

// Edit workflow: Intelligent Maintenance Analysis
// Change cron: */30 * * * * (every 30 min)
// To: 0 */2 * * * (every 2 hours)
```

### Adjust Data Retention

**InfluxDB:**
```bash
# Create retention policy (keep 30 days)
curl -X POST http://localhost:8086/api/v2/dbrps \
  -H "Authorization: Token your-super-secret-auth-token" \
  -H "Content-Type: application/json" \
  -d '{
    "bucketID": "...",
    "database": "predictive_maintenance",
    "default": true,
    "retention_policy": "30d"
  }'
```

---

## 🆘 TROUBLESHOOTING

### Issue: API not responding
```bash
# Check logs
docker logs satnusa_api

# Common causes:
# - Models not trained: Run python main_pipeline.py --mode train
# - InfluxDB not ready: Wait 30 seconds after docker-compose up
# - Port conflict: Change API_PORT in .env

# Restart API
docker-compose restart api
```

### Issue: n8n workflow fails
```bash
# Check execution log
# Open: http://localhost:5678/executions
# Click failed execution → View error

# Common causes:
# - Credentials not set: Configure in Settings → Credentials
# - API endpoint wrong: Check node URL (should be http://api:8000)
# - Timeout: Increase timeout in node settings
```

### Issue: Qdrant empty
```bash
# Check collection
curl http://localhost:6333/collections/maintenance_knowledge | jq

# If vectors_count = 0, repopulate:
python populate_qdrant.py

# Check OpenAI API key
python -c "import os; print(os.getenv('OPENAI_API_KEY'))"
```

### Issue: No data in Grafana
```bash
# Check InfluxDB has data
curl -X POST "http://localhost:8086/api/v2/query?org=satnusa" \
  -H "Authorization: Token your-super-secret-auth-token" \
  -d '{"query":"from(bucket:\"predictive_maintenance\") |> range(start: -1h) |> limit(n:10)"}' | jq

# If no data:
# 1. Check MQTT is publishing: mosquitto_sub -t "#"
# 2. Check n8n MQTT workflow is active
# 3. Manually publish test data

# Grafana datasource:
# - Check URL: http://influxdb:8086 (not localhost)
# - Check token is correct
# - Check organization: satnusa
```

---

## 📊 PERFORMANCE BENCHMARKS

**Expected Performance (8GB RAM, 4 cores):**
- **Data Ingestion:** 1000+ points/second
- **ML Prediction:** <50ms (single), <200ms (batch of 100)
- **AI Q&A Response:** 2-3 seconds (OpenAI API)
- **Grafana Query:** <100ms (last 24h)
- **n8n Workflow:** 2-5 seconds (end-to-end)

**Resource Usage:**
- **InfluxDB:** 500MB RAM, 10GB disk
- **Grafana:** 200MB RAM
- **n8n:** 300MB RAM
- **Qdrant:** 400MB RAM
- **API:** 500MB RAM
- **Mosquitto:** 50MB RAM
- **Total:** ~2GB RAM, 15GB disk

---

## 🎉 NEXT STEPS

Once deployed:

✅ **Week 1: Monitoring**
- [ ] Watch Grafana dashboards daily
- [ ] Review n8n execution logs
- [ ] Verify alerts are being sent

✅ **Week 2: Calibration**
- [ ] Adjust prediction thresholds based on false positives
- [ ] Tune alert frequency
- [ ] Add more equipment

✅ **Week 3: Training**
- [ ] Retrain models with production data
- [ ] Update Qdrant with facility-specific procedures
- [ ] Onboard maintenance team

✅ **Month 2: Scale**
- [ ] Add more sensors (vibration, temperature, etc.)
- [ ] Integrate with existing systems (SCADA, ERP, CMMS)
- [ ] Deploy to production environment

---

## 📞 SUPPORT

**Documentation:**
- Full Guide: `/home/sptg/works/satnusa/README.md`
- Speaker Guide: `/home/sptg/works/satnusa/SPEAKER_GUIDE.md`
- Quick Reference: `/home/sptg/works/satnusa/QUICK_REFERENCE.md`

**API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Community:**
- InfluxDB: https://community.influxdata.com
- n8n: https://community.n8n.io
- Qdrant: https://qdrant.tech/documentation

---

**🎉 Congratulations! Your predictive maintenance system is live! 🎉**

---

*Generated: 2025-11-12*  
*Version: 1.0.0*  
*Support: Check TROUBLESHOOTING section above*
