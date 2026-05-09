"""
FastAPI REST API for Predictive Maintenance
Provides endpoints for predictions, health monitoring, and data ingestion
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import pandas as pd
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings
from models.predictive_models import (
    AnomalyDetectionModel,
    RULPredictionModel,
    FailureClassificationModel
)
from database.influxdb_handler import InfluxDBHandler

# Initialize FastAPI
app = FastAPI(
    title="Predictive Maintenance API",
    description="REST API for equipment health monitoring and predictive maintenance",
    version="1.0.0"
)

# CORS middleware for n8n integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instances
anomaly_model = AnomalyDetectionModel()
rul_model = RULPredictionModel()
failure_model = FailureClassificationModel()
db_handler = None

# Load models on startup
@app.on_event("startup")
async def startup_event():
    """Load models and initialize database connection"""
    global db_handler
    
    print("\n🚀 Starting Predictive Maintenance API...")
    
    # Load trained models
    try:
        model_dir = settings.MODEL_PATH
        
        if os.path.exists(f"{model_dir}/anomaly_detection_model.pkl"):
            anomaly_model.load(f"{model_dir}/anomaly_detection_model.pkl")
            print("✅ Anomaly detection model loaded")
        else:
            print("⚠️  Anomaly model not found. Train first!")
        
        if os.path.exists(f"{model_dir}/rul_prediction_model.pkl"):
            rul_model.load(f"{model_dir}/rul_prediction_model.pkl")
            print("✅ RUL prediction model loaded")
        else:
            print("⚠️  RUL model not found. Train first!")
        
        if os.path.exists(f"{model_dir}/failure_classification_model.pkl"):
            failure_model.load(f"{model_dir}/failure_classification_model.pkl")
            print("✅ Failure classification model loaded")
        else:
            print("⚠️  Failure model not found. Train first!")
    
    except Exception as e:
        print(f"⚠️  Error loading models: {e}")
    
    # Initialize database
    try:
        db_handler = InfluxDBHandler()
        print("✅ Database connection established")
    except Exception as e:
        print(f"⚠️  Database connection failed: {e}")
    
    print("✅ API ready!\n")


# Pydantic models for request/response
class SensorReading(BaseModel):
    """Single sensor reading"""
    timestamp: Optional[str] = Field(default_factory=lambda: datetime.now().isoformat())
    equipment_id: str = Field(..., description="Equipment identifier")
    equipment_type: str = Field(..., description="Equipment type: motor, pump, bearing, production_line")
    vibration_rms: float = Field(..., ge=0, description="Vibration RMS (mm/s)")
    temperature: float = Field(..., ge=0, le=200, description="Temperature (°C)")
    current: float = Field(..., ge=0, description="Current draw (A)")
    acoustic_db: float = Field(..., ge=0, le=120, description="Acoustic level (dB)")
    operating_hours: Optional[float] = Field(default=0, ge=0, description="Total operating hours")
    health_score: Optional[float] = Field(default=100, ge=0, le=100, description="Current health score")
    
    class Config:
        schema_extra = {
            "example": {
                "equipment_id": "MOTOR-01",
                "equipment_type": "motor",
                "vibration_rms": 1.5,
                "temperature": 45.0,
                "current": 12.0,
                "acoustic_db": 55.0,
                "operating_hours": 1000.0,
                "health_score": 85.0
            }
        }


class PredictionResponse(BaseModel):
    """Prediction response"""
    equipment_id: str
    timestamp: str
    anomaly_detected: bool
    anomaly_probability: float
    rul_hours: float
    rul_days: float
    failure_type: str
    failure_confidence: float
    maintenance_recommended: bool
    risk_level: str  # low, medium, high, critical


class HealthSummary(BaseModel):
    """Equipment health summary"""
    equipment_id: str
    equipment_type: str
    current_health_score: float
    status: str  # healthy, warning, critical
    last_updated: str


# API Endpoints
@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Predictive Maintenance API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "predict": "/predict",
            "batch_predict": "/predict/batch",
            "ingest": "/ingest/sensor",
            "equipment_summary": "/equipment/summary",
            "equipment_health": "/equipment/{equipment_id}/health"
        }
    }


@app.get("/health")
async def health_check():
    """API health check"""
    return {
        "status": "healthy",
        "models": {
            "anomaly": anomaly_model.is_trained,
            "rul": rul_model.is_trained,
            "failure": failure_model.is_trained
        },
        "database": db_handler is not None,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/ingest/sensor", status_code=201)
async def ingest_sensor_data(
    reading: SensorReading,
    background_tasks: BackgroundTasks
):
    """
    Ingest sensor data and store in InfluxDB
    
    This endpoint is called by n8n workflows or IoT devices
    """
    if db_handler is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    # Convert to dictionary
    data = reading.dict()
    
    # Add computed fields
    data['is_anomaly'] = data['health_score'] < 70
    data['maintenance_due'] = data['health_score'] < 50
    
    # Store in database (background task)
    background_tasks.add_task(db_handler.write_sensor_data, data)
    
    return {
        "message": "Sensor data received",
        "equipment_id": reading.equipment_id,
        "timestamp": data['timestamp']
    }


@app.post("/ingest/batch", status_code=201)
async def ingest_batch_sensor_data(
    readings: List[SensorReading],
    background_tasks: BackgroundTasks
):
    """Ingest multiple sensor readings in batch"""
    if db_handler is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    data_list = []
    for reading in readings:
        data = reading.dict()
        data['is_anomaly'] = data['health_score'] < 70
        data['maintenance_due'] = data['health_score'] < 50
        data_list.append(data)
    
    # Store in database (background task)
    background_tasks.add_task(db_handler.write_batch_sensor_data, data_list)
    
    return {
        "message": "Batch data received",
        "count": len(readings),
        "timestamp": datetime.now().isoformat()
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict_single(reading: SensorReading):
    """
    Run predictions on single sensor reading
    
    Returns: Anomaly detection, RUL, and failure type predictions
    """
    if not all([anomaly_model.is_trained, rul_model.is_trained, failure_model.is_trained]):
        raise HTTPException(status_code=503, detail="Models not trained yet")
    
    # Convert to DataFrame
    df = pd.DataFrame([reading.dict()])
    
    try:
        # Run predictions
        anomaly_result = anomaly_model.predict(df)
        rul_result = rul_model.predict(df)
        failure_result = failure_model.predict(df)
        
        # Combine results
        anomaly_detected = bool(anomaly_result['is_anomaly'][0])
        anomaly_prob = float(anomaly_result['anomaly_probability'][0])
        rul_hours = float(rul_result['rul_hours'][0])
        rul_days = float(rul_result['rul_days'][0])
        failure_type = failure_result['failure_type'][0]
        failure_conf = float(failure_result['confidence'][0])
        
        # Determine risk level
        if anomaly_prob > 0.8 or rul_days < 7:
            risk_level = "critical"
        elif anomaly_prob > 0.6 or rul_days < 14:
            risk_level = "high"
        elif anomaly_prob > 0.4 or rul_days < 30:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Maintenance recommendation
        maintenance_recommended = (risk_level in ["critical", "high"]) or (rul_days < 14)
        
        response = PredictionResponse(
            equipment_id=reading.equipment_id,
            timestamp=reading.timestamp or datetime.now().isoformat(),
            anomaly_detected=anomaly_detected,
            anomaly_probability=round(anomaly_prob, 3),
            rul_hours=round(rul_hours, 2),
            rul_days=round(rul_days, 2),
            failure_type=failure_type,
            failure_confidence=round(failure_conf, 3),
            maintenance_recommended=maintenance_recommended,
            risk_level=risk_level
        )
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


@app.post("/predict/batch")
async def predict_batch(readings: List[SensorReading]):
    """Run predictions on multiple sensor readings"""
    if not all([anomaly_model.is_trained, rul_model.is_trained, failure_model.is_trained]):
        raise HTTPException(status_code=503, detail="Models not trained yet")
    
    results = []
    df = pd.DataFrame([r.dict() for r in readings])
    
    try:
        # Run predictions
        anomaly_result = anomaly_model.predict(df)
        rul_result = rul_model.predict(df)
        failure_result = failure_model.predict(df)
        
        # Combine results
        for i, reading in enumerate(readings):
            anomaly_detected = bool(anomaly_result['is_anomaly'][i])
            anomaly_prob = float(anomaly_result['anomaly_probability'][i])
            rul_hours = float(rul_result['rul_hours'][i])
            rul_days = float(rul_result['rul_days'][i])
            failure_type = failure_result['failure_type'][i]
            failure_conf = float(failure_result['confidence'][i])
            
            # Risk level
            if anomaly_prob > 0.8 or rul_days < 7:
                risk_level = "critical"
            elif anomaly_prob > 0.6 or rul_days < 14:
                risk_level = "high"
            elif anomaly_prob > 0.4 or rul_days < 30:
                risk_level = "medium"
            else:
                risk_level = "low"
            
            results.append({
                "equipment_id": reading.equipment_id,
                "anomaly_detected": anomaly_detected,
                "anomaly_probability": round(anomaly_prob, 3),
                "rul_hours": round(rul_hours, 2),
                "rul_days": round(rul_days, 2),
                "failure_type": failure_type,
                "failure_confidence": round(failure_conf, 3),
                "risk_level": risk_level,
                "maintenance_recommended": risk_level in ["critical", "high"]
            })
        
        return {"predictions": results, "count": len(results)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch prediction error: {str(e)}")


@app.get("/equipment/summary")
async def get_equipment_summary():
    """Get summary of all equipment health status"""
    if db_handler is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        df = db_handler.get_equipment_health_summary()
        
        if df.empty:
            return {"equipment": [], "count": 0}
        
        summary = []
        for _, row in df.iterrows():
            health_score = row.get('health_score', 100)
            
            if health_score > 80:
                status = "healthy"
            elif health_score > 50:
                status = "warning"
            else:
                status = "critical"
            
            summary.append({
                "equipment_id": row.get('equipment_id', 'unknown'),
                "health_score": round(health_score, 2),
                "status": status,
                "maintenance_due": row.get('maintenance_due', False)
            })
        
        return {"equipment": summary, "count": len(summary)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching summary: {str(e)}")


@app.get("/equipment/{equipment_id}/health")
async def get_equipment_health(equipment_id: str, hours: int = 24):
    """Get detailed health metrics for specific equipment"""
    if db_handler is None:
        raise HTTPException(status_code=503, detail="Database not available")
    
    try:
        df = db_handler.query_recent_data(equipment_id=equipment_id, hours=hours)
        
        if df.empty:
            raise HTTPException(status_code=404, detail="Equipment not found or no data")
        
        # Calculate statistics
        latest = df.iloc[-1]
        
        stats = {
            "equipment_id": equipment_id,
            "equipment_type": latest.get('equipment_type', 'unknown'),
            "data_points": len(df),
            "time_range_hours": hours,
            "current_metrics": {
                "vibration_rms": round(latest.get('vibration_rms', 0), 3),
                "temperature": round(latest.get('temperature', 0), 2),
                "current": round(latest.get('current', 0), 2),
                "acoustic_db": round(latest.get('acoustic_db', 0), 1),
                "health_score": round(latest.get('health_score', 0), 2),
            },
            "statistics": {
                "vibration_mean": round(df['vibration_rms'].mean(), 3),
                "vibration_max": round(df['vibration_rms'].max(), 3),
                "temperature_mean": round(df['temperature'].mean(), 2),
                "temperature_max": round(df['temperature'].max(), 2),
            },
            "last_updated": latest.get('timestamp', datetime.now()).isoformat() if hasattr(latest.get('timestamp', None), 'isoformat') else str(latest.get('timestamp', 'N/A'))
        }
        
        return stats
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching health data: {str(e)}")


@app.get("/models/feature-importance")
async def get_feature_importance():
    """Get feature importance from trained models"""
    if not anomaly_model.is_trained:
        raise HTTPException(status_code=503, detail="Models not trained yet")
    
    importance = anomaly_model.get_feature_importance(top_n=15)
    
    return {
        "features": importance.to_dict('records'),
        "model": "anomaly_detection"
    }


# Run with: uvicorn api:app --reload --host 0.0.0.0 --port 8000
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
