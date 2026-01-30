import React from 'react';
import { Activity, TrendingUp, TrendingDown, Target, BarChart2 } from 'lucide-react';
import './StatsCards.css';

function StatsCards({ stats }) {
  const getStatusColor = (value, min, max) => {
    if (value >= min && value <= max) return 'good';
    if (value < min) return 'low';
    return 'high';
  };

  const avgStatus = getStatusColor(stats.average, 70, 180);

  return (
    <div className="stats-cards">
      <div className="stat-card">
        <div className="stat-icon average">
          <Activity size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-label">Average</div>
          <div className={`stat-value ${avgStatus}`}>
            {stats.average} <span className="unit">mg/dL</span>
          </div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon low">
          <TrendingDown size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-label">Minimum</div>
          <div className="stat-value">
            {stats.min} <span className="unit">mg/dL</span>
          </div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon high">
          <TrendingUp size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-label">Maximum</div>
          <div className="stat-value">
            {stats.max} <span className="unit">mg/dL</span>
          </div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon target">
          <Target size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-label">Time in Range</div>
          <div className="stat-value">
            {stats.time_in_range}%
          </div>
          <div className="stat-subtitle">70-180 mg/dL</div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon readings">
          <BarChart2 size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-label">Total Readings</div>
          <div className="stat-value">
            {stats.total_readings}
          </div>
        </div>
      </div>
    </div>
  );
}

export default StatsCards;