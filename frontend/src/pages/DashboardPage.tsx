import { Link } from "react-router-dom";
import {
  AlertTriangle,
  ArrowUpRight,
  Bot,
  CheckCircle2,
  ClipboardCheck,
  Flame,
  Package,
  Radio,
  Truck,
  XCircle,
} from "lucide-react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "@/lib/api";
import { formatTimeAgo } from "@/lib/utils";
import { useCommandStore } from "@/store/useCommandStore";
import { EmergencyMapCanvas } from "@/components/map/EmergencyMapCanvas";
import { Badge, Button, Card, CardContent, CardHeader } from "@/components/ui/primitives";

export function DashboardPage() {
  const kpis = useCommandStore((s) => s.kpis);
  const alerts = useCommandStore((s) => s.alerts);
  const mapState = useCommandStore((s) => s.mapState);
  const agentLogs = useCommandStore((s) => s.agentLogs);
  const agents = useCommandStore((s) => s.agents);
  const orders = useCommandStore((s) => s.orders);
  const refreshAll = useCommandStore((s) => s.refreshAll);
  const pushToast = useCommandStore((s) => s.pushToast);

  const pendingApprovals = orders.filter((o) => o.status === "PENDING" && o.requires_approval);
  const activeAgent = agents.find((a) => a.status === "PROCESSING") || agents[0];

  const handleApproval = async (orderId: string, decision: "approved" | "rejected") => {
    await api.approveOrder(orderId, decision);
    await refreshAll();
    pushToast({
      title: decision === "approved" ? "Relief Order Dispatched" : "Order Cancelled",
      message:
        decision === "approved"
          ? "Inventory reserved & vehicle tracking started on Live Map."
          : "Order cancelled and locks released.",
      severity: decision === "approved" ? "INFO" : "WARNING",
    });
  };

  const stockBySupplierChart = mapState.suppliers.map((s) => ({
    name: s.name.split(" ")[0],
    units: s.total_available_units,
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-lg font-bold text-white">Emergency Command Dashboard</h1>
          <p className="text-xs text-slate-300">
            Real-time disaster overview, supply readiness, fleet availability, and autonomous AI coordination
          </p>
        </div>
      </div>

      {/* Live Automation Status Ticker */}
      <div
        role="status"
        aria-live="polite"
        className="glass-panel rounded-xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 text-xs"
      >
        <div className="flex items-center gap-2.5 min-w-0">
          <span className="flex h-2.5 w-2.5 relative shrink-0" aria-hidden="true">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75" />
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-cyan-400" />
          </span>
          <span className="font-mono text-cyan-200 font-semibold shrink-0">AUTOMATION BUS:</span>
          <span className="text-slate-100 truncate">
            {activeAgent
              ? `${activeAgent.display_name} — ${activeAgent.current_task}`
              : "6-Agent LangGraph pipeline online and monitoring telemetry"}
          </span>
        </div>
        <Link to="/agents" className="text-cyan-300 hover:text-cyan-200 font-mono flex items-center gap-1 shrink-0">
          <Radio className="h-3.5 w-3.5" aria-hidden="true" /> Inspect Graph
        </Link>
      </div>

      {/* Glossy KPI Strip */}
      <section aria-label="Operational KPIs" className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <Card className="p-4 border-t-2 border-t-red-500/60">
          <div className="flex items-center justify-between text-xs text-slate-300">
            <span>Active Emergencies</span>
            <Flame className="h-4 w-4 text-red-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono tabular-nums text-white">
            {kpis.active_emergencies}
          </div>
          <div className="mt-1 text-[11px] text-red-300">{kpis.affected_zones} hazard zones tracked</div>
        </Card>

        <Card className="p-4 border-t-2 border-t-cyan-400/60">
          <div className="flex items-center justify-between text-xs text-slate-300">
            <span>Active Deliveries</span>
            <ClipboardCheck className="h-4 w-4 text-cyan-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono tabular-nums text-white">
            {kpis.active_deliveries}
          </div>
          <div className="mt-1 text-[11px] text-emerald-300">{kpis.delivered_orders} completed orders</div>
        </Card>

        <Card className="p-4 border-t-2 border-t-blue-400/60">
          <div className="flex items-center justify-between text-xs text-slate-300">
            <span>Available Vehicles</span>
            <Truck className="h-4 w-4 text-blue-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono tabular-nums text-white">
            {kpis.available_vehicles}/{kpis.total_vehicles}
          </div>
          <div className="mt-1 text-[11px] text-slate-300">Ready for immediate dispatch</div>
        </Card>

        <Card className="p-4 border-t-2 border-t-emerald-400/60">
          <div className="flex items-center justify-between text-xs text-slate-300">
            <span>Available Supplies</span>
            <Package className="h-4 w-4 text-emerald-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono tabular-nums text-white">
            {kpis.total_available_units.toLocaleString()}
          </div>
          <div className="mt-1 text-[11px] text-amber-300">{kpis.low_stock_items} low-stock alerts</div>
        </Card>

        <Card className="p-4 border-t-2 border-t-amber-400/60">
          <div className="flex items-center justify-between text-xs text-slate-300">
            <span>Pending Approvals</span>
            <Bot className="h-4 w-4 text-amber-400" aria-hidden="true" />
          </div>
          <div className="mt-2 text-2xl font-bold font-mono tabular-nums text-white">
            {kpis.pending_approvals}
          </div>
          <div className="mt-1 text-[11px] text-cyan-300">{kpis.active_agents} AI agents active</div>
        </Card>
      </section>

      {/* Human-in-the-Loop Approval Gate Banner */}
      {pendingApprovals.length > 0 && (
        <section aria-label="Pending commander approvals" className="space-y-3">
          {pendingApprovals.map((ord) => (
            <Card
              key={ord.id}
              className="border-amber-400/50 bg-gradient-to-r from-amber-500/10 via-amber-500/5 to-cyan-500/5 shadow-[0_0_28px_rgba(245,158,11,0.12)]"
            >
              <div className="p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone="orange">COMMANDER APPROVAL REQUIRED</Badge>
                    <span className="font-mono text-sm font-bold text-white">{ord.order_code}</span>
                    <span className="text-xs text-slate-200">→ {ord.shelter_name}</span>
                  </div>
                  <p className="text-xs text-slate-200 leading-relaxed">{ord.ai_rationale}</p>
                  <div className="flex flex-wrap gap-3 pt-1 text-[11px] font-mono text-cyan-200">
                    {ord.deliveries.map((d) => (
                      <span key={d.id}>
                        [{d.vehicle_callsign} • {d.supplier_name} • {d.route?.distance_km ?? 0} km]
                      </span>
                    ))}
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <Button variant="success" size="sm" onClick={() => handleApproval(ord.id, "approved")}>
                    <CheckCircle2 className="h-4 w-4" aria-hidden="true" /> Approve & Dispatch
                  </Button>
                  <Button variant="outline" size="sm" onClick={() => handleApproval(ord.id, "rejected")}>
                    <XCircle className="h-4 w-4 text-red-400" aria-hidden="true" /> Reject
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </section>
      )}

      {/* Map + Alerts Row */}
      <div className="grid lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-8">
          <CardHeader>
            <div>
              <h2 className="text-sm font-semibold text-white">Tactical Situation Map</h2>
              <p className="text-xs text-slate-300">Live hazard polygons, depots, shelters & safe routes</p>
            </div>
            <Link to="/map">
              <Button variant="outline" size="sm">
                Full Map <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent className="p-3">
            <EmergencyMapCanvas mapState={mapState} heightClass="h-[360px]" />
          </CardContent>
        </Card>

        <Card className="lg:col-span-4 flex flex-col">
          <CardHeader>
            <div className="flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-red-400" aria-hidden="true" />
              <h2 className="text-sm font-semibold text-white">Critical & Operational Alerts</h2>
            </div>
            <Badge tone={kpis.unread_alerts > 0 ? "red" : "neutral"}>{kpis.unread_alerts} New</Badge>
          </CardHeader>
          <CardContent className="flex-1 max-h-[380px] overflow-y-auto divide-y divide-white/[0.06] p-0">
            {alerts.length === 0 ? (
              <div className="p-5 text-xs text-slate-300">No active alerts.</div>
            ) : (
              alerts.map((a) => (
                <div key={a.id} className="p-4 space-y-1.5 hover:bg-white/[0.02]">
                  <div className="flex items-center justify-between">
                    <Badge tone={a.severity === "CRITICAL" ? "red" : a.severity === "WARNING" ? "orange" : "green"}>
                      {a.severity}
                    </Badge>
                    <span className="font-mono text-[11px] text-slate-400">{formatTimeAgo(a.created_at)}</span>
                  </div>
                  <div className="text-xs font-semibold text-white">{a.title}</div>
                  <div className="text-xs text-slate-300">{a.message}</div>
                </div>
              ))
            )}
          </CardContent>
        </Card>
      </div>

      {/* Recent AI Agent Activity + Supplier Stock Chart */}
      <div className="grid lg:grid-cols-12 gap-6">
        <Card className="lg:col-span-7">
          <CardHeader>
            <div className="flex items-center gap-2">
              <Bot className="h-4 w-4 text-cyan-400" aria-hidden="true" />
              <h2 className="text-sm font-semibold text-white">Recent AI Agent Activities</h2>
            </div>
            <Link to="/agents">
              <Button variant="ghost" size="sm">
                Agent Center <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent className="max-h-72 overflow-y-auto divide-y divide-white/[0.06] p-0">
            {agentLogs.slice(0, 8).map((log) => (
              <div key={log.id} className="p-3.5 flex items-start justify-between gap-3 text-xs hover:bg-white/[0.02]">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-cyan-200">{log.agent_name}</span>
                    {log.target_agent && (
                      <span className="text-slate-400 font-mono">→ {log.target_agent}</span>
                    )}
                    <Badge tone="neutral">{log.message_type}</Badge>
                  </div>
                  <p className="text-slate-200">{log.summary}</p>
                </div>
                <span className="font-mono text-[11px] text-slate-400 shrink-0">
                  {formatTimeAgo(log.created_at)}
                </span>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card className="lg:col-span-5">
          <CardHeader>
            <div>
              <h2 className="text-sm font-semibold text-white">Regional Depot Availability</h2>
              <p className="text-xs text-slate-300">Available relief units by supplier hub</p>
            </div>
          </CardHeader>
          <CardContent className="h-72" role="region" aria-label="Regional depot availability bar chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stockBySupplierChart}>
                <XAxis dataKey="name" stroke="#94A3B8" fontSize={11} />
                <YAxis stroke="#94A3B8" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0F172A",
                    borderColor: "rgba(148,163,184,0.25)",
                    borderRadius: "10px",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="units" fill="#22D3EE" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
