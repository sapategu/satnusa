"""
LangChain-based AI Maintenance Assistant
Provides: Automated Reports, Root Cause Analysis, Maintenance Recommendations
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import SystemMessage, HumanMessage
from typing import Dict
import pandas as pd
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ..config import settings


class MaintenanceAssistant:
    """
    AI-powered Maintenance Assistant using LangChain
    
    Teaching Points:
    - RAG for equipment documentation
    - Automated report generation
    - Root cause analysis from sensor patterns
    - Maintenance procedure recommendations
    """
    
    def __init__(self, api_key: str = None, model: str = None):
        """Initialize the AI assistant"""
        self.api_key = api_key or settings.GOOGLE_API_KEY
        self.model_name = model or settings.GOOGLE_MODEL
        
        if not self.api_key:
            print("⚠️  Warning: Google API key not set. AI features will be limited.")
            print("   Set GOOGLE_API_KEY in .env file or environment variable")
            self.llm = None
        else:
            self.llm = ChatGoogleGenerativeAI(
                google_api_key=self.api_key,
                model=self.model_name,
                temperature=0.3  # Lower temperature for more consistent technical responses
            )
            print(f"✅ AI Assistant initialized with model: {self.model_name}")
        
        # Knowledge base for RAG
        self.knowledge_base = self._build_knowledge_base()
    
    def _build_knowledge_base(self) -> Dict[str, str]:
        """
        Build knowledge base for equipment maintenance
        
        In production: This would be loaded from vector database (ChromaDB, Pinecone)
        For training: We use structured dictionaries
        """
        return {
            "bearing_failure": """
            BEARING FAILURE - Symptoms and Actions:
            
            Symptoms:
            - High vibration (>5 mm/s RMS)
            - Elevated acoustic emissions (>75 dB)
            - Possible temperature increase
            - Grinding or rumbling sounds
            
            Root Causes:
            - Inadequate lubrication
            - Contamination (dirt, moisture)
            - Misalignment
            - Overloading
            - Fatigue (end of service life)
            
            Immediate Actions:
            1. Reduce equipment speed if possible
            2. Inspect for abnormal sounds
            3. Check lubrication levels
            4. Schedule bearing replacement within 48-72 hours
            
            Maintenance Procedure:
            1. Lock out / Tag out equipment
            2. Remove load from bearing
            3. Clean housing thoroughly
            4. Inspect shaft for damage
            5. Install new bearing with proper alignment
            6. Apply correct lubricant (type and quantity)
            7. Test run and verify vibration levels
            """,
            
            "overheating": """
            OVERHEATING - Symptoms and Actions:
            
            Symptoms:
            - Temperature >80°C
            - May accompany high current draw
            - Reduced efficiency
            - Thermal discoloration
            
            Root Causes:
            - Poor ventilation / blocked cooling
            - Excessive load
            - Electrical resistance issues
            - Friction from misalignment
            - Inadequate lubrication
            
            Immediate Actions:
            1. Reduce load if possible
            2. Verify cooling systems operational
            3. Check for obstructions in air flow
            4. Monitor temperature continuously
            5. Prepare for shutdown if >90°C
            
            Maintenance Procedure:
            1. Clean cooling fans and vents
            2. Check thermal paste on sensors
            3. Verify electrical connections are tight
            4. Inspect for misalignment
            5. Test under load and monitor temperature
            """,
            
            "imbalance": """
            MECHANICAL IMBALANCE - Symptoms and Actions:
            
            Symptoms:
            - High vibration at 1x rotational frequency
            - Relatively normal temperature
            - May cause bearing wear over time
            
            Root Causes:
            - Uneven mass distribution
            - Worn or damaged components
            - Loose mounting
            - Accumulation of debris
            
            Immediate Actions:
            1. Reduce speed if vibration is severe
            2. Check for loose bolts/mounting
            3. Inspect for obvious damage or debris
            4. Schedule balancing procedure
            
            Maintenance Procedure:
            1. Perform dynamic balancing
            2. Check coupling alignment
            3. Tighten all mounting bolts
            4. Replace worn components
            5. Verify vibration <2 mm/s after correction
            """,
            
            "electrical_fault": """
            ELECTRICAL FAULT - Symptoms and Actions:
            
            Symptoms:
            - High current draw (>120% rated)
            - Possible overheating
            - Erratic operation
            - Tripping circuit breakers
            
            Root Causes:
            - Phase imbalance
            - Winding insulation breakdown
            - Loose connections
            - Voltage irregularities
            - Motor winding damage
            
            Immediate Actions:
            1. Check voltage balance across phases
            2. Measure current on all phases
            3. Inspect connections for looseness/corrosion
            4. Consider immediate shutdown if current >150% rated
            
            Maintenance Procedure:
            1. Perform insulation resistance test
            2. Tighten all electrical connections
            3. Check for signs of arcing or burning
            4. Verify proper grounding
            5. Test motor winding resistance
            6. May require motor rewind or replacement
            """,
            
            "general_maintenance": """
            PREVENTIVE MAINTENANCE - Best Practices:
            
            Daily Checks:
            - Visual inspection for leaks, damage
            - Listen for unusual sounds
            - Check temperature by touch
            - Verify normal operation
            
            Weekly:
            - Record vibration readings
            - Check lubrication levels
            - Clean exterior surfaces
            - Inspect mounting bolts
            
            Monthly:
            - Detailed vibration analysis
            - Temperature trending
            - Electrical measurements
            - Lubrication replenishment
            
            Quarterly:
            - Alignment verification
            - Bearing inspection
            - Motor current signature analysis
            - Update maintenance records
            
            Annually:
            - Complete teardown inspection
            - Replace wear components
            - Recalibrate sensors
            - Performance testing
            """
        }
    
    def generate_maintenance_report(self, prediction_data: Dict) -> str:
        """
        Generate automated maintenance report from prediction data
        
        Args:
            prediction_data: Dictionary with prediction results
            
        Returns:
            Formatted maintenance report
        """
        if not self.llm:
            return self._generate_basic_report(prediction_data)
        
        # Build the user message with formatted data
        user_content = f"""Generate a maintenance report for the following equipment:
            
Equipment ID: {prediction_data.get('equipment_id', 'Unknown')}
Equipment Type: {prediction_data.get('equipment_type', 'Unknown')}

CURRENT STATUS:
- Anomaly Detected: {prediction_data.get('anomaly_detected', False)}
- Anomaly Probability: {prediction_data.get('anomaly_probability', 0):.1%}
- Remaining Useful Life: {prediction_data.get('rul_days', 0):.1f} days
- Predicted Failure Type: {prediction_data.get('failure_type', 'Unknown')}
- Risk Level: {prediction_data.get('risk_level', 'Unknown')}

SENSOR READINGS:
- Vibration: {prediction_data.get('vibration_rms', 0)} mm/s
- Temperature: {prediction_data.get('temperature', 0)}°C
- Current: {prediction_data.get('current', 0)} A
- Acoustic: {prediction_data.get('acoustic_db', 0)} dB

Generate a report with:
1. EXECUTIVE SUMMARY (2-3 sentences)
2. RISK ASSESSMENT
3. RECOMMENDED ACTIONS (specific and prioritized)
4. TIMELINE (when to act)
"""
        
        messages = [
            SystemMessage(content="""You are an expert maintenance engineer creating equipment health reports.
            Generate clear, actionable reports for shop floor technicians.
            Focus on: current status, risk assessment, and specific actions needed."""),
            HumanMessage(content=user_content)
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            print(f"⚠️  Error generating AI report: {e}")
            return self._generate_basic_report(prediction_data)
    
    def _generate_basic_report(self, data: Dict) -> str:
        """Generate basic report without AI (fallback)"""
        report = f"""
MAINTENANCE REPORT
{'=' * 60}

Equipment: {data.get('equipment_id', 'Unknown')} ({data.get('equipment_type', 'Unknown')})
Report Date: {data.get('timestamp', 'N/A')}

CURRENT STATUS:
- Risk Level: {data.get('risk_level', 'Unknown').upper()}
- Anomaly Detected: {'YES' if data.get('anomaly_detected') else 'NO'}
- Anomaly Probability: {data.get('anomaly_probability', 0):.1%}
- Remaining Useful Life: {data.get('rul_days', 0):.1f} days

SENSOR READINGS:
- Vibration: {data.get('vibration_rms', 0)} mm/s
- Temperature: {data.get('temperature', 0)}°C
- Current: {data.get('current', 0)} A
- Acoustic: {data.get('acoustic_db', 0)} dB

PREDICTED FAILURE TYPE: {data.get('failure_type', 'Unknown')}

RECOMMENDATION:
{"⚠️  IMMEDIATE MAINTENANCE REQUIRED" if data.get('maintenance_recommended') else "Continue monitoring"}
"""
        return report
    
    def analyze_root_cause(self, sensor_data: pd.DataFrame, failure_type: str) -> str:
        """
        Provide root cause analysis based on sensor patterns
        
        Args:
            sensor_data: DataFrame with historical sensor readings
            failure_type: Predicted failure type
            
        Returns:
            Root cause analysis text
        """
        # Get relevant knowledge
        knowledge = self.knowledge_base.get(failure_type, self.knowledge_base['general_maintenance'])
        
        # Calculate sensor statistics
        stats = {
            'vibration_trend': 'increasing' if sensor_data['vibration_rms'].diff().mean() > 0 else 'stable',
            'temp_trend': 'increasing' if sensor_data['temperature'].diff().mean() > 0 else 'stable',
            'vibration_max': sensor_data['vibration_rms'].max(),
            'temp_max': sensor_data['temperature'].max(),
            'current_max': sensor_data['current'].max()
        }
        
        if not self.llm:
            # Return knowledge base info
            analysis = f"""
ROOT CAUSE ANALYSIS
{'=' * 60}

Failure Type: {failure_type}

{knowledge}

SENSOR TRENDS:
- Vibration: {stats['vibration_trend']} (max: {stats['vibration_max']:.2f} mm/s)
- Temperature: {stats['temp_trend']} (max: {stats['temp_max']:.1f}°C)
- Current: Max {stats['current_max']:.1f} A
"""
            return analysis
        
        user_content = f"""Analyze the following equipment issue:

FAILURE TYPE: {failure_type}

SENSOR TRENDS:
- Vibration: {stats['vibration_trend']} (max: {stats['vibration_max']:.2f} mm/s)
- Temperature: {stats['temp_trend']} (max: {stats['temp_max']:.1f}°C)  
- Current: max {stats['current_max']:.1f} A

EQUIPMENT KNOWLEDGE:
{knowledge}

Provide root cause analysis with:
1. Most Likely Cause (based on sensor patterns)
2. Contributing Factors
3. Why This Diagnosis (explain the sensor evidence)
4. Next Diagnostic Steps
"""
        
        messages = [
            SystemMessage(content="""You are an expert in equipment diagnostics and root cause analysis.
            Analyze sensor patterns and provide specific, actionable insights."""),
            HumanMessage(content=user_content)
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            print(f"⚠️  Error generating root cause analysis: {e}")
            return self._generate_basic_report({'failure_type': failure_type})
    
    def get_maintenance_procedure(self, failure_type: str, urgency: str = "normal") -> str:
        """
        Get specific maintenance procedures for failure type
        
        Args:
            failure_type: Type of failure
            urgency: 'critical', 'high', 'normal'
            
        Returns:
            Step-by-step maintenance procedure
        """
        knowledge = self.knowledge_base.get(failure_type, self.knowledge_base['general_maintenance'])
        
        if not self.llm:
            return f"""
MAINTENANCE PROCEDURE
{'=' * 60}

Failure Type: {failure_type}
Urgency: {urgency.upper()}

{knowledge}
"""
        
        user_content = f"""Create a maintenance procedure for:

ISSUE: {failure_type}
URGENCY: {urgency}

REFERENCE KNOWLEDGE:
{knowledge}

Provide:
1. REQUIRED TOOLS & MATERIALS
2. SAFETY PRECAUTIONS
3. STEP-BY-STEP PROCEDURE (numbered)
4. VERIFICATION STEPS (how to confirm fix)
5. ESTIMATED TIME

Make it practical and specific for shop floor use.
"""
        
        messages = [
            SystemMessage(content="""You are a maintenance supervisor creating work orders.
            Provide clear, step-by-step procedures that technicians can follow."""),
            HumanMessage(content=user_content)
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            print(f"⚠️  Error generating procedure: {e}")
            return knowledge
    
    def answer_question(self, question: str, context: Dict = None) -> str:
        """
        Answer maintenance-related questions
        
        Args:
            question: User's question
            context: Optional context data
            
        Returns:
            Answer text
        """
        if not self.llm:
            return "AI assistant not available. Please set GOOGLE_API_KEY."
        
        # Build context string
        context_str = ""
        if context:
            context_str = "\n\nCurrent Equipment Context:\n"
            for key, value in context.items():
                context_str += f"- {key}: {value}\n"
        
        user_content = f"""{question}
            
{context_str}

Provide a clear, actionable answer."""
        
        messages = [
            SystemMessage(content="""You are an expert maintenance engineer assistant.
            Answer questions about predictive maintenance, equipment health, and troubleshooting.
            Be specific, practical, and safety-conscious."""),
            HumanMessage(content=user_content)
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            return f"Error processing question: {e}"


# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("AI MAINTENANCE ASSISTANT DEMO")
    print("=" * 70)
    
    # Initialize assistant
    assistant = MaintenanceAssistant()
    
    # Example prediction data
    example_prediction = {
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
    
    # Generate report
    print("\n📋 AUTOMATED MAINTENANCE REPORT:")
    print("-" * 70)
    report = assistant.generate_maintenance_report(example_prediction)
    print(report)
    
    # Get maintenance procedure
    print("\n\n🔧 MAINTENANCE PROCEDURE:")
    print("-" * 70)
    procedure = assistant.get_maintenance_procedure("bearing_failure", urgency="critical")
    print(procedure)
    
    # Example sensor data for root cause
    import numpy as np
    sample_data = pd.DataFrame({
        'vibration_rms': np.random.uniform(4, 7, 10),
        'temperature': np.random.uniform(65, 75, 10),
        'current': np.random.uniform(12, 15, 10)
    })
    
    print("\n\n🔍 ROOT CAUSE ANALYSIS:")
    print("-" * 70)
    root_cause = assistant.analyze_root_cause(sample_data, "bearing_failure")
    print(root_cause)
