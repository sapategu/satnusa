"""
Training Script for Workshop Participants
Step-by-step guided training for predictive maintenance system
"""
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.database.influxdb_handler import InfluxDBHandler
from src.models.predictive_models import AnomalyDetectionModel
from src.ai.assistant import MaintenanceAssistant


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def print_step(step_num, title):
    """Print step header"""
    print(f"\n{'=' * 70}")
    print(f"STEP {step_num}: {title}")
    print('=' * 70 + "\n")


def wait_for_input(message="Press ENTER to continue..."):
    """Wait for user input"""
    input(f"\n{message}")


def workshop_module_1():
    """Module 1: Understanding Sensor Data"""
    print_header("MODULE 1: SENSOR DATA BASICS")
    
    print("""
🎯 LEARNING OBJECTIVES:
   - Understand different sensor types
   - Learn normal vs abnormal sensor patterns
   - Observe how equipment degrades over time
    """)
    
    wait_for_input()
    
    print_step(1, "Create Equipment Simulator")
    print("Creating simulator for a motor...")
    
    from src.sensors.simulator import SensorSimulator
    motor = SensorSimulator("MOTOR-WORKSHOP", "motor")
    
    print("✅ Motor simulator created")
    print(f"   Baseline vibration: {motor.state.vibration_baseline} mm/s")
    print(f"   Baseline temperature: {motor.state.temperature_baseline}°C")
    
    wait_for_input()
    
    print_step(2, "Read Normal Sensor Data")
    print("Reading sensors 5 times (normal operation)...\n")
    
    for i in range(5):
        data = motor.read_sensors()
        print(f"Reading {i+1}:")
        print(f"  Vibration: {data['vibration_rms']:.2f} mm/s")
        print(f"  Temperature: {data['temperature']:.1f}°C")
        print(f"  Current: {data['current']:.2f} A")
        print(f"  Health Score: {data['health_score']:.1f}%\n")
        time.sleep(1)
    
    wait_for_input()
    
    print_step(3, "Inject Bearing Failure")
    print("⚠️  Injecting bearing failure anomaly...\n")
    
    motor.inject_anomaly("bearing_failure")
    
    print("Reading sensors after failure...\n")
    for i in range(3):
        data = motor.read_sensors()
        print(f"Reading {i+1}:")
        print(f"  Vibration: {data['vibration_rms']:.2f} mm/s ⚠️")
        print(f"  Temperature: {data['temperature']:.1f}°C")
        print(f"  Acoustic: {data['acoustic_db']:.1f} dB ⚠️")
        print(f"  Health Score: {data['health_score']:.1f}% ⚠️\n")
        time.sleep(1)
    
    print("\n💡 OBSERVATION:")
    print("   Notice how vibration and acoustic levels increased!")
    print("   This is typical of bearing failures.")
    
    wait_for_input("Press ENTER for Module 2...")


def workshop_module_2():
    """Module 2: Data Storage & Retrieval"""
    print_header("MODULE 2: TIME-SERIES DATABASE")
    
    print("""
🎯 LEARNING OBJECTIVES:
   - Connect to InfluxDB
   - Store sensor data
   - Query historical data
    """)
    
    wait_for_input()
    
    print_step(1, "Connect to InfluxDB")
    
    try:
        db = InfluxDBHandler()
        print("✅ Connected to InfluxDB!")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\n💡 TIP: Make sure Docker services are running:")
        print("   docker-compose up -d")
        return
    
    wait_for_input()
    
    print_step(2, "Store Sensor Readings")
    print("Simulating and storing 10 sensor readings...\n")
    
    from src.sensors.simulator import SensorSimulator
    motor = SensorSimulator("MOTOR-WORKSHOP", "motor")
    
    stored_count = 0
    for i in range(10):
        data = motor.read_sensors()
        success = db.write_sensor_data(data)
        if success:
            stored_count += 1
            print(f"  ✓ Reading {i+1} stored")
        time.sleep(0.5)
    
    print(f"\n✅ Stored {stored_count} readings in InfluxDB")
    
    wait_for_input()
    
    print_step(3, "Query Recent Data")
    print("Retrieving last 1 hour of data...\n")
    
    df = db.query_recent_data(hours=1)
    
    if not df.empty:
        print(f"✅ Retrieved {len(df)} data points")
        print("\nSample data:")
        print(df[['equipment_id', 'vibration_rms', 'temperature', 'health_score']].head())
    else:
        print("No data found")
    
    db.close()
    
    wait_for_input("Press ENTER for Module 3...")


def workshop_module_3():
    """Module 3: Machine Learning Models"""
    print_header("MODULE 3: PREDICTIVE ML MODELS")
    
    print("""
🎯 LEARNING OBJECTIVES:
   - Generate training data
   - Train anomaly detection model
   - Make predictions
   - Interpret results
    """)
    
    wait_for_input()
    
    print_step(1, "Generate Training Data")
    print("Creating 500 sensor readings with various conditions...\n")
    
    from src.sensors.simulator import MultiEquipmentSimulator
    import pandas as pd
    
    equipment_config = [
        {"id": "MOTOR-01", "type": "motor"},
        {"id": "PUMP-01", "type": "pump"}
    ]
    
    simulator = MultiEquipmentSimulator(equipment_config)
    
    data_points = []
    for i in range(250):
        data_points.extend(simulator.read_all_sensors())
        
        # Inject anomalies
        if i % 50 == 0 and i > 0:
            simulator.simulators["MOTOR-01"].inject_anomaly("bearing_failure")
            print(f"  ⚠️  Injected anomaly at iteration {i}")
    
    df_train = pd.DataFrame(data_points)
    print(f"\n✅ Generated {len(df_train)} training samples")
    print(f"   Normal samples: {(~df_train['is_anomaly']).sum()}")
    print(f"   Anomaly samples: {df_train['is_anomaly'].sum()}")
    
    wait_for_input()
    
    print_step(2, "Train Anomaly Detection Model")
    
    model = AnomalyDetectionModel()
    metrics = model.train(df_train)
    
    print("\n📊 MODEL PERFORMANCE:")
    print(f"   Accuracy: {metrics['accuracy']:.3f}")
    
    wait_for_input()
    
    print_step(3, "Make Predictions")
    print("Testing on new data...\n")
    
    # Generate test data with anomaly
    test_motor = simulator.simulators["MOTOR-01"]
    test_motor.inject_anomaly("overheating")
    
    test_data = [test_motor.read_sensors()]
    df_test = pd.DataFrame(test_data)
    
    predictions = model.predict(df_test)
    
    print("🔮 PREDICTION RESULTS:")
    print(f"   Anomaly Detected: {'YES ⚠️' if predictions['is_anomaly'][0] else 'NO ✅'}")
    print(f"   Probability: {predictions['anomaly_probability'][0]:.1%}")
    print(f"   Confidence: {predictions['confidence'][0]:.1%}")
    
    print("\n💡 INTERPRETATION:")
    if predictions['is_anomaly'][0]:
        print("   The model detected abnormal behavior!")
        print("   Action: Schedule maintenance inspection")
    else:
        print("   Equipment is operating normally")
        print("   Action: Continue monitoring")
    
    # Show feature importance
    print("\n📈 TOP 5 IMPORTANT FEATURES:")
    importance = model.get_feature_importance(top_n=5)
    print(importance.to_string(index=False))
    
    wait_for_input("Press ENTER for Module 4...")


def workshop_module_4():
    """Module 4: AI Maintenance Assistant"""
    print_header("MODULE 4: AI-POWERED MAINTENANCE ASSISTANT")
    
    print("""
🎯 LEARNING OBJECTIVES:
   - Generate automated maintenance reports
   - Get root cause analysis
   - Receive maintenance recommendations
    """)
    
    wait_for_input()
    
    print_step(1, "Initialize AI Assistant")
    
    assistant = MaintenanceAssistant()
    
    if not assistant.llm:
        print("⚠️  OpenAI API key not configured")
        print("   The assistant will use fallback mode (basic reports)")
        print("\n💡 To enable full AI features:")
        print("   1. Get API key from: https://platform.openai.com/api-keys")
        print("   2. Add to .env: OPENAI_API_KEY=sk-your-key")
    else:
        print("✅ AI Assistant ready with GPT model")
    
    wait_for_input()
    
    print_step(2, "Generate Maintenance Report")
    
    # Example prediction data
    prediction_data = {
        "equipment_id": "MOTOR-01",
        "equipment_type": "motor",
        "timestamp": "2025-11-12T10:30:00",
        "anomaly_detected": True,
        "anomaly_probability": 0.85,
        "rul_days": 5.5,
        "failure_type": "bearing_failure",
        "risk_level": "critical",
        "vibration_rms": 6.2,
        "temperature": 72.0,
        "current": 13.5,
        "acoustic_db": 78.0,
        "maintenance_recommended": True
    }
    
    print("Generating report...\n")
    report = assistant.generate_maintenance_report(prediction_data)
    print(report)
    
    wait_for_input()
    
    print_step(3, "Get Maintenance Procedure")
    
    print("Requesting step-by-step maintenance procedure...\n")
    procedure = assistant.get_maintenance_procedure("bearing_failure", urgency="critical")
    print(procedure)
    
    print("\n" + "=" * 70)
    print("🎉 WORKSHOP COMPLETE!")
    print("=" * 70)
    print("""
You have successfully:
✅ Understood sensor data patterns
✅ Stored data in time-series database
✅ Trained ML models for predictions
✅ Used AI assistant for maintenance support

NEXT STEPS:
1. Explore the full API: http://localhost:8000/docs
2. Import Grafana dashboards for visualization
3. Setup n8n workflows for automation
4. Deploy on real equipment!

Good luck with your predictive maintenance journey! 🚀
    """)


def main():
    """Main workshop flow"""
    print("\n")
    print("=" * 70)
    print("           PREDICTIVE MAINTENANCE WORKSHOP")
    print("    Hands-on Training for Industrial AI Implementation")
    print("=" * 70)
    
    print("""
This interactive workshop will guide you through:

Module 1: Sensor Data Basics (15 min)
Module 2: Time-Series Database (15 min)
Module 3: ML Model Training (20 min)
Module 4: AI Assistant (15 min)

Total duration: ~60 minutes
    """)
    
    choice = input("\nStart workshop? (yes/no): ").lower()
    
    if choice in ['yes', 'y']:
        workshop_module_1()
        workshop_module_2()
        workshop_module_3()
        workshop_module_4()
    else:
        print("Workshop cancelled. Run again when ready!")


if __name__ == "__main__":
    main()
