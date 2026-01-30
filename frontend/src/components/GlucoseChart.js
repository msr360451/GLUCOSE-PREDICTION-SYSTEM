import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';
import { format } from 'date-fns';

function GlucoseChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div style={{ 
        height: 300, 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        color: '#9ca3af'
      }}>
        No data available
      </div>
    );
  }

  const chartData = data.map(reading => ({
    time: format(new Date(reading.timestamp), 'HH:mm'),
    glucose: reading.glucose_value,
    fullTime: format(new Date(reading.timestamp), 'PPpp')
  }));

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const value = payload[0].value;
      let status = 'Normal';
      let statusColor = '#10b981';

      if (value < 70) {
        status = 'Low';
        statusColor = '#3b82f6';
      } else if (value > 180) {
        status = 'High';
        statusColor = '#ef4444';
      }

      return (
        <div style={{
          background: 'white',
          padding: '12px',
          border: '2px solid #e5e7eb',
          borderRadius: '8px',
          boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
        }}>
          <p style={{ margin: 0, color: '#6b7280', fontSize: '12px' }}>
            {payload[0].payload.fullTime}
          </p>
          <p style={{ 
            margin: '4px 0', 
            fontWeight: 'bold', 
            fontSize: '18px',
            color: '#1f2937'
          }}>
            {value} mg/dL
          </p>
          <p style={{ 
            margin: 0, 
            color: statusColor, 
            fontSize: '12px',
            fontWeight: '600'
          }}>
            {status}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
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
        
        <Line 
          type="monotone" 
          dataKey="glucose" 
          stroke="#667eea" 
          strokeWidth={3}
          dot={{ fill: '#667eea', r: 4 }}
          activeDot={{ r: 6 }}
          name="Glucose Level"
        />
      </LineChart>
    </ResponsiveContainer>
  );
}

export default GlucoseChart;