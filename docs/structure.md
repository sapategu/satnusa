# Project Structure

```
satnusa/
├── src/                           # Source code
│   ├── sensors/                   # Sensor simulation
│   │   ├── simulator.py          # Advanced sensor simulation with degradation
│   │   └── __init__.py
│   ├── database/                  # Data storage
│   │   ├── influxdb_handler.py   # InfluxDB integration
│   │   └── __init__.py
│   ├── models/                    # ML models
│   │   ├── predictive_models.py  # Anomaly, RUL, Failure classification
│   │   └── __init__.py
│   ├── ai/                        # AI assistant
│   │   ├── assistant.py          # LangChain-based maintenance assistant
│   │   └── __init__.py
│   ├── api/                       # REST API
│   │   └── main.py               # FastAPI endpoints
│   └── config.py                  # Configuration management
│
├── config/                        # Configuration files
│   ├── grafana/                   # Grafana dashboards
│   │   └── dashboard_predictive_maintenance.json
│   ├── n8n/                       # n8n workflows
│   │   ├── workflow_scheduled_predictions.json
│   │   └── workflow_mqtt_ingestion.json
│   └── mosquitto/                 # MQTT broker config
│       └── mosquitto.conf
│
├── compose/                       # Individual Docker compose files (legacy)
│   ├── grafana/
│   ├── influxdb/
│   ├── n8n/
│   ├── portainer/
│   └── proxy/
│
├── data/                          # Data directory
│   └── Production_Planning_AI_Dataset_3000.csv
│
├── models/                        # Trained model storage
│   ├── anomaly_model.joblib      # (generated after training)
│   ├── rul_model.joblib          # (generated after training)
│   └── failure_model.joblib      # (generated after training)
│
├── docker-compose.yml             # Complete stack deployment
├── Dockerfile                     # API container
├── pyproject.toml                 # Python dependencies
├── .env.example                   # Environment variables template
│
├── main_pipeline.py               # Main orchestration script
├── workshop_training.py           # Interactive training workshop
├── quickstart.sh                  # Quick start script
├── test_data.json                 # Test data for API
│
├── README.md                      # Complete documentation
└── PROJECT_STRUCTURE.md           # This file
```

## Component Description

### Core Modules

#### 1. **Sensor Simulation** (`src/sensors/`)
- **Purpose**: Generate realistic sensor data with degradation patterns
- **Features**:
  - Multiple equipment types (motor, pump, bearing, production line)
  - 4 sensor types (vibration, temperature, current, acoustic)
  - Realistic degradation over time
  - Anomaly injection for testing
  - Configurable sampling rates

#### 2. **Database Layer** (`src/database/`)
- **Purpose**: Time-series data storage and retrieval
- **Features**:
  - InfluxDB 2.x integration
  - Batch and single-point writes
  - Optimized queries for ML training
  - Health summary aggregations

#### 3. **ML Models** (`src/models/`)
- **Purpose**: Predictive maintenance machine learning
- **Models**:
  - **Anomaly Detection**: Binary classification (normal vs abnormal)
  - **RUL Prediction**: Regression for remaining useful life
  - **Failure Classification**: Multi-class (bearing failure, overheating, etc.)
- **Features**:
  - Advanced feature engineering (25+ features)
  - RandomForest implementation
  - Model persistence (joblib)
  - Feature importance analysis

#### 4. **AI Assistant** (`src/ai/`)
- **Purpose**: LLM-powered maintenance insights
- **Features**:
  - Automated report generation
  - Root cause analysis
  - Maintenance procedure recommendations
  - Knowledge base (RAG)
  - Natural language Q&A

#### 5. **REST API** (`src/api/`)
- **Purpose**: Production-ready API endpoints
- **Features**:
  - FastAPI framework
  - Automatic OpenAPI documentation
  - Background task processing
  - CORS support for n8n integration
  - Health monitoring endpoints

### Configuration Files

#### Docker Compose
- **Full Stack**: `docker-compose.yml` - All services in one file
- **Individual**: `compose/*` - Legacy individual services

#### Grafana
- Pre-configured dashboard JSON
- 7 panels covering all sensors
- Alert thresholds
- Real-time updates

#### n8n Workflows
- **Scheduled Predictions**: Run predictions every 15 minutes
- **MQTT Ingestion**: Process incoming sensor data
- Alert routing and AI report generation

### Scripts

#### `main_pipeline.py`
- **Purpose**: Main orchestration script
- **Modes**:
  - `simulate`: Generate sensor data
  - `train`: Train ML models
  - `predict`: Run predictions
  - `full`: Complete pipeline

#### `workshop_training.py`
- **Purpose**: Interactive training for participants
- **Modules**:
  1. Sensor data basics
  2. Time-series database
  3. ML model training
  4. AI assistant

#### `quickstart.sh`
- **Purpose**: One-command startup
- **Actions**:
  - Check Docker
  - Create .env
  - Start services
  - Display URLs

## Data Flow

```
Sensors (Real/Simulated)
    ↓
MQTT Broker
    ↓
┌────┴────┐
│         │
n8n    InfluxDB ← API (ingestion)
│         ↓
│    Grafana (visualization)
│         ↓
│    ML Models (training data)
│         ↓
└→ API (predictions)
    ↓
AI Assistant (reports)
    ↓
n8n (alerts & automation)
```

## File Dependencies

```
main_pipeline.py
├── src/sensors/simulator.py
├── src/database/influxdb_handler.py
├── src/models/predictive_models.py
└── src/config.py

src/api/main.py
├── src/models/predictive_models.py
├── src/database/influxdb_handler.py
└── src/config.py

src/ai/assistant.py
├── langchain_openai
└── src/config.py

src/models/predictive_models.py
├── sklearn.ensemble
├── sklearn.preprocessing
└── src/sensors/simulator.py (for training data)
```

## Environment Variables

Required in `.env`:
```bash
# InfluxDB
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=your-super-secret-auth-token
INFLUXDB_ORG=satnusa
INFLUXDB_BUCKET=predictive_maintenance

# MQTT
MQTT_BROKER=localhost
MQTT_PORT=1883

# API
API_HOST=0.0.0.0
API_PORT=8000

# OpenAI (optional)
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini

# Paths
MODEL_PATH=./models
TRAINING_DATA_PATH=./data/training
```

## Port Allocations

| Service | Port | Purpose |
|---------|------|---------|
| API | 8000 | REST API |
| InfluxDB | 8086 | Database |
| Grafana | 3000 | Dashboards |
| n8n | 5678 | Workflows |
| MQTT | 1883 | Messaging |
| MQTT WS | 9001 | WebSockets |

## Model Files

Generated after training:
- `models/anomaly_model.joblib` (~1-5 MB)
- `models/rul_model.joblib` (~1-5 MB)
- `models/failure_model.joblib` (~1-5 MB)

Each contains:
- Trained RandomForest model
- StandardScaler for features
- Feature column names
- Training metadata

## Docker Volumes

Persistent data storage:
- `influxdb_data`: Time-series database
- `influxdb_config`: InfluxDB configuration
- `grafana_data`: Dashboards and settings
- `n8n_data`: Workflow definitions
- `mosquitto_data`: MQTT persistence
- `mosquitto_logs`: MQTT logs

## Extension Points

### Adding New Equipment Types
1. Update `src/config.py` - Add to `EQUIPMENT_TYPES`
2. Update `src/sensors/simulator.py` - Add baselines in `_set_baselines()`
3. Retrain models with new data

### Adding New Sensors
1. Update `SensorSimulator` class with new `generate_*()` method
2. Update `read_sensors()` to include new sensor
3. Update API models (`SensorReading`)
4. Update InfluxDB schema
5. Update Grafana dashboard

### Adding New ML Models
1. Create model class in `src/models/predictive_models.py`
2. Implement `train()` and `predict()` methods
3. Add to API endpoints
4. Update n8n workflows

### Custom AI Knowledge
1. Edit `src/ai/assistant.py`
2. Update `_build_knowledge_base()` method
3. Add equipment-specific documentation

## Testing

### Unit Tests
```bash
# Test sensor simulation
python -m src.sensors.simulator

# Test database
python -m src.database.influxdb_handler

# Test models
python -m src.models.predictive_models

# Test AI assistant
python -m src.ai.assistant
```

### Integration Tests
```bash
# Full pipeline
python main_pipeline.py --mode full --duration 5

# API tests
curl http://localhost:8000/health
```

### Workshop
```bash
# Interactive training
python workshop_training.py
```

## Deployment Checklist

- [ ] Environment variables configured (`.env`)
- [ ] Docker services running
- [ ] InfluxDB initialized
- [ ] Training data generated
- [ ] Models trained
- [ ] API accessible
- [ ] Grafana dashboard imported
- [ ] n8n workflows imported
- [ ] MQTT broker accessible
- [ ] (Optional) OpenAI API key configured

## Support

For issues or questions:
1. Check logs: `docker-compose logs [service]`
2. Review README.md troubleshooting section
3. Check GitHub issues
4. Contact: your-support-email@domain.com
