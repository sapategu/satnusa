"""
Configuration Management
Centralized configuration for the entire system
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application Settings"""
    
    # InfluxDB Configuration
    INFLUXDB_URL: str = "http://localhost:8086"
    INFLUXDB_TOKEN: str = "your-super-secret-auth-token"
    INFLUXDB_ORG: str = "satnusa"
    INFLUXDB_BUCKET: str = "predictive_maintenance"
    
    # MQTT Configuration
    MQTT_BROKER: str = "localhost"
    MQTT_PORT: int = 1883
    MQTT_TOPIC_PREFIX: str = "shopfloor/sensors"
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # OpenAI Configuration for LangChain
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    
    # Google Gemini Configuration for LangChain
    GOOGLE_API_KEY: Optional[str] = None
    GOOGLE_MODEL: str = "gemini-1.5-flash"
    
    # Qdrant Configuration
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION: str = "maintenance_knowledge"
    
    # Model Configuration
    MODEL_PATH: str = "./models"
    TRAINING_DATA_PATH: str = "./data/training"
    
    # Sensor Configuration
    SENSOR_FREQUENCY_HZ: float = 10.0  # 10 Hz for vibration/acoustic
    SENSOR_SLOW_FREQUENCY_HZ: float = 1.0  # 1 Hz for temp/current
    
    # Equipment Configuration
    EQUIPMENT_TYPES: list = ["motor", "pump", "bearing", "production_line"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
