"""
InfluxDB Integration
Handles time-series data ingestion and retrieval
"""
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from datetime import datetime
from typing import Dict, List
import pandas as pd
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings


class InfluxDBHandler:
    """
    InfluxDB client for time-series data storage
    
    Teaching Points:
    - Time-series database for sensor data
    - Efficient querying for ML training
    - Data retention policies
    """
    
    def __init__(
        self,
        url: str = None,
        token: str = None,
        org: str = None,
        bucket: str = None
    ):
        self.url = url or settings.INFLUXDB_URL
        self.token = token or settings.INFLUXDB_TOKEN
        self.org = org or settings.INFLUXDB_ORG
        self.bucket = bucket or settings.INFLUXDB_BUCKET
        
        # Initialize client
        try:
            self.client = InfluxDBClient(
                url=self.url,
                token=self.token,
                org=self.org
            )
            self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
            self.query_api = self.client.query_api()
            print(f"✅ Connected to InfluxDB at {self.url}")
        except Exception as e:
            print(f"❌ Failed to connect to InfluxDB: {e}")
            print("💡 Tip: Make sure InfluxDB is running via docker-compose")
            raise
    
    def write_sensor_data(self, sensor_data: Dict) -> bool:
        """
        Write sensor reading to InfluxDB
        
        Args:
            sensor_data: Dictionary with sensor readings
            
        Returns:
            True if successful
        """
        try:
            point = (
                Point("sensor_reading")
                .tag("equipment_id", sensor_data["equipment_id"])
                .tag("equipment_type", sensor_data["equipment_type"])
                .field("vibration_rms", float(sensor_data["vibration_rms"]))
                .field("temperature", float(sensor_data["temperature"]))
                .field("current", float(sensor_data["current"]))
                .field("acoustic_db", float(sensor_data["acoustic_db"]))
                .field("operating_hours", float(sensor_data["operating_hours"]))
                .field("health_score", float(sensor_data["health_score"]))
                .field("is_anomaly", int(sensor_data["is_anomaly"]))
                .field("maintenance_due", int(sensor_data["maintenance_due"]))
                .time(datetime.fromisoformat(sensor_data["timestamp"]), WritePrecision.NS)
            )
            
            self.write_api.write(bucket=self.bucket, org=self.org, record=point)
            return True
            
        except Exception as e:
            print(f"❌ Error writing to InfluxDB: {e}")
            return False
    
    def write_batch_sensor_data(self, sensor_data_list: List[Dict]) -> int:
        """
        Write multiple sensor readings in batch
        
        Returns:
            Number of successfully written points
        """
        points = []
        for sensor_data in sensor_data_list:
            try:
                point = (
                    Point("sensor_reading")
                    .tag("equipment_id", sensor_data["equipment_id"])
                    .tag("equipment_type", sensor_data["equipment_type"])
                    .field("vibration_rms", float(sensor_data["vibration_rms"]))
                    .field("temperature", float(sensor_data["temperature"]))
                    .field("current", float(sensor_data["current"]))
                    .field("acoustic_db", float(sensor_data["acoustic_db"]))
                    .field("operating_hours", float(sensor_data["operating_hours"]))
                    .field("health_score", float(sensor_data["health_score"]))
                    .field("is_anomaly", int(sensor_data["is_anomaly"]))
                    .field("maintenance_due", int(sensor_data["maintenance_due"]))
                    .time(datetime.fromisoformat(sensor_data["timestamp"]), WritePrecision.NS)
                )
                points.append(point)
            except Exception as e:
                print(f"⚠️  Skipping invalid data point: {e}")
        
        try:
            self.write_api.write(bucket=self.bucket, org=self.org, record=points)
            return len(points)
        except Exception as e:
            print(f"❌ Error writing batch to InfluxDB: {e}")
            return 0
    
    def query_recent_data(
        self,
        equipment_id: str = None,
        hours: int = 24
    ) -> pd.DataFrame:
        """
        Query recent sensor data for analysis
        
        Args:
            equipment_id: Filter by equipment (None = all)
            hours: Number of hours to look back
            
        Returns:
            DataFrame with sensor readings
        """
        equipment_filter = f'|> filter(fn: (r) => r["equipment_id"] == "{equipment_id}")' if equipment_id else ""
        
        query = f'''
        from(bucket: "{self.bucket}")
          |> range(start: -{hours}h)
          |> filter(fn: (r) => r["_measurement"] == "sensor_reading")
          {equipment_filter}
          |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
        '''
        
        try:
            result = self.query_api.query_data_frame(query, org=self.org)
            
            if isinstance(result, list):
                result = pd.concat(result, ignore_index=True)
            
            if not result.empty:
                # Clean up columns
                result = result.rename(columns={"_time": "timestamp"})
                cols_to_keep = [
                    "timestamp", "equipment_id", "equipment_type",
                    "vibration_rms", "temperature", "current", "acoustic_db",
                    "operating_hours", "health_score", "is_anomaly", "maintenance_due"
                ]
                result = result[[col for col in cols_to_keep if col in result.columns]]
            
            return result
            
        except Exception as e:
            print(f"❌ Error querying InfluxDB: {e}")
            return pd.DataFrame()
    
    def query_for_training(
        self,
        equipment_type: str = None,
        days: int = 30
    ) -> pd.DataFrame:
        """
        Query data optimized for ML model training
        
        Args:
            equipment_type: Filter by equipment type
            days: Number of days of data
            
        Returns:
            DataFrame suitable for training
        """
        type_filter = f'|> filter(fn: (r) => r["equipment_type"] == "{equipment_type}")' if equipment_type else ""
        
        query = f'''
        from(bucket: "{self.bucket}")
          |> range(start: -{days}d)
          |> filter(fn: (r) => r["_measurement"] == "sensor_reading")
          {type_filter}
          |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
        '''
        
        try:
            result = self.query_api.query_data_frame(query, org=self.org)
            
            if isinstance(result, list):
                result = pd.concat(result, ignore_index=True)
            
            if not result.empty:
                result = result.rename(columns={"_time": "timestamp"})
                
                # Add time-based features
                if "timestamp" in result.columns:
                    result["timestamp"] = pd.to_datetime(result["timestamp"])
                    result["hour_of_day"] = result["timestamp"].dt.hour
                    result["day_of_week"] = result["timestamp"].dt.dayofweek
            
            return result
            
        except Exception as e:
            print(f"❌ Error querying training data: {e}")
            return pd.DataFrame()
    
    def get_equipment_health_summary(self) -> pd.DataFrame:
        """
        Get current health status of all equipment
        
        Returns:
            DataFrame with latest health metrics
        """
        query = f'''
        from(bucket: "{self.bucket}")
          |> range(start: -1h)
          |> filter(fn: (r) => r["_measurement"] == "sensor_reading")
          |> filter(fn: (r) => r["_field"] == "health_score" or r["_field"] == "maintenance_due")
          |> last()
          |> pivot(rowKey:["equipment_id"], columnKey: ["_field"], valueColumn: "_value")
        '''
        
        try:
            result = self.query_api.query_data_frame(query, org=self.org)
            
            if isinstance(result, list) and len(result) > 0:
                result = pd.concat(result, ignore_index=True)
            
            return result
            
        except Exception as e:
            print(f"❌ Error querying health summary: {e}")
            return pd.DataFrame()
    
    def close(self):
        """Close InfluxDB connection"""
        if hasattr(self, 'client'):
            self.client.close()
            print("✅ InfluxDB connection closed")


# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("INFLUXDB INTEGRATION TEST")
    print("=" * 70)
    
    # Test connection
    try:
        db = InfluxDBHandler()
        
        # Write test data
        test_data = {
            "timestamp": datetime.now().isoformat(),
            "equipment_id": "TEST-01",
            "equipment_type": "motor",
            "vibration_rms": 1.5,
            "temperature": 45.0,
            "current": 12.0,
            "acoustic_db": 55.0,
            "operating_hours": 100.0,
            "health_score": 95.0,
            "is_anomaly": False,
            "maintenance_due": False
        }
        
        print("\n📝 Writing test data...")
        success = db.write_sensor_data(test_data)
        
        if success:
            print("✅ Data written successfully")
            
            print("\n📊 Querying recent data...")
            df = db.query_recent_data(hours=1)
            print(f"Retrieved {len(df)} records")
            print(df.head())
        
        db.close()
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        print("\n💡 Make sure InfluxDB is running:")
        print("   cd compose/influxdb && docker-compose up -d")
