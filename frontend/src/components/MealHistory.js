import React from 'react';
import { Utensils, Clock } from 'lucide-react';
import { format } from 'date-fns';
import './MealHistory.css';

function MealHistory({ meals }) {
  if (!meals || meals.length === 0) {
    return (
      <div className="meal-history-card">
        <div className="chart-header">
          <div className="chart-title">
            <Utensils size={24} />
            <h3>Recent Meals (24 Hours)</h3>
          </div>
        </div>
        <div className="no-meals">
          <Utensils size={48} className="no-meals-icon" />
          <p>No meals logged yet</p>
          <small>Start tracking your meals to see how they affect glucose</small>
        </div>
      </div>
    );
  }

  const getMealIcon = (type) => {
    switch(type) {
      case 'breakfast': return '🌅';
      case 'lunch': return '☀️';
      case 'dinner': return '🌙';
      case 'snack': return '🍎';
      default: return '🍽️';
    }
  };

  const getMealColor = (type) => {
    switch(type) {
      case 'breakfast': return '#f59e0b';
      case 'lunch': return '#10b981';
      case 'dinner': return '#667eea';
      case 'snack': return '#ec4899';
      default: return '#6b7280';
    }
  };

  return (
    <div className="meal-history-card">
      <div className="chart-header">
        <div className="chart-title">
          <Utensils size={24} />
          <h3>Recent Meals (24 Hours)</h3>
        </div>
        <div className="data-count">
          {meals.length} meals
        </div>
      </div>

      <div className="meals-list">
        {meals.map((meal, index) => (
          <div key={index} className="meal-item">
            <div className="meal-icon" style={{ background: getMealColor(meal.meal_type) }}>
              {getMealIcon(meal.meal_type)}
            </div>
            <div className="meal-content">
              <div className="meal-header">
                <span className="meal-type">{meal.meal_type}</span>
                <span className="meal-time">
                  <Clock size={14} />
                  {format(new Date(meal.timestamp), 'HH:mm')}
                </span>
              </div>
              <div className="meal-details">
                <span className="meal-stat">
                  <strong>{meal.carbs}g</strong> carbs
                </span>
                {meal.calories && (
                  <span className="meal-stat">
                    <strong>{meal.calories}</strong> cal
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default MealHistory;