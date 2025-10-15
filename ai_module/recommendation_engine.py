"""
AI Recommendation Engine for Smart Event Management System
Analyzes attendance patterns and suggests optimal time slots for events
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import mysql.connector
from datetime import datetime, timedelta
import pickle
import os
import logging

logger = logging.getLogger(__name__)

class EventRecommendationEngine:
    """AI engine for recommending optimal event scheduling"""
    
    def __init__(self, db_config):
        self.db_config = db_config
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = [
            'hour', 'day_of_week', 'month', 'event_type_encoded', 
            'venue_capacity', 'department_encoded', 'year_of_study'
        ]
        
    def get_db_connection(self):
        """Create database connection"""
        try:
            connection = mysql.connector.connect(**self.db_config)
            return connection
        except Exception as e:
            logger.error(f"Error connecting to database: {e}")
            return None
    
    def load_historical_data(self):
        """Load historical event and attendance data"""
        connection = self.get_db_connection()
        if not connection:
            return None
        
        try:
            query = """
            SELECT 
                e.event_id,
                e.event_name,
                e.event_type,
                e.start_date,
                e.start_time,
                e.end_date,
                e.end_time,
                e.max_participants,
                v.capacity as venue_capacity,
                s.department,
                s.year_of_study,
                COUNT(r.registration_id) as total_registrations,
                COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) as attendance_count,
                ROUND((COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) / 
                       NULLIF(COUNT(r.registration_id), 0)) * 100, 2) as attendance_percentage
            FROM Events e
            LEFT JOIN Venues v ON e.venue_id = v.venue_id
            LEFT JOIN Registrations r ON e.event_id = r.event_id AND r.status = 'registered'
            LEFT JOIN Students s ON r.student_id = s.student_id
            LEFT JOIN Attendance a ON e.event_id = a.event_id AND r.student_id = a.student_id
            WHERE e.status = 'completed'
            GROUP BY e.event_id, e.event_name, e.event_type, e.start_date, e.start_time, 
                     e.end_date, e.end_time, e.max_participants, v.capacity, s.department, s.year_of_study
            """
            
            df = pd.read_sql(query, connection)
            return df
        except Exception as e:
            logger.error(f"Error loading historical data: {e}")
            return None
        finally:
            if connection.is_connected():
                connection.close()
    
    def preprocess_data(self, df):
        """Preprocess data for machine learning"""
        if df is None or df.empty:
            return None
        
        # Create features from datetime
        df['start_datetime'] = pd.to_datetime(df['start_date'] + ' ' + df['start_time'])
        df['hour'] = df['start_datetime'].dt.hour
        df['day_of_week'] = df['start_datetime'].dt.dayofweek
        df['month'] = df['start_datetime'].dt.month
        
        # Encode categorical variables
        categorical_columns = ['event_type', 'department']
        for col in categorical_columns:
            if col in df.columns:
                le = LabelEncoder()
                df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
        
        # Handle missing values
        df = df.fillna(0)
        
        # Create target variable (attendance percentage)
        df['target'] = df['attendance_percentage'].fillna(0)
        
        return df
    
    def train_model(self):
        """Train the recommendation model"""
        df = self.load_historical_data()
        if df is None or df.empty:
            logger.warning("No historical data available for training")
            return False
        
        df = self.preprocess_data(df)
        if df is None:
            return False
        
        # Prepare features and target
        X = df[self.feature_columns].fillna(0)
        y = df['target'].fillna(0)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            max_depth=10,
            min_samples_split=5
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        mse = mean_squared_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        logger.info(f"Model trained - MSE: {mse:.2f}, R2: {r2:.2f}")
        
        # Save model
        self.save_model()
        return True
    
    def predict_attendance(self, event_type, venue_capacity, department=None, year_of_study=None):
        """Predict attendance for different time slots"""
        if self.model is None:
            logger.error("Model not trained")
            return None
        
        # Generate time slots for prediction
        time_slots = self.generate_time_slots()
        predictions = []
        
        for slot in time_slots:
            # Prepare features
            features = {
                'hour': slot['hour'],
                'day_of_week': slot['day_of_week'],
                'month': slot['month'],
                'event_type_encoded': self.encode_event_type(event_type),
                'venue_capacity': venue_capacity,
                'department_encoded': self.encode_department(department),
                'year_of_study': year_of_study or 3
            }
            
            # Create feature vector
            feature_vector = np.array([features[col] for col in self.feature_columns]).reshape(1, -1)
            feature_vector_scaled = self.scaler.transform(feature_vector)
            
            # Predict attendance
            predicted_attendance = self.model.predict(feature_vector_scaled)[0]
            predictions.append({
                'time_slot': slot,
                'predicted_attendance': max(0, min(100, predicted_attendance))
            })
        
        return predictions
    
    def generate_time_slots(self):
        """Generate possible time slots for events"""
        time_slots = []
        
        # Weekdays (Monday-Friday)
        for day in range(5):  # Monday to Friday
            for hour in [9, 10, 11, 14, 15, 16, 17]:  # Common event hours
                time_slots.append({
                    'hour': hour,
                    'day_of_week': day,
                    'month': datetime.now().month,
                    'day_name': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'][day]
                })
        
        # Weekends
        for day in [5, 6]:  # Saturday, Sunday
            for hour in [10, 11, 14, 15, 16]:  # Weekend hours
                time_slots.append({
                    'hour': hour,
                    'day_of_week': day,
                    'month': datetime.now().month,
                    'day_name': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][day]
                })
        
        return time_slots
    
    def encode_event_type(self, event_type):
        """Encode event type"""
        if 'event_type' in self.label_encoders:
            try:
                return self.label_encoders['event_type'].transform([event_type])[0]
            except:
                return 0
        return 0
    
    def encode_department(self, department):
        """Encode department"""
        if 'department' in self.label_encoders:
            try:
                return self.label_encoders['department'].transform([department])[0]
            except:
                return 0
        return 0
    
    def get_recommendations(self, event_type, venue_capacity, department=None, year_of_study=None):
        """Get top time slot recommendations"""
        predictions = self.predict_attendance(event_type, venue_capacity, department, year_of_study)
        if not predictions:
            return []
        
        # Sort by predicted attendance
        recommendations = sorted(predictions, key=lambda x: x['predicted_attendance'], reverse=True)
        
        # Return top 5 recommendations
        return recommendations[:5]
    
    def save_model(self):
        """Save trained model and encoders"""
        model_dir = 'models'
        os.makedirs(model_dir, exist_ok=True)
        
        # Save model
        with open(os.path.join(model_dir, 'attendance_model.pkl'), 'wb') as f:
            pickle.dump(self.model, f)
        
        # Save scaler
        with open(os.path.join(model_dir, 'scaler.pkl'), 'wb') as f:
            pickle.dump(self.scaler, f)
        
        # Save encoders
        with open(os.path.join(model_dir, 'encoders.pkl'), 'wb') as f:
            pickle.dump(self.label_encoders, f)
        
        logger.info("Model saved successfully")
    
    def load_model(self):
        """Load trained model and encoders"""
        model_dir = 'models'
        
        try:
            # Load model
            with open(os.path.join(model_dir, 'attendance_model.pkl'), 'rb') as f:
                self.model = pickle.load(f)
            
            # Load scaler
            with open(os.path.join(model_dir, 'scaler.pkl'), 'rb') as f:
                self.scaler = pickle.load(f)
            
            # Load encoders
            with open(os.path.join(model_dir, 'encoders.pkl'), 'rb') as f:
                self.label_encoders = pickle.load(f)
            
            logger.info("Model loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def analyze_attendance_patterns(self):
        """Analyze attendance patterns and return insights"""
        df = self.load_historical_data()
        if df is None or df.empty:
            return None
        
        df = self.preprocess_data(df)
        if df is None:
            return None
        
        insights = {
            'best_hours': df.groupby('hour')['attendance_percentage'].mean().sort_values(ascending=False).head(3).to_dict(),
            'best_days': df.groupby('day_of_week')['attendance_percentage'].mean().sort_values(ascending=False).head(3).to_dict(),
            'best_event_types': df.groupby('event_type')['attendance_percentage'].mean().sort_values(ascending=False).to_dict(),
            'department_preferences': df.groupby('department')['attendance_percentage'].mean().sort_values(ascending=False).to_dict(),
            'average_attendance': df['attendance_percentage'].mean(),
            'total_events': len(df)
        }
        
        return insights

# Example usage and testing
if __name__ == "__main__":
    # Database configuration
    db_config = {
        'host': 'localhost',
        'database': 'smart_event_management',
        'user': 'root',
        'password': 'password',
        'charset': 'utf8mb4'
    }
    
    # Initialize recommendation engine
    engine = EventRecommendationEngine(db_config)
    
    # Train model
    if engine.train_model():
        print("Model trained successfully")
        
        # Get recommendations
        recommendations = engine.get_recommendations(
            event_type='workshop',
            venue_capacity=100,
            department='Computer Science',
            year_of_study=3
        )
        
        print("Top 5 time slot recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec['time_slot']['day_name']} at {rec['time_slot']['hour']}:00 - "
                  f"Predicted Attendance: {rec['predicted_attendance']:.1f}%")
        
        # Analyze patterns
        insights = engine.analyze_attendance_patterns()
        if insights:
            print("\nAttendance Pattern Analysis:")
            print(f"Average Attendance: {insights['average_attendance']:.1f}%")
            print(f"Total Events Analyzed: {insights['total_events']}")
    else:
        print("Failed to train model")




