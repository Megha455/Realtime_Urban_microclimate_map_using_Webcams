import React, { useState, useEffect } from 'react'
import Map from './components/Map'
import Legend from './components/Legend'
import axios from 'axios'

const API_URL = window.location.origin.replace('3000', '8000')
const WS_URL = API_URL.replace('http', 'ws')

function App() {
  const [heatmapData, setHeatmapData] = useState([])
  const [selectedLocation, setSelectedLocation] = useState(null)
  const [loading, setLoading] = useState(true)
  const [lastUpdate, setLastUpdate] = useState(null)
  const [wsConnected, setWsConnected] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchHeatmapData()
    
    const ws = new WebSocket(`${WS_URL}/ws`)

    ws.onopen = () => {
      console.log('WebSocket connected')
      setWsConnected(true)
    }

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (message.type === 'initial' || message.type === 'update') {
        setHeatmapData(message.data)
        setLastUpdate(new Date(message.timestamp))
        setLoading(false)
      }
    }

    ws.onerror = () => setWsConnected(false)
    ws.onclose = () => setWsConnected(false)

    return () => ws.close()
  }, [])

  const fetchHeatmapData = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/heatmap`)
      setHeatmapData(response.data)
      setLastUpdate(new Date())
      setLoading(false)
    } catch (err) {
      setError('Failed to load data')
      setLoading(false)
    }
  }

  const fetchLocationDetails = async (locationId) => {
    try {
      const response = await axios.get(`${API_URL}/api/location/${locationId}`)
      setSelectedLocation(response.data)
    } catch (err) {
      console.error(err)
    }
  }

  const getComfortColor = (index) => {
    if (index >= 80) return '#4ade80'
    if (index >= 60) return '#fbbf24'
    if (index >= 40) return '#fb923c'
    return '#ef4444'
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-left">
          <h1>🌤️ Urban Micro-Climate Map</h1>
          <p className="subtitle">Real-time comfort analysis</p>
        </div>
        <div className="header-info">
          <div className={`status ${wsConnected ? 'connected' : 'disconnected'}`}>
            {wsConnected ? '● Live' : '○ Offline'}
          </div>
          {lastUpdate && (
            <div className="last-update">
              Last update: {lastUpdate.toLocaleTimeString()}
            </div>
          )}
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="main-container">
        <div className="map-section">
          {loading ? (
            <div className="loading">
              <div className="spinner"></div>
              <p>Loading micro-climate data...</p>
            </div>
          ) : (
            <Map 
              data={heatmapData} 
              onLocationClick={fetchLocationDetails}
              getComfortColor={getComfortColor}
            />
          )}
        </div>

        <div className="sidebar">
          <Legend getComfortColor={getComfortColor} />
          
          {selectedLocation && (
            <div className="location-details">
              <h3>📍 Location Details</h3>
              <div className="location-name">{selectedLocation.location_id}</div>
              
              <div className="detail-grid">
                <div className="detail-card">
                  <div className="detail-label">Comfort Index</div>
                  <div className="detail-value" style={{color: getComfortColor(selectedLocation.avg_comfort_index)}}>
                    {selectedLocation.avg_comfort_index?.toFixed(1)}%
                  </div>
                </div>
                <div className="detail-card">
                  <div className="detail-label">Conditions</div>
                  <div className="detail-value">{selectedLocation.current_conditions}</div>
                </div>
                <div className="detail-card">
                  <div className="detail-label">Sun Exposure</div>
                  <div className="detail-value">{(selectedLocation.avg_sun_exposure * 100)?.toFixed(0)}%</div>
                </div>
                <div className="detail-card">
                  <div className="detail-label">Trend</div>
                  <div className="detail-value">{selectedLocation.trend}</div>
                </div>
              </div>
            </div>
          )}

          <div className="info-panel">
            <h3>ℹ️ About</h3>
            <p>This map displays real-time micro-climate conditions using data from public webcams.</p>
            <div className="stats">
              <div className="stat-item">
                <strong>{heatmapData.length}</strong>
                <span>Locations</span>
              </div>
              <div className="stat-item">
                <strong>{wsConnected ? 'Live' : 'Cached'}</strong>
                <span>Data</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App