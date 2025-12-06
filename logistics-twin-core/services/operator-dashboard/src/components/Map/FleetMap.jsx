import React, { useEffect } from "react";
import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  Polyline,
  useMap,
} from "react-leaflet";
import { useQuery } from "react-query";
import { fetchTrucks } from "../../services/api";
import { useDashboard } from "../../context/DashboardContext";
import L from "leaflet";

// Fix Leaflet's default icon issue in React
import icon from "leaflet/dist/images/marker-icon.png";
import iconShadow from "leaflet/dist/images/marker-shadow.png";

let DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});
L.Marker.prototype.options.icon = DefaultIcon;

// Helper to center map on data
function ChangeView({ center }) {
  const map = useMap();
  map.setView(center, 10);
  return null;
}

export default function FleetMap() {
  const { routes, setTrucks } = useDashboard();

  // 1. Poll for Trucks (every 5 seconds)
  const { data: truckData } = useQuery("trucks", fetchTrucks, {
    refetchInterval: 5000,
    onSuccess: (data) => setTrucks(data),
  });

  // Colors for different routes
  const colors = [
    "#e74c3c",
    "#3498db",
    "#2ecc71",
    "#9b59b6",
    "#f1c40f",
    "#34495e",
  ];

  return (
    <MapContainer
      center={[39.15, -75.5]}
      zoom={9}
      style={{ height: "100%", width: "100%", zIndex: 0 }}
    >
      <TileLayer
        attribution="&copy; OSM Contributors"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      {/* 2. Render Real-time Trucks */}
      {truckData?.map((truck) => (
        <Marker
          key={truck.id}
          position={[truck.location.latitude, truck.location.longitude]}
        >
          <Popup>
            <b>Truck: {truck.license_plate}</b>
            <br />
            Status: {truck.status}
          </Popup>
        </Marker>
      ))}

      {/* 3. Render Optimized Routes */}
      {routes.map((route, index) => {
        // Extract coordinates from steps
        const positions = route.steps.map((step) => [
          step.location.lat,
          step.location.lon,
        ]);

        return (
          <React.Fragment key={route.truck_id}>
            <Polyline
              positions={positions}
              pathOptions={{ color: colors[index % colors.length], weight: 4 }}
            />
          </React.Fragment>
        );
      })}
    </MapContainer>
  );
}
