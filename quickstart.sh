#!/bin/bash
# Quick start script for the predictive maintenance system

set -e

echo "========================================"
echo "Predictive Maintenance Quick Start"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY"
    echo ""
fi

# Start Docker services
echo "🚀 Starting Docker services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo ""
echo "🔍 Checking service status..."
docker-compose ps

echo ""
echo "========================================"
echo "✅ Services are running!"
echo "========================================"
echo ""
echo "Service URLs:"
echo "  📊 InfluxDB:  http://localhost:8086"
echo "  📈 Grafana:   http://localhost:3000 (admin/admin)"
echo "  🔄 n8n:       http://localhost:5678 (admin/admin123)"
echo "  🌐 API:       http://localhost:8000"
echo "  📡 MQTT:      localhost:1883"
echo ""
echo "Next steps:"
echo "  1. Install Python dependencies: pip install -e ."
echo "  2. Run full pipeline: python main_pipeline.py --mode full --duration 10"
echo "  3. Open Grafana and import dashboard: config/grafana/dashboard_predictive_maintenance.json"
echo "  4. Access API docs: http://localhost:8000/docs"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f"
echo ""
