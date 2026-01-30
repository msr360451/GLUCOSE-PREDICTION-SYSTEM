import numpy as np
from datetime import datetime, timedelta

class EnhancedPredictionService:
    def __init__(self, ml_service, db_models):
        self.ml_service = ml_service
        self.models = db_models
        
    def get_recent_meals(self, user_id, hours=2):
        """Get meals from last 2 hours"""
        since = datetime.utcnow() - timedelta(hours=hours)
        meals = self.models['Meal'].query.filter(
            self.models['Meal'].user_id == user_id,
            self.models['Meal'].timestamp >= since
        ).all()
        
        total_carbs = sum(m.carbs for m in meals)
        total_calories = sum(m.calories or 0 for m in meals)
        
        return {
            'count': len(meals),
            'total_carbs': total_carbs,
            'total_calories': total_calories
        }
    
    def get_recent_exercise(self, user_id, hours=1):
        """Get exercise from last 1 hour"""
        since = datetime.utcnow() - timedelta(hours=hours)
        exercises = self.models['Exercise'].query.filter(
            self.models['Exercise'].user_id == user_id,
            self.models['Exercise'].timestamp >= since
        ).all()
        
        total_minutes = sum(e.duration_minutes for e in exercises)
        
        # Calculate intensity multiplier
        intensity_map = {'light': 0.5, 'moderate': 1.0, 'vigorous': 1.5}
        weighted_minutes = sum(
            e.duration_minutes * intensity_map.get(e.intensity, 1.0) 
            for e in exercises
        )
        
        return {
            'count': len(exercises),
            'total_minutes': total_minutes,
            'weighted_minutes': weighted_minutes
        }
    
    def calculate_meal_effect(self, carbs, time_since_meal_minutes):
        """
        Calculate expected glucose rise from meal
        
        Rules:
        - Peak effect at 30-60 minutes
        - 1g carbs ≈ 3-5 mg/dL rise
        - Effect diminishes over 2-3 hours
        """
        if time_since_meal_minutes > 180:  # 3 hours
            return 0
        
        # Carb impact factor (mg/dL per gram of carbs)
        carb_factor = 4
        
        # Time-based absorption curve (Gaussian-like)
        peak_time = 45  # minutes
        if time_since_meal_minutes < peak_time:
            # Rising phase
            absorption = time_since_meal_minutes / peak_time
        else:
            # Falling phase
            absorption = 1 - ((time_since_meal_minutes - peak_time) / 135)
        
        absorption = max(0, min(1, absorption))
        
        return carbs * carb_factor * absorption
    
    def calculate_exercise_effect(self, weighted_minutes, time_since_exercise_minutes):
        """
        Calculate expected glucose drop from exercise
        
        Rules:
        - Effect starts immediately
        - 30 min moderate exercise ≈ 20-40 mg/dL drop
        - Effect lasts 1-2 hours
        """
        if time_since_exercise_minutes > 120:  # 2 hours
            return 0
        
        # Exercise impact (mg/dL drop per weighted minute)
        exercise_factor = 0.8
        
        # Time-based effect curve
        if time_since_exercise_minutes < 60:
            # Strong effect in first hour
            effect_multiplier = 1.0
        else:
            # Diminishing effect
            effect_multiplier = 1 - ((time_since_exercise_minutes - 60) / 60)
        
        effect_multiplier = max(0, min(1, effect_multiplier))
        
        return -1 * weighted_minutes * exercise_factor * effect_multiplier
    
    def adjust_predictions(self, base_predictions, meal_data, exercise_data):
        """
        Adjust ML predictions based on meals and exercise
        
        Args:
            base_predictions: Array of 6 predictions from ML model
            meal_data: Recent meal information
            exercise_data: Recent exercise information
        
        Returns:
            Adjusted predictions with meal/exercise effects
        """
        adjusted = base_predictions.copy()
        
        current_time = 0  # minutes from now
        
        for i in range(len(adjusted)):
            current_time = (i + 1) * 5  # Each prediction is 5 minutes ahead
            
            # Calculate meal effect
            meal_effect = 0
            if meal_data['total_carbs'] > 0:
                # Assume meal was eaten at time 0 (now)
                meal_effect = self.calculate_meal_effect(
                    meal_data['total_carbs'],
                    current_time
                )
            
            # Calculate exercise effect
            exercise_effect = 0
            if exercise_data['weighted_minutes'] > 0:
                # Assume exercise happened recently
                exercise_effect = self.calculate_exercise_effect(
                    exercise_data['weighted_minutes'],
                    current_time
                )
            
            # Apply adjustments
            adjusted[i] += meal_effect + exercise_effect
            
            # Keep in realistic range
            adjusted[i] = np.clip(adjusted[i], 40, 400)
        
        return adjusted
    
    def predict_with_context(self, user_id, glucose_values, model_type='ensemble'):
        """
        Make context-aware predictions
        
        Returns:
            {
                'base_predictions': [...],  # From ML model only
                'adjusted_predictions': [...],  # With meal/exercise adjustments
                'meal_context': {...},
                'exercise_context': {...},
                'explanation': "..."
            }
        """
        # Get base ML predictions
        if self.ml_service.models_loaded:
            base_predictions = self.ml_service.predict_glucose(glucose_values, model_type)
        else:
            base_predictions = self.ml_service.simple_prediction(glucose_values)
        
        base_predictions = np.array(base_predictions)
        
        # Get context
        meal_data = self.get_recent_meals(user_id, hours=2)
        exercise_data = self.get_recent_exercise(user_id, hours=1)
        
        # Adjust predictions
        adjusted_predictions = self.adjust_predictions(
            base_predictions,
            meal_data,
            exercise_data
        )
        
        # Generate explanation
        explanation = self._generate_explanation(meal_data, exercise_data)
        
        return {
            'base_predictions': base_predictions.tolist(),
            'adjusted_predictions': adjusted_predictions.tolist(),
            'meal_context': meal_data,
            'exercise_context': exercise_data,
            'explanation': explanation,
            'has_context': meal_data['count'] > 0 or exercise_data['count'] > 0
        }
    
    def _generate_explanation(self, meal_data, exercise_data):
        """Generate human-readable explanation"""
        parts = []
        
        if meal_data['count'] > 0:
            parts.append(
                f"Recent meal: {meal_data['total_carbs']}g carbs → "
                f"Expected rise of ~{int(meal_data['total_carbs'] * 3)}-{int(meal_data['total_carbs'] * 5)} mg/dL"
            )
        
        if exercise_data['count'] > 0:
            parts.append(
                f"Recent exercise: {exercise_data['total_minutes']} min → "
                f"Expected drop of ~{int(exercise_data['weighted_minutes'] * 0.5)}-{int(exercise_data['weighted_minutes'] * 1)} mg/dL"
            )
        
        if not parts:
            return "Predictions based on glucose history only (no recent meals or exercise)"
        
        return " | ".join(parts)