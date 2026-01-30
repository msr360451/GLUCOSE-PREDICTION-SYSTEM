import React, { useState, useEffect } from "react";
import axios from "axios";
import {
  Activity,
  LogOut,
  Plus,
  TrendingUp,
  AlertCircle,
  Utensils,
  BarChart3,
  Target,
  Clock,
} from "lucide-react";

import GlucoseChart from "./GlucoseChart";
import PredictionChart from "./PredictionChart";
import AddDataModal from "./AddDataModal";
import AddMealModal from "./AddMealModal";
import MealHistory from "./MealHistory";
import ActivityTracker from "./ActivityTracker";
import StatsCards from "./StatsCards";
import "./Dashboard.css";

const API_URL = "http://localhost:5000/api";

function Dashboard({ user, onLogout }) {
  // ===== STATE VARIABLES =====
  const [glucoseData, setGlucoseData] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [meals, setMeals] = useState([]);
  const [stats, setStats] = useState(null);
  const [modelStatus, setModelStatus] = useState(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showMealModal, setShowMealModal] = useState(false);
  const [loading, setLoading] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // 🔹 ADD THIS STATE (STEP 4)
  const [contextInfo, setContextInfo] = useState(null);

  // ===== LOAD DATA ON MOUNT =====
  useEffect(() => {
    if (!user) return;
    fetchAllData();
    checkModelStatus();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  // ===== FETCH ALL DATA =====
  const fetchAllData = async () => {
    try {
      await Promise.all([
        fetchGlucoseData(),
        fetchStats(),
        fetchMeals()
      ]);
      setLoading(false);
    } catch (err) {
      setError("Failed to load dashboard data");
      setLoading(false);
    }
  };

  // ===== FETCH GLUCOSE DATA =====
  const fetchGlucoseData = async () => {
    try {
      const res = await axios.get(`${API_URL}/glucose/${user.id}?hours=24`);
      setGlucoseData(res.data.readings);
    } catch (err) {
      console.error("Error fetching glucose:", err);
    }
  };

  // ===== FETCH STATS =====
  const fetchStats = async () => {
    try {
      const res = await axios.get(`${API_URL}/stats/${user.id}`);
      setStats(res.data);
    } catch (err) {
      console.error("Error fetching stats:", err);
    }
  };

  // ===== FETCH MEALS =====
  const fetchMeals = async () => {
    try {
      const res = await axios.get(`${API_URL}/meals/${user.id}?hours=24`);
      setMeals(res.data.meals);
    } catch (err) {
      console.error("Error fetching meals:", err);
    }
  };

  // ===== CHECK MODEL STATUS =====
  const checkModelStatus = async () => {
    try {
      const res = await axios.get(`${API_URL}/models/status`);
      setModelStatus(res.data);
    } catch (err) {
      console.error("Error checking models:", err);
    }
  };

  // ===== ADD GLUCOSE READING =====
  const handleAddGlucose = async (data) => {
    try {
      await axios.post(`${API_URL}/glucose`, {
        user_id: user.id,
        timestamp: new Date().toISOString(),
        glucose_value: parseFloat(data.glucose_value),
      });

      setSuccess("Glucose reading added successfully!");
      setTimeout(() => setSuccess(""), 3000);

      await fetchAllData();
      setShowAddModal(false);
    } catch (err) {
      setError("Failed to add glucose reading");
      setTimeout(() => setError(""), 3000);
    }
  };

  // ===== ADD MEAL =====
  const handleAddMeal = async (data) => {
    try {
      await axios.post(`${API_URL}/meals`, {
        user_id: user.id,
        timestamp: new Date().toISOString(),
        carbs: parseFloat(data.carbs),
        calories: data.calories ? parseFloat(data.calories) : null,
        meal_type: data.meal_type,
      });

      setSuccess("Meal logged successfully!");
      setTimeout(() => setSuccess(""), 3000);

      await fetchMeals();
      setShowMealModal(false);
    } catch (err) {
      setError("Failed to log meal");
      setTimeout(() => setError(""), 3000);
    }
  };

  // ===== GENERATE PREDICTIONS (UPDATED – STEP 4) =====
  const handlePredict = async () => {
    if (glucoseData.length < 24) {
      setError("Need at least 24 glucose readings to make predictions");
      setTimeout(() => setError(""), 3000);
      return;
    }

    setPredicting(true);
    setError("");

    try {
      const res = await axios.post(`${API_URL}/predict`, {
        user_id: user.id,
        model: "ensemble",
        use_context: true  // Enable context-aware predictions
      });

      setPredictions(res.data.predictions);
      setContextInfo({
        context_aware: res.data.context_aware,
        explanation: res.data.explanation,
        meal_context: res.data.meal_context,
        exercise_context: res.data.exercise_context
      });
      
      setSuccess("Predictions generated successfully!");
      setTimeout(() => setSuccess(""), 3000);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to generate predictions");
      setTimeout(() => setError(""), 3000);
    } finally {
      setPredicting(false);
    }
  };

  // ===== LOADING SCREEN =====
  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  // ===== MAIN DASHBOARD =====
  return (
    <div className="dashboard">
      {/* ===== HEADER ===== */}
      <header className="dashboard-header">
        <div className="header-left">
          <Activity size={32} className="header-icon" />
          <div>
            <h1>GlucoPredict</h1>
            <p>Welcome back, {user.name}!</p>
          </div>
        </div>
        <button onClick={onLogout} className="btn btn-secondary">
          <LogOut size={18} />
          <span>Logout</span>
        </button>
      </header>

      {/* ===== ALERTS ===== */}
      {error && (
        <div className="alert alert-error">
          <AlertCircle size={20} />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <div className="alert alert-success">
          <span>{success}</span>
        </div>
      )}

      {/* ===== MODEL STATUS BANNER ===== */}
      {modelStatus && (
        <div
          className={`model-status ${
            modelStatus.ml_models_loaded ? "active" : "inactive"
          }`}
        >
          <div className="status-content">
            <div className="status-indicator"></div>
            <div>
              <strong>ML Models Status:</strong> {modelStatus.message}
            </div>
          </div>
        </div>
      )}

      {/* ===== STATS CARDS ===== */}
      {stats && <StatsCards stats={stats} />}

      {/* ===== ACTION BUTTONS ===== */}
      <div className="action-buttons">
        <button onClick={() => setShowAddModal(true)} className="btn btn-success">
          <Plus size={20} />
          <span>Add Glucose Reading</span>
        </button>

        <button onClick={() => setShowMealModal(true)} className="btn btn-primary">
          <Utensils size={20} />
          <span>Log Meal</span>
        </button>

        <button
          onClick={handlePredict}
          className="btn btn-primary"
          disabled={predicting || glucoseData.length < 24}
        >
          <TrendingUp size={20} />
          <span>{predicting ? "Generating..." : "Generate Predictions"}</span>
        </button>
      </div>

      {/* ===== CHARTS GRID ===== */}
      <div className="charts-grid">
        <div className="chart-card">
          <div className="chart-header">
            <div className="chart-title">
              <BarChart3 size={24} />
              <h3>Glucose History (24 Hours)</h3>
            </div>
            <div className="data-count">{glucoseData.length} readings</div>
          </div>
          <GlucoseChart data={glucoseData} />
        </div>

        {predictions.length > 0 && (
          <div className="chart-card">
            <div className="chart-header">
              <div className="chart-title">
                <Target size={24} />
                <h3>Predicted Glucose (Next 30 Minutes)</h3>
              </div>
              <div className="prediction-badge">
                <Clock size={16} />
                <span>6 predictions</span>
              </div>
            </div>
            <PredictionChart
              currentData={glucoseData.slice(-10)}
              predictions={predictions}
              contextInfo={contextInfo}   // 🔹 ADD THIS (STEP 4)
            />
          </div>
        )}

        <MealHistory meals={meals} />
        <ActivityTracker userId={user.id} />
      </div>

      {/* ===== MODALS ===== */}
      {showAddModal && (
        <AddDataModal
          onClose={() => setShowAddModal(false)}
          onSubmit={handleAddGlucose}
        />
      )}

      {showMealModal && (
        <AddMealModal
          onClose={() => setShowMealModal(false)}
          onSubmit={handleAddMeal}
        />
      )}
    </div>
  );
}

export default Dashboard;
