import { useEffect, useState } from "react";
import { Bot, Cpu, Play, Sparkles, Terminal } from "lucide-react";
import { api } from "@/lib/api";
import { cn, formatTimeAgo } from "@/lib/utils";
import { useCommandStore } from "@/store/useCommandStore";
import { Badge, Button, Card, CardContent, CardHeader } from "@/components/ui/primitives";

const GRAPH_NODES = [
  { key: "master_coordinator", short: "Master Init", x: 60, y: 120, color: "#22D3EE" },
  { key: "weather_agent", short: "Weather Intel", x: 230, y: 45, color: "#F59E0B" },
  { key: "inventory_agent", short: "Inventory", x: 400, y: 120, color: "#3B82F6" },
  { key: "fleet_agent", short: "Fleet Mgmt", x: 570, y: 45, color: "#10B981" },
  { key: "route_agent", short: "Route Opt", x: 740, y: 120, color: "#06B6D4" },
  { key: "order_agent", short: "Order Agent", x: 910, y: 45, color: "#A855F7" },
];

export function AgentCenterPage() {
  const agents = useCommandStore((s) => s.agents);
  const agentLogs = useCommandStore((s) => s.agentLogs);
  const mapState = useCommandStore((s) => s.mapState);
  const refreshAll = useCommandStore((s) => s.refreshAll);
  const pushToast = useCommandStore((s) => s.pushToast);

  const [agentFilter, setAgentFilter] = useState("ALL");
  const [activeTab, setActiveTab] = useState<"comms" | "logs">("comms");
  const [running, setRunning] = useState(false);
  const [pulseIdx, setPulseIdx] = useState<number>(0);

  useEffect(() => {
    const procIdx = GRAPH_NODES.findIndex(
      (n) => agents.find((a) => a.agent_key === n.key)?.status === "PROCESSING"
    );
    if (procIdx >= 0) {
      setPulseIdx(procIdx);
      return;
    }
    const timer = setInterval(() => {
      setPulseIdx((i) => (i + 1) % GRAPH_NODES.length);
    }, 1800);
    return () => clearInterval(timer);
  }, [agents]);

  const activeEmergencies = mapState.emergencies.filter((e) => e.status === "ACTIVE");
  const targetEmergencyId = activeEmergencies[0]?.id || mapState.emergencies[0]?.id;

  const handleManualRun = async () => {
    if (!targetEmergencyId) return;
    setRunning(true);
    try {
      await api.runAgents(targetEmergencyId, false);
      await refreshAll();
      pushToast({
        title: "LangGraph Coordination Complete",
        message: "All 6 agents completed execution and generated an auditable relief plan.",
        severity: "INFO",
      });
    } catch (err) {
      pushToast({
        title: "Agent Run Error",
        message: err instanceof Error ? err.message : "Failed to run workflow",
        severity: "WARNING",
      });
    } finally {
      setRunning(false);
    }
  };

  const filteredLogs =
    agentFilter === "ALL" ? agentLogs : agentLogs.filter((l) => l.agent_key === agentFilter);

  const statusTone = (status: string) => {
    if (status === "PROCESSING") return "cyan";
    if (status === "ACTIVE") return "green";
    if (status === "ERROR") return "red";
    return "neutral";
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-lg font-bold text-white">AI Agent Command Center</h1>
          <p className="text-xs text-slate-300">
            Interactive LangGraph automation graph • Gemini API reasoning + deterministic geospatial &amp; inventory tools
          </p>
        </div>
        <Button onClick={handleManualRun} disabled={running || !targetEmergencyId} className="animate-shimmer">
          <Play className="h-4 w-4" aria-hidden="true" />
          {running ? "Executing 6-Agent Graph..." : "Run Coordination Cycle"}
        </Button>
      </div>

      {/* Interactive Glossy Node-Edge Automation Canvas */}
      <Card>
        <CardHeader>
          <div className="flex items-center gap-2">
            <Cpu className="h-4 w-4 text-cyan-400" aria-hidden="true" />
            <h2 className="text-sm font-semibold text-white">Live LangGraph Automation Canvas</h2>
          </div>
          <Badge tone="cyan">
            <Sparkles className="h-3 w-3" aria-hidden="true" /> Shared ReliefGraphState
          </Badge>
        </CardHeader>
        <CardContent
          role="region"
          aria-label="6-Agent LangGraph execution topology"
          className="bg-[#060A14]/90 bg-tech-grid p-4 overflow-x-auto"
        >
          <div className="min-w-[880px] relative h-[215px]">
            <svg viewBox="0 0 1040 200" className="absolute inset-0 w-full h-full pointer-events-none" aria-hidden="true">
              <defs>
                <filter id="nodeEdgeGlow" x="-20%" y="-20%" width="140%" height="140%">
                  <feGaussianBlur stdDeviation="3" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
              </defs>
              {GRAPH_NODES.slice(0, -1).map((node, i) => {
                const next = GRAPH_NODES[i + 1];
                const x1 = node.x + 85;
                const y1 = node.y + 28;
                const x2 = next.x + 5;
                const y2 = next.y + 28;
                const cx = (x1 + x2) / 2;
                const pathD = `M ${x1} ${y1} C ${cx} ${y1}, ${cx} ${y2}, ${x2} ${y2}`;
                const isLit = i === pulseIdx || i === (pulseIdx - 1 + GRAPH_NODES.length) % GRAPH_NODES.length;
                return (
                  <g key={node.key}>
                    <path
                      d={pathD}
                      fill="none"
                      stroke={isLit ? "#22D3EE" : "rgba(148,163,184,0.22)"}
                      strokeWidth={isLit ? 2.5 : 1.5}
                      filter={isLit ? "url(#nodeEdgeGlow)" : undefined}
                      className={isLit ? "animate-flow-dash" : undefined}
                    />
                    {isLit && (
                      <circle r="4" fill="#22D3EE">
                        <animateMotion dur="1.4s" repeatCount="indefinite" path={pathD} />
                      </circle>
                    )}
                  </g>
                );
              })}
            </svg>

            {GRAPH_NODES.map((node, idx) => {
              const live = agents.find((a) => a.agent_key === node.key);
              const isProc = live?.status === "PROCESSING";
              const isHighlighted = isProc || idx === pulseIdx;
              return (
                <div
                  key={node.key}
                  style={{ left: `${(node.x / 1040) * 100}%`, top: `${node.y}px` }}
                  className={cn(
                    "absolute w-[155px] rounded-xl p-3 transition-all duration-300 backdrop-blur-xl",
                    isHighlighted
                      ? "glass-panel border-cyan-400/60 animate-node-active scale-[1.03]"
                      : "glass-card border-white/10 opacity-95"
                  )}
                >
                  <div className="flex items-center justify-between gap-1.5">
                    <span className="text-xs font-semibold text-white truncate">{node.short}</span>
                    <span
                      aria-hidden="true"
                      className={cn(
                        "h-2.5 w-2.5 rounded-full shrink-0",
                        isProc
                          ? "bg-cyan-400 animate-ping"
                          : isHighlighted
                          ? "bg-cyan-400 shadow-[0_0_8px_#22D3EE]"
                          : live?.status === "ACTIVE"
                          ? "bg-emerald-400"
                          : "bg-slate-500"
                      )}
                    />
                  </div>
                  <div className="mt-1.5 flex items-center justify-between text-[10px] font-mono">
                    <span className={isHighlighted ? "text-cyan-200" : "text-slate-300"}>
                      {live?.status || "IDLE"}
                    </span>
                    <span className="text-slate-400">#{live?.tasks_completed ?? 0}</span>
                  </div>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* 6 Specialized Agent Cards */}
      <section aria-label="Agent roster cards" className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        {agents.map((ag) => (
          <Card
            key={ag.id}
            className={cn(
              "p-4 flex flex-col justify-between transition-all",
              ag.status === "PROCESSING" && "border-cyan-400/70 animate-node-active"
            )}
          >
            <div className="space-y-2.5">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-cyan-500/15 border border-cyan-400/25">
                    <Bot className="h-4 w-4 text-cyan-300" aria-hidden="true" />
                  </div>
                  <h2 className="text-sm font-semibold text-white">{ag.display_name}</h2>
                </div>
                <Badge tone={statusTone(ag.status)}>{ag.status}</Badge>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">{ag.role_description}</p>
            </div>
            <div className="mt-4 pt-3 border-t border-white/[0.08] space-y-1.5 text-xs">
              <div className="text-slate-200 truncate">
                <span className="text-slate-400">Task:</span> {ag.current_task}
              </div>
              <div className="flex items-center justify-between font-mono text-[11px] text-slate-400">
                <span>Tasks Completed: {ag.tasks_completed}</span>
                <span>{formatTimeAgo(ag.last_active_at)}</span>
              </div>
            </div>
          </Card>
        ))}
      </section>

      {/* Inter-Agent Communication & Execution Logs */}
      <Card>
        <CardHeader className="flex-wrap gap-3">
          <div className="flex items-center gap-2">
            <Terminal className="h-4 w-4 text-cyan-400" aria-hidden="true" />
            <div role="tablist" aria-label="Agent log views" className="flex rounded-xl border border-white/15 bg-[#060A14] p-0.5 text-xs">
              <button
                type="button"
                role="tab"
                aria-selected={activeTab === "comms"}
                onClick={() => setActiveTab("comms")}
                className={cn(
                  "px-3 py-1.5 rounded-lg font-medium transition-colors",
                  activeTab === "comms" ? "bg-cyan-500/25 text-cyan-200" : "text-slate-300 hover:text-white"
                )}
              >
                Agent-to-Agent Communication
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={activeTab === "logs"}
                onClick={() => setActiveTab("logs")}
                className={cn(
                  "px-3 py-1.5 rounded-lg font-medium transition-colors",
                  activeTab === "logs" ? "bg-cyan-500/25 text-cyan-200" : "text-slate-300 hover:text-white"
                )}
              >
                Execution &amp; Tool Logs
              </button>
            </div>
          </div>

          <div>
            <label htmlFor="agent-log-filter" className="sr-only">
              Filter logs by agent
            </label>
            <select
              id="agent-log-filter"
              aria-label="Filter logs by agent"
              value={agentFilter}
              onChange={(e) => setAgentFilter(e.target.value)}
              className="h-8 rounded-lg border border-white/20 bg-slate-900/95 px-3 text-xs text-slate-100"
            >
              <option value="ALL">All Agents</option>
              {agents.map((a) => (
                <option key={a.agent_key} value={a.agent_key}>
                  {a.display_name}
                </option>
              ))}
            </select>
          </div>
        </CardHeader>

        <CardContent role="tabpanel" className="max-h-[420px] overflow-y-auto divide-y divide-white/[0.06] p-0">
          {filteredLogs.length === 0 ? (
            <div className="p-6 text-xs text-slate-300">
              No execution logs yet. Click &quot;Simulate Emergency&quot; to watch agents collaborate.
            </div>
          ) : (
            filteredLogs.map((log) => (
              <div key={log.id} className="p-4 text-xs space-y-2 hover:bg-white/[0.02] transition-colors">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Badge tone={log.message_type === "APPROVAL_REQUEST" ? "orange" : "cyan"}>
                      {log.message_type}
                    </Badge>
                    <span className="font-semibold text-white">{log.agent_name}</span>
                    {log.target_agent && (
                      <span className="font-mono text-cyan-300">→ {log.target_agent}</span>
                    )}
                  </div>
                  <div className="flex items-center gap-3 font-mono text-[11px] text-slate-400">
                    <span>{log.duration_ms} ms</span>
                    <span>{formatTimeAgo(log.created_at)}</span>
                  </div>
                </div>
                <p className="text-slate-200">{log.summary}</p>
                {activeTab === "logs" && Object.keys(log.payload || {}).length > 0 && (
                  <pre className="rounded-xl bg-[#060A14] border border-white/10 p-3 font-mono text-[11px] text-slate-300 overflow-x-auto">
                    {JSON.stringify(log.payload, null, 2)}
                  </pre>
                )}
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
