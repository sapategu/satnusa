# n8n MQTT Credential Setup Guide

## Quick Start

All 4 workflows have been imported into n8n. Now you need to add the MQTT credential for the workflows to work properly.

## MQTT Broker Details

The Mosquitto MQTT broker is running in the Docker container with the following configuration:

```
Host: mosquitto (or localhost)
Port: 1883
Username: mqtt_user
Password: mqtt_password123
Protocol: MQTT
```

## Adding MQTT Credential to n8n

### Step 1: Open n8n UI
- Go to: http://localhost:5678
- Username: admin
- Password: admin123

### Step 2: Add Credentials
1. Click on **Credentials** in the left sidebar
2. Click **New** (or the + button)
3. Search for and select **MQTT**

### Step 3: Configure MQTT Credential

Fill in the following values:

| Field | Value |
|-------|-------|
| **Credential Name** | `MQTT Broker` |
| **Host** | `mosquitto` |
| **Port** | `1883` |
| **Username** | `mqtt_user` |
| **Password** | `mqtt_password123` |
| **Protocol** | MQTT (default) |
| **CA Certificate** | (leave empty) |
| **Client Certificate** | (leave empty) |
| **Client Key** | (leave empty) |

Click **Save**

### Step 4: Verify Credential in Workflows

The **MQTT Ingestion** workflow should now be able to connect to the MQTT broker:

1. Open the workflow: "Sensor Data Ingestion from MQTT"
2. Click on the **MQTT Trigger** node
3. In the "Credential to connect with" field, select **MQTT Broker** (the credential you just created)
4. Click **Save**

## Other Credentials Needed

Besides MQTT, you'll also need to configure:

### 1. **InfluxDB Credential**
```
URL: http://influxdb:8086
Token: your-super-secret-auth-token
Organization: satnusa
Bucket: predictive_maintenance
```

### 2. **Google Gemini API Credential**
```
API Key: (your GOOGLE_API_KEY from .env)
```

### 3. **Qdrant API Credential**
```
URL: http://qdrant:6333
API Key: (optional, if Qdrant requires auth)
```

### 4. **HTTP Request** (for FastAPI calls)
```
URL: http://host.docker.internal:8000 (if running API on host)
or http://api:8000 (if API is containerized)
```

## Activating Workflows

Once credentials are configured:

1. Go to each workflow
2. Click the **Activate** button (top right)
3. You'll see a green checkmark when active

## Workflows Overview

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| **MQTT Ingestion** | MQTT Trigger | Listens for sensor data from MQTT topics |
| **Scheduled Predictions** | Every 15 minutes | Runs predictive models on collected data |
| **AI Agent Analysis** | Every 30 minutes | Generates AI-powered maintenance insights |
| **Equipment Q&A** | Webhook | Interactive equipment questions via API |

## Testing MQTT Connection

To test if MQTT is working:

```bash
# In a new terminal, subscribe to MQTT topic
mosquitto_sub -h localhost -p 1883 -u mqtt_user -P mqtt_password123 -t "shopfloor/sensors/+"

# In another terminal, publish test message
mosquitto_pub -h localhost -p 1883 -u mqtt_user -P mqtt_password123 -t "shopfloor/sensors/motor1" -m '{"equipment_id":"motor1","temperature":65,"vibration_rms":0.5}'
```

## Environment Variables in Docker

The MQTT credentials are also available as environment variables in n8n container:

```
MQTT_BROKER=mosquitto
MQTT_PORT=1883
MQTT_USERNAME=mqtt_user
MQTT_PASSWORD=mqtt_password123
```

These can be referenced in nodes using `$env` syntax if needed.

## Troubleshooting

### "Connection failed"
- Check that mosquitto container is running: `docker ps | grep mosquitto`
- Verify credentials are correct
- Test with mosquitto_sub command above

### "Credential not found"
- Make sure you created the MQTT credential and named it "MQTT Broker"
- Refresh the workflow page (Ctrl+R)

### "Cannot activate workflow"
- Check that all nodes have required credentials configured
- Look for red warning icons on nodes

## Next Steps

1. ✅ Import workflows (done)
2. ✅ Setup MQTT credential (this guide)
3. ⏭️ Setup other credentials (InfluxDB, Gemini, Qdrant, HTTP)
4. ⏭️ Activate all workflows
5. ⏭️ Send test MQTT messages to trigger workflows
6. ⏭️ Monitor execution in n8n UI

---

For more help, see:
- Main README: `../README.md`
- Setup Guide: `../docs/steps.md`
- n8n Official Docs: https://docs.n8n.io
