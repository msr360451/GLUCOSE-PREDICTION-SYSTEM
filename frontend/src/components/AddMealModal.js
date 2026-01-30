import React, { useState } from 'react';
import { X, Utensils } from 'lucide-react';
import './AddMealModal.css';

function AddMealModal({ onClose, onSubmit }) {
  const [formData, setFormData] = useState({
    meal_type: 'breakfast',
    carbs: '',
    calories: '',
  });
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setError('');
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const carbs = parseFloat(formData.carbs);
    
    if (isNaN(carbs) || carbs < 0) {
      setError('Please enter valid carbohydrates (grams)');
      return;
    }

    onSubmit(formData);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content meal-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <Utensils size={28} className="modal-icon" />
            <h2>Log Meal</h2>
          </div>
          <button className="close-btn" onClick={onClose}>
            <X size={24} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-form">
          {error && <div className="alert alert-error">{error}</div>}

          <div className="input-group">
            <label>Meal Type</label>
            <select
              name="meal_type"
              value={formData.meal_type}
              onChange={handleChange}
              required
            >
              <option value="breakfast">🌅 Breakfast</option>
              <option value="lunch">☀️ Lunch</option>
              <option value="dinner">🌙 Dinner</option>
              <option value="snack">🍎 Snack</option>
            </select>
          </div>

          <div className="input-row">
            <div className="input-group">
              <label>Carbohydrates (g) *</label>
              <input
                type="number"
                name="carbs"
                value={formData.carbs}
                onChange={handleChange}
                placeholder="e.g., 45"
                min="0"
                step="0.1"
                required
              />
            </div>

            <div className="input-group">
              <label>Calories (optional)</label>
              <input
                type="number"
                name="calories"
                value={formData.calories}
                onChange={handleChange}
                placeholder="e.g., 350"
                min="0"
                step="1"
              />
            </div>
          </div>

          <div className="meal-guide">
            <h4>📊 Quick Reference:</h4>
            <div className="guide-items">
              <div className="guide-item">• Bread slice: ~15g carbs</div>
              <div className="guide-item">• Rice (1 cup): ~45g carbs</div>
              <div className="guide-item">• Banana: ~27g carbs</div>
              <div className="guide-item">• Apple: ~25g carbs</div>
            </div>
          </div>

          <div className="modal-actions">
            <button type="button" onClick={onClose} className="btn btn-secondary">
              Cancel
            </button>
            <button type="submit" className="btn btn-success">
              <Utensils size={18} />
              <span>Log Meal</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default AddMealModal;