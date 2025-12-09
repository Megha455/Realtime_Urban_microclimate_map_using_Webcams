import React, { useEffect } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup, Tooltip, useMap } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'

const MapUpdater = ({ data }) => {
  const map = useMap()
  useEffect(() => {
    if (data && data.length > 0) {
      const bounds = data.map(point => [point.lat, point.lon])
      map.fitBounds(bounds, { padding: [50, 50], maxZoom: 13 })
    }
  }, [data, map])
  return null
}

const Map = ({ data, onLocationClick, getComfortColor }) => {
  const getEmoji = (condition) => {
    const emojis = { 'sunny': '☀️', 'partly_cloudy': '⛅', 'cloudy': '☁️', 'rainy': '🌧️', 'windy': '💨' }
    return emojis[condition] || '🌤️'
  }

  return (
    <MapContainer center={[40.7128, -74.0060]} zoom={12} style={{ height: '100%', width: '100%' }}>
      <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      <MapUpdater data={data} />
      {data.map((point, index) => (
        <CircleMarker
          key={index}
          center={[point.lat, point.lon]}
          radius={20}
          fillColor={getComfortColor(point.comfort_index)}
          fillOpacity={0.7}
          color="#fff"
          weight={3}
          eventHandlers={{ click: () => onLocationClick(point.name) }}
        >
          <Tooltip direction="top">
            <strong>{point.name}</strong><br/>
            {getEmoji(point.conditions)} {point.comfort_index?.toFixed(0)}%
          </Tooltip>
          <Popup>
            <h4>{getEmoji(point.conditions)} {point.name}</h4>
            <p><strong>Comfort:</strong> {point.comfort_index?.toFixed(1)}%</p>
            <p><strong>Conditions:</strong> {point.conditions}</p>
            <small>Updated: {new Date(point.timestamp).toLocaleString()}</small>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  )
}

export default Map