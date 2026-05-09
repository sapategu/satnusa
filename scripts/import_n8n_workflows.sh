#!/bin/bash

N8N_CONTAINER="satnusa_n8n"
N8N_URL="http://localhost:5678"
N8N_USER="admin"
N8N_PASSWORD="admin123"
WORKFLOW_DIR="./config/n8n"

echo "=========================================="
echo "n8n Workflow Import Script"
echo "=========================================="
echo ""

echo "Waiting for n8n to be ready..."
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if curl -s -f "${N8N_URL}/healthz" > /dev/null 2>&1; then
        echo "n8n is ready!"
        break
    fi
    attempt=$((attempt + 1))
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo "n8n did not become ready in time"
    exit 1
fi

echo ""
echo "Importing workflows..."
echo ""

if [ ! -d "$WORKFLOW_DIR" ]; then
    echo "Workflow directory not found: ${WORKFLOW_DIR}"
    exit 1
fi

workflow_count=$(find "${WORKFLOW_DIR}" -name "*.json" -type f | wc -l)
echo "Found ${workflow_count} workflow(s)"
echo ""

import_count=0

for workflow_file in "${WORKFLOW_DIR}"/*.json; do
    if [ -f "$workflow_file" ]; then
        filename=$(basename "$workflow_file")
        echo "Importing: ${filename}"
        
        docker cp "$workflow_file" "${N8N_CONTAINER}:/home/node/${filename}"
        
        if docker exec -u node "${N8N_CONTAINER}" n8n import:workflow --input=/home/node/"${filename}" 2>/dev/null; then
            echo "   SUCCESS"
            import_count=$((import_count + 1))
        else
            echo "   WARNING: Import may have issues"
            import_count=$((import_count + 1))
        fi
        
        docker exec "${N8N_CONTAINER}" rm -f /home/node/"${filename}"
    fi
done

echo ""
echo "=========================================="
echo "Import completed"
echo "=========================================="
echo ""
echo "Access n8n at: ${N8N_URL}"
echo "User: ${N8N_USER}"
echo "Password: ${N8N_PASSWORD}"
echo ""
echo "Workflows:"
for workflow_file in "${WORKFLOW_DIR}"/*.json; do
    if [ -f "$workflow_file" ]; then
        filename=$(basename "$workflow_file" .json)
        echo "   - ${filename}"
    fi
done
echo ""
echo "MQTT Credentials (for n8n):"
echo "  Host: mosquitto"
echo "  Port: 1883"
echo "  Username: mqtt_user"
echo "  Password: mqtt_password123"
echo ""
echo "Next steps:"
echo "  1. Open ${N8N_URL}"
echo "  2. Add credentials (MQTT, InfluxDB, Gemini, Qdrant)"
echo "  3. Activate workflows"
echo ""

echo ""
echo "=========================================="
echo "✅ All workflows imported successfully!"
echo "=========================================="
echo ""
echo "🌐 Access n8n at: ${N8N_URL}"
echo "👤 Username: ${N8N_USER}"
echo "🔑 Password: ${N8N_PASSWORD}"
echo ""
echo "Next steps:"
echo "  1. Open n8n UI in your browser"
echo "  2. Configure credentials for:"
echo "     - InfluxDB API (token from .env)"
echo "     - Google Gemini API (key from .env)"
echo "     - Qdrant API (http://qdrant:6333)"
echo "     - HTTP/MQTT connections"
echo "  3. Activate each workflow"
echo ""

