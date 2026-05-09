# 🔧 MQTT Workflow Activation Fix

## Problem
The workflow shows "Connection closed" error when trying to activate the MQTT Trigger.

## Root Cause
The workflow references an MQTT credential that either:
1. Doesn't exist in n8n
2. Is configured incorrectly  
3. Has the wrong connection settings

## Solution Steps

### 1. Create MQTT Credential in n8n

1. **Open n8n**: http://localhost:5678
   - Username: `admin`
   - Password: `admin123`

2. **Go to Credentials**:
   - Click "Credentials" in the left sidebar
   - Click "New" or the "+" button

3. **Create MQTT Credential**:
   - Search for and select **"MQTT"**
   - Fill in the exact values:

   | Field | Value | Notes |
   |-------|-------|-------|
   | **Credential name** | `MQTT Broker` | Must match workflow exactly |
   | **Host** | `mosquitto` | Container name, NOT localhost |
   | **Port** | `1883` | Standard MQTT port |
   | **Username** | (leave empty) | Anonymous access enabled |
   | **Password** | (leave empty) | Anonymous access enabled |
   | **Protocol** | `MQTT` | Default selection |
   | **Clean Session** | `true` | Default |
   | **Client ID** | (leave empty) | Auto-generated |

4. **Save the credential**

### 2. Test MQTT Connection

Before activating the workflow, test the MQTT broker:

```bash
# Test from command line
docker exec satnusa_mosquitto mosquitto_sub -h localhost -p 1883 -t "shopfloor/sensors/+" &

# In another terminal, publish test data
docker exec satnusa_mosquitto mosquitto_pub -h localhost -p 1883 -t "shopfloor/sensors/motor1" -m '{"equipment_id":"MOTOR-01","temperature":65,"vibration_rms":0.5,"current":10.2,"acoustic_db":45}'
```

### 3. Verify Workflow Configuration

1. **Open the MQTT Ingestion workflow**
2. **Click on "MQTT Trigger" node**
3. **Verify credential is selected**:
   - In "Credential to connect with" dropdown
   - Should show "MQTT Broker"
   - If not, select it from the dropdown

4. **Check topic pattern**:
   - Should be: `shopfloor/sensors/+`
   - The `+` is a wildcard for any equipment ID

### 4. Activate Workflow

1. **Save the workflow** (Ctrl+S)
2. **Click "Activate" button** (top right)
3. **Check for errors**

### 5. Test End-to-End

Once activated, test the complete flow:

```bash
# Publish sensor data
docker exec satnusa_mosquitto mosquitto_pub -h localhost -p 1883 \
  -t "shopfloor/sensors/motor1" \
  -m '{
    "equipment_id": "MOTOR-01",
    "equipment_type": "motor", 
    "temperature": 75.5,
    "vibration_rms": 2.1,
    "current": 12.3,
    "acoustic_db": 65,
    "operating_hours": 1500,
    "health_score": 85
  }'
```

Check in n8n:
- Go to "Executions" tab
- Should see successful execution
- Click on execution to see data flow

## Troubleshooting

### Error: "Could not connect to MQTT broker"
- **Check credential configuration** (host must be `mosquitto`)
- **Verify MQTT broker is running**: `docker ps | grep mosquitto`
- **Test connectivity**: `docker exec satnusa_n8n ping mosquitto`

### Error: "Credential not found"
- **Delete and recreate credential** with exact name "MQTT Broker"
- **Refresh the workflow page** (Ctrl+R)
- **Re-select credential** in MQTT Trigger node

### Error: "Connection timeout"
- **Check firewall/network**: MQTT port 1883 should be accessible
- **Verify Docker network**: Both containers should be in `satnusa_predictive_maintenance` network

### Workflow activates but no data flows
- **Check MQTT topic**: Make sure publishing to `shopfloor/sensors/XXXX`
- **Verify JSON format**: Must be valid JSON with required fields
- **Check n8n executions**: Look for parsing errors in "Executions" tab

## Network Test Commands

```bash
# Test MQTT from outside containers
mosquitto_pub -h localhost -p 1883 -t "test/topic" -m "hello"

# Test from n8n container
docker exec satnusa_n8n nc -zv mosquitto 1883

# Test from mosquitto container
docker exec satnusa_mosquitto mosquitto_pub -h localhost -p 1883 -t "test" -m "test"

# Check Docker network
docker network inspect satnusa_predictive_maintenance
```

## Expected Workflow Flow

1. **MQTT Trigger** receives sensor data from `shopfloor/sensors/+`
2. **Parse Sensor Data** extracts and formats the JSON payload
3. **Send to API** forwards data to FastAPI endpoint (if running)
4. **Store in InfluxDB** writes time-series data directly to InfluxDB

## Success Indicators

✅ Workflow shows "Active" status (green)  
✅ No error messages in workflow  
✅ MQTT test messages trigger executions  
✅ Data appears in n8n execution logs  
✅ Data reaches InfluxDB (check via UI)  

---

**Next Steps After Fix:**
1. Configure other credentials (InfluxDB, Gemini, Qdrant)
2. Activate remaining workflows
3. Test complete sensor data flow
4. Monitor executions for errors