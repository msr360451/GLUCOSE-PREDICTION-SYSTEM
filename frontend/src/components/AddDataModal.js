import React, { useState } from 'react';
import { X } from 'lucide-react';
import './AddDataModal.css';

function AddDataModal({ onClose, onSubmit }) {
  const [glucoseValue, setGlucoseValue] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const value = parseFloat(glucoseValue);
    
    if (isNaN(value) || value < 20 || value > 600) {
      setError('Please enter a valid glucose value between 20 and 600 mg/dL');
      return;
    }

    onSubmit({ glucose_value: value });
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add Glucose Reading</h2>
          <button className="close-btn" onClick={onClose}>
            <X size={24} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="modal-form">
          {error && <div className="alert alert-error">{error}</div>}

          <div className="input-group">
            <label>Glucose Value (mg/dL)</label>
            <input
              type="number"
              value={glucoseValue}
              onChange={(e) => {
                setGlucoseValue(e.target.value);
                setError('');
              }}
              placeholder="Enter glucose value (e.g., 120)"
              min="20"
              max="600"
              step="0.1"
              required
              autoFocus
            />
            <small className="input-hint">
              Normal range: 70-180 mg/dL
            </small>
          </div>

          <div className="glucose-guide">
            <h4>Reference Guide:</h4>
            <div className="guide-items">
              <div className="guide-item low">
                <span className="guide-dot"></span>
                <span>&lt; 70 mg/dL - Low</span>
              </div>
              <div className="guide-item normal">
                <span className="guide-dot"></span>
                <span>70-180 mg/dL - Normal</span>
              </div>
              <div className="guide-item high">
                <span className="guide-dot"></span>
                <span>&gt; 180 mg/dL - High</span>
              </div>
            </div>
          </div>

          <div className="modal-actions">
            <button type="button" onClick={onClose} className="btn btn-secondary">
              Cancel
            </button>
            <button type="submit" className="btn btn-success">
              Add Reading
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

export default AddDataModal;