"""
Advanced Sensor Simulation with Realistic Degradation Patterns
Simulates: Vibration, Temperature, Current/Power, and Acoustic Emissions
Equipment: Motors, Pumps, Bearings, Production Lines
"""
import numpy as np
import pandas as pd
import time
from datetime import datetime
from typing import Dict, List
from dataclasses import dataclass
import random


@dataclass
class EquipmentState:
    """Track equipment degradation state"""
    equipment_id: str
    equipment_type: str  # motor, pump, bearing, production_line
    health_score: float = 100.0  # 100 = perfect, 0 = failed
    operating_hours: float = 0.0
    degradation_rate: float = 0.01  # per hour
    last_maintenance: float = 0.0
    failure_threshold: float = 20.0
    
    # Component-specific wear
    bearing_wear: float = 0.0
    vibration_baseline: float = 1.0
    temperature_baseline: float = 40.0
    current_baseline: float = 10.0
    acoustic_baseline: float = 50.0


class SensorSimulator:
    """
    Realistic sensor data simulator with degradation patterns
    
    Teaching Points:
    - How sensor data degrades over time
    - Realistic noise patterns
    - Anomaly injection
    - Multi-sensor correlation
    """
    
    def __init__(self, equipment_id: str, equipment_type: str, seed: int = None):
        self.equipment_id = equipment_id
        self.equipment_type = equipment_type
        
        if seed:
            np.random.seed(seed)
            random.seed(seed)
        
        # Initialize equipment state
        self.state = EquipmentState(
            equipment_id=equipment_id,
            equipment_type=equipment_type
        )
        
        # Set equipment-specific baselines
        self._set_baselines()
        
        # Time tracking
        self.start_time = time.time()
        self.last_update = self.start_time
        
    def _set_baselines(self):
        """Set realistic baseline values per equipment type"""
        baselines = {
            "motor": {
                "vibration": 1.2,  # mm/s RMS
                "temperature": 45.0,  # °C
                "current": 12.0,  # Amperes
                "acoustic": 55.0,  # dB
                "degradation_rate": 0.008
            },
            "pump": {
                "vibration": 2.5,
                "temperature": 50.0,
                "current": 15.0,
                "acoustic": 65.0,
                "degradation_rate": 0.012
            },
            "bearing": {
                "vibration": 0.8,
                "temperature": 40.0,
                "current": 8.0,
                "acoustic": 45.0,
                "degradation_rate": 0.015
            },
            "production_line": {
                "vibration": 3.0,
                "temperature": 55.0,
                "current": 25.0,
                "acoustic": 70.0,
                "degradation_rate": 0.005
            }
        }
        
        base = baselines.get(self.equipment_type, baselines["motor"])
        self.state.vibration_baseline = base["vibration"]
        self.state.temperature_baseline = base["temperature"]
        self.state.current_baseline = base["current"]
        self.state.acoustic_baseline = base["acoustic"]
        self.state.degradation_rate = base["degradation_rate"]
    
    def update_degradation(self, time_delta_hours: float):
        """
        Update equipment health based on operating time
        
        Teaching: Equipment degrades over time, faster when running hot or under load
        """
        # Natural degradation
        self.state.operating_hours += time_delta_hours
        degradation = self.state.degradation_rate * time_delta_hours
        
        # Accelerated degradation under stress
        if self.state.temperature_baseline > 70:
            degradation *= 1.5
        
        # Update health
        self.state.health_score = max(0, self.state.health_score - degradation)
        
        # Update bearing wear (affects vibration)
        self.state.bearing_wear += degradation * 0.5
    
    def generate_vibration(self) -> float:
        """
        Generate vibration reading (mm/s RMS)
        
        Teaching: Vibration increases with bearing wear and imbalance
        - Normal: 0.5-3.0 mm/s
        - Warning: 3.0-7.0 mm/s  
        - Critical: >7.0 mm/s
        """
        base = self.state.vibration_baseline
        
        # Health-based increase
        health_factor = 1 + (100 - self.state.health_score) / 50
        
        # Bearing wear effect
        wear_effect = self.state.bearing_wear * 0.1
        
        # Random noise (sensor noise + mechanical vibration)
        noise = np.random.normal(0, base * 0.1)
        
        # Periodic component (rotation frequency)
        rotation_freq = 30  # Hz (1800 RPM)
        time_now = time.time() - self.start_time
        periodic = 0.2 * base * np.sin(2 * np.pi * rotation_freq * time_now)
        
        vibration = base * health_factor + wear_effect + noise + periodic
        
        return max(0.1, vibration)
    
    def generate_temperature(self) -> float:
        """
        Generate temperature reading (°C)
        
        Teaching: Temperature rises with friction, electrical resistance, poor lubrication
        - Normal: 30-60°C
        - Warning: 60-80°C
        - Critical: >80°C
        """
        base = self.state.temperature_baseline
        
        # Health degradation causes heating
        health_factor = 1 + (100 - self.state.health_score) / 100
        
        # Bearing wear causes friction heating
        friction_heat = self.state.bearing_wear * 2
        
        # Random fluctuation
        noise = np.random.normal(0, 2.0)
        
        # Ambient variation
        time_now = time.time() - self.start_time
        ambient_variation = 3 * np.sin(2 * np.pi * time_now / 3600)  # hourly cycle
        
        temperature = base * health_factor + friction_heat + noise + ambient_variation
        
        return max(20, min(120, temperature))
    
    def generate_current(self) -> float:
        """
        Generate current/power consumption reading (Amperes)
        
        Teaching: Current increases with mechanical resistance and inefficiency
        - Baseline depends on equipment
        - Increases 10-30% as equipment degrades
        """
        base = self.state.current_baseline
        
        # Degradation increases current draw
        health_factor = 1 + (100 - self.state.health_score) / 200
        
        # Load variation
        load_variation = np.random.uniform(0.9, 1.1)
        
        # Random noise
        noise = np.random.normal(0, base * 0.05)
        
        current = base * health_factor * load_variation + noise
        
        return max(0.5, current)
    
    def generate_acoustic(self) -> float:
        """
        Generate acoustic emission reading (dB)
        
        Teaching: Acoustic signatures change with wear (bearing defects, cavitation)
        - Normal: 40-65 dB
        - Warning: 65-80 dB
        - Critical: >80 dB
        """
        base = self.state.acoustic_baseline
        
        # Bearing defects create acoustic emissions
        defect_noise = self.state.bearing_wear * 3
        
        # Health degradation
        health_factor = 1 + (100 - self.state.health_score) / 150
        
        # Random component
        noise = np.random.normal(0, 3.0)
        
        # Impulse events (bearing defects)
        if random.random() < (0.01 * (100 - self.state.health_score)):
            impulse = random.uniform(10, 25)
        else:
            impulse = 0
        
        acoustic = base * health_factor + defect_noise + noise + impulse
        
        return max(30, min(100, acoustic))
    
    def inject_anomaly(self, anomaly_type: str = "random"):
        """
        Inject specific anomaly patterns for testing
        
        Teaching: Different failure modes have different signatures
        """
        if anomaly_type == "bearing_failure":
            self.state.bearing_wear += 20
            self.state.health_score -= 30
        elif anomaly_type == "overheating":
            self.state.temperature_baseline += 25
            self.state.health_score -= 20
        elif anomaly_type == "imbalance":
            self.state.vibration_baseline *= 2.5
            self.state.health_score -= 15
        elif anomaly_type == "electrical_fault":
            self.state.current_baseline *= 1.5
            self.state.health_score -= 25
        else:
            # Random anomaly
            self.state.health_score -= random.uniform(20, 40)
    
    def read_sensors(self) -> Dict:
        """
        Read all sensors and return data dictionary
        
        Returns realistic multi-sensor data with correlations
        """
        # Update degradation
        current_time = time.time()
        time_delta = (current_time - self.last_update) / 3600  # hours
        self.update_degradation(time_delta)
        self.last_update = current_time
        
        # Generate sensor readings
        data = {
            "timestamp": datetime.now().isoformat(),
            "equipment_id": self.equipment_id,
            "equipment_type": self.equipment_type,
            
            # Sensor readings
            "vibration_rms": round(self.generate_vibration(), 3),
            "temperature": round(self.generate_temperature(), 2),
            "current": round(self.generate_current(), 2),
            "acoustic_db": round(self.generate_acoustic(), 1),
            
            # Computed features
            "operating_hours": round(self.state.operating_hours, 2),
            "health_score": round(self.state.health_score, 2),
            
            # Metadata
            "is_anomaly": self.state.health_score < 30,
            "maintenance_due": self.state.health_score < self.state.failure_threshold
        }
        
        return data
    
    def reset_after_maintenance(self):
        """Simulate maintenance reset"""
        self.state.health_score = 100.0
        self.state.bearing_wear = 0.0
        self.state.last_maintenance = self.state.operating_hours
        self._set_baselines()


class MultiEquipmentSimulator:
    """
    Simulate multiple equipment simultaneously
    
    Teaching: Real shopfloor has multiple machines with different states
    """
    
    def __init__(self, equipment_config: List[Dict]):
        """
        equipment_config: [{"id": "MOTOR-01", "type": "motor"}, ...]
        """
        self.simulators = {}
        
        for config in equipment_config:
            sim = SensorSimulator(
                equipment_id=config["id"],
                equipment_type=config["type"]
            )
            self.simulators[config["id"]] = sim
    
    def read_all_sensors(self) -> List[Dict]:
        """Read all equipment sensors"""
        return [sim.read_sensors() for sim in self.simulators.values()]
    
    def get_equipment_status(self) -> pd.DataFrame:
        """Get summary status of all equipment"""
        data = self.read_all_sensors()
        return pd.DataFrame(data)


# Example usage and testing
if __name__ == "__main__":
    print("=" * 70)
    print("REALISTIC SENSOR SIMULATION FOR PREDICTIVE MAINTENANCE")
    print("=" * 70)
    
    # Setup equipment
    equipment_config = [
        {"id": "MOTOR-01", "type": "motor"},
        {"id": "PUMP-01", "type": "pump"},
        {"id": "BEARING-01", "type": "bearing"},
        {"id": "LINE-01", "type": "production_line"}
    ]
    
    multi_sim = MultiEquipmentSimulator(equipment_config)
    
    print("\n📊 Reading sensors every 5 seconds...")
    print("💡 Teaching: Observe how sensor values correlate and change")
    print("⚠️  Press Ctrl+C to stop\n")
    
    try:
        iteration = 0
        while True:
            df = multi_sim.get_equipment_status()
            
            print(f"\n--- Iteration {iteration} ---")
            print(df[["equipment_id", "vibration_rms", "temperature", 
                     "current", "health_score", "is_anomaly"]])
            
            # Inject anomaly occasionally for testing
            if iteration == 10:
                print("\nINJECTING BEARING FAILURE ANOMALY to BEARING-01")
                multi_sim.simulators["BEARING-01"].inject_anomaly("bearing_failure")
            
            iteration += 1
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n\n✅ Simulation stopped.")
        print("📈 Final equipment status:")
        final_df = multi_sim.get_equipment_status()
        print(final_df)
