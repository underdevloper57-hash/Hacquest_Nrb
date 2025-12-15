import React, { useState, useEffect } from 'react';
import Map, { Marker, Popup } from 'react-map-gl';
import axios from 'axios';
import 'mapbox-gl/dist/mapbox-gl.css';
import './App.css';

const MAPBOX_TOKEN = import.meta.env.VITE_MAPBOX_TOKEN || '7gh8hqKiOUDIC2FjC6sg';
const API_BASE_URL = 'http://localhost:8000'; // Backend runs from /api folder

const BANGALORE_CENTER = {
  latitude: 12.9716,
  longitude: 77.5946,
  zoom: 11
};

function App() {
  const [bottleneckData, setBottleneckData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [mode, setMode] = useState('normal');
  const [filter, setFilter] = useState('combined');
  const [selectedLocation, setSelectedLocation] = useState(null);
  const [lastUpdate, setLastUpdate] = useState(null);

  const fetchBottlenecks = async (currentMode) => {
    try {
      setLoading(true);
      const response = await axios.get(`${API_BASE_URL}/bottlenecks`, {
        params: { mode: currentMode }
      });
      setBottleneckData(response.data);
      setLastUpdate(new Date().toLocaleTimeString());
      setError(null);
    } catch (err) {
      setError('Failed to fetch data. Make sure the backend is running on port 8000.');
      console.error('Error fetching bottlenecks:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBottlenecks(mode);
    
    // Auto-refresh every 60 seconds
    const interval = setInterval(() => {
      fetchBottlenecks(mode);
    }, 60000);

    return () => clearInterval(interval);
  }, [mode]);

  const getStressValue = (location) => {
    switch (filter) {
      case 'traffic':
        return location.traffic_stress;
      case 'water':
        return location.water_stress;
      case 'waste':
        return location.waste_stress;
      case 'combined':
      default:
        return location.total_stress;
    }
  };

  const getMarkerColor = (location) => {
    const stress = getStressValue(location);
    
    if (stress > 2.5) return '#ef4444'; // Red - High
    if (stress > 1.5) return '#f59e0b'; // Orange - Medium
    return '#22c55e'; // Green - Low
  };

  const getMarkerSize = (location) => {
    return location.severity === 'high' ? 16 : location.severity === 'medium' ? 12 : 8;
  };

  const handleModeChange = (newMode) => {
    setMode(newMode);
    setSelectedLocation(null);
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <h1>🏙️ Bangalore Bottleneck Finder</h1>
          <p className="subtitle">Real-time Urban Infrastructure Stress Monitor</p>
        </div>
        {lastUpdate && (
          <div className="update-time">
            Last updated: {lastUpdate}
          </div>
        )}
      </header>

      {/* Control Panel */}
      <div className="control-panel">
        <div className="control-group">
          <label>Stress Mode:</label>
          <div className="button-group">
            <button
              className={mode === 'normal' ? 'active' : ''}
              onClick={() => handleModeChange('normal')}
            >
              ☀️ Normal
            </button>
            <button
              className={mode === 'rain' ? 'active' : ''}
              onClick={() => handleModeChange('rain')}
            >
              🌧️ Rain
            </button>
            <button
              className={mode === 'peak' ? 'active' : ''}
              onClick={() => handleModeChange('peak')}
            >
              🚦 Peak Hours
            </button>
          </div>
        </div>

        <div className="control-group">
          <label>Filter:</label>
          <div className="button-group">
            <button
              className={filter === 'combined' ? 'active' : ''}
              onClick={() => setFilter('combined')}
            >
              🔄 Combined
            </button>
            <button
              className={filter === 'traffic' ? 'active' : ''}
              onClick={() => setFilter('traffic')}
            >
              🚗 Traffic
            </button>
            <button
              className={filter === 'water' ? 'active' : ''}
              onClick={() => setFilter('water')}
            >
              💧 Water
            </button>
            <button
              className={filter === 'waste' ? 'active' : ''}
              onClick={() => setFilter('waste')}
            >
              🗑️ Waste
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="main-content">
        {/* Map */}
        <div className="map-container">
          {error ? (
            <div className="error-message">
              <p>{error}</p>
              <button onClick={() => fetchBottlenecks(mode)}>Retry</button>
            </div>
          ) : (
            <Map
              mapboxAccessToken={MAPBOX_TOKEN}
              initialViewState={BANGALORE_CENTER}
              style={{ width: '100%', height: '100%' }}
              mapStyle="mapbox://styles/mapbox/streets-v12"
            >
              {bottleneckData?.all_locations.map((location) => (
                <Marker
                  key={location.id}
                  latitude={location.lat}
                  longitude={location.lng}
                  onClick={(e) => {
                    e.originalEvent.stopPropagation();
                    setSelectedLocation(location);
                  }}
                >
                  <div
                    className="custom-marker"
                    style={{
                      backgroundColor: getMarkerColor(location),
                      width: `${getMarkerSize(location)}px`,
                      height: `${getMarkerSize(location)}px`,
                      cursor: 'pointer'
                    }}
                  />
                </Marker>
              ))}

              {selectedLocation && (
                <Popup
                  latitude={selectedLocation.lat}
                  longitude={selectedLocation.lng}
                  onClose={() => setSelectedLocation(null)}
                  closeButton={true}
                  closeOnClick={false}
                  anchor="top"
                >
                  <div className="popup-content">
                    <h3>{selectedLocation.name}</h3>
                    <p className="ward-name">{selectedLocation.ward}</p>
                    
                    <div className="stress-metrics">
                      <div className="metric">
                        <span className="metric-label">🚗 Traffic:</span>
                        <span className="metric-value">{selectedLocation.traffic_stress}</span>
                      </div>
                      <div className="metric">
                        <span className="metric-label">💧 Water:</span>
                        <span className="metric-value">{selectedLocation.water_stress}</span>
                      </div>
                      <div className="metric">
                        <span className="metric-label">🗑️ Waste:</span>
                        <span className="metric-value">{selectedLocation.waste_stress}</span>
                      </div>
                      <div className="metric total">
                        <span className="metric-label">📊 Total:</span>
                        <span className="metric-value">{selectedLocation.total_stress}</span>
                      </div>
                    </div>

                    {selectedLocation.explanation && (
                      <div className="explanation">
                        <strong>Issues:</strong>
                        <p>{selectedLocation.explanation}</p>
                      </div>
                    )}
                    
                    {selectedLocation.is_anomaly && (
                      <div className="anomaly-badge">
                        ⚠️ AI Detected Anomaly
                      </div>
                    )}
                  </div>
                </Popup>
              )}
            </Map>
          )}
          
          {loading && (
            <div className="loading-overlay">
              <div className="spinner"></div>
              <p>Loading data...</p>
            </div>
          )}
        </div>

        {/* Side Panel */}
        <div className="side-panel">
          <div className="panel-section">
            <h2>🎯 Top 3 Bottlenecks</h2>
            
            {bottleneckData && (
              <>
                <div className="weather-info">
                  <span>🌤️ Weather: {bottleneckData.weather_condition}</span>
                  <span>💧 Rain Multiplier: {bottleneckData.rain_multiplier}x</span>
                </div>

                <div className="bottleneck-list">
                  {bottleneckData.top_bottlenecks.map((bottleneck, index) => (
                    <div
                      key={bottleneck.id}
                      className="bottleneck-card"
                      onClick={() => setSelectedLocation(bottleneck)}
                      style={{ borderLeftColor: getMarkerColor(bottleneck) }}
                    >
                      <div className="bottleneck-header">
                        <span className="rank">#{index + 1}</span>
                        <h3>{bottleneck.name}</h3>
                      </div>
                      <p className="ward">{bottleneck.ward}</p>
                      
                      <div className="bottleneck-metrics">
                        <div className="metric-row">
                          <span>Total Stress:</span>
                          <strong>{bottleneck.total_stress}</strong>
                        </div>
                        <div className="metric-row">
                          <span>Traffic:</span>
                          <span>{bottleneck.traffic_stress}</span>
                        </div>
                        <div className="metric-row">
                          <span>Water:</span>
                          <span>{bottleneck.water_stress}</span>
                        </div>
                        <div className="metric-row">
                          <span>Waste:</span>
                          <span>{bottleneck.waste_stress}</span>
                        </div>
                      </div>

                      {bottleneck.is_anomaly && (
                        <div className="anomaly-indicator">
                          ⚠️ Anomaly Detected
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>

          <div className="panel-section">
            <h3>📈 Summary</h3>
            {bottleneckData?.summary && (
              <div className="summary-stats">
                <div className="stat-item">
                  <span className="stat-label">🔴 High Severity:</span>
                  <span className="stat-value">{bottleneckData.summary.high_severity}</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">🟡 Medium Severity:</span>
                  <span className="stat-value">{bottleneckData.summary.medium_severity}</span>
                </div>
                <div className="stat-item">
                  <span className="stat-label">🟢 Low Severity:</span>
                  <span className="stat-value">{bottleneckData.summary.low_severity}</span>
                </div>
              </div>
            )}
          </div>

          <div className="legend">
            <h4>Legend</h4>
            <div className="legend-item">
              <span className="legend-color" style={{ backgroundColor: '#ef4444' }}></span>
              High Stress (&gt; 2.5)
            </div>
            <div className="legend-item">
              <span className="legend-color" style={{ backgroundColor: '#f59e0b' }}></span>
              Medium Stress (1.5 - 2.5)
            </div>
            <div className="legend-item">
              <span className="legend-color" style={{ backgroundColor: '#22c55e' }}></span>
              Low Stress (&lt; 1.5)
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
