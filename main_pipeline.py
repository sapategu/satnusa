"""
Main Orchestration Script
End-to-end pipeline: Sensor Simulation → Database → Training → API
"""
import time
import sys
import os
from datetime import datetime
import argparse

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.sensors.simulator import MultiEquipmentSimulator
from src.database.influxdb_handler import InfluxDBHandler
from src.models.predictive_models import (
    AnomalyDetectionModel,
    RULPredictionModel,
    FailureClassificationModel
)
from src.config import settings


def setup_environment():
    """Create necessary directories"""
    os.makedirs(settings.MODEL_PATH, exist_ok=True)
    os.makedirs(settings.TRAINING_DATA_PATH, exist_ok=True)
    print("✅ Environment setup complete")


def run_sensor_simulation(duration_minutes: int = 5, interval_seconds: int = 5):
    """
    Run sensor simulation and store data in InfluxDB
    
    Args:
        duration_minutes: How long to run simulation
        interval_seconds: Time between readings
    """
    print("\n" + "=" * 70)
    print("SENSOR SIMULATION MODE")
    print("=" * 70)
    
    # Setup equipment
    equipment_config = [
        {"id": "MOTOR-01", "type": "motor"},
        {"id": "MOTOR-02", "type": "motor"},
        {"id": "PUMP-01", "type": "pump"},
        {"id": "BEARING-01", "type": "bearing"},
        {"id": "LINE-01", "type": "production_line"}
    ]
    
    simulator = MultiEquipmentSimulator(equipment_config)
    db = InfluxDBHandler()
    
    print(f"\n📊 Simulating {len(equipment_config)} equipment")
    print(f"⏱️  Duration: {duration_minutes} minutes")
    print(f"📡 Interval: {interval_seconds} seconds")
    print("\n💡 Press Ctrl+C to stop early\n")
    
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    iteration = 0
    
    try:
        while time.time() < end_time:
            # Read all sensors
            readings = simulator.read_all_sensors()
            
            # Store in database
            count = db.write_batch_sensor_data(readings)
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Iteration {iteration}: "
                  f"Stored {count} readings")
            
            # Inject anomalies occasionally for training data
            if iteration % 20 == 0 and iteration > 0:
                equipment_id = f"MOTOR-0{(iteration % 2) + 1}"
                anomaly_type = ["bearing_failure", "overheating", "imbalance"][iteration % 3]
                simulator.simulators[equipment_id].inject_anomaly(anomaly_type)
                print(f"   ⚠️  Injected {anomaly_type} into {equipment_id}")
            
            iteration += 1
            time.sleep(interval_seconds)
    
    except KeyboardInterrupt:
        print("\n\n⏸️  Simulation stopped by user")
    
    elapsed = time.time() - start_time
    print("\n✅ Simulation complete!")
    print(f"   Duration: {elapsed/60:.1f} minutes")
    print(f"   Total iterations: {iteration}")
    print(f"   Data points: {iteration * len(equipment_config)}")
    
    db.close()


def train_models(use_historical_days: int = 1):
    """
    Train ML models using data from InfluxDB
    
    Args:
        use_historical_days: Number of days of historical data to use
    """
    print("\n" + "=" * 70)
    print("MODEL TRAINING MODE")
    print("=" * 70)
    
    # Load data from InfluxDB
    print(f"\n📥 Loading training data (last {use_historical_days} days)...")
    db = InfluxDBHandler()
    df = db.query_for_training(days=use_historical_days)
    
    if df.empty:
        print("❌ No training data available!")
        print("   Run sensor simulation first: python main_pipeline.py --mode simulate")
        return
    
    print(f"✅ Loaded {len(df)} training samples")
    print(f"   Equipment types: {df['equipment_type'].unique().tolist()}")
    print(f"   Time range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    # Train Anomaly Detection Model
    print("\n" + "-" * 70)
    anomaly_model = AnomalyDetectionModel()
    anomaly_metrics = anomaly_model.train(df)
    anomaly_model.save(f"{settings.MODEL_PATH}/anomaly_model.joblib")
    
    # Train RUL Prediction Model
    print("\n" + "-" * 70)
    rul_model = RULPredictionModel()
    rul_metrics = rul_model.train(df)
    rul_model.save(f"{settings.MODEL_PATH}/rul_model.joblib")
    
    # Train Failure Classification Model
    print("\n" + "-" * 70)
    failure_model = FailureClassificationModel()
    failure_metrics = failure_model.train(df)
    failure_model.save(f"{settings.MODEL_PATH}/failure_model.joblib")
    
    print("\n" + "=" * 70)
    print("✅ ALL MODELS TRAINED AND SAVED!")
    print("=" * 70)
    print("\n📊 Model Performance Summary:")
    print(f"   Anomaly Detection Accuracy: {anomaly_metrics['accuracy']:.3f}")
    print(f"   RUL Prediction MAE: {rul_metrics['mae']:.2f} hours")
    print(f"   Failure Classification Accuracy: {failure_metrics['accuracy']:.3f}")
    
    # Show feature importance
    print("\n📈 Top Important Features:")
    importance = anomaly_model.get_feature_importance(top_n=10)
    print(importance.to_string(index=False))
    
    db.close()


def run_predictions(equipment_id: str = None):
    """
    Run predictions on recent data
    
    Args:
        equipment_id: Specific equipment to predict (None = all)
    """
    print("\n" + "=" * 70)
    print("PREDICTION MODE")
    print("=" * 70)
    
    # Load models
    print("\n📦 Loading trained models...")
    anomaly_model = AnomalyDetectionModel()
    rul_model = RULPredictionModel()
    failure_model = FailureClassificationModel()
    
    try:
        anomaly_model.load(f"{settings.MODEL_PATH}/anomaly_model.joblib")
        rul_model.load(f"{settings.MODEL_PATH}/rul_model.joblib")
        failure_model.load(f"{settings.MODEL_PATH}/failure_model.joblib")
        print("✅ Models loaded successfully")
    except Exception as e:
        print(f"❌ Error loading models: {e}")
        print("   Train models first: python main_pipeline.py --mode train")
        return
    
    # Get recent data
    print("\n📥 Loading recent sensor data...")
    db = InfluxDBHandler()
    df = db.query_recent_data(equipment_id=equipment_id, hours=1)
    
    if df.empty:
        print("❌ No recent data available!")
        return
    
    print(f"✅ Loaded {len(df)} recent readings")
    
    # Run predictions
    print("\n🔮 Running predictions...")
    anomaly_results = anomaly_model.predict(df)
    rul_results = rul_model.predict(df)
    failure_results = failure_model.predict(df)
    
    # Combine results
    df['anomaly_detected'] = anomaly_results['is_anomaly']
    df['anomaly_probability'] = anomaly_results['anomaly_probability']
    df['rul_days'] = rul_results['rul_days']
    df['failure_type'] = failure_results['failure_type']
    df['failure_confidence'] = failure_results['confidence']
    
    # Display results
    print("\n" + "=" * 70)
    print("PREDICTION RESULTS")
    print("=" * 70)
    
    # Group by equipment
    for equipment in df['equipment_id'].unique():
        eq_df = df[df['equipment_id'] == equipment].iloc[-1]
        
        print(f"\n🔧 {equipment} ({eq_df['equipment_type']})")
        print(f"   Health Score: {eq_df['health_score']:.1f}%")
        print(f"   Anomaly: {'⚠️  YES' if eq_df['anomaly_detected'] else '✅ NO'} "
              f"(prob: {eq_df['anomaly_probability']:.1%})")
        print(f"   RUL: {eq_df['rul_days']:.1f} days")
        print(f"   Failure Type: {eq_df['failure_type']}")
        
        # Risk assessment
        if eq_df['anomaly_probability'] > 0.7 or eq_df['rul_days'] < 7:
            print("   ⚠️  CRITICAL: Immediate maintenance required!")
        elif eq_df['anomaly_probability'] > 0.5 or eq_df['rul_days'] < 14:
            print("   ⚠️  HIGH RISK: Schedule maintenance soon")
        else:
            print("   ✅ Status: Normal operation")
    
    db.close()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Predictive Maintenance Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run sensor simulation for 10 minutes
  python main_pipeline.py --mode simulate --duration 10
  
  # Train models using last 2 days of data
  python main_pipeline.py --mode train --days 2
  
  # Run predictions on all equipment
  python main_pipeline.py --mode predict
  
  # Run predictions on specific equipment
  python main_pipeline.py --mode predict --equipment MOTOR-01
        """
    )
    
    parser.add_argument(
        '--mode',
        choices=['simulate', 'train', 'predict', 'full'],
        required=True,
        help='Operation mode'
    )
    parser.add_argument(
        '--duration',
        type=int,
        default=5,
        help='Simulation duration in minutes (default: 5)'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=5,
        help='Sensor reading interval in seconds (default: 5)'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=1,
        help='Days of historical data for training (default: 1)'
    )
    parser.add_argument(
        '--equipment',
        type=str,
        help='Specific equipment ID for predictions'
    )
    
    args = parser.parse_args()
    
    # Setup
    setup_environment()
    
    # Execute based on mode
    if args.mode == 'simulate':
        run_sensor_simulation(duration_minutes=args.duration, interval_seconds=args.interval)
    
    elif args.mode == 'train':
        train_models(use_historical_days=args.days)
    
    elif args.mode == 'predict':
        run_predictions(equipment_id=args.equipment)
    
    elif args.mode == 'full':
        print("\n🚀 RUNNING FULL PIPELINE")
        print("   1. Sensor Simulation")
        print("   2. Model Training")
        print("   3. Predictions")
        
        run_sensor_simulation(duration_minutes=args.duration, interval_seconds=args.interval)
        time.sleep(2)
        train_models(use_historical_days=args.days)
        time.sleep(2)
        run_predictions()
        
        print("\n" + "=" * 70)
        print("✅ FULL PIPELINE COMPLETE!")
        print("=" * 70)


if __name__ == "__main__":
    main()
