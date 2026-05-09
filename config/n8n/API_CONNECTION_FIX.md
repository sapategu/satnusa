# 🔧 n8n API Connection Fix

## Problem Solved ✅

The n8n workflows were failing to connect to the FastAPI service with error:
```
Problem in node 'Get Equipment Status'
The service refused the connection - perhaps it is offline
```

## Root Cause

The n8n workflows were trying to connect to `localhost:8000`, which doesn't work from within Docker containers. They need to use the Docker container name for internal network communication.

## Solution Applied

Updated all workflow JSON files to use the correct internal Docker network addresses:

### Before (❌ Wrong):
```json
"url": "http://localhost:8000/equipment/summary"
```

### After (✅ Correct):
```json
"url": "http://api:8000/equipment/summary"
```

## Files Updated

1. **workflow_mqtt_ingestion.json**
   - `http://localhost:8000/ingest/sensor` → `http://api:8000/ingest/sensor`

2. **workflow_scheduled_predictions.json**
   - `http://localhost:8000/equipment/summary` → `http://api:8000/equipment/summary`
   - `http://localhost:8000/predict` → `http://api:8000/predict`
   - `http://localhost:8000/ai/generate-report` → `http://api:8000/ai/generate-report`

3. **workflow_ai_agent_analysis.json**
   - `http://localhost:8000/equipment/summary` → `http://api:8000/equipment/summary`
   - `http://localhost:8000/predict` → `http://api:8000/predict`
   - `http://localhost:8000/equipment/{{equipment_id}}/health` → `http://api:8000/equipment/{{equipment_id}}/health`

4. **workflow_ai_agent_qa.json**
   - `http://localhost:8000/equipment/{{equipment_id}}/health` → `http://api:8000/equipment/{{equipment_id}}/health`
   - `http://localhost:8000/equipment/summary` → `http://api:8000/equipment/summary`

## Docker Network Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                Docker Network: predictive_maintenance       │
├─────────────────────────────────────────────────────────────┤
│ Container Name    │ Internal Address  │ External Port       │
├─────────────────────────────────────────────────────────────┤
│ satnusa_api       │ api:8000         │ localhost:8080      │
│ satnusa_n8n       │ n8n:5678         │ localhost:5678      │
│ satnusa_influxdb  │ influxdb:8086    │ localhost:8086      │
│ satnusa_grafana   │ grafana:3000     │ localhost:3000      │
│ satnusa_mosquitto │ mosquitto:1883   │ localhost:1883      │
│ satnusa_qdrant    │ qdrant:6333      │ localhost:6333      │
└─────────────────────────────────────────────────────────────┘
```

## Key Insights

1. **Internal vs External Addresses:**
   - **External:** Use `localhost:8080` from your browser/host machine
   - **Internal:** Use `api:8000` from within Docker containers (like n8n)

2. **Port Mapping:**
   - The API container exposes port `8000` internally
   - Docker maps it to port `8080` externally (`8080:8000`)
   - n8n must use the internal port `8000`

3. **Container Names:**
   - Docker Compose automatically creates DNS entries for container names
   - `satnusa_api` is accessible as `api` within the network
   - This is defined by the service name in `docker-compose.yml`

## Testing Connectivity

From n8n container:
```bash
docker exec satnusa_n8n wget -qO- http://api:8000/docs
```

From host machine:
```bash
curl http://localhost:8080/docs
```

## Verification Steps

1. **Check Container Status:**
   ```bash
   docker ps | grep satnusa
   ```

2. **Test API Endpoints:**
   ```bash
   curl http://localhost:8080/equipment/summary
   curl http://localhost:8080/docs
   ```

3. **Test Internal Network:**
   ```bash
   docker exec satnusa_n8n wget -qO- http://api:8000/equipment/summary
   ```

4. **Check n8n Workflows:**
   - Open http://localhost:5678
   - Execute any workflow with HTTP Request nodes
   - Should now connect successfully

## Next Steps

1. **✅ Workflows Re-imported:** All 4 workflows updated and imported
2. **🔧 Configure Credentials:** Set up MQTT, InfluxDB, Gemini API keys in n8n
3. **▶️ Activate Workflows:** Enable workflows in n8n UI
4. **🧪 Test End-to-End:** Run sensor simulation and verify data flow

## Status: ✅ RESOLVED

The n8n workflows can now successfully communicate with the FastAPI service using the correct Docker internal network addresses.

---

**Last Updated:** November 12, 2025  
**Fixed By:** Docker network address correction  
**Impact:** All HTTP Request nodes in n8n workflows now functional