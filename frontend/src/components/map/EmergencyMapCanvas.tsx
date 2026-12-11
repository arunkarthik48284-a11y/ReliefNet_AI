import { useMemo } from "react";
import L from "leaflet";
import { GeoJSON, MapContainer, Marker, Polyline, Popup, TileLayer } from "react-leaflet";
import type { MapState } from "@/types";

export interface LayerVisibility {
  hazards: boolean;
  suppliers: boolean;
  shelters: boolean;
  vehicles: boolean;
  routes: boolean;
}

const DEFAULT_LAYERS: LayerVisibility = {
  hazards: true,
  suppliers: true,
  shelters: true,
  vehicles: true,
  routes: true,
};

function createMarkerIcon(color: string, label: string, pulse = false) {
  return L.divIcon({
    className: "relief-div-icon",
    html: `
      <div style="position:relative;display:flex;align-items:center;justify-content:center;width:28px;height:28px;">
        ${
          pulse
            ? `<span style="position:absolute;inset:-4px;border-radius:9999px;background:${color};opacity:0.35;animation:ping 1.6s cubic-bezier(0,0,0.2,1) infinite;"></span>`
            : ""
        }
        <div style="width:24px;height:24px;border-radius:9999px;background:#090E1A;border:2px solid ${color};display:flex;align-items:center;justify-content:center;color:${color};font-size:10px;font-weight:700;font-family:JetBrains Mono,monospace;box-shadow:0 0 12px ${color}66;">
          ${label}
        </div>
      </div>
    `,
    iconSize: [28, 28],
    iconAnchor: [14, 14],
  });
}

export interface SelectedMapEntity {
  kind: "emergency" | "supplier" | "shelter" | "vehicle" | "route";
  data: Record<string, unknown>;
}

export function EmergencyMapCanvas({
  mapState,
  heightClass = "h-[460px]",
  layers = DEFAULT_LAYERS,
  onSelectEntity,
}: {
  mapState: MapState;
  heightClass?: string;
  layers?: LayerVisibility;
  onSelectEntity?: (entity: SelectedMapEntity) => void;
}) {
  const center: [number, number] = [13.038, 80.225];

  const icons = useMemo(
    () => ({
      emergency: createMarkerIcon("#EF4444", "!", true),
      supplier: createMarkerIcon("#06B6D4", "S", false),
      shelterOpen: createMarkerIcon("#F59E0B", "H", false),
      shelterCrit: createMarkerIcon("#EF4444", "H", true),
      vehAvail: createMarkerIcon("#3B82F6", "V", false),
      vehTransit: createMarkerIcon("#10B981", "T", true),
      vehMaint: createMarkerIcon("#64748B", "M", false),
    }),
    []
  );

  return (
    <div
      role="region"
      aria-label="Interactive emergency operations map"
      className={`relative w-full ${heightClass} rounded-xl overflow-hidden border border-slate-800 bg-[#090E1A]`}
    >
      <MapContainer center={center} zoom={11} className="h-full w-full" scrollWheelZoom>
        <TileLayer
          attribution='&copy; <a href="https://carto.com/">CARTO</a>'
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        />

        {/* Hazard Polygons & Disaster Epicenters */}
        {layers.hazards &&
          mapState.emergencies.map((emg) => (
            <div key={emg.id}>
              {emg.zones.map((zone) => (
                <GeoJSON
                  key={zone.id}
                  data={zone.polygon_geojson as GeoJSON.GeoJsonObject}
                  style={{
                    color: emg.severity === "CRITICAL" ? "#EF4444" : "#F59E0B",
                    weight: 2,
                    fillColor: emg.severity === "CRITICAL" ? "#EF4444" : "#F59E0B",
                    fillOpacity: 0.24,
                    dashArray: "4 4",
                  }}
                  eventHandlers={{
                    click: () =>
                      onSelectEntity?.({
                        kind: "emergency",
                        data: { ...emg, zone },
                      }),
                  }}
                >
                  <Popup>
                    <div className="text-xs space-y-1">
                      <div className="font-bold text-red-400">{zone.name}</div>
                      <div>Risk Score: {zone.risk_score}/100</div>
                      <div>Type: {zone.zone_type}</div>
                    </div>
                  </Popup>
                </GeoJSON>
              ))}
              {emg.status === "ACTIVE" && (
                <Marker
                  position={[emg.epicenter_lat, emg.epicenter_lng]}
                  icon={icons.emergency}
                  eventHandlers={{
                    click: () => onSelectEntity?.({ kind: "emergency", data: emg as unknown as Record<string, unknown> }),
                  }}
                >
                  <Popup>
                    <div className="text-xs space-y-1">
                      <div className="font-bold text-red-400">{emg.title}</div>
                      <div>Severity: {emg.severity}</div>
                    </div>
                  </Popup>
                </Marker>
              )}
            </div>
          ))}

        {/* Recommended Safe Routes & Blocked Corridors */}
        {layers.routes &&
          mapState.routes.map((rte) => {
            const safeLatLngs = rte.polyline_geojson.coordinates.map(
              ([lng, lat]) => [lat, lng] as [number, number]
            );
            const blockedLatLngs = rte.blocked_polyline_geojson?.coordinates.map(
              ([lng, lat]) => [lat, lng] as [number, number]
            );
            return (
              <div key={rte.id}>
                {blockedLatLngs && (
                  <Polyline
                    positions={blockedLatLngs}
                    pathOptions={{ color: "#EF4444", weight: 2.5, dashArray: "6 8", opacity: 0.7 }}
                  />
                )}
                <Polyline
                  positions={safeLatLngs}
                  pathOptions={{ color: "#06B6D4", weight: 4, opacity: 0.92 }}
                  eventHandlers={{
                    click: () => onSelectEntity?.({ kind: "route", data: rte as unknown as Record<string, unknown> }),
                  }}
                >
                  <Popup>
                    <div className="text-xs space-y-1">
                      <div className="font-bold text-cyan-400">Safe Delivery Route</div>
                      <div>Distance: {rte.distance_km} km ({rte.duration_min} min)</div>
                      {rte.detour_km > 0 && <div className="text-amber-300">Hazard Bypass: +{rte.detour_km} km</div>}
                    </div>
                  </Popup>
                </Polyline>
              </div>
            );
          })}

        {/* Suppliers */}
        {layers.suppliers &&
          mapState.suppliers.map((sup) => (
            <Marker
              key={sup.id}
              position={[sup.lat, sup.lng]}
              icon={icons.supplier}
              eventHandlers={{
                click: () => onSelectEntity?.({ kind: "supplier", data: sup as unknown as Record<string, unknown> }),
              }}
            >
              <Popup>
                <div className="text-xs space-y-1">
                  <div className="font-bold text-cyan-400">{sup.name}</div>
                  <div>Status: {sup.status}</div>
                  <div>Available Units: {sup.total_available_units.toLocaleString()}</div>
                </div>
              </Popup>
            </Marker>
          ))}

        {/* Emergency Shelters */}
        {layers.shelters &&
          mapState.shelters.map((shl) => (
            <Marker
              key={shl.id}
              position={[shl.lat, shl.lng]}
              icon={shl.status === "CRITICAL_NEED" ? icons.shelterCrit : icons.shelterOpen}
              eventHandlers={{
                click: () => onSelectEntity?.({ kind: "shelter", data: shl as unknown as Record<string, unknown> }),
              }}
            >
              <Popup>
                <div className="text-xs space-y-1">
                  <div className="font-bold text-amber-400">{shl.name}</div>
                  <div>
                    Occupancy: {shl.current_occupancy}/{shl.capacity_people}
                  </div>
                  <div>Status: {shl.status}</div>
                </div>
              </Popup>
            </Marker>
          ))}

        {/* Relief Vehicles */}
        {layers.vehicles &&
          mapState.vehicles.map((veh) => (
            <Marker
              key={veh.id}
              position={[veh.current_lat, veh.current_lng]}
              icon={
                veh.status === "IN_TRANSIT"
                  ? icons.vehTransit
                  : veh.status === "MAINTENANCE"
                  ? icons.vehMaint
                  : icons.vehAvail
              }
              eventHandlers={{
                click: () => onSelectEntity?.({ kind: "vehicle", data: veh as unknown as Record<string, unknown> }),
              }}
            >
              <Popup>
                <div className="text-xs space-y-1">
                  <div className="font-bold text-emerald-400">
                    {veh.callsign} ({veh.vehicle_type})
                  </div>
                  <div>Driver: {veh.driver_name}</div>
                  <div>
                    Status: {veh.status} {veh.status === "IN_TRANSIT" ? `(${veh.progress_pct}%)` : ""}
                  </div>
                  {veh.status === "IN_TRANSIT" && <div>ETA: {veh.eta_minutes} min</div>}
                </div>
              </Popup>
            </Marker>
          ))}
      </MapContainer>
    </div>
  );
}
