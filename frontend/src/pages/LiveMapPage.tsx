import { useState } from "react";
import { Layers, X } from "lucide-react";
import { useCommandStore } from "@/store/useCommandStore";
import {
  EmergencyMapCanvas,
  type LayerVisibility,
  type SelectedMapEntity,
} from "@/components/map/EmergencyMapCanvas";
import { Badge, Card } from "@/components/ui/primitives";

export function LiveMapPage() {
  const mapState = useCommandStore((s) => s.mapState);
  const [layers, setLayers] = useState<LayerVisibility>({
    hazards: true,
    suppliers: true,
    shelters: true,
    vehicles: true,
    routes: true,
  });
  const [selected, setSelected] = useState<SelectedMapEntity | null>(null);

  const toggleLayer = (key: keyof LayerVisibility) =>
    setLayers((prev) => ({ ...prev, [key]: !prev[key] }));

  return (
    <div className="space-y-4 h-full flex flex-col">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-bold text-white">Live Emergency Operations Map</h1>
          <p className="text-xs text-slate-300">
            Real-time disaster zones, supplier depots, relief shelters, moving fleet & hazard-avoiding OSRM routes
          </p>
        </div>

        {/* Frosted Layer Controls */}
        <fieldset className="glass-panel flex flex-wrap items-center gap-2 rounded-xl px-3.5 py-2 text-xs">
          <legend className="sr-only">Map layer toggles</legend>
          <Layers className="h-4 w-4 text-cyan-400 mr-1" aria-hidden="true" />
          {(
            [
              ["hazards", "Hazards & Flood Zones", "text-red-300"],
              ["routes", "Safe Routes", "text-cyan-300"],
              ["vehicles", "Vehicles", "text-emerald-300"],
              ["suppliers", "Suppliers", "text-cyan-200"],
              ["shelters", "Shelters", "text-amber-300"],
            ] as const
          ).map(([key, label, color]) => (
            <label key={key} htmlFor={`layer-${key}`} className="flex items-center gap-1.5 cursor-pointer px-1.5">
              <input
                id={`layer-${key}`}
                type="checkbox"
                checked={layers[key]}
                onChange={() => toggleLayer(key)}
                className="accent-cyan-400"
              />
              <span className={color}>{label}</span>
            </label>
          ))}
        </fieldset>
      </div>

      {/* Main Map Viewport + Frosted HUD Overlays */}
      <div className="relative flex-1 min-h-[540px]">
        <EmergencyMapCanvas
          mapState={mapState}
          heightClass="h-[calc(100vh-220px)] min-h-[540px]"
          layers={layers}
          onSelectEntity={setSelected}
        />

        {/* Glass Color Legend Overlay */}
        <aside
          aria-label="Map marker legend"
          className="glass-panel absolute bottom-4 left-4 z-[900] rounded-xl p-3.5 text-[11px] space-y-1.5"
        >
          <div className="font-semibold text-white mb-1">Tactical Legend</div>
          <div className="flex items-center gap-2 text-slate-200">
            <span className="h-2.5 w-2.5 rounded-full bg-red-500 shadow-[0_0_8px_#EF4444]" aria-hidden="true" /> Flooded / Hazard Polygon &amp; Epicenter
          </div>
          <div className="flex items-center gap-2 text-slate-200">
            <span className="h-2.5 w-2.5 rounded-full bg-cyan-400 shadow-[0_0_8px_#22D3EE]" aria-hidden="true" /> Safe Supplier Depot (S) &amp; Safe Route
          </div>
          <div className="flex items-center gap-2 text-slate-200">
            <span className="h-2.5 w-2.5 rounded-full bg-amber-400 shadow-[0_0_8px_#F59E0B]" aria-hidden="true" /> Emergency Shelter (H)
          </div>
          <div className="flex items-center gap-2 text-slate-200">
            <span className="h-2.5 w-2.5 rounded-full bg-emerald-400 shadow-[0_0_8px_#10B981]" aria-hidden="true" /> Vehicle In Transit (T) / Available (V)
          </div>
          <div className="flex items-center gap-2 text-slate-200">
            <span className="w-4 border-t-2 border-dashed border-red-500" aria-hidden="true" /> Blocked Corridor Avoided
          </div>
        </aside>

        {/* Frosted Entity Inspector Drawer */}
        {selected && (
          <Card
            role="region"
            aria-label="Selected map entity details"
            className="glass-panel absolute top-4 right-4 z-[950] w-80 p-4 space-y-3"
          >
            <div className="flex items-center justify-between border-b border-white/10 pb-2">
              <Badge tone="cyan">{selected.kind.toUpperCase()}</Badge>
              <button
                type="button"
                aria-label="Close entity details"
                onClick={() => setSelected(null)}
                className="rounded p-1 text-slate-300 hover:bg-white/10 hover:text-white"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>
            <div className="space-y-2 text-xs">
              <div className="text-sm font-bold text-white">
                {String(
                  selected.data.name || selected.data.title || selected.data.callsign || "Active Safe Route"
                )}
              </div>
              <pre className="max-h-60 overflow-auto rounded-xl bg-[#060A14]/90 p-2.5 font-mono text-[11px] text-slate-200 border border-white/10">
                {JSON.stringify(
                  Object.fromEntries(
                    Object.entries(selected.data).filter(
                      ([k]) => !["polygon_geojson", "polyline_geojson", "blocked_polyline_geojson", "zones"].includes(k)
                    )
                  ),
                  null,
                  2
                )}
              </pre>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
