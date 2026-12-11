import { useEffect, useState } from "react";
import { Bot, CheckCircle2, ClipboardList, Plus, Route as RouteIcon, Truck, XCircle } from "lucide-react";
import { api } from "@/lib/api";
import { cn, formatTimeAgo } from "@/lib/utils";
import { useCommandStore } from "@/store/useCommandStore";
import type { MapShelter } from "@/types";
import { Badge, Button, Card, CardContent, CardHeader } from "@/components/ui/primitives";

const STAGES = ["PENDING", "APPROVED", "DISPATCHED", "IN_TRANSIT", "DELIVERED"];

function getStageIndex(status: string): number {
  if (status === "DELIVERED") return 4;
  if (status === "IN_TRANSIT") return 3;
  if (status === "DISPATCHED") return 2;
  if (status === "APPROVED") return 1;
  return 0;
}

export function OrdersPage() {
  const orders = useCommandStore((s) => s.orders);
  const mapState = useCommandStore((s) => s.mapState);
  const refreshAll = useCommandStore((s) => s.refreshAll);
  const pushToast = useCommandStore((s) => s.pushToast);

  const [statusFilter, setStatusFilter] = useState("ALL");
  const [modalOpen, setModalOpen] = useState(false);
  const [shelters, setShelters] = useState<MapShelter[]>([]);
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    emergency_id: "",
    shelter_id: "",
    urgency: "CRITICAL",
    water_qty: 250,
    food_qty: 180,
    medicine_qty: 60,
    auto_approve: false,
  });

  useEffect(() => {
    api.getShelters().then((shl) => {
      setShelters(shl);
      setForm((prev) => ({
        ...prev,
        emergency_id: prev.emergency_id || mapState.emergencies[0]?.id || "",
        shelter_id: prev.shelter_id || shl[0]?.id || "",
      }));
    }).catch(() => {});
  }, [mapState.emergencies.length]);

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setModalOpen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const handleCreateOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.emergency_id || !form.shelter_id) return;
    setSubmitting(true);
    try {
      const items = [
        { category: "WATER", quantity: form.water_qty },
        { category: "FOOD", quantity: form.food_qty },
        { category: "MEDICINE", quantity: form.medicine_qty },
      ].filter((i) => i.quantity > 0);

      await api.createReliefRequest({
        emergency_id: form.emergency_id,
        shelter_id: form.shelter_id,
        requested_items: items,
        urgency: form.urgency,
        auto_coordinate: true,
        auto_approve: form.auto_approve,
      });
      setModalOpen(false);
      await refreshAll();
      pushToast({
        title: "AI Relief Order Generated",
        message: "6-Agent workflow matched supplier, vehicle, and safe bypass route.",
        severity: "INFO",
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleApprove = async (id: string, decision: "approved" | "rejected") => {
    await api.approveOrder(id, decision);
    await refreshAll();
  };

  const handleMarkDelivered = async (id: string) => {
    await api.updateOrderStatus(id, "DELIVERED");
    await refreshAll();
  };

  const filtered =
    statusFilter === "ALL" ? orders : orders.filter((o) => o.status === statusFilter);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-lg font-bold text-white">Relief Order &amp; Dispatch Management</h1>
          <p className="text-xs text-slate-300">
            Create shelter requests, inspect AI-coordinated delivery plans, and track end-to-end fulfillment
          </p>
        </div>
        <Button onClick={() => setModalOpen(true)}>
          <Plus className="h-4 w-4" aria-hidden="true" /> Create Relief Request
        </Button>
      </div>

      {/* Status Filter Pills */}
      <div role="group" aria-label="Filter orders by status" className="flex flex-wrap gap-2">
        {["ALL", "PENDING", "IN_TRANSIT", "DELIVERED", "CANCELLED"].map((st) => (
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

      {/* Orders List */}
      <div className="space-y-4">
        {filtered.map((ord) => {
          const activeIdx = getStageIndex(ord.status);
          return (
            <Card key={ord.id}>
              <CardHeader className="flex-wrap gap-3">
                <div className="flex items-center gap-3">
                  <ClipboardList className="h-4 w-4 text-cyan-400" aria-hidden="true" />
                  <h2 className="font-mono text-sm font-bold text-white">{ord.order_code}</h2>
                  <span className="text-xs text-slate-200">→ {ord.shelter_name}</span>
                  <Badge
                    tone={
                      ord.status === "DELIVERED"
                        ? "green"
                        : ord.status === "IN_TRANSIT"
                        ? "cyan"
                        : ord.status === "CANCELLED"
                        ? "red"
                        : "orange"
                    }
                  >
                    {ord.status}
                  </Badge>
                </div>
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs text-slate-400">{formatTimeAgo(ord.created_at)}</span>
                  {ord.status === "PENDING" && (
                    <>
                      <Button variant="success" size="sm" onClick={() => handleApprove(ord.id, "approved")}>
                        <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" /> Approve &amp; Dispatch
                      </Button>
                      <Button variant="outline" size="sm" onClick={() => handleApprove(ord.id, "rejected")}>
                        <XCircle className="h-3.5 w-3.5 text-red-400" aria-hidden="true" /> Reject
                      </Button>
                    </>
                  )}
                  {ord.status === "IN_TRANSIT" && (
                    <Button variant="outline" size="sm" onClick={() => handleMarkDelivered(ord.id)}>
                      Confirm Delivered
                    </Button>
                  )}
                </div>
              </CardHeader>

              <CardContent className="space-y-4">
                {ord.status !== "CANCELLED" && (
                  <div
                    role="progressbar"
                    aria-label={`Order ${ord.order_code} fulfillment stage: ${ord.status}`}
                    aria-valuemin={0}
                    aria-valuemax={4}
                    aria-valuenow={activeIdx}
                    className="grid grid-cols-5 gap-2"
                  >
                    {STAGES.map((stage, i) => {
                      const done = i <= activeIdx;
                      return (
                        <div key={stage} className="space-y-1.5">
                          <div
                            className={cn(
                              "h-1.5 rounded-full transition-colors",
                              done ? (ord.status === "DELIVERED" ? "bg-emerald-500" : "bg-cyan-400") : "bg-slate-800"
                            )}
                          />
                          <div
                            className={cn(
                              "text-[10px] font-mono",
                              done ? "text-slate-100 font-semibold" : "text-slate-400"
                            )}
                          >
                            {stage}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}

                <div className="rounded-lg border border-slate-800 bg-[#090E1A] p-3 text-xs text-slate-200 flex items-start gap-2.5">
                  <Bot className="h-4 w-4 text-cyan-400 shrink-0 mt-0.5" aria-hidden="true" />
                  <span>{ord.ai_rationale}</span>
                </div>

                <div className="grid md:grid-cols-2 gap-3">
                  {ord.deliveries.map((d) => (
                    <div
                      key={d.id}
                      className="rounded-lg border border-slate-800 bg-[#0D1526] p-3.5 text-xs space-y-2"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-white flex items-center gap-1.5">
                          <Truck className="h-3.5 w-3.5 text-cyan-400" aria-hidden="true" /> {d.vehicle_callsign} ({d.driver_name})
                        </span>
                        <span className="font-mono text-emerald-300">
                          {d.progress_pct}% {d.status === "IN_TRANSIT" ? `• ETA ${d.eta_minutes}m` : ""}
                        </span>
                      </div>
                      <div className="text-slate-300">Origin: {d.supplier_name}</div>
                      {d.route && (
                        <div className="flex items-center gap-2 text-[11px] font-mono text-cyan-200">
                          <RouteIcon className="h-3.5 w-3.5" aria-hidden="true" />
                          <span>
                            {d.route.distance_km} km ({d.route.duration_min} min)
                            {d.route.detour_km > 0 ? ` • +${d.route.detour_km} km hazard bypass` : ""}
                          </span>
                        </div>
                      )}
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {d.allocated_items.map((item, idx) => (
                          <Badge key={idx} tone="neutral">
                            {item.quantity} {item.category}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Create Relief Request Modal */}
      {modalOpen && (
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="create-order-modal-title"
          className="fixed inset-0 z-[1300] flex items-center justify-center bg-black/75 p-4"
        >
          <Card className="w-full max-w-lg p-6 space-y-4 border-slate-700">
            <div>
              <h2 id="create-order-modal-title" className="text-base font-bold text-white">
                Create AI-Coordinated Relief Request
              </h2>
              <p className="text-xs text-slate-300">
                LangGraph agents will automatically match safe depots, assign vehicles, and route around hazards.
              </p>
            </div>
            <form onSubmit={handleCreateOrder} className="space-y-3 text-xs">
              <div>
                <label htmlFor="order-emergency-select" className="block text-slate-300 mb-1">
                  Active Emergency
                </label>
                <select
                  id="order-emergency-select"
                  required
                  value={form.emergency_id}
                  onChange={(e) => setForm({ ...form, emergency_id: e.target.value })}
                  className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                >
                  {mapState.emergencies.map((em) => (
                    <option key={em.id} value={em.id}>
                      {em.title} ({em.severity})
                    </option>
                  ))}
                </select>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="order-shelter-select" className="block text-slate-300 mb-1">
                    Destination Shelter
                  </label>
                  <select
                    id="order-shelter-select"
                    required
                    value={form.shelter_id}
                    onChange={(e) => setForm({ ...form, shelter_id: e.target.value })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  >
                    {shelters.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label htmlFor="order-urgency-select" className="block text-slate-300 mb-1">
                    Urgency
                  </label>
                  <select
                    id="order-urgency-select"
                    value={form.urgency}
                    onChange={(e) => setForm({ ...form, urgency: e.target.value })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  >
                    <option value="CRITICAL">CRITICAL</option>
                    <option value="HIGH">HIGH</option>
                    <option value="MEDIUM">MEDIUM</option>
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label htmlFor="order-water-qty" className="block text-slate-300 mb-1">
                    Water (cases)
                  </label>
                  <input
                    id="order-water-qty"
                    type="number"
                    min={0}
                    value={form.water_qty}
                    onChange={(e) => setForm({ ...form, water_qty: Number(e.target.value) })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  />
                </div>
                <div>
                  <label htmlFor="order-food-qty" className="block text-slate-300 mb-1">
                    Food (packs)
                  </label>
                  <input
                    id="order-food-qty"
                    type="number"
                    min={0}
                    value={form.food_qty}
                    onChange={(e) => setForm({ ...form, food_qty: Number(e.target.value) })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  />
                </div>
                <div>
                  <label htmlFor="order-med-qty" className="block text-slate-300 mb-1">
                    Medicine (kits)
                  </label>
                  <input
                    id="order-med-qty"
                    type="number"
                    min={0}
                    value={form.medicine_qty}
                    onChange={(e) => setForm({ ...form, medicine_qty: Number(e.target.value) })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  />
                </div>
              </div>
              <label htmlFor="order-auto-approve" className="flex items-center gap-2 pt-1 text-slate-200 cursor-pointer">
                <input
                  id="order-auto-approve"
                  type="checkbox"
                  checked={form.auto_approve}
                  onChange={(e) => setForm({ ...form, auto_approve: e.target.checked })}
                  className="accent-cyan-400"
                />
                Auto-approve and immediately dispatch vehicles
              </label>

              <div className="flex justify-end gap-2 pt-3">
                <Button type="button" variant="ghost" onClick={() => setModalOpen(false)}>
                  Cancel
                </Button>
                <Button type="submit" disabled={submitting}>
                  {submitting ? "Agents Coordinating..." : "Coordinate with AI Agents"}
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}
