import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';
import { format } from 'date-fns';

function PredictionChart({ currentData, predictions, contextInfo }) {
  if (!predictions || predictions.length === 0) {
    return (
      <div style={{ 
        height: 300, 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        color: '#9ca3af'
      }}>
        No predictions available
      </div>
    );
  }

  // Prepare current data
  const historicalData = currentData.slice(-10).map(reading => ({
    time: format(new Date(reading.timestamp), 'HH:mm'),
    actual: reading.glucose_value,
    predicted: null,
    base: null,
    type: 'historical',
    fullTime: format(new Date(reading.timestamp), 'PPpp')
  }));

  // Prepare prediction data
  const predictionData = predictions.map((pred, index) => ({
    time: format(new Date(pred.time), 'HH:mm'),
    actual: null,
    predicted: pred.value,
    base: pred.base_value,  // Base ML prediction without context
    type: 'prediction',
    fullTime: format(new Date(pred.time), 'PPpp')
  }));

  // Combine data
  const chartData = [...historicalData, ...predictionData];

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      const isPrediction = data.type === 'prediction';
      
      return (
        <div style={{
          background: 'white',
          padding: '12px',
          border: '2px solid #e5e7eb',
          borderRadius: '8px',
          boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
        }}>
          <p style={{ 
            margin: '0 0 8px 0', 
            color: '#6b7280', 
            fontSize: '12px',
            fontWeight: '600',
            borderBottom: '1px solid #e5e7eb',
            paddingBottom: '4px'
          }}>
            {data.fullTime}
          </p>
          
          {data.actual && (
            <p style={{ margin: '4px 0', fontSize: '14px' }}>
              <span style={{ color: '#667eea', fontWeight: 'bold' }}>Actual:</span> {data.actual.toFixed(1)} mg/dL
            </p>
          )}
          
          {data.predicted && (
            <>
              <p style={{ margin: '4px 0', fontSize: '14px' }}>
                <span style={{ color: '#10b981', fontWeight: 'bold' }}>Context-Aware:</span> {data.predicted.toFixed(1)} mg/dL
              </p>
              {data.base && (
                <p style={{ margin: '4px 0', fontSize: '12px', color: '#9ca3af' }}>
                  <span>Base Prediction:</span> {data.base.toFixed(1)} mg/dL
                </p>
              )}
            </>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <div>
      {/* Context Info Banner */}
      {contextInfo && contextInfo.explanation && (
        <div style={{
          background: '#f0f9ff',
          padding: '12px',
          borderRadius: '8px',
          marginBottom: '12px',
          border: '1px solid #bae6fd',
          fontSize: '13px',
          color: '#075985'
        }}>
          <strong>🔍 Context:</strong> {contextInfo.explanation}
        </div>
      )}
      
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
          <XAxis 
            dataKey="time" 
            stroke="#6b7280"
            style={{ fontSize: '12px' }}
          />
          <YAxis 
            stroke="#6b7280"
            style={{ fontSize: '12px' }}
            label={{ value: 'mg/dL', angle: -90, position: 'insideLeft', style: { fontSize: '12px' } }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
          
          {/* Reference lines for normal range */}
          <ReferenceLine y={70} stroke="#3b82f6" strokeDasharray="3 3" label="Low" />
          <ReferenceLine y={180} stroke="#ef4444" strokeDasharray="3 3" label="High" />
          
          {/* Actual glucose line */}
          <Line 
            type="monotone" 
            dataKey="actual" 
            stroke="#667eea" 
            strokeWidth={3}
            dot={{ fill: '#667eea', r: 4 }}
            activeDot={{ r: 6 }}
            name="Actual Glucose"
            connectNulls={false}
          />
          
          {/* Base prediction line (without context) */}
          {contextInfo && contextInfo.context_aware && (
            <Line 
              type="monotone" 
              dataKey="base" 
              stroke="#d1d5db" 
              strokeWidth={2}
              strokeDasharray="5 5"
              dot={{ fill: '#d1d5db', r: 3 }}
              name="Base ML Prediction"
              connectNulls={false}
            />
          )}
          
          {/* Context-aware prediction line */}
          <Line 
            type="monotone" 
            dataKey="predicted" 
            stroke="#10b981" 
            strokeWidth={3}
            strokeDasharray="5 5"
            dot={{ fill: '#10b981', r: 4 }}
            activeDot={{ r: 6 }}
            name={contextInfo && contextInfo.context_aware ? "Context-Aware Prediction" : "ML Prediction"}
            connectNulls={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default PredictionChart;