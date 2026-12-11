import { useEffect, useState } from "react";
import { Fuel, MapPin, Phone, Truck, User, Wrench } from "lucide-react";
import { api } from "@/lib/api";
import { useCommandStore } from "@/store/useCommandStore";
import type { Vehicle } from "@/types";
import { Badge, Button, Card } from "@/components/ui/primitives";

export function FleetPage() {
  const mapVehicles = useCommandStore((s) => s.mapState.vehicles);
  const refreshAll = useCommandStore((s) => s.refreshAll);
  const pushToast = useCommandStore((s) => s.pushToast);

  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [statusFilter, setStatusFilter] = useState("ALL");

  const loadFleet = async () => {
    const data = await api.getVehicles({ status: statusFilter });
    setVehicles(data);
  };

  useEffect(() => {
    void loadFleet();
  }, [statusFilter, mapVehicles.length]);

  const toggleMaintenance = async (v: Vehicle) => {
    const nextStatus = v.status === "MAINTENANCE" ? "AVAILABLE" : "MAINTENANCE";
    await api.updateVehicleStatus(v.id, nextStatus);
    await loadFleet();
    await refreshAll();
    pushToast({
      title: `Vehicle ${v.callsign} Updated`,
      message: `Status changed to ${nextStatus}.`,
      severity: "INFO",
    });
  };

  const merged = vehicles.map((v) => {
    const live = mapVehicles.find((mv) => mv.id === v.id);
    return live
      ? {
          ...v,
          current_lat: live.current_lat,
          current_lng: live.current_lng,
          speed_kmh: live.speed_kmh,
          status: live.status,
        }
      : v;
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-lg font-bold text-white">Fleet &amp; Driver Operations</h1>
          <p className="text-xs text-slate-300">
            Live vehicle availability, payload capacities, simulated drivers, and active dispatch assignments
          </p>
        </div>

        <div role="group" aria-label="Filter vehicles by status" className="flex flex-wrap items-center gap-2">
          {["ALL", "AVAILABLE", "IN_TRANSIT", "MAINTENANCE"].map((st) => (
            <Button
              key={st}
              size="sm"
              aria-pressed={statusFilter === st}
              variant={statusFilter === st ? "primary" : "outline"}
              onClick={() => setStatusFilter(st)}
            >
              {st.replace("_", " ")}
            </Button>
          ))}
        </div>
      </div>

      <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        {merged.map((v) => (
          <Card key={v.id} className="p-5 space-y-4">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-500/15 border border-blue-500/30 text-blue-300">
                  <Truck className="h-5 w-5" aria-hidden="true" />
                </div>
                <div>
                  <h2 className="font-mono text-sm font-bold text-white">{v.callsign}</h2>
                  <div className="text-xs text-slate-300">{v.vehicle_type.replace("_", " ")}</div>
                </div>
              </div>
              <Badge
                tone={
                  v.status === "IN_TRANSIT"
                    ? "green"
                    : v.status === "AVAILABLE"
                    ? "cyan"
                    : "orange"
                }
              >
                {v.status}
              </Badge>
            </div>

            <div className="grid grid-cols-2 gap-3 rounded-lg border border-slate-800 bg-[#090E1A] p-3 text-xs">
              <div>
                <div className="text-slate-400">Payload Cap</div>
                <div className="font-mono font-semibold text-slate-100">{v.capacity_kg.toLocaleString()} kg</div>
              </div>
              <div>
                <div className="text-slate-400">Fuel / Speed</div>
                <div className="font-mono font-semibold text-slate-100 flex items-center gap-1.5">
                  <Fuel className="h-3.5 w-3.5 text-cyan-400" aria-hidden="true" /> {v.fuel_pct}% • {v.speed_kmh} km/h
                </div>
              </div>
              <div className="col-span-2">
                <div className="text-slate-400">Live Coordinates</div>
                <div className="font-mono text-[11px] text-cyan-200 flex items-center gap-1">
                  <MapPin className="h-3 w-3" aria-hidden="true" /> {v.current_lat.toFixed(4)}, {v.current_lng.toFixed(4)}
                </div>
              </div>
            </div>

            {v.driver && (
              <div className="flex items-center justify-between text-xs text-slate-200">
                <span className="flex items-center gap-1.5">
                  <User className="h-3.5 w-3.5 text-slate-400" aria-hidden="true" /> {v.driver.name} ({v.driver.experience_years}y)
                </span>
                <span className="flex items-center gap-1 font-mono text-slate-300">
                  <Phone className="h-3 w-3" aria-hidden="true" /> {v.driver.phone}
                </span>
              </div>
            )}

            {v.assigned_order_code && (
              <div className="rounded-md bg-emerald-500/10 border border-emerald-500/30 px-3 py-2 text-xs text-emerald-200">
                Active Delivery: <strong className="font-mono">{v.assigned_order_code}</strong> → {v.assigned_destination}
              </div>
            )}

            <div className="pt-2 border-t border-slate-800/80 flex justify-end">
              <Button
                variant="outline"
                size="sm"
                disabled={v.status === "IN_TRANSIT"}
                onClick={() => toggleMaintenance(v)}
              >
                <Wrench className="h-3.5 w-3.5" aria-hidden="true" />
                {v.status === "MAINTENANCE" ? "Mark Available" : "Set Maintenance"}
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
