import { useEffect } from 'react'
import { Circle, MapContainer, Polygon, Polyline, Popup, TileLayer, useMap } from 'react-leaflet'
import type { FloodZone, RouteInfo, Shelter } from '../types'
import { RISK_COLORS } from '../types'

function FlyTo({ center }: { center: [number, number] }) {
  const map = useMap()
  useEffect(() => {
    map.flyTo(center, 13, { duration: 0.8 })
  }, [center, map])
  return null
}

export function FloodMap({
  zones,
  shelters = [],
  roads = [],
  routes = [],
  selected,
  onSelectZone,
  center = [9.98, 76.30],
  height = '560px',
}: {
  zones: FloodZone[]
  shelters?: Shelter[]
  roads?: { from: number[]; to: number[]; risk_level: string; is_flooded: boolean; name: string }[]
  routes?: RouteInfo[]
  selected?: [number, number]
  onSelectZone?: (zone: FloodZone) => void
  center?: [number, number]
  height?: string
}) {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-200" style={{ height }}>
      <MapContainer center={center} zoom={12} scrollWheelZoom className="h-full w-full">
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {selected ? <FlyTo center={selected} /> : null}
        {roads.map((road, index) => (
          <Polyline
            key={`road-${index}`}
            positions={[road.from as [number, number], road.to as [number, number]]}
            pathOptions={{
              color: road.is_flooded ? '#7f1d1d' : RISK_COLORS[road.risk_level] || '#64748b',
              weight: road.is_flooded ? 6 : 3,
              opacity: 0.7,
              dashArray: road.is_flooded ? '6 6' : undefined,
            }}
          >
            <Popup>
              <strong>{road.name}</strong>
              <div>{road.is_flooded ? 'FLOODED' : road.risk_level}</div>
            </Popup>
          </Polyline>
        ))}
        {zones.map((zone) => (
          <Polygon
            key={zone.id}
            positions={(zone.polygon.length ? zone.polygon : [[zone.latitude, zone.longitude]]) as [number, number][]}
            pathOptions={{
              color: RISK_COLORS[zone.risk_level],
              fillColor: RISK_COLORS[zone.risk_level],
              fillOpacity: 0.28,
              weight: 2,
            }}
            eventHandlers={{ click: () => onSelectZone?.(zone) }}
          >
            <Popup>
              <div className="min-w-44 text-sm">
                <strong>{zone.name}</strong>
                <div>Risk: {zone.risk_level}</div>
                <div>Probability: {(zone.flood_probability * 100).toFixed(0)}%</div>
                <div>Rainfall: {zone.rainfall_mm} mm</div>
                <div>River: {zone.river_level} m</div>
                <div>Elevation: {zone.elevation_m} m</div>
                <div>Population: {zone.population.toLocaleString()}</div>
              </div>
            </Popup>
          </Polygon>
        ))}
        {shelters.map((shelter) => (
          <Circle
            key={`s-${shelter.id}`}
            center={[shelter.latitude, shelter.longitude]}
            radius={160}
            pathOptions={{ color: '#0f766e', fillColor: '#14b8a6', fillOpacity: 0.85 }}
          >
            <Popup>
              <strong>{shelter.name}</strong>
              <div>
                {shelter.occupancy}/{shelter.capacity} occupied
              </div>
              <div>Available: {shelter.available}</div>
            </Popup>
          </Circle>
        ))}
        {routes.map((route) => (
          <Polyline
            key={`${route.label}-${route.distance_km}`}
            positions={route.coordinates as [number, number][]}
            pathOptions={{
              color: route.recommendation === 'SAFER' ? '#2563eb' : '#9f1239',
              weight: route.recommendation === 'SAFER' ? 6 : 4,
              opacity: 0.9,
            }}
          >
            <Popup>
              {route.label}: {route.distance_km} km · {route.recommendation}
            </Popup>
          </Polyline>
        ))}
      </MapContainer>
    </div>
  )
}
