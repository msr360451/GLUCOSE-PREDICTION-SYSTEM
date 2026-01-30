from flask import Flask, request, jsonify
from flask_cors import CORS
from config import Config
from models import db, User, GlucoseReading, Meal, Lifestyle, Prediction, Exercise, Medication, Note, Alert
from datetime import datetime, timedelta
import numpy as np
from ml_service import ml_service

# 🔹 ADD THIS IMPORT (STEP 2)
from ml_service_enhanced import EnhancedPredictionService

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

db.init_app(app)

# 🔹 ADD THIS VARIABLE (STEP 2)
enhanced_predictor = None

with app.app_context():
    db.create_all()
    print("✓ Database initialized!")
    ml_service.load_models()
    
    # 🔹 ADD THIS BLOCK (STEP 2)
    db_models = {
        'Meal': Meal,
        'Exercise': Exercise
    }
    enhanced_predictor = EnhancedPredictionService(ml_service, db_models)
    print("✓ Enhanced prediction service initialized!")

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        name=data['name'],
        email=data['email'],
        password=data['password']
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'User registered successfully',
        'user': {'id': user.id, 'name': user.name, 'email': user.email}
    }), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or user.password != data['password']:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    return jsonify({
        'message': 'Login successful',
        'user': {'id': user.id, 'name': user.name, 'email': user.email}
    }), 200

# ===================== GLUCOSE ENDPOINTS =====================
@app.route('/api/glucose', methods=['POST'])
def add_glucose():
    data = request.json

    try:
        timestamp = datetime.fromisoformat(
            data['timestamp'].replace("Z", "+00:00")
        )

        reading = GlucoseReading(
            user_id=data['user_id'],
            timestamp=timestamp,
            glucose_value=data['glucose_value']
        )
        
        db.session.add(reading)
        db.session.commit()
        
        check_glucose_alerts(data['user_id'], data['glucose_value'])
        
        return jsonify({'message': 'Glucose reading added', 'id': reading.id}), 201

    except Exception as e:
        print("❌ Error adding glucose:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/api/glucose/<int:user_id>', methods=['GET'])
def get_glucose(user_id):
    hours = request.args.get('hours', 24, type=int)
    since = datetime.utcnow() - timedelta(hours=hours)
    
    readings = GlucoseReading.query.filter(
        GlucoseReading.user_id == user_id,
        GlucoseReading.timestamp >= since
    ).order_by(GlucoseReading.timestamp).all()
    
    return jsonify({
        'readings': [{
            'id': r.id,
            'timestamp': r.timestamp.isoformat(),
            'glucose_value': r.glucose_value
        } for r in readings]
    }), 200

# ===================== MEAL ENDPOINTS =====================
@app.route('/api/meals', methods=['POST'])
def add_meal():
    data = request.json
    
    timestamp = datetime.fromisoformat(
        data['timestamp'].replace("Z", "+00:00")
    )
    
    meal = Meal(
        user_id=data['user_id'],
        timestamp=timestamp,
        carbs=data['carbs'],
        calories=data.get('calories'),
        meal_type=data.get('meal_type', 'snack')
    )
    
    db.session.add(meal)
    db.session.commit()
    
    return jsonify({'message': 'Meal added', 'id': meal.id}), 201

@app.route('/api/meals/<int:user_id>', methods=['GET'])
def get_meals(user_id):
    hours = request.args.get('hours', 24, type=int)
    since = datetime.utcnow() - timedelta(hours=hours)

    meals = Meal.query.filter(
        Meal.user_id == user_id,
        Meal.timestamp >= since
    ).order_by(Meal.timestamp.desc()).all()

    return jsonify({
        'meals': [{
            'id': m.id,
            'timestamp': m.timestamp.isoformat(),
            'carbs': m.carbs,
            'calories': m.calories,
            'meal_type': m.meal_type
        } for m in meals]
    }), 200

# ===================== EXERCISE ENDPOINTS =====================
@app.route('/api/exercise', methods=['POST'])
def add_exercise():
    data = request.json
    
    try:
        timestamp = datetime.fromisoformat(
            data['timestamp'].replace("Z", "+00:00")
        )
        
        exercise = Exercise(
            user_id=data['user_id'],
            timestamp=timestamp,
            activity_type=data['activity_type'],
            duration_minutes=data['duration_minutes'],
            intensity=data.get('intensity', 'moderate'),
            calories_burned=data.get('calories_burned'),
            notes=data.get('notes')
        )
        
        db.session.add(exercise)
        db.session.commit()
        
        return jsonify({'message': 'Exercise logged', 'id': exercise.id}), 201
    except Exception as e:
        print("❌ Error adding exercise:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/api/exercise/<int:user_id>', methods=['GET'])
def get_exercise(user_id):
    hours = request.args.get('hours', 24, type=int)
    since = datetime.utcnow() - timedelta(hours=hours)
    
    exercises = Exercise.query.filter(
        Exercise.user_id == user_id,
        Exercise.timestamp >= since
    ).order_by(Exercise.timestamp.desc()).all()
    
    return jsonify({
        'exercises': [{
            'id': e.id,
            'timestamp': e.timestamp.isoformat(),
            'activity_type': e.activity_type,
            'duration_minutes': e.duration_minutes,
            'intensity': e.intensity,
            'calories_burned': e.calories_burned,
            'notes': e.notes
        } for e in exercises]
    }), 200

# ===================== MEDICATION ENDPOINTS =====================
@app.route('/api/medication', methods=['POST'])
def add_medication():
    data = request.json
    
    try:
        timestamp = datetime.fromisoformat(
            data['timestamp'].replace("Z", "+00:00")
        )
        
        medication = Medication(
            user_id=data['user_id'],
            timestamp=timestamp,
            medication_type=data['medication_type'],
            dosage=data['dosage'],
            unit=data.get('unit', 'units'),
            notes=data.get('notes')
        )
        
        db.session.add(medication)
        db.session.commit()
        
        return jsonify({'message': 'Medication logged', 'id': medication.id}), 201
    except Exception as e:
        print("❌ Error adding medication:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/api/medication/<int:user_id>', methods=['GET'])
def get_medication(user_id):
    hours = request.args.get('hours', 24, type=int)
    since = datetime.utcnow() - timedelta(hours=hours)
    
    medications = Medication.query.filter(
        Medication.user_id == user_id,
        Medication.timestamp >= since
    ).order_by(Medication.timestamp.desc()).all()
    
    return jsonify({
        'medications': [{
            'id': m.id,
            'timestamp': m.timestamp.isoformat(),
            'medication_type': m.medication_type,
            'dosage': m.dosage,
            'unit': m.unit,
            'notes': m.notes
        } for m in medications]
    }), 200

# ===================== NOTES ENDPOINTS =====================
@app.route('/api/notes', methods=['POST'])
def add_note():
    data = request.json
    
    try:
        timestamp = datetime.fromisoformat(
            data['timestamp'].replace("Z", "+00:00")
        )
        
        note = Note(
            user_id=data['user_id'],
            timestamp=timestamp,
            content=data['content'],
            mood=data.get('mood'),
            stress_level=data.get('stress_level'),
            sleep_hours=data.get('sleep_hours'),
            tags=data.get('tags')
        )
        
        db.session.add(note)
        db.session.commit()
        
        return jsonify({'message': 'Note added', 'id': note.id}), 201
    except Exception as e:
        print("❌ Error adding note:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/api/notes/<int:user_id>', methods=['GET'])
def get_notes(user_id):
    days = request.args.get('days', 7, type=int)
    since = datetime.utcnow() - timedelta(days=days)
    
    notes = Note.query.filter(
        Note.user_id == user_id,
        Note.timestamp >= since
    ).order_by(Note.timestamp.desc()).all()
    
    return jsonify({
        'notes': [{
            'id': n.id,
            'timestamp': n.timestamp.isoformat(),
            'content': n.content,
            'mood': n.mood,
            'stress_level': n.stress_level,
            'sleep_hours': n.sleep_hours,
            'tags': n.tags
        } for n in notes]
    }), 200

# ===================== ALERT ENDPOINTS =====================
@app.route('/api/alerts/<int:user_id>', methods=['GET'])
def get_alerts(user_id):
    alerts = Alert.query.filter_by(user_id=user_id, is_read=False)\
        .order_by(Alert.timestamp.desc())\
        .limit(10).all()
    
    return jsonify({
        'alerts': [{
            'id': a.id,
            'timestamp': a.timestamp.isoformat(),
            'alert_type': a.alert_type,
            'severity': a.severity,
            'message': a.message,
            'glucose_value': a.glucose_value
        } for a in alerts]
    }), 200

@app.route('/api/alerts/<int:alert_id>/read', methods=['PUT'])
def mark_alert_read(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    alert.is_read = True
    db.session.commit()
    return jsonify({'message': 'Alert marked as read'}), 200

# ===================== LIFESTYLE ENDPOINTS =====================
@app.route('/api/lifestyle', methods=['POST'])
def add_lifestyle():
    data = request.json
    
    timestamp = datetime.fromisoformat(
        data['timestamp'].replace("Z", "+00:00")
    )
    
    lifestyle = Lifestyle(
        user_id=data['user_id'],
        timestamp=timestamp,
        exercise_minutes=data.get('exercise_minutes', 0),
        sleep_hours=data.get('sleep_hours', 7.0),
        stress_level=data.get('stress_level', 5)
    )
    
    db.session.add(lifestyle)
    db.session.commit()
    
    return jsonify({'message': 'Lifestyle data added', 'id': lifestyle.id}), 201

# ===================== PREDICTION ENDPOINTS =====================
# 🔴 REPLACED COMPLETELY AS REQUESTED
@app.route('/api/predict', methods=['POST'])
def predict_glucose():
    data = request.json
    user_id = data['user_id']
    model_type = data.get('model', 'ensemble')
    use_context = data.get('use_context', True)
    
    print(f"\n🔮 Prediction request from user {user_id} using {model_type} model")
    
    readings = GlucoseReading.query.filter_by(user_id=user_id)\
        .order_by(GlucoseReading.timestamp.desc())\
        .limit(50).all()
    
    if len(readings) < 24:
        return jsonify({
            'error': f'Not enough data. Need at least 24 readings, have {len(readings)}'
        }), 400
    
    glucose_values = [r.glucose_value for r in reversed(readings)]
    
    try:
        if use_context and enhanced_predictor:
            print("✓ Using context-aware predictions (meals + exercise)")
            result = enhanced_predictor.predict_with_context(
                user_id,
                glucose_values,
                model_type
            )
            
            predictions = result['adjusted_predictions']
            base_predictions = result['base_predictions']
            
        else:
            print("✓ Using basic ML predictions")
            if ml_service.models_loaded:
                predictions = ml_service.predict_glucose(glucose_values, model_type)
            else:
                predictions = ml_service.simple_prediction(glucose_values)
            
            base_predictions = predictions
            result = {
                'has_context': False,
                'explanation': 'Predictions based on glucose history only'
            }
        
        prediction_results = []
        base_time = datetime.utcnow()
        
        for i, pred_value in enumerate(predictions):
            pred_time = base_time + timedelta(minutes=(i+1)*5)
            
            prediction_results.append({
                'time': pred_time.isoformat(),
                'value': round(float(pred_value), 1),
                'base_value': round(float(base_predictions[i]), 1) if use_context else None
            })
            
            pred_record = Prediction(
                user_id=user_id,
                timestamp=pred_time,
                predicted_value=float(pred_value),
                model_used=model_type
            )
            db.session.add(pred_record)
        
        db.session.commit()
        
        print(f"✅ Generated {len(predictions)} predictions")
        
        response = {
            'predictions': prediction_results,
            'model_used': model_type,
            'baseline': round(float(glucose_values[-1]), 1),
            'ml_models_active': ml_service.models_loaded,
            'context_aware': use_context and result.get('has_context', False),
            'explanation': result.get('explanation', ''),
        }
        
        if use_context:
            response['meal_context'] = result.get('meal_context', {})
            response['exercise_context'] = result.get('exercise_context', {})
        
        return jsonify(response), 200
        
    except Exception as e:
        print(f"❌ Prediction error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

# ===================== STATS ENDPOINTS =====================
@app.route('/api/stats/<int:user_id>', methods=['GET'])
def get_stats(user_id):
    readings = GlucoseReading.query.filter_by(user_id=user_id)\
        .order_by(GlucoseReading.timestamp.desc())\
        .limit(100).all()
    
    if not readings:
        return jsonify({'error': 'No data available'}), 404
    
    values = [r.glucose_value for r in readings]
    
    return jsonify({
        'average': round(np.mean(values), 1),
        'min': round(np.min(values), 1),
        'max': round(np.max(values), 1),
        'std_dev': round(np.std(values), 1),
        'time_in_range': round(len([v for v in values if 70 <= v <= 180]) / len(values) * 100, 1),
        'total_readings': len(values)
    }), 200

# ===================== EXPORT ENDPOINTS =====================
@app.route('/api/export/csv/<int:user_id>', methods=['GET'])
def export_csv(user_id):
    days = request.args.get('days', 30, type=int)
    since = datetime.utcnow() - timedelta(days=days)
    
    readings = GlucoseReading.query.filter(
        GlucoseReading.user_id == user_id,
        GlucoseReading.timestamp >= since
    ).order_by(GlucoseReading.timestamp).all()
    
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Timestamp', 'Glucose (mg/dL)'])
    
    for r in readings:
        writer.writerow([r.timestamp.isoformat(), r.glucose_value])
    
    return jsonify({
        'csv_data': output.getvalue(),
        'filename': f'glucose_data_{user_id}_{datetime.now().strftime("%Y%m%d")}.csv'
    }), 200

# ===================== ANALYTICS ENDPOINTS =====================
@app.route('/api/analytics/<int:user_id>', methods=['GET'])
def get_analytics(user_id):
    days = request.args.get('days', 7, type=int)
    since = datetime.utcnow() - timedelta(days=days)
    
    readings = GlucoseReading.query.filter(
        GlucoseReading.user_id == user_id,
        GlucoseReading.timestamp >= since
    ).order_by(GlucoseReading.timestamp).all()
    
    if len(readings) < 10:
        return jsonify({'error': 'Not enough data'}), 400
    
    values = [r.glucose_value for r in readings]
    
    time_in_range = len([v for v in values if 70 <= v <= 180]) / len(values) * 100
    time_above = len([v for v in values if v > 180]) / len(values) * 100
    time_below = len([v for v in values if v < 70]) / len(values) * 100
    
    cv = (np.std(values) / np.mean(values)) * 100
    
    daily_data = {}
    for r in readings:
        date_key = r.timestamp.date().isoformat()
        daily_data.setdefault(date_key, []).append(r.glucose_value)
    
    daily_averages = [{
        'date': date,
        'average': round(np.mean(vals), 1),
        'min': round(np.min(vals), 1),
        'max': round(np.max(vals), 1)
    } for date, vals in daily_data.items()]
    
    return jsonify({
        'time_in_range': round(time_in_range, 1),
        'time_above_range': round(time_above, 1),
        'time_below_range': round(time_below, 1),
        'coefficient_of_variation': round(cv, 1),
        'glycemic_variability': 'Low' if cv < 36 else 'High',
        'daily_averages': daily_averages,
        'total_readings': len(readings),
        'days_analyzed': days
    }), 200

# ===================== ALERT CHECKING FUNCTION =====================
def check_glucose_alerts(user_id, glucose_value):
    alerts_to_create = []
    
    if glucose_value < 54:
        alerts_to_create.append({
            'alert_type': 'critical_low',
            'severity': 'critical',
            'message': f'⚠️ CRITICAL LOW: Glucose at {glucose_value} mg/dL. Take action immediately!',
            'glucose_value': glucose_value
        })
    elif glucose_value < 70:
        alerts_to_create.append({
            'alert_type': 'low',
            'severity': 'warning',
            'message': f'⚠️ Low glucose: {glucose_value} mg/dL. Consider having a snack.',
            'glucose_value': glucose_value
        })
    elif glucose_value > 180:
        alerts_to_create.append({
            'alert_type': 'high',
            'severity': 'warning',
            'message': f'⚠️ High glucose: {glucose_value} mg/dL. Monitor closely.',
            'glucose_value': glucose_value
        })
    elif glucose_value > 250:
        alerts_to_create.append({
            'alert_type': 'critical_high',
            'severity': 'critical',
            'message': f'🚨 CRITICAL HIGH: Glucose at {glucose_value} mg/dL. Seek medical attention!',
            'glucose_value': glucose_value
        })
    
    for alert_data in alerts_to_create:
        alert = Alert(
            user_id=user_id,
            alert_type=alert_data['alert_type'],
            severity=alert_data['severity'],
            message=alert_data['message'],
            glucose_value=alert_data['glucose_value']
        )
        db.session.add(alert)
    
    if alerts_to_create:
        db.session.commit()

@app.route('/api/models/status', methods=['GET'])
def model_status():
    return jsonify({
        'ml_models_loaded': ml_service.models_loaded,
        'available_models': ['lstm', 'cnn', 'gru', 'transformer', 'ensemble'] if ml_service.models_loaded else [],
        'message': 'ML models active' if ml_service.models_loaded else 'Using simple predictions. Train models for better accuracy.'
    }), 200

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'message': 'GlucoPredict API is running',
        'version': '1.0.0',
        'ml_models_loaded': ml_service.models_loaded
    }), 200

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 GlucoPredict Backend Starting...")
    print("="*60 + "\n")
    app.run(debug=True, port=5000)
