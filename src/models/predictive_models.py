"""
Predictive Maintenance ML Models using RandomForest
Implements: Anomaly Detection, RUL Prediction, Failure Classification
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, confusion_matrix,
    mean_absolute_error, mean_squared_error, r2_score
)
import joblib
import os
# from datetime import datetime
from typing import Dict, Tuple, List
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings


class FeatureEngineering:
    """
    Feature engineering for predictive maintenance
    
    Teaching Points:
    - Rolling statistics capture trends
    - Rate of change detects anomalies
    - Domain-specific features
    """
    
    @staticmethod
    def create_features(df: pd.DataFrame) -> pd.DataFrame:
        """
        Create advanced features from raw sensor data
        
        Args:
            df: DataFrame with sensor readings
            
        Returns:
            DataFrame with additional features
        """
        df = df.copy()
        df = df.sort_values(['equipment_id', 'timestamp'])
        
        # Rolling statistics (3-point and 10-point windows)
        for col in ['vibration_rms', 'temperature', 'current', 'acoustic_db']:
            if col in df.columns:
                # Rolling mean
                df[f'{col}_rolling_mean_3'] = df.groupby('equipment_id')[col].transform(
                    lambda x: x.rolling(window=3, min_periods=1).mean()
                )
                df[f'{col}_rolling_mean_10'] = df.groupby('equipment_id')[col].transform(
                    lambda x: x.rolling(window=10, min_periods=1).mean()
                )
                
                # Rolling std (volatility)
                df[f'{col}_rolling_std_3'] = df.groupby('equipment_id')[col].transform(
                    lambda x: x.rolling(window=3, min_periods=1).std()
                ).fillna(0)
                
                # Rate of change
                df[f'{col}_rate_change'] = df.groupby('equipment_id')[col].transform(
                    lambda x: x.diff()
                ).fillna(0)
        
        # Multi-sensor features
        if all(col in df.columns for col in ['vibration_rms', 'temperature']):
            # Vibration-Temperature correlation (bearing issues)
            df['vib_temp_ratio'] = df['vibration_rms'] / (df['temperature'] + 1)
            
        if all(col in df.columns for col in ['current', 'temperature']):
            # Current-Temperature correlation (electrical issues)
            df['current_temp_product'] = df['current'] * df['temperature']
        
        if all(col in df.columns for col in ['vibration_rms', 'acoustic_db']):
            # Vibration-Acoustic correlation (mechanical issues)
            df['vib_acoustic_ratio'] = df['vibration_rms'] / (df['acoustic_db'] + 1)
        
        # Time-based features
        if 'operating_hours' in df.columns:
            df['operating_hours_squared'] = df['operating_hours'] ** 2
        
        return df
    
    @staticmethod
    def select_features() -> List[str]:
        """Return list of feature columns for modeling"""
        base_features = [
            'vibration_rms', 'temperature', 'current', 'acoustic_db',
            'operating_hours'
        ]
        
        engineered_features = [
            'vibration_rms_rolling_mean_3', 'vibration_rms_rolling_mean_10',
            'vibration_rms_rolling_std_3', 'vibration_rms_rate_change',
            'temperature_rolling_mean_3', 'temperature_rolling_mean_10',
            'temperature_rolling_std_3', 'temperature_rate_change',
            'current_rolling_mean_3', 'current_rolling_mean_10',
            'current_rolling_std_3', 'current_rate_change',
            'acoustic_db_rolling_mean_3', 'acoustic_db_rolling_mean_10',
            'acoustic_db_rolling_std_3', 'acoustic_db_rate_change',
            'vib_temp_ratio', 'current_temp_product', 'vib_acoustic_ratio',
            'operating_hours_squared'
        ]
        
        return base_features + engineered_features


class AnomalyDetectionModel:
    """
    Random Forest-based Anomaly Detection
    
    Teaching Points:
    - Binary classification: normal vs anomaly
    - Handles imbalanced data
    - Feature importance for root cause
    """
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=10,
            min_samples_leaf=5,
            class_weight='balanced',  # Handle imbalanced data
            random_state=42,
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.is_trained = False
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for training"""
        # Feature engineering
        df = FeatureEngineering.create_features(df)
        
        # Select features
        self.feature_columns = [col for col in FeatureEngineering.select_features() if col in df.columns]
        
        X = df[self.feature_columns].values
        y = df['is_anomaly'].values if 'is_anomaly' in df.columns else None
        
        # Handle missing values
        X = np.nan_to_num(X, nan=0.0)
        
        return X, y
    
    def train(self, df: pd.DataFrame) -> Dict:
        """
        Train anomaly detection model
        
        Args:
            df: Training data with 'is_anomaly' labels
            
        Returns:
            Training metrics
        """
        print("\n🔬 Training Anomaly Detection Model...")
        
        X, y = self.prepare_data(df)
        
        if y is None:
            raise ValueError("Training data must have 'is_anomaly' column")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        # y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        # Metrics
        metrics = {
            'accuracy': self.model.score(X_test_scaled, y_test),
            'classification_report': classification_report(y_test, y_pred, output_dict=True),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'feature_importance': dict(zip(
                self.feature_columns,
                self.model.feature_importances_.tolist()
            ))
        }
        
        print(f"✅ Model trained. Accuracy: {metrics['accuracy']:.3f}")
        print("\n📊 Classification Report:")
        print(classification_report(y_test, y_pred))
        
        return metrics
    
    def predict(self, df: pd.DataFrame) -> Dict:
        """
        Predict anomalies
        
        Returns:
            Dictionary with predictions and probabilities
        """
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        X, _ = self.prepare_data(df)
        X_scaled = self.scaler.transform(X)
        
        predictions = self.model.predict(X_scaled)
        proba = self.model.predict_proba(X_scaled)
        
        # Handle case where only one class exists (e.g., all normal data)
        if proba.shape[1] == 1:
            # If only one class, assume it's normal (class 0)
            probabilities = np.zeros(len(predictions))  # 0% probability of being anomaly
        else:
            probabilities = proba[:, 1]  # Probability of being anomaly (class 1)
        
        return {
            'is_anomaly': predictions.tolist(),
            'anomaly_probability': probabilities.tolist(),
            'confidence': (np.max(proba, axis=1)).tolist()
        }
    
    def get_feature_importance(self, top_n: int = 10) -> pd.DataFrame:
        """Get top important features"""
        if not self.is_trained:
            return pd.DataFrame()
        
        importance_df = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False).head(top_n)
        
        return importance_df
    
    def save(self, path: str):
        """Save model to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'is_trained': self.is_trained
        }, path)
        print(f"✅ Model saved to {path}")
    
    def load(self, path: str):
        """Load model from disk"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.feature_columns = data['feature_columns']
        self.is_trained = data['is_trained']
        print(f"✅ Model loaded from {path}")


class RULPredictionModel:
    """
    Remaining Useful Life (RUL) Prediction using Random Forest Regressor
    
    Teaching Points:
    - Regression problem: predict hours until failure
    - Critical for maintenance planning
    - Confidence intervals for decision making
    """
    
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=150,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.is_trained = False
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for training"""
        df = FeatureEngineering.create_features(df)
        
        self.feature_columns = [col for col in FeatureEngineering.select_features() if col in df.columns]
        
        X = df[self.feature_columns].values
        
        # Calculate RUL from health score
        # RUL = (health_score / degradation_rate) in hours
        # Simplified: RUL inversely proportional to (100 - health_score)
        if 'health_score' in df.columns:
            y = 100 - df['health_score'].values  # Hours until failure approximation
        else:
            y = None
        
        X = np.nan_to_num(X, nan=0.0)
        
        return X, y
    
    def train(self, df: pd.DataFrame) -> Dict:
        """
        Train RUL prediction model
        
        Args:
            df: Training data with 'health_score'
            
        Returns:
            Training metrics
        """
        print("\n🔬 Training RUL Prediction Model...")
        
        X, y = self.prepare_data(df)
        
        if y is None:
            raise ValueError("Training data must have 'health_score' column")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        
        metrics = {
            'mae': mean_absolute_error(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'r2_score': r2_score(y_test, y_pred),
            'feature_importance': dict(zip(
                self.feature_columns,
                self.model.feature_importances_.tolist()
            ))
        }
        
        print(f"✅ Model trained. MAE: {metrics['mae']:.2f} hours, R²: {metrics['r2_score']:.3f}")
        
        return metrics
    
    def predict(self, df: pd.DataFrame) -> Dict:
        """
        Predict RUL
        
        Returns:
            Dictionary with RUL predictions
        """
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        X, _ = self.prepare_data(df)
        X_scaled = self.scaler.transform(X)
        
        # Predictions from all trees
        predictions = self.model.predict(X_scaled)
        
        # Confidence interval using individual trees
        tree_predictions = np.array([tree.predict(X_scaled) for tree in self.model.estimators_])
        std_predictions = np.std(tree_predictions, axis=0)
        
        return {
            'rul_hours': predictions.tolist(),
            'rul_days': (predictions / 24).tolist(),
            'confidence_std': std_predictions.tolist(),
            'upper_bound': (predictions + 1.96 * std_predictions).tolist(),
            'lower_bound': np.maximum(0, predictions - 1.96 * std_predictions).tolist()
        }
    
    def save(self, path: str):
        """Save model to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'is_trained': self.is_trained
        }, path)
        print(f"✅ Model saved to {path}")
    
    def load(self, path: str):
        """Load model from disk"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.feature_columns = data['feature_columns']
        self.is_trained = data['is_trained']
        print(f"✅ Model loaded from {path}")


class FailureClassificationModel:
    """
    Failure Type Classification using Random Forest
    
    Teaching Points:
    - Multi-class classification
    - Identifies root cause of failure
    - Guides maintenance actions
    """
    
    def __init__(self):
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            random_state=42,
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_columns = []
        self.is_trained = False
        
        # Failure types based on sensor patterns
        self.failure_types = [
            'normal',
            'bearing_failure',
            'overheating',
            'imbalance',
            'electrical_fault',
            'general_degradation'
        ]
    
    def _infer_failure_type(self, row) -> str:
        """Infer failure type from sensor patterns"""
        if row.get('health_score', 100) > 70:
            return 'normal'
        
        # Bearing failure: high vibration + high acoustic
        if row.get('vibration_rms', 0) > 5 and row.get('acoustic_db', 0) > 75:
            return 'bearing_failure'
        
        # Overheating: high temperature
        if row.get('temperature', 0) > 80:
            return 'overheating'
        
        # Imbalance: high vibration + normal temperature
        if row.get('vibration_rms', 0) > 4 and row.get('temperature', 0) < 70:
            return 'imbalance'
        
        # Electrical fault: high current
        if row.get('current', 0) > 20:
            return 'electrical_fault'
        
        return 'general_degradation'
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for training"""
        df = FeatureEngineering.create_features(df)
        
        self.feature_columns = [col for col in FeatureEngineering.select_features() if col in df.columns]
        
        X = df[self.feature_columns].values
        
        # Infer failure types if not provided
        if 'failure_type' not in df.columns:
            df['failure_type'] = df.apply(self._infer_failure_type, axis=1)
        
        y = self.label_encoder.fit_transform(df['failure_type'].values)
        
        X = np.nan_to_num(X, nan=0.0)
        
        return X, y
    
    def train(self, df: pd.DataFrame) -> Dict:
        """Train failure classification model"""
        print("\n🔬 Training Failure Classification Model...")
        
        X, y = self.prepare_data(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        
        # Get unique classes in test data
        unique_test_classes = np.unique(np.concatenate([y_test, y_pred]))
        target_names = [self.label_encoder.classes_[i] for i in unique_test_classes]
        
        metrics = {
            'accuracy': self.model.score(X_test_scaled, y_test),
            'classification_report': classification_report(
                y_test, y_pred,
                labels=unique_test_classes,
                target_names=target_names,
                output_dict=True,
                zero_division=0
            ),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
            'classes': self.label_encoder.classes_.tolist(),
            'active_classes': target_names
        }
        
        print(f"✅ Model trained. Accuracy: {metrics['accuracy']:.3f}")
        
        return metrics
    
    def predict(self, df: pd.DataFrame) -> Dict:
        """Predict failure type"""
        if not self.is_trained:
            raise ValueError("Model must be trained first")
        
        X, _ = self.prepare_data(df)
        X_scaled = self.scaler.transform(X)
        
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)
        
        # Clip predictions to valid range to avoid unseen labels
        n_classes = len(self.label_encoder.classes_)
        predictions = np.clip(predictions, 0, n_classes - 1)
        
        # Handle case where predictions might be outside the label encoder's range
        try:
            failure_types = self.label_encoder.inverse_transform(predictions)
        except ValueError:
            # Fallback: use the most frequent class or 'general_degradation'
            failure_types = np.array(['general_degradation'] * len(predictions))
        
        return {
            'failure_type': failure_types.tolist(),
            'probabilities': {
                cls: probabilities[:, i].tolist()
                for i, cls in enumerate(self.label_encoder.classes_)
            },
            'confidence': (np.max(probabilities, axis=1)).tolist(),
            'n_classes_trained': n_classes
        }
    
    def save(self, path: str):
        """Save model to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder,
            'feature_columns': self.feature_columns,
            'is_trained': self.is_trained
        }, path)
        print(f"✅ Model saved to {path}")
    
    def load(self, path: str):
        """Load model from disk"""
        data = joblib.load(path)
        self.model = data['model']
        self.scaler = data['scaler']
        self.label_encoder = data['label_encoder']
        self.feature_columns = data['feature_columns']
        self.is_trained = data['is_trained']
        print(f"✅ Model loaded from {path}")


# Example usage
if __name__ == "__main__":
    print("=" * 70)
    print("ML MODELS TRAINING DEMO")
    print("=" * 70)
    
    # Generate synthetic training data
    from sensors.simulator import MultiEquipmentSimulator
    
    equipment_config = [
        {"id": "MOTOR-01", "type": "motor"},
        {"id": "PUMP-01", "type": "pump"},
    ]
    
    simulator = MultiEquipmentSimulator(equipment_config)
    
    print("\n📊 Generating training data...")
    data_points = []
    for i in range(500):
        data_points.extend(simulator.read_all_sensors())
        
        # Inject anomalies
        if i % 50 == 0 and i > 0:
            simulator.simulators["MOTOR-01"].inject_anomaly("bearing_failure")
    
    df_train = pd.DataFrame(data_points)
    print(f"✅ Generated {len(df_train)} training samples")
    
    # Train models
    anomaly_model = AnomalyDetectionModel()
    anomaly_metrics = anomaly_model.train(df_train)
    
    rul_model = RULPredictionModel()
    rul_metrics = rul_model.train(df_train)
    
    failure_model = FailureClassificationModel()
    failure_metrics = failure_model.train(df_train)
    
    # Save models
    os.makedirs(settings.MODEL_PATH, exist_ok=True)
    anomaly_model.save(f"{settings.MODEL_PATH}/anomaly_model.joblib")
    rul_model.save(f"{settings.MODEL_PATH}/rul_model.joblib")
    failure_model.save(f"{settings.MODEL_PATH}/failure_model.joblib")
    
    print("\n✅ All models trained and saved!")
