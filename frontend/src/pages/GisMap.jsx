import L from "leaflet";
import { useEffect, useMemo, useState } from "react";
import { MapContainer, Marker, Popup, TileLayer } from "react-leaflet";
import api, { getApiError } from "../api/client";

const markerIcon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41]
});

export default function GisMap() {
  const [filters, setFilters] = useState({ district: "", breed: "" });
  const [locations, setLocations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function fetchLocations() {
      setLoading(true);
      setError("");
      try {
        console.log("Fetching map locations...");
        const params = new URLSearchParams(Object.entries(filters).filter(([, value]) => value));
        const res = await api.get(`/locations?${params}`);
        if (!cancelled) setLocations(res.data.locations || []);
      } catch (err) {
        console.error(err);
        if (!cancelled) setError(getApiError(err));
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    fetchLocations();
    return () => {
      cancelled = true;
    };
  }, [filters]);

  const center = useMemo(() => {
    const first = locations[0];
    return first ? [first.latitude, first.longitude] : [22.9734, 78.6569];
  }, [locations]);

  return (
    <div className="grid gap-4">
      <section className="panel grid gap-3 md:grid-cols-3">
        <label><span className="label">District Filter</span><input className="input" value={filters.district} onChange={(event) => setFilters({ ...filters, district: event.target.value })} /></label>
        <label><span className="label">Breed Filter</span><input className="input" value={filters.breed} onChange={(event) => setFilters({ ...filters, breed: event.target.value })} /></label>
        <div className="flex items-end"><button className="btn-secondary" onClick={() => setFilters({ district: "", breed: "" })}>Clear Filters</button></div>
      </section>
      {loading && <div className="panel">Loading map data...</div>}
      {error && (
        <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
          Unable to load map locations. Reason: {error}
        </div>
      )}
      <MapContainer center={center} zoom={5} scrollWheelZoom>
        <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        {locations.map((animal) => (
          <Marker key={animal.animal_id} position={[animal.latitude, animal.longitude]} icon={markerIcon}>
            <Popup>
              <strong>{animal.animal_id}</strong><br />
              {animal.breed}<br />
              Owner: {animal.owner?.name || "N/A"}
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
