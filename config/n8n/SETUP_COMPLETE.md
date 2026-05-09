# n8n Workflows - Setup Complete ✅

## Status Summary

### Workflows Imported Successfully
✅ workflow_ai_agent_analysis.json - AI Agent Intelligent Maintenance Analysis  
✅ workflow_ai_agent_qa.json - AI Agent Interactive Equipment Q&A  
✅ workflow_mqtt_ingestion.json - Sensor Data Ingestion from MQTT  
✅ workflow_scheduled_predictions.json - Predictive Maintenance Scheduled Predictions  

## Docker Compose Updates

### MQTT Broker (Mosquitto)
The docker-compose.yml has been updated with MQTT authentication:

```yaml
mosquitto:
  environment:
    - MOSQUITTO_USERNAME=mqtt_user
    - MOSQUITTO_PASSWORD=mqtt_password123
```

### n8n Service
Environment variables added for easy credential configuration:

```yaml
n8n:
  environment:
    - MQTT_BROKER=mosquitto
    - MQTT_PORT=1883
    - MQTT_USERNAME=mqtt_user
    - MQTT_PASSWORD=mqtt_password123
    - INFLUXDB_TOKEN=your-super-secret-auth-token
    - INFLUXDB_ORG=satnusa
    - INFLUXDB_BUCKET=predictive_maintenance
    - INFLUXDB_URL=http://influxdb:8086
    - QDRANT_URL=http://qdrant:6333
    - GOOGLE_API_KEY=${GOOGLE_API_KEY:-}
```

## Access Information

| Service | URL | User | Password |
|---------|-----|------|----------|
| **n8n** | http://localhost:5678 | admin | admin123 |
| **Grafana** | http://localhost:3000 | admin | admin |
| **InfluxDB** | http://localhost:8086 | admin | adminpassword123 |
| **Qdrant** | http://localhost:6333 | - | - |
| **MQTT** | mosquitto:1883 | mqtt_user | mqtt_password123 |

## Next Steps

### 1. Add MQTT Credential (IMPORTANT!)
See `MQTT_SETUP.md` for detailed instructions.

Quick steps:
1. Open n8n: http://localhost:5678
2. Go to Credentials → New
3. Select MQTT and add:
   - Host: `mosquitto`
   - Port: `1883`
   - Username: `mqtt_user`
   - Password: `mqtt_password123`
4. Name it "MQTT Broker"

### 2. Configure Other Credentials
- InfluxDB credential for workflows to store/read data
- Google Gemini API for AI agent workflows
- Qdrant API for knowledge base lookups

### 3. Activate Workflows
Once credentials are configured, activate each workflow by clicking the Activate button.

### 4. Test MQTT Integration
```bash
# Publish test sensor data
mosquitto_pub -h localhost -p 1883 -u mqtt_user -P mqtt_password123 \
  -t "shopfloor/sensors/motor1" \
  -m '{"equipment_id":"motor1","temperature":65,"vibration_rms":0.5}'
```

## Workflow Details

### 1. MQTT Ingestion
- **Trigger**: MQTT messages from `shopfloor/sensors/+`
- **Function**: Receives sensor data and parses it
- **Output**: Stores sensor data in InfluxDB
- **Status**: Ready (needs credential)

### 2. Scheduled Predictions
- **Trigger**: Every 15 minutes
- **Function**: Retrieves latest sensor data and runs ML predictions
- **Output**: Stores predictions in InfluxDB and sends alerts
- **Status**: Ready (needs credentials)

### 3. AI Agent Analysis
- **Trigger**: Every 30 minutes
- **Function**: Generates intelligent maintenance analysis using Gemini
- **Output**: Creates detailed maintenance reports
- **Status**: Ready (needs credentials)

### 4. Equipment Q&A
- **Trigger**: Webhook endpoint `/equipment-assistant`
- **Function**: Interactive Q&A about equipment using Gemini
- **Output**: Returns AI-powered answers via webhook
- **Status**: Ready (needs credentials)

## File Changes Made

### Docker Compose
- `docker-compose.yml` - Added MQTT credentials and n8n environment variables

### Workflow Files
- `workflow_mqtt_ingestion.json` - Added `"active": false`, removed invalid tags
- `workflow_scheduled_predictions.json` - Added `"active": false`, removed invalid tags
- `workflow_ai_agent_analysis.json` - Added `"active": false`, removed invalid tags
- `workflow_ai_agent_qa.json` - Added `"active": false`, removed invalid tags

### Scripts
- `scripts/import_n8n_workflows.sh` - Updated to use correct n8n import method with credentials output

### Documentation
- `config/n8n/MQTT_SETUP.md` - Complete MQTT credential setup guide
- `config/n8n/SETUP_COMPLETE.md` - This file

## Credential Summary

| Service | Host | Port | User | Pass |
|---------|------|------|------|------|
| MQTT | `mosquitto` | 1883 | mqtt_user | mqtt_password123 |
| InfluxDB | `influxdb` | 8086 | admin | adminpassword123 |
| Qdrant | `qdrant` | 6333 | - | - |
| n8n | localhost | 5678 | admin | admin123 |

## Troubleshooting

### Workflows won't activate
- Check all credentials are configured (MQTT, InfluxDB, Gemini, Qdrant)
- Look for red warning icons on nodes
- Verify node credentials are selected

### MQTT connection fails
- Ensure mosquitto container is running: `docker ps | grep mosquitto`
- Test connection: `mosquitto_sub -h localhost -p 1883 -u mqtt_user -P mqtt_password123 -t "test"`
- Check n8n logs: `docker logs satnusa_n8n`

### Data not flowing
- Verify MQTT messages are being published correctly
- Check InfluxDB has data: Open Influx UI and query the bucket
- Monitor workflow executions in n8n

## Starting Fresh

If you need to reimport workflows:

```bash
# Stop and remove n8n data
docker compose down -v
docker compose up -d

# Reimport workflows
bash scripts/import_n8n_workflows.sh
```

## Additional Resources

- [n8n Documentation](https://docs.n8n.io)
- [MQTT Node Docs](https://docs.n8n.io/integrations/builtin/network-protocols/mqtt/)
- [InfluxDB Setup](../docs/steps.md#step-8-influxdb-setup)
- [Main Setup Guide](../docs/steps.md)

---

**Status**: ✅ All workflows imported successfully!  
**Next**: Configure MQTT credential (see MQTT_SETUP.md)  
**Version**: November 12, 2025
