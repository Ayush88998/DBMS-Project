"""
API Integration for AI Recommendation Engine
Provides Flask API endpoints for AI recommendations
"""

from flask import Blueprint, request, jsonify
from recommendation_engine import EventRecommendationEngine
import logging

logger = logging.getLogger(__name__)

# Create blueprint for AI module
ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')

# Initialize recommendation engine
db_config = {
    'host': 'localhost',
    'database': 'smart_event_management',
    'user': 'root',
    'password': 'password',
    'charset': 'utf8mb4'
}

recommendation_engine = EventRecommendationEngine(db_config)

@ai_bp.route('/recommendations', methods=['POST'])
def get_time_recommendations():
    """Get AI-powered time slot recommendations for events"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['event_type', 'venue_capacity']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Get recommendations
        recommendations = recommendation_engine.get_recommendations(
            event_type=data['event_type'],
            venue_capacity=data['venue_capacity'],
            department=data.get('department'),
            year_of_study=data.get('year_of_study')
        )
        
        if not recommendations:
            return jsonify({'error': 'No recommendations available'}), 404
        
        # Format response
        formatted_recommendations = []
        for rec in recommendations:
            formatted_recommendations.append({
                'day': rec['time_slot']['day_name'],
                'hour': rec['time_slot']['hour'],
                'predicted_attendance': round(rec['predicted_attendance'], 1),
                'confidence': 'high' if rec['predicted_attendance'] > 70 else 'medium' if rec['predicted_attendance'] > 50 else 'low'
            })
        
        return jsonify({
            'recommendations': formatted_recommendations,
            'total_recommendations': len(formatted_recommendations)
        })
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@ai_bp.route('/analyze-patterns', methods=['GET'])
def analyze_attendance_patterns():
    """Analyze historical attendance patterns"""
    try:
        insights = recommendation_engine.analyze_attendance_patterns()
        
        if not insights:
            return jsonify({'error': 'No data available for analysis'}), 404
        
        return jsonify({
            'insights': insights,
            'analysis_date': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error analyzing patterns: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@ai_bp.route('/train-model', methods=['POST'])
def train_model():
    """Train the AI recommendation model"""
    try:
        success = recommendation_engine.train_model()
        
        if success:
            return jsonify({
                'message': 'Model trained successfully',
                'status': 'success'
            })
        else:
            return jsonify({
                'error': 'Failed to train model',
                'status': 'error'
            }), 500
            
    except Exception as e:
        logger.error(f"Error training model: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@ai_bp.route('/predict-attendance', methods=['POST'])
def predict_attendance():
    """Predict attendance for a specific event configuration"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['event_type', 'venue_capacity']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Get predictions for all time slots
        predictions = recommendation_engine.predict_attendance(
            event_type=data['event_type'],
            venue_capacity=data['venue_capacity'],
            department=data.get('department'),
            year_of_study=data.get('year_of_study')
        )
        
        if not predictions:
            return jsonify({'error': 'No predictions available'}), 404
        
        # Format response
        formatted_predictions = []
        for pred in predictions:
            formatted_predictions.append({
                'day': pred['time_slot']['day_name'],
                'hour': pred['time_slot']['hour'],
                'predicted_attendance': round(pred['predicted_attendance'], 1)
            })
        
        return jsonify({
            'predictions': formatted_predictions,
            'total_predictions': len(formatted_predictions)
        })
        
    except Exception as e:
        logger.error(f"Error predicting attendance: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@ai_bp.route('/model-status', methods=['GET'])
def get_model_status():
    """Get the current status of the AI model"""
    try:
        # Try to load model
        model_loaded = recommendation_engine.load_model()
        
        return jsonify({
            'model_loaded': model_loaded,
            'model_available': recommendation_engine.model is not None,
            'encoders_available': len(recommendation_engine.label_encoders) > 0
        })
        
    except Exception as e:
        logger.error(f"Error checking model status: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@ai_bp.route('/optimize-schedule', methods=['POST'])
def optimize_schedule():
    """Optimize event schedule for maximum attendance"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if 'events' not in data:
            return jsonify({'error': 'Missing required field: events'}), 400
        
        events = data['events']
        optimized_schedule = []
        
        for event in events:
            # Get recommendations for each event
            recommendations = recommendation_engine.get_recommendations(
                event_type=event['event_type'],
                venue_capacity=event['venue_capacity'],
                department=event.get('department'),
                year_of_study=event.get('year_of_study')
            )
            
            if recommendations:
                best_slot = recommendations[0]  # Get the best recommendation
                optimized_schedule.append({
                    'event_id': event.get('event_id'),
                    'event_name': event.get('event_name'),
                    'recommended_day': best_slot['time_slot']['day_name'],
                    'recommended_hour': best_slot['time_slot']['hour'],
                    'predicted_attendance': round(best_slot['predicted_attendance'], 1),
                    'improvement': round(best_slot['predicted_attendance'] - event.get('current_attendance', 0), 1)
                })
        
        return jsonify({
            'optimized_schedule': optimized_schedule,
            'total_events': len(optimized_schedule)
        })
        
    except Exception as e:
        logger.error(f"Error optimizing schedule: {e}")
        return jsonify({'error': 'Internal server error'}), 500




