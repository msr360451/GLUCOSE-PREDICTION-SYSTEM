import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Activity, Plus, X, Dumbbell } from 'lucide-react';
import { format } from 'date-fns';
import './ActivityTracker.css';

const API_URL = 'http://localhost:5000/api';

function ActivityTracker({ userId }) {
  const [exercises, setExercises] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState({
    activity_type: 'walking',
    duration_minutes: '',
    intensity: 'moderate',
    calories_burned: '',
    notes: ''
  });

  useEffect(() => {
    fetchExercises();
  }, []);

  const fetchExercises = async () => {
    try {
      const response = await axios.get(`${API_URL}/exercise/${userId}?hours=24`);
      setExercises(response.data.exercises);
    } catch (err) {
      console.error('Error fetching exercises:', err);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      await axios.post(`${API_URL}/exercise`, {
        user_id: userId,
        timestamp: new Date().toISOString(),
        ...formData,
        duration_minutes: parseInt(formData.duration_minutes),
        calories_burned: formData.calories_burned ? parseInt(formData.calories_burned) : null
      });
      
      setFormData({
        activity_type: 'walking',
        duration_minutes: '',
        intensity: 'moderate',
        calories_burned: '',
        notes: ''
      });
      
      setShowModal(false);
      fetchExercises();
    } catch (err) {
      console.error('Error adding exercise:', err);
    }
  };

  const getActivityIcon = (type) => {
    const icons = {
      walking: '🚶',
      running: '🏃',
      cycling: '🚴',
      swimming: '🏊',
      gym: '💪',
      yoga: '🧘',
      sports: '⚽',
      other: '🏋️'
    };
    return icons[type] || '🏃';
  };

  const getIntensityColor = (intensity) => {
    switch(intensity) {
      case 'light': return '#10b981';
      case 'moderate': return '#f59e0b';
      case 'vigorous': return '#ef4444';
      default: return '#6b7280';
    }
  };

  return (
    <div className="activity-tracker-card">
      <div className="card-header">
        <div className="header-title">
          <Dumbbell size={24} />
          <h3>Exercise & Activity</h3>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-icon">
          <Plus size={20} />
        </button>
      </div>

      {exercises.length === 0 ? (
        <div className="no-data">
          <Activity size={48} />
          <p>No activities logged today</p>
          <button onClick={() => setShowModal(true)} className="btn btn-primary btn-sm">
            Log Activity
          </button>
        </div>
      ) : (
        <div className="activity-list">
          {exercises.map((exercise) => (
            <div key={exercise.id} className="activity-item">
              <div className="activity-icon">{getActivityIcon(exercise.activity_type)}</div>
              <div className="activity-content">
                <div className="activity-header">
                  <span className="activity-type">{exercise.activity_type}</span>
                  <span 
                    className="activity-intensity"
                    style={{ color: getIntensityColor(exercise.intensity) }}
                  >
                    {exercise.intensity}
                  </span>
                </div>
                <div className="activity-details">
                  <span>{exercise.duration_minutes} min</span>
                  {exercise.calories_burned && <span>{exercise.calories_burned} cal</span>}
                  <span>{format(new Date(exercise.timestamp), 'HH:mm')}</span>
                </div>
                {exercise.notes && (
                  <p className="activity-notes">{exercise.notes}</p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Log Exercise</h2>
              <button className="close-btn" onClick={() => setShowModal(false)}>
                <X size={24} />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="modal-form">
              <div className="input-group">
                <label>Activity Type</label>
                <select
                  value={formData.activity_type}
                  onChange={(e) => setFormData({...formData, activity_type: e.target.value})}
                  required
                >
                  <option value="walking">🚶 Walking</option>
                  <option value="running">🏃 Running</option>
                  <option value="cycling">🚴 Cycling</option>
                  <option value="swimming">🏊 Swimming</option>
                  <option value="gym">💪 Gym Workout</option>
                  <option value="yoga">🧘 Yoga</option>
                  <option value="sports">⚽ Sports</option>
                  <option value="other">🏋️ Other</option>
                </select>
              </div>

              <div className="input-row">
                <div className="input-group">
                  <label>Duration (minutes) *</label>
                  <input
                    type="number"
                    value={formData.duration_minutes}
                    onChange={(e) => setFormData({...formData, duration_minutes: e.target.value})}
                    placeholder="30"
                    min="1"
                    required
                  />
                </div>

                <div className="input-group">
                  <label>Intensity</label>
                  <select
                    value={formData.intensity}
                    onChange={(e) => setFormData({...formData, intensity: e.target.value})}
                  >
                    <option value="light">Light</option>
                    <option value="moderate">Moderate</option>
                    <option value="vigorous">Vigorous</option>
                  </select>
                </div>
              </div>

              <div className="input-group">
                <label>Calories Burned (optional)</label>
                <input
                  type="number"
                  value={formData.calories_burned}
                  onChange={(e) => setFormData({...formData, calories_burned: e.target.value})}
                  placeholder="250"
                  min="0"
                />
              </div>

              <div className="input-group">
                <label>Notes (optional)</label>
                <textarea
                  value={formData.notes}
                  onChange={(e) => setFormData({...formData, notes: e.target.value})}
                  placeholder="How did you feel?"
                  rows="3"
                />
              </div>

              <div className="modal-actions">
                <button type="button" onClick={() => setShowModal(false)} className="btn btn-secondary">
                  Cancel
                </button>
                <button type="submit" className="btn btn-success">
                  Log Activity
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default ActivityTracker;