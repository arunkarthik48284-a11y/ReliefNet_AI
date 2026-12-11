import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Activity,
  ArrowRight,
  Bot,
  CheckCircle2,
  CloudRain,
  Cpu,
  MapPin,
  PackageCheck,
  Play,
  Route as RouteIcon,
  ShieldAlert,
  Sparkles,
  Truck,
  Zap,
} from "lucide-react";
import { Badge, Button, Card } from "@/components/ui/primitives";

const AGENT_SHOWCASE = [
  {
    key: "master",
    step: "01",
    name: "Master Coordinator",
    role: "LangGraph State Supervisor",
    latency: "42 ms",
    desc: "Decomposes incoming disasters, orchestrates all 5 specialist agents, validates cross-agent consistency, and enforces human approval gates.",
    sample: "Validated Plan ORD-2026-101 (Confidence 95%). Bypassing Guindy Flood Zone via +4.8 km northern corridor.",
  },
  {
    key: "weather",
    step: "02",
    name: "Weather Intelligence",
    role: "Open-Meteo + Hazard Telemetry",
    latency: "310 ms",
    desc: "Monitors live precipitation and wind gusts, scores corridor risk (0-100), and delineates inundated flood polygons.",
    sample: "Detected 138.2 mm/h rainfall spike at Guindy-Velachery; flagged arterial road segment impassable.",
  },
  {
    key: "inventory",
    step: "03",
    name: "Inventory Agent",
    role: "Safe-Zone Supply Matching",
    latency: "95 ms",
    desc: "Excludes flooded warehouses, scans regional depot stock (on_hand - reserved), and executes multi-depot split fulfillment.",
    sample: "Matched Central Metro Depot & Ambattur Hub for 400 Water Cases, 250 Food Packs, 100 Medical Kits.",
  },
  {
    key: "fleet",
    step: "04",
    name: "Fleet Management",
    role: "Payload & Cold-Chain Assignment",
    latency: "78 ms",
    desc: "Selects nearest AVAILABLE trucks or refrigerated medical vans matching cargo weight and proximity to origin hubs.",
    sample: "Assigned TRK-104 (6,000 kg cap, Driver: Rajesh Kumar) located 1.4 km from Central Metro Depot.",
  },
  {
    key: "route",
    step: "05",
    name: "Route Optimization",
    role: "OSRM + Shapely Hazard Detours",
    latency: "420 ms",
    desc: "Queries OSRM driving geometries and checks Shapely polygon intersections to synthesize safe bypass routes around floods.",
    sample: "Direct NH-48 route intersected Flood Polygon. Computed safe OSRM bypass (16.4 km, ETA 21 min).",
  },
  {
    key: "order",
    step: "06",
    name: "Emergency Order Agent",
    role: "Atomic Stock Lock & Dispatch",
    latency: "110 ms",
    desc: "Generates structured multi-leg relief orders, locks inventory reservations atomically, and initiates live GPS delivery tracking.",
    sample: "Reserved 900 units across 4 categories; initiated live telemetry tracking for ORD-2026-101.",
  },
];

export function LandingPage() {
  const [selectedIdx, setSelectedIdx] = useState(0);
  const [autoCycle, setAutoCycle] = useState(true);

  useEffect(() => {
    if (!autoCycle) return;
    const timer = setInterval(() => {
      setSelectedIdx((i) => (i + 1) % AGENT_SHOWCASE.length);
    }, 2600);
    return () => clearInterval(timer);
  }, [autoCycle]);

  const selectedAgent = AGENT_SHOWCASE[selectedIdx];

  return (
    <div className="min-h-screen bg-[#060A14] text-slate-100 relative overflow-x-hidden">
      <a
        href="#landing-main"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-[2000] focus:rounded-lg focus:bg-cyan-400 focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-slate-950"
      >
        Skip to main content
      </a>

      {/* Subtle Ambient Light Orbs */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden" aria-hidden="true">
        <div className="absolute -top-40 left-1/4 h-96 w-96 rounded-full bg-cyan-500/10 blur-[120px]" />
        <div className="absolute top-1/3 -right-32 h-96 w-96 rounded-full bg-blue-600/10 blur-[130px]" />
      </div>

      {/* Glossy Top Navbar */}
      <header className="sticky top-0 z-50 border-b border-white/[0.08] bg-[#060A14]/80 backdrop-blur-xl">
        <nav aria-label="Landing navigation" className="mx-auto flex max-w-7xl items-center justify-between px-6 py-3.5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-cyan-400/25 to-blue-500/15 border border-cyan-400/35 text-cyan-300 shadow-[0_0_20px_rgba(6,182,212,0.25)]">
              <ShieldAlert className="h-5 w-5" aria-hidden="true" />
            </div>
            <span className="text-lg font-bold tracking-tight text-white">ReliefNet AI</span>
            <Badge tone="cyan" className="hidden sm:inline-flex">
              <Sparkles className="h-3 w-3" aria-hidden="true" /> Autonomous Ops v1.0
            </Badge>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/map">
              <Button variant="ghost">Live Map</Button>
            </Link>
            <Link to="/agents">
              <Button variant="outline" className="hidden sm:inline-flex">
                Agent Graph
              </Button>
            </Link>
            <Link to="/dashboard">
              <Button variant="primary" className="animate-shimmer">
                Launch Command Center <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Button>
            </Link>
          </div>
        </nav>
      </header>

      <main id="landing-main" tabIndex={-1} className="focus:outline-none">
        {/* Hero Section */}
        <section aria-labelledby="hero-heading" className="relative mx-auto max-w-7xl px-6 py-14 lg:py-20 grid lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-6 space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-cyan-400/30 bg-cyan-500/10 px-3.5 py-1 text-xs font-medium text-cyan-200 shadow-[0_0_20px_rgba(6,182,212,0.15)] backdrop-blur-md">
              <span className="h-2 w-2 rounded-full bg-cyan-400 animate-ping" aria-hidden="true" />
              Autonomous Multi-Agent Disaster Logistics
            </div>

            <h1 id="hero-heading" className="text-4xl lg:text-5xl font-bold tracking-tight leading-[1.12] text-white">
              Coordinate Life-Saving Relief Supplies at Machine Speed.
            </h1>

            <p className="text-base lg:text-lg text-slate-300 leading-relaxed">
              ReliefNet AI connects real-time weather risk telemetry, regional warehouse inventory, live fleet GPS,
              and hazard-avoiding OSRM routing inside an autonomous network of 6 specialized LangGraph agents.
            </p>

            <div className="flex flex-wrap items-center gap-3 pt-2">
              <Link to="/dashboard">
                <Button size="lg" variant="primary" className="animate-shimmer">
                  <Zap className="h-4 w-4" aria-hidden="true" /> Launch Command Dashboard
                </Button>
              </Link>
              <Link to="/agents">
                <Button size="lg" variant="outline">
                  <Bot className="h-4 w-4 text-cyan-300" aria-hidden="true" /> Inspect Live Agent Graph
                </Button>
              </Link>
            </div>

            <div className="grid grid-cols-3 gap-4 pt-6 border-t border-white/[0.08]">
              <div className="glass-card rounded-xl p-3.5">
                <div className="text-xl font-bold font-mono text-cyan-300">6 Agents</div>
                <div className="text-xs text-slate-300 mt-0.5">LangGraph Pipeline</div>
              </div>
              <div className="glass-card rounded-xl p-3.5">
                <div className="text-xl font-bold font-mono text-emerald-300">&lt; 5s</div>
                <div className="text-xs text-slate-300 mt-0.5">OSRM Bypass Solve</div>
              </div>
              <div className="glass-card rounded-xl p-3.5">
                <div className="text-xl font-bold font-mono text-amber-300">100%</div>
                <div className="text-xs text-slate-300 mt-0.5">Auditable Decisions</div>
              </div>
            </div>
          </div>

          {/* Glossy Animated Automation Hero Preview */}
          <div className="lg:col-span-6">
            <div className="glass-panel rounded-2xl overflow-hidden shadow-[0_24px_60px_-15px_rgba(6,182,212,0.22)]">
              <div className="flex items-center justify-between px-4 py-3 border-b border-white/[0.08] bg-white/[0.02] text-xs">
                <div className="flex items-center gap-2 font-mono text-cyan-200">
                  <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" aria-hidden="true" />
                  LIVE AUTOMATION TWIN • CHENNAI SECTOR
                </div>
                <Badge tone="red">
                  <Activity className="h-3 w-3" aria-hidden="true" /> FLOOD BYPASS ACTIVE
                </Badge>
              </div>

              <div className="relative h-[340px] bg-[#070B14] bg-tech-grid p-4 overflow-hidden">
                <div className="absolute top-3 left-3 z-10 flex items-center gap-2 rounded-xl border border-white/15 bg-[#0B1221]/90 backdrop-blur-md px-3 py-1.5 text-[11px] font-mono shadow-lg">
                  <span className="h-2 w-2 rounded-full bg-cyan-400 animate-ping" aria-hidden="true" />
                  <span className="text-slate-300">Active Node:</span>
                  <span className="text-cyan-200 font-semibold">{selectedAgent.name}</span>
                </div>

                <div className="absolute top-3 right-3 z-10 rounded-xl border border-emerald-400/30 bg-emerald-500/15 backdrop-blur-md px-3 py-1.5 text-[11px] font-mono text-emerald-200">
                  CONFIDENCE 95% • SAFE
                </div>

                <svg
                  viewBox="0 0 520 280"
                  className="w-full h-full"
                  role="img"
                  aria-label="Animated logistics map showing a safe cyan delivery route curving around a flooded red hazard zone from Central Depot to Velachery Camp"
                >
                  <defs>
                    <filter id="cyanGlow" x="-30%" y="-30%" width="160%" height="160%">
                      <feGaussianBlur stdDeviation="3.5" result="blur" />
                      <feMerge>
                        <feMergeNode in="blur" />
                        <feMergeNode in="SourceGraphic" />
                      </feMerge>
                    </filter>
                    <path id="safeBypassPath" d="M 82 88 Q 245 14, 372 78 T 432 206" />
                  </defs>

                  <circle cx="255" cy="145" r="34" fill="none" stroke="#EF4444" strokeOpacity="0.25" strokeWidth="1.5">
                    <animate attributeName="r" values="28;62;28" dur="3.4s" repeatCount="indefinite" />
                    <animate attributeName="stroke-opacity" values="0.45;0.04;0.45" dur="3.4s" repeatCount="indefinite" />
                  </circle>

                  <polygon
                    points="206,96 296,86 326,150 274,204 192,178"
                    fill="rgba(239,68,68,0.20)"
                    stroke="#EF4444"
                    strokeWidth="2"
                    strokeDasharray="5 4"
                  />
                  <text x="216" y="148" fill="#FECACA" fontSize="10" fontFamily="JetBrains Mono" fontWeight="600">
                    FLOOD ZONE (RISK 91)
                  </text>

                  <line
                    x1="82"
                    y1="88"
                    x2="432"
                    y2="206"
                    stroke="#EF4444"
                    strokeWidth="2"
                    strokeDasharray="6 6"
                    opacity="0.55"
                  />

                  <use href="#safeBypassPath" fill="none" stroke="#06B6D4" strokeWidth="5" strokeOpacity="0.18" filter="url(#cyanGlow)" />
                  <use href="#safeBypassPath" fill="none" stroke="#22D3EE" strokeWidth="2.8" className="animate-flow-dash" />

                  <g transform="translate(82, 88)">
                    <circle r="11" fill="#090E1A" stroke="#22D3EE" strokeWidth="2.5" />
                    <text x="-3" y="4" fill="#22D3EE" fontSize="10" fontFamily="JetBrains Mono" fontWeight="700">S</text>
                    <text x="-36" y="25" fill="#A5F3FC" fontSize="9.5" fontFamily="JetBrains Mono">CENTRAL DEPOT</text>
                  </g>

                  <g transform="translate(432, 206)">
                    <circle r="11" fill="#090E1A" stroke="#F59E0B" strokeWidth="2.5" />
                    <text x="-3.5" y="4" fill="#F59E0B" fontSize="10" fontFamily="JetBrains Mono" fontWeight="700">H</text>
                    <text x="-52" y="25" fill="#FDE68A" fontSize="9.5" fontFamily="JetBrains Mono">VELACHERY CAMP</text>
                  </g>

                  <g>
                    <circle r="11" fill="rgba(16,185,129,0.28)">
                      <animate attributeName="r" values="9;16;9" dur="1.8s" repeatCount="indefinite" />
                    </circle>
                    <circle r="7" fill="#10B981" stroke="#ECFDF5" strokeWidth="2" />
                    <animateMotion dur="5.5s" repeatCount="indefinite" rotate="auto">
                      <mpath href="#safeBypassPath" />
                    </animateMotion>
                  </g>
                </svg>

                <div className="absolute bottom-3 left-3 right-3 rounded-xl border border-white/15 bg-[#0B1221]/92 backdrop-blur-xl px-3.5 py-2.5 flex items-center justify-between gap-3 text-xs shadow-lg">
                  <div className="flex items-center gap-2 truncate">
                    <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" aria-hidden="true" />
                    <span className="text-slate-100 truncate">{selectedAgent.sample}</span>
                  </div>
                  <span className="font-mono text-[11px] text-cyan-200 shrink-0">{selectedAgent.latency}</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Connected Automation Pipeline Strip */}
        <section aria-labelledby="pipeline-heading" className="border-y border-white/[0.08] bg-white/[0.02] backdrop-blur-sm py-14">
          <div className="mx-auto max-w-7xl px-6">
            <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
              <div>
                <h2 id="pipeline-heading" className="text-2xl font-bold text-white">End-to-End Autonomous Execution</h2>
                <p className="text-sm text-slate-300 mt-1">
                  Every disaster trigger flows automatically across four synchronized operational stages.
                </p>
              </div>
              <Badge tone="cyan">Real-Time WebSocket + LangGraph</Badge>
            </div>

            <div className="grid md:grid-cols-4 gap-5 relative">
              {[
                {
                  step: "01",
                  icon: CloudRain,
                  glow: "text-red-300 border-red-400/35 bg-red-500/15",
                  title: "Detect Weather & Hazards",
                  desc: "Open-Meteo feeds and disaster triggers map flooded polygons and impassable road corridors.",
                },
                {
                  step: "02",
                  icon: PackageCheck,
                  glow: "text-cyan-300 border-cyan-400/35 bg-cyan-500/15",
                  title: "Match Safe Stock & Fleet",
                  desc: "Inventory and Fleet agents locate safe depots outside hazard buffers and assign capacity-matched trucks.",
                },
                {
                  step: "03",
                  icon: RouteIcon,
                  glow: "text-blue-300 border-blue-400/35 bg-blue-500/15",
                  title: "Compute Safe Bypass Routes",
                  desc: "OSRM + Shapely intersection checks dynamically detour around flooded polygons before dispatch.",
                },
                {
                  step: "04",
                  icon: Truck,
                  glow: "text-emerald-300 border-emerald-400/35 bg-emerald-500/15",
                  title: "Approve & Track Live",
                  desc: "Commanders approve critical plans in one click and monitor live GPS delivery until confirmation.",
                },
              ].map((item) => {
                const Icon = item.icon;
                return (
                  <Card key={item.step} className="p-5 hover:-translate-y-1 transition-all duration-300">
                    <div className="flex items-center justify-between mb-4">
                      <div className={`flex h-11 w-11 items-center justify-center rounded-xl border ${item.glow}`}>
                        <Icon className="h-5 w-5" aria-hidden="true" />
                      </div>
                      <span className="font-mono text-xs text-slate-400">STAGE {item.step}</span>
                    </div>
                    <h3 className="text-sm font-semibold text-white">{item.title}</h3>
                    <p className="mt-2 text-xs text-slate-300 leading-relaxed">{item.desc}</p>
                  </Card>
                );
              })}
            </div>
          </div>
        </section>

        {/* Interactive 6-Agent Automation Explorer */}
        <section aria-labelledby="agents-heading" className="mx-auto max-w-7xl px-6 py-16">
          <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
            <div>
              <h2 id="agents-heading" className="text-2xl font-bold text-white">Interactive 6-Agent Collaboration Network</h2>
              <p className="text-sm text-slate-300 mt-1">
                Watch agents hand off tasks automatically or click any node to inspect its live state.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                aria-pressed={autoCycle}
                onClick={() => setAutoCycle((v) => !v)}
              >
                <Play className="h-3.5 w-3.5 text-cyan-300" aria-hidden="true" />
                {autoCycle ? "Auto-Flow: ON" : "Auto-Flow: PAUSED"}
              </Button>
              <Link to="/agents">
                <Button variant="primary" size="sm">
                  Open Full Agent Studio <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                </Button>
              </Link>
            </div>
          </div>

          <div className="grid lg:grid-cols-12 gap-6">
            <div className="lg:col-span-5 space-y-2.5" role="list" aria-label="Specialized AI agents">
              {AGENT_SHOWCASE.map((ag, idx) => {
                const active = idx === selectedIdx;
                return (
                  <button
                    key={ag.key}
                    type="button"
                    aria-pressed={active}
                    onClick={() => {
                      setAutoCycle(false);
                      setSelectedIdx(idx);
                    }}
                    className={`w-full text-left rounded-xl border p-3.5 transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-400 ${
                      active
                        ? "glass-panel border-cyan-400/50 shadow-[0_0_24px_rgba(6,182,212,0.18)]"
                        : "border-white/[0.1] bg-white/[0.02] hover:bg-white/[0.05]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2.5">
                        <span
                          aria-hidden="true"
                          className={`h-2 w-2 rounded-full ${
                            active ? "bg-cyan-400 animate-ping" : "bg-slate-500"
                          }`}
                        />
                        <span className="text-sm font-semibold text-white">{ag.name}</span>
                      </div>
                      <span className="text-[11px] font-mono text-cyan-200">{ag.role}</span>
                    </div>
                  </button>
                );
              })}
            </div>

            <Card className="lg:col-span-7 p-6 flex flex-col justify-between">
              <div className="space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <Badge tone="cyan">
                    <Cpu className="h-3 w-3" aria-hidden="true" /> STEP {selectedAgent.step} • {selectedAgent.role}
                  </Badge>
                  <Badge tone="green">LATENCY {selectedAgent.latency}</Badge>
                </div>
                <h3 className="text-2xl font-bold text-white">{selectedAgent.name}</h3>
                <p className="text-sm text-slate-200 leading-relaxed">{selectedAgent.desc}</p>

                <div className="rounded-xl border border-cyan-500/30 bg-[#060A14]/90 p-4 space-y-2 shadow-inner">
                  <div className="flex items-center justify-between text-[11px] font-mono uppercase text-slate-400">
                    <span>Tool-Grounded Output Stream</span>
                    <span className="text-emerald-300">VERIFIED</span>
                  </div>
                  <div className="text-xs font-mono text-cyan-200 leading-relaxed">{selectedAgent.sample}</div>
                </div>
              </div>

              <div className="pt-6 flex items-center justify-between border-t border-white/[0.08] mt-6 text-xs text-slate-300">
                <span className="flex items-center gap-1.5">
                  <MapPin className="h-3.5 w-3.5 text-cyan-300" aria-hidden="true" /> LangGraph StateGraph + PostgreSQL Audit Trail
                </span>
                <Link to="/dashboard" className="text-cyan-200 hover:text-cyan-100 font-semibold flex items-center gap-1">
                  <Zap className="h-3.5 w-3.5" aria-hidden="true" /> Run Flood Simulation
                </Link>
              </div>
            </Card>
          </div>
        </section>
      </main>
    </div>
  );
}
