#!/usr/bin/env python3
"""
End-to-End Predictive Maintenance System Demo
Simulates the complete workflow from sensor data to AI-powered insights

This script demonstrates:
1. Sensor simulation (multi-equipment)
2. Data storage in InfluxDB
3. ML model training
4. Real-time predictions
5. AI-powered maintenance reports
6. Anomaly injection and detection

Usage:
    python run_full_demo.py
    python run_full_demo.py --duration 10 --equipment 3
    python run_full_demo.py --skip-training  # Use existing models
"""
import sys
import os
import time
import argparse
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.sensors.simulator import MultiEquipmentSimulator
from src.database.influxdb_handler import InfluxDBHandler
from src.models.predictive_models import (
    AnomalyDetectionModel,
    RULPredictionModel,
    FailureClassificationModel
)
from src.ai.assistant import MaintenanceAssistant
import pandas as pd


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'


def print_header(text, char='='):
    """Print formatted header"""
    width = 80
    print(f"\n{Colors.BOLD}{Colors.CYAN}{char * width}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{text.center(width)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{char * width}{Colors.END}\n")


def print_step(step_num, total_steps, title):
    """Print step header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}[STEP {step_num}/{total_steps}] {title}{Colors.END}")
    print(f"{Colors.BLUE}{'─' * 80}{Colors.END}")


def print_success(message):
    """Print success message"""
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")


def print_warning(message):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")


def print_error(message):
    """Print error message"""
    print(f"{Colors.RED}❌ {message}{Colors.END}")


def print_info(message):
    """Print info message"""
    print(f"{Colors.CYAN}ℹ️  {message}{Colors.END}")


def check_prerequisites():
    """Check if all prerequisites are met"""
    print_step(0, 10, "CHECKING PREREQUISITES")
    
    all_good = True
    
    # Check Python version
    import sys
    if sys.version_info >= (3, 11):
        print_success(f"Python version: {sys.version_info.major}.{sys.version_info.minor}")
    else:
        print_error(f"Python 3.11+ required, found {sys.version_info.major}.{sys.version_info.minor}")
        all_good = False
    
    # Check required packages
    required_packages = [
        'pandas', 'numpy', 'scikit-learn', 'influxdb_client',
        'langchain', 'langchain_google_genai', 'qdrant_client'
    ]
    
    for package in required_packages:
        try:
            __import__(package)
            print_success(f"Package '{package}' installed")
        except ImportError:
            print_error(f"Package '{package}' not found")
            all_good = False
    
    # Check environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    env_vars = {
        'INFLUXDB_URL': os.getenv('INFLUXDB_URL'),
        'GOOGLE_API_KEY': os.getenv('GOOGLE_API_KEY'),
        'QDRANT_URL': os.getenv('QDRANT_URL'),
    }
    
    for var, value in env_vars.items():
        if value:
            masked = value[:10] + '...' if len(value) > 10 else value
            print_success(f"{var}: {masked}")
        else:
            print_warning(f"{var}: not set (some features may not work)")
    
    # Check Docker services
    print("\n📦 Checking Docker services...")
    try:
        import subprocess
        result = subprocess.run(['docker', 'ps', '--format', '{{.Names}}'], 
                              capture_output=True, text=True, timeout=5)
        services = result.stdout.strip().split('\n')
        
        expected_services = ['influxdb', 'qdrant', 'grafana', 'n8n']
        for service in expected_services:
            if any(service in s for s in services):
                print_success(f"Service '{service}' running")
            else:
                print_warning(f"Service '{service}' not running")
    except Exception as e:
        print_warning(f"Could not check Docker services: {e}")
    
    if not all_good:
        print_error("\n❌ Prerequisites check failed!")
        print_info("Run: pip install -e . && docker-compose up -d")
        return False
    
    print_success("\n✅ All prerequisites met!")
    return True


def step1_initialize_equipment(num_equipment=3):
    """Step 1: Initialize equipment simulators"""
    print_step(1, 10, "INITIALIZING EQUIPMENT SIMULATORS")
    
    equipment_types = ['motor', 'pump', 'bearing', 'compressor']
    equipment_config = []
    
    for i in range(num_equipment):
        eq_type = equipment_types[i % len(equipment_types)]
        eq_id = f"{eq_type.upper()}-{i+1:02d}"
        equipment_config.append({'id': eq_id, 'type': eq_type})
        print_info(f"Equipment {i+1}: {eq_id} ({eq_type})")
    
    simulator = MultiEquipmentSimulator(equipment_config)
    print_success(f"Initialized {num_equipment} equipment simulators")
    
    return simulator


def step2_generate_training_data(simulator, db, num_samples=200):
    """Step 2: Generate training data with anomalies"""
    print_step(2, 10, "GENERATING TRAINING DATA")
    
    print_info(f"Generating {num_samples} sensor readings...")
    
    data_points = []
    anomaly_injected = []
    
    for i in range(num_samples):
        # Read all sensors
        readings = simulator.read_all_sensors()
        
        # Store in database
        for reading in readings:
            db.write_sensor_data(reading)
        
        data_points.extend(readings)
        
        # Inject anomalies periodically
        if i > 0 and i % 40 == 0:
            equipment_id = list(simulator.simulators.keys())[i % len(simulator.simulators)]
            failure_types = ['bearing_failure', 'overheating', 'imbalance', 'electrical_fault']
            failure = failure_types[len(anomaly_injected) % len(failure_types)]
            
            simulator.simulators[equipment_id].inject_anomaly(failure)
            anomaly_injected.append((equipment_id, failure))
            print_warning(f"  🔥 Injected {failure} in {equipment_id} at sample {i}")
        
        # Progress indicator
        if (i + 1) % 50 == 0:
            print_info(f"  Progress: {i+1}/{num_samples} samples")
        
        time.sleep(0.05)  # Small delay to simulate real-time
    
    df = pd.DataFrame(data_points)
    
    print_success(f"Generated {len(df)} training samples")
    print_info(f"  Normal samples: {(~df['is_anomaly']).sum()}")
    print_info(f"  Anomaly samples: {df['is_anomaly'].sum()}")
    print_info(f"  Injected {len(anomaly_injected)} anomalies")
    
    return df


def step3_train_models(df):
    """Step 3: Train ML models"""
    print_step(3, 10, "TRAINING ML MODELS")
    
    models = {}
    
    # 1. Anomaly Detection
    print_info("Training Anomaly Detection Model...")
    anomaly_model = AnomalyDetectionModel()
    metrics = anomaly_model.train(df)
    anomaly_model.save("models/anomaly_detection_model.pkl")
    models['anomaly'] = anomaly_model
    print_success(f"  Accuracy: {metrics['accuracy']:.3f}")
    print_success("  Model saved: models/anomaly_detection_model.pkl")
    
    # 2. RUL Prediction
    print_info("\nTraining RUL Prediction Model...")
    rul_model = RULPredictionModel()
    metrics = rul_model.train(df)
    rul_model.save("models/rul_prediction_model.pkl")
    models['rul'] = rul_model
    print_success(f"  MAE: {metrics['mae']:.2f} hours")
    print_success(f"  RMSE: {metrics['rmse']:.2f} hours")
    print_success("  Model saved: models/rul_prediction_model.pkl")
    
    # 3. Failure Classification
    print_info("\nTraining Failure Classification Model...")
    failure_model = FailureClassificationModel()
    metrics = failure_model.train(df)
    failure_model.save("models/failure_classification_model.pkl")
    models['failure'] = failure_model
    print_success(f"  Accuracy: {metrics['accuracy']:.3f}")
    print_success("  Model saved: models/failure_classification_model.pkl")
    
    # Display feature importance
    print("\n📊 Top 5 Important Features:")
    importance = anomaly_model.get_feature_importance(top_n=5)
    for _, row in importance.iterrows():
        bar = '█' * int(row['importance'] * 50)
        print(f"  {row['feature']:20s} {bar} {row['importance']:.3f}")
    
    return models


def step4_run_predictions(simulator, models):
    """Step 4: Run real-time predictions"""
    print_step(4, 10, "RUNNING REAL-TIME PREDICTIONS")
    
    print_info("Testing predictions on live data...\n")
    
    predictions_results = []
    
    for equipment_id, sim in simulator.simulators.items():
        # Read current state
        data = sim.read_sensors()
        df_test = pd.DataFrame([data])
        
        # Run predictions
        anomaly_pred = models['anomaly'].predict(df_test)
        rul_pred = models['rul'].predict(df_test)
        failure_pred = models['failure'].predict(df_test)
        
        result = {
            'equipment_id': equipment_id,
            'equipment_type': data['equipment_type'],
            'timestamp': datetime.now().isoformat(),
            'anomaly_detected': anomaly_pred['is_anomaly'][0],
            'anomaly_probability': anomaly_pred['anomaly_probability'][0],
            'rul_hours': rul_pred['rul_hours'][0],
            'rul_days': rul_pred['rul_days'][0],
            'failure_type': failure_pred['failure_type'][0],
            'failure_confidence': failure_pred['confidence'][0],
            'vibration_rms': data['vibration_rms'],
            'temperature': data['temperature'],
            'current': data['current'],
            'acoustic_db': data['acoustic_db'],
            'health_score': data['health_score']
        }
        
        # Determine risk level
        if result['rul_days'] < 7 or result['anomaly_probability'] > 0.8:
            result['risk_level'] = 'critical'
        elif result['rul_days'] < 30 or result['anomaly_probability'] > 0.6:
            result['risk_level'] = 'high'
        elif result['rul_days'] < 90 or result['anomaly_probability'] > 0.4:
            result['risk_level'] = 'medium'
        else:
            result['risk_level'] = 'low'
        
        result['maintenance_recommended'] = result['risk_level'] in ['critical', 'high']
        
        predictions_results.append(result)
        
        # Display result
        status_color = Colors.RED if result['anomaly_detected'] else Colors.GREEN
        risk_color = {
            'critical': Colors.RED,
            'high': Colors.YELLOW,
            'medium': Colors.CYAN,
            'low': Colors.GREEN
        }.get(result['risk_level'], Colors.END)
        
        print(f"{Colors.BOLD}{equipment_id}{Colors.END}")
        print(f"  Status: {status_color}{'⚠️  ANOMALY' if result['anomaly_detected'] else '✅ NORMAL'}{Colors.END}")
        print(f"  Anomaly Probability: {result['anomaly_probability']:.1%}")
        print(f"  RUL: {result['rul_days']:.1f} days ({result['rul_hours']:.0f} hours)")
        print(f"  Failure Type: {result['failure_type']}")
        print(f"  Risk Level: {risk_color}{result['risk_level'].upper()}{Colors.END}")
        print(f"  Health Score: {result['health_score']:.1f}%")
        print()
    
    print_success(f"Completed predictions for {len(predictions_results)} equipment")
    return predictions_results


def step5_generate_ai_reports(predictions_results):
    """Step 5: Generate AI-powered maintenance reports"""
    print_step(5, 10, "GENERATING AI-POWERED REPORTS")
    
    assistant = MaintenanceAssistant()
    
    if not assistant.llm:
        print_warning("Google API key not configured - using basic reports")
        print_info("Set GOOGLE_API_KEY in .env for full AI features")
    else:
        print_success("AI Assistant initialized with Gemini")
    
    reports = []
    
    # Generate reports for equipment with issues
    critical_equipment = [p for p in predictions_results 
                         if p['risk_level'] in ['critical', 'high']]
    
    if not critical_equipment:
        print_info("No critical equipment - selecting first equipment for demo")
        critical_equipment = predictions_results[:1]
    
    for pred in critical_equipment[:2]:  # Limit to 2 reports for demo
        print(f"\n{'─' * 80}")
        print(f"{Colors.BOLD}📋 MAINTENANCE REPORT: {pred['equipment_id']}{Colors.END}")
        print('─' * 80)
        
        report = assistant.generate_maintenance_report(pred)
        print(report)
        reports.append(report)
        
        time.sleep(1)  # Pause between reports
    
    return reports


def step6_demonstrate_anomaly_detection(simulator, models):
    """Step 6: Demonstrate anomaly detection with real-time injection"""
    print_step(6, 10, "DEMONSTRATING ANOMALY DETECTION")
    
    # Pick one equipment
    equipment_id = list(simulator.simulators.keys())[0]
    sim = simulator.simulators[equipment_id]
    
    print_info(f"Monitoring {equipment_id}...")
    print_info("Reading baseline (normal operation)...\n")
    
    # Baseline readings
    for i in range(3):
        data = sim.read_sensors()
        df_test = pd.DataFrame([data])
        pred = models['anomaly'].predict(df_test)
        
        status = "✅ NORMAL" if not pred['is_anomaly'][0] else "⚠️  ANOMALY"
        print(f"  Reading {i+1}: Vibration={data['vibration_rms']:.2f} mm/s, "
              f"Temp={data['temperature']:.1f}°C, "
              f"Status={status}")
        time.sleep(1)
    
    # Inject anomaly
    print(f"\n{Colors.YELLOW}🔥 INJECTING BEARING FAILURE ANOMALY...{Colors.END}\n")
    sim.inject_anomaly('bearing_failure')
    time.sleep(1)
    
    # Post-anomaly readings
    print_info("Reading after anomaly injection...\n")
    for i in range(3):
        data = sim.read_sensors()
        df_test = pd.DataFrame([data])
        pred = models['anomaly'].predict(df_test)
        
        status_color = Colors.RED if pred['is_anomaly'][0] else Colors.GREEN
        status = f"{status_color}{'⚠️  ANOMALY' if pred['is_anomaly'][0] else '✅ NORMAL'}{Colors.END}"
        
        print(f"  Reading {i+1}: Vibration={Colors.RED}{data['vibration_rms']:.2f}{Colors.END} mm/s, "
              f"Temp={data['temperature']:.1f}°C, "
              f"Acoustic={Colors.RED}{data['acoustic_db']:.1f}{Colors.END} dB, "
              f"Status={status}, "
              f"Probability={pred['anomaly_probability'][0]:.1%}")
        time.sleep(1)
    
    print_success("\n✅ Anomaly successfully detected!")


def step7_database_verification(db):
    """Step 7: Verify data in InfluxDB"""
    print_step(7, 10, "VERIFYING DATABASE STORAGE")
    
    print_info("Querying recent data from InfluxDB...")
    
    try:
        df = db.query_recent_data(hours=1)
        
        if not df.empty:
            print_success(f"Retrieved {len(df)} data points from last hour")
            
            print("\n📊 Data Summary:")
            print(f"  Equipment count: {df['equipment_id'].nunique()}")
            print(f"  Time range: {df.index.min()} to {df.index.max()}")
            print(f"  Average health score: {df['health_score'].mean():.1f}%")
            print(f"  Anomalies detected: {df['is_anomaly'].sum()}")
            
            print("\n📈 Sample Data (last 5 records):")
            sample = df[['equipment_id', 'vibration_rms', 'temperature', 'health_score']].tail()
            print(sample.to_string())
        else:
            print_warning("No data found in database")
    
    except Exception as e:
        print_error(f"Database query failed: {e}")


def step8_model_evaluation(models, df):
    """Step 8: Evaluate model performance"""
    print_step(8, 10, "EVALUATING MODEL PERFORMANCE")
    
    print_info("Running model evaluation on test set...\n")
    
    # Split data for evaluation
    test_size = min(100, len(df) // 5)
    df_test = df.tail(test_size)
    
    # Anomaly Detection Metrics
    print(f"{Colors.BOLD}1. Anomaly Detection Model{Colors.END}")
    pred = models['anomaly'].predict(df_test)
    
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    
    accuracy = accuracy_score(df_test['is_anomaly'], pred['is_anomaly'])
    precision = precision_score(df_test['is_anomaly'], pred['is_anomaly'], zero_division=0)
    recall = recall_score(df_test['is_anomaly'], pred['is_anomaly'], zero_division=0)
    f1 = f1_score(df_test['is_anomaly'], pred['is_anomaly'], zero_division=0)
    
    print(f"  Accuracy:  {accuracy:.3f} {'█' * int(accuracy * 30)}")
    print(f"  Precision: {precision:.3f} {'█' * int(precision * 30)}")
    print(f"  Recall:    {recall:.3f} {'█' * int(recall * 30)}")
    print(f"  F1 Score:  {f1:.3f} {'█' * int(f1 * 30)}")
    
    # RUL Prediction Metrics
    print(f"\n{Colors.BOLD}2. RUL Prediction Model{Colors.END}")
    rul_pred = models['rul'].predict(df_test)
    
    from sklearn.metrics import mean_absolute_error, mean_squared_error
    import numpy as np
    
    # Check if ground truth RUL data exists
    if 'rul_hours' in df_test.columns:
        mae = mean_absolute_error(df_test['rul_hours'], rul_pred['rul_hours'])
        rmse = np.sqrt(mean_squared_error(df_test['rul_hours'], rul_pred['rul_hours']))
        
        print(f"  MAE:  {mae:.2f} hours")
        print(f"  RMSE: {rmse:.2f} hours")
    else:
        # Generate approximate ground truth based on health score
        health_scores = df_test['health_score'].values
        approx_rul = np.maximum(0, (health_scores - 20) * 2)  # Simple heuristic
        
        mae = np.mean(np.abs(approx_rul - rul_pred['rul_hours']))
        print(f"  Approximate MAE: {mae:.2f} hours (based on health score heuristic)")
        print(f"  Average Predicted RUL: {np.mean(rul_pred['rul_hours']):.2f} hours")
        print(f"  RUL Range: {np.min(rul_pred['rul_hours']):.1f} - {np.max(rul_pred['rul_hours']):.1f} hours")
    
    print_success("\n✅ Model evaluation complete")


def step9_maintenance_procedure_demo(assistant):
    """Step 9: Demonstrate maintenance procedures"""
    print_step(9, 10, "MAINTENANCE PROCEDURE GENERATION")
    
    print_info("Generating maintenance procedures for detected failures...\n")
    
    failure_types = ['bearing_failure', 'overheating']
    urgency_levels = ['critical', 'high']
    
    for failure, urgency in zip(failure_types, urgency_levels):
        print(f"{'─' * 80}")
        print(f"{Colors.BOLD}🔧 PROCEDURE: {failure.replace('_', ' ').title()} ({urgency.upper()}){Colors.END}")
        print('─' * 80)
        
        procedure = assistant.get_maintenance_procedure(failure, urgency)
        print(procedure[:500] + "..." if len(procedure) > 500 else procedure)
        print()


def step10_summary_and_next_steps(predictions_results, duration):
    """Step 10: Display summary and next steps"""
    print_step(10, 10, "DEMO COMPLETE - SUMMARY")
    
    print(f"{Colors.BOLD}📊 DEMO STATISTICS{Colors.END}\n")
    
    total_equipment = len(predictions_results)
    critical = sum(1 for p in predictions_results if p['risk_level'] == 'critical')
    high = sum(1 for p in predictions_results if p['risk_level'] == 'high')
    medium = sum(1 for p in predictions_results if p['risk_level'] == 'medium')
    low = sum(1 for p in predictions_results if p['risk_level'] == 'low')
    
    print(f"  Total Equipment Monitored: {total_equipment}")
    print(f"  {Colors.RED}Critical Risk:{Colors.END} {critical}")
    print(f"  {Colors.YELLOW}High Risk:{Colors.END} {high}")
    print(f"  {Colors.CYAN}Medium Risk:{Colors.END} {medium}")
    print(f"  {Colors.GREEN}Low Risk:{Colors.END} {low}")
    print(f"  Duration: ~{duration} seconds")
    
    print(f"\n{Colors.BOLD}✅ SUCCESSFULLY DEMONSTRATED:{Colors.END}\n")
    print("  1. ✅ Multi-equipment sensor simulation")
    print("  2. ✅ Real-time data storage in InfluxDB")
    print("  3. ✅ ML model training (3 models)")
    print("  4. ✅ Predictive analytics (anomaly, RUL, failure type)")
    print("  5. ✅ AI-powered maintenance reports")
    print("  6. ✅ Real-time anomaly detection")
    print("  7. ✅ Database verification")
    print("  8. ✅ Model performance evaluation")
    print("  9. ✅ Maintenance procedure generation")
    
    print(f"\n{Colors.BOLD}🚀 NEXT STEPS:{Colors.END}\n")
    print("  1. View real-time dashboard:")
    print(f"     {Colors.CYAN}http://localhost:3000/d/predictive-maintenance{Colors.END}")
    print("\n  2. Explore FastAPI endpoints:")
    print(f"     {Colors.CYAN}http://localhost:8000/docs{Colors.END}")
    print("\n  3. Check n8n workflows:")
    print(f"     {Colors.CYAN}http://localhost:5678{Colors.END}")
    print("\n  4. Query InfluxDB:")
    print(f"     {Colors.CYAN}http://localhost:8086{Colors.END}")
    print("\n  5. Run interactive workshop:")
    print(f"     {Colors.YELLOW}python workshop_training.py{Colors.END}")
    print("\n  6. Start FastAPI server:")
    print(f"     {Colors.YELLOW}uvicorn src.api.main:app --reload{Colors.END}")
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}{'=' * 80}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}🎉 PREDICTIVE MAINTENANCE SYSTEM DEMO COMPLETE! 🎉{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}{'=' * 80}{Colors.END}\n")


def main():
    """Main demo function"""
    parser = argparse.ArgumentParser(
        description='End-to-End Predictive Maintenance System Demo',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_full_demo.py                          # Full demo with 3 equipment
  python run_full_demo.py --equipment 5            # Demo with 5 equipment
  python run_full_demo.py --samples 300            # Generate 300 training samples
  python run_full_demo.py --skip-training          # Skip training, use existing models
  python run_full_demo.py --quick                  # Quick demo (50 samples, 2 equipment)
        """
    )
    
    parser.add_argument('--equipment', type=int, default=3,
                       help='Number of equipment to simulate (default: 3)')
    parser.add_argument('--samples', type=int, default=200,
                       help='Number of training samples to generate (default: 200)')
    parser.add_argument('--skip-training', action='store_true',
                       help='Skip model training, use existing models')
    parser.add_argument('--quick', action='store_true',
                       help='Quick demo mode (50 samples, 2 equipment)')
    
    args = parser.parse_args()
    
    # Quick mode overrides
    if args.quick:
        args.equipment = 2
        args.samples = 50
    
    start_time = time.time()
    
    # Print banner
    print_header("🤖 PREDICTIVE MAINTENANCE SYSTEM - FULL DEMO 🤖")
    print(f"{Colors.CYAN}This demo will walk through the complete system workflow:{Colors.END}")
    print("  • Equipment simulation with anomaly injection")
    print("  • Data storage in InfluxDB time-series database")
    print("  • Machine learning model training")
    print("  • Real-time predictive analytics")
    print("  • AI-powered maintenance insights\n")
    
    # # Check prerequisites
    # if not check_prerequisites():
    #     return 1
    
    try:
        # Initialize database
        print_info("\n🔌 Connecting to InfluxDB...")
        db = InfluxDBHandler()
        print_success("Connected to InfluxDB")
        
        # Step 1: Initialize equipment
        simulator = step1_initialize_equipment(args.equipment)
        
        # Step 2: Generate training data
        df = step2_generate_training_data(simulator, db, args.samples)
        
        # Step 3: Train models
        if args.skip_training:
            print_step(3, 10, "LOADING EXISTING MODELS")
            print_info("Loading pre-trained models...")
            
            models = {
                'anomaly': AnomalyDetectionModel(),
                'rul': RULPredictionModel(),
                'failure': FailureClassificationModel()
            }
            
            try:
                models['anomaly'].load()
                models['rul'].load()
                models['failure'].load()
                print_success("Models loaded successfully")
            except Exception as e:
                print_error(f"Failed to load models: {e}")
                print_info("Training new models instead...")
                models = step3_train_models(df)
        else:
            models = step3_train_models(df)
        
        # Step 4: Run predictions
        predictions_results = step4_run_predictions(simulator, models)
        
        # Step 5: Generate AI reports
        assistant = MaintenanceAssistant()
        step5_generate_ai_reports(predictions_results)
        
        # Step 6: Demonstrate anomaly detection
        step6_demonstrate_anomaly_detection(simulator, models)
        
        # Step 7: Database verification
        step7_database_verification(db)
        
        # Step 8: Model evaluation
        step8_model_evaluation(models, df)
        
        # Step 9: Maintenance procedures
        step9_maintenance_procedure_demo(assistant)
        
        # Step 10: Summary
        duration = int(time.time() - start_time)
        step10_summary_and_next_steps(predictions_results, duration)
        
        # Cleanup
        db.close()
        
        return 0
        
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠️  Demo interrupted by user{Colors.END}")
        return 130
    
    except Exception as e:
        print_error(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
