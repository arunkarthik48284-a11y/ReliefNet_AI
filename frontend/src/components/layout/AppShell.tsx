import React, { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bot,
  ChevronDown,
  ClipboardList,
  LayoutDashboard,
  Map as MapIcon,
  Package,
  Radio,
  RotateCcw,
  ShieldAlert,
  Truck,
  X,
  Zap,
} from "lucide-react";
import { api } from "@/lib/api";
import { cn, formatTimeAgo } from "@/lib/utils";
import { useCommandStore } from "@/store/useCommandStore";
import { Badge, Button } from "@/components/ui/primitives";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Command Dashboard", icon: LayoutDashboard },
  { to: "/map", label: "Live Emergency Map", icon: MapIcon },
  { to: "/agents", label: "AI Agent Center", icon: Bot },
  { to: "/inventory", label: "Inventory & Suppliers", icon: Package },
  { to: "/fleet", label: "Fleet Management", icon: Truck },
  { to: "/orders", label: "Relief Orders", icon: ClipboardList },
  { to: "/analytics", label: "Analytics & Reports", icon: BarChart3 },
];

export function AppShell() {
  const kpis = useCommandStore((s) => s.kpis);
  const alerts = useCommandStore((s) => s.alerts);
  const wsConnected = useCommandStore((s) => s.wsConnected);
  const simSpeed = useCommandStore((s) => s.simSpeed);
  const setSimSpeed = useCommandStore((s) => s.setSimSpeed);
  const autoApproveDemo = useCommandStore((s) => s.autoApproveDemo);
  const setAutoApproveDemo = useCommandStore((s) => s.setAutoApproveDemo);
  const refreshAll = useCommandStore((s) => s.refreshAll);
  const pushToast = useCommandStore((s) => s.pushToast);
  const toasts = useCommandStore((s) => s.toasts);
  const dismissToast = useCommandStore((s) => s.dismissToast);

  const [scenario, setScenario] = useState<"flood" | "cyclone">("flood");
  const [simBusy, setSimBusy] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);

  const handleSimulate = async () => {
    setSimBusy(true);
    try {
      const res = await api.triggerSimulation(scenario, simSpeed, autoApproveDemo);
      pushToast({
        title: "Emergency Simulation Triggered",
        message: `${res.title} — 6 AI Agents coordinating response.`,
        severity: "CRITICAL",
      });
      await refreshAll();
    } catch (err) {
      pushToast({
        title: "Simulation Failed",
        message: err instanceof Error ? err.message : "Backend unavailable",
        severity: "WARNING",
      });
    } finally {
      setSimBusy(false);
    }
  };

  const handleReset = async () => {
    setSimBusy(true);
    try {
      await api.resetSimulation();
      await refreshAll();
      pushToast({
        title: "Simulation Reset",
        message: "Restored baseline Chennai emergency operations dataset.",
        severity: "INFO",
      });
    } finally {
      setSimBusy(false);
    }
  };

  const handleSpeedChange = async (spd: number) => {
    setSimSpeed(spd);
    try {
      await api.setSimulationSpeed(spd);
    } catch {
      // ignore
    }
  };

  const handleAck = async (id: string) => {
    await api.acknowledgeAlert(id);
    await refreshAll();
  };

  return (
    <div className="flex h-screen w-full overflow-hidden bg-[#060A14] text-slate-100">
      {/* Frosted Left Navigation Sidebar */}
      <aside className="hidden md:flex w-64 shrink-0 flex-col border-r border-white/[0.08] bg-[#09101E]/85 backdrop-blur-xl">
        <NavLink to="/" className="flex items-center gap-3 px-5 py-4 border-b border-white/[0.07]">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-400/25 to-blue-500/15 border border-cyan-400/35 text-cyan-300 shadow-[0_0_16px_rgba(6,182,212,0.25)]">
            <ShieldAlert className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold tracking-tight text-white">ReliefNet AI</div>
            <div className="text-[11px] font-mono text-cyan-400">COMMAND CENTER</div>
          </div>
        </NavLink>

        <nav className="flex-1 space-y-1 p-3 overflow-y-auto">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  cn(
                    "flex items-center justify-between rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200",
                    isActive
                      ? "bg-gradient-to-r from-cyan-500/20 to-blue-500/10 text-cyan-200 border border-cyan-400/30 shadow-[0_0_18px_rgba(6,182,212,0.14),inset_0_1px_0_rgba(255,255,255,0.1)]"
                      : "text-slate-400 hover:bg-white/[0.04] hover:text-slate-100 border border-transparent"
                  )
                }
              >
                <span className="flex items-center gap-3">
                  <Icon className="h-4 w-4" />
                  {item.label}
                </span>
                {item.to === "/orders" && kpis.pending_approvals > 0 && (
                  <span className="rounded-full bg-amber-500/20 border border-amber-400/30 px-2 py-0.5 text-[11px] font-mono text-amber-300">
                    {kpis.pending_approvals}
                  </span>
                )}
                {item.to === "/agents" && kpis.active_agents > 0 && (
                  <span className="h-2 w-2 rounded-full bg-cyan-400 animate-ping" />
                )}
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-white/[0.07] p-4 space-y-2.5 text-xs">
          <div className="flex items-center justify-between">
            <span className="text-slate-400">Telemetry Stream</span>
            <span className="flex items-center gap-1.5 font-mono">
              <span
                className={cn(
                  "h-2 w-2 rounded-full",
                  wsConnected ? "bg-emerald-400 animate-pulse shadow-[0_0_8px_#10B981]" : "bg-amber-400"
                )}
              />
              {wsConnected ? "LIVE WS" : "SYNCING"}
            </span>
          </div>
          <div className="rounded-xl border border-amber-400/25 bg-amber-500/10 px-3 py-2 text-[11px] text-amber-200/90 backdrop-blur-md">
            <div className="font-semibold flex items-center gap-1.5">
              <Radio className="h-3.5 w-3.5 text-amber-400" />
              SIMULATION READY
            </div>
            <div className="text-amber-300/70 mt-0.5">Live Open-Meteo + OSRM + Sim GPS</div>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col min-w-0 overflow-hidden">
        {/* Frosted Top Command Header */}
        <header className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.08] bg-[#0B1221]/75 backdrop-blur-xl px-4 lg:px-6 py-3 shrink-0">
          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.04] px-2.5 py-1 text-xs">
              <Activity className="h-3.5 w-3.5 text-cyan-400" />
              <span className="text-slate-400">Sector:</span>
              <span className="font-medium text-slate-200">Chennai Coastal</span>
            </div>
            <Badge tone={kpis.active_emergencies > 0 ? "red" : "green"}>
              {kpis.active_emergencies} Active Emergencies
            </Badge>
            <Badge tone="cyan">{kpis.active_deliveries} Active Deliveries</Badge>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Scenario Selector */}
            <div className="relative">
              <select
                value={scenario}
                onChange={(e) => setScenario(e.target.value as "flood" | "cyclone")}
                className="h-9 appearance-none rounded-lg border border-white/15 bg-slate-900/90 pl-3 pr-8 text-xs font-medium text-slate-200 focus:outline-none focus:border-cyan-400"
              >
                <option value="flood">Scenario: Urban Flash Flood</option>
                <option value="cyclone">Scenario: Coastal Cyclone</option>
              </select>
              <ChevronDown className="pointer-events-none absolute right-2.5 top-2.5 h-4 w-4 text-slate-400" />
            </div>

            {/* Sim Speed */}
            <div className="hidden lg:flex items-center rounded-lg border border-white/10 bg-slate-900/80 p-0.5 text-xs">
              {[1, 2, 5].map((spd) => (
                <button
                  key={spd}
                  onClick={() => handleSpeedChange(spd)}
                  className={cn(
                    "px-2.5 py-1 rounded-md font-mono transition-colors",
                    simSpeed === spd ? "bg-cyan-500/25 text-cyan-300" : "text-slate-400 hover:text-slate-200"
                  )}
                >
                  {spd}x
                </button>
              ))}
            </div>

            {/* Auto-approve toggle */}
            <label className="hidden xl:flex items-center gap-1.5 rounded-lg border border-white/10 bg-slate-900/80 px-2.5 py-1.5 text-xs text-slate-300 cursor-pointer">
              <input
                type="checkbox"
                checked={autoApproveDemo}
                onChange={(e) => setAutoApproveDemo(e.target.checked)}
                className="accent-cyan-500"
              />
              Auto-Approve
            </label>

            {/* Glossy Shimmer Simulate Emergency CTA */}
            <Button variant="danger" className="animate-shimmer" onClick={handleSimulate} disabled={simBusy}>
              <Zap className="h-4 w-4" />
              {simBusy ? "Triggering..." : "Simulate Emergency"}
            </Button>

            <Button variant="outline" size="md" onClick={handleReset} disabled={simBusy} title="Reset Demo Data">
              <RotateCcw className="h-4 w-4" />
              <span className="hidden sm:inline">Reset</span>
            </Button>

            {/* Notification Bell */}
            <div className="relative">
              <Button variant="secondary" size="md" onClick={() => setNotifOpen((v) => !v)}>
                <AlertTriangle className="h-4 w-4 text-amber-400" />
                <span className="font-mono text-xs">{kpis.unread_alerts}</span>
              </Button>
              {notifOpen && (
                <div className="glass-panel absolute right-0 mt-2 w-96 rounded-2xl z-[1200] overflow-hidden">
                  <div className="flex items-center justify-between px-4 py-3 border-b border-white/10">
                    <span className="text-sm font-semibold">Command Alerts</span>
                    <button onClick={() => setNotifOpen(false)} className="text-slate-400 hover:text-white">
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                  <div className="max-h-80 overflow-y-auto divide-y divide-white/[0.06]">
                    {alerts.length === 0 ? (
                      <div className="p-4 text-xs text-slate-400">No active alerts.</div>
                    ) : (
                      alerts.map((a) => (
                        <div key={a.id} className="p-3.5 text-xs space-y-1">
                          <div className="flex items-center justify-between gap-2">
                            <Badge tone={a.severity === "CRITICAL" ? "red" : a.severity === "WARNING" ? "orange" : "green"}>
                              {a.severity}
                            </Badge>
                            <span className="text-slate-500 font-mono">{formatTimeAgo(a.created_at)}</span>
                          </div>
                          <div className="font-semibold text-slate-100">{a.title}</div>
                          <div className="text-slate-400">{a.message}</div>
                          {!a.is_acknowledged && (
                            <button
                              onClick={() => handleAck(a.id)}
                              className="text-cyan-400 hover:underline pt-1 font-medium"
                            >
                              Acknowledge
                            </button>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Page Viewport */}
        <main className="flex-1 overflow-y-auto p-4 lg:p-6">
          <Outlet />
        </main>
      </div>

      {/* Live Glassmorphic Floating Toasts */}
      <div className="fixed bottom-4 right-4 z-[1500] flex flex-col gap-2.5 w-80 pointer-events-none">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={cn(
              "glass-panel pointer-events-auto rounded-xl p-3.5 transition-all",
              t.severity === "CRITICAL"
                ? "border-red-500/50 shadow-[0_0_24px_rgba(239,68,68,0.22)]"
                : t.severity === "WARNING"
                ? "border-amber-500/50"
                : "border-cyan-500/40"
            )}
          >
            <div className="flex items-start justify-between gap-2">
              <div className="text-xs font-semibold text-white">{t.title}</div>
              <button onClick={() => dismissToast(t.id)} className="text-slate-400 hover:text-white">
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
            <div className="mt-1 text-xs text-slate-300 line-clamp-2">{t.message}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
