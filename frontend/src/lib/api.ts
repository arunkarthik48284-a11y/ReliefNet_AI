import type {
  AIAgent,
  AgentLog,
  AlertItem,
  AnalyticsOverview,
  DashboardKPIs,
  MapShelter,
  MapState,
  ReliefOrder,
  Supplier,
  Vehicle,
} from "@/types";

const rawApiUrl = (import.meta.env.VITE_API_URL as string | undefined)?.trim().replace(/\/+$/, "");
const BASE = rawApiUrl ? `${rawApiUrl}/api/v1` : "/api/v1";

export function isProductionBackendMissing(): boolean {
  return !import.meta.env.DEV && !rawApiUrl;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getDashboardSummary: () => request<{ kpis: DashboardKPIs; alerts: AlertItem[] }>("/dashboard/summary"),
  getMapState: () => request<MapState>("/map/state"),
  getEmergencies: () => request<MapState["emergencies"]>("/emergencies"),
  createEmergency: (body: Record<string, unknown>) =>
    request("/emergencies", { method: "POST", body: JSON.stringify(body) }),
  getShelters: () => request<MapShelter[]>("/shelters"),
  getAlerts: () => request<AlertItem[]>("/alerts"),
  acknowledgeAlert: (id: string) => request(`/alerts/${id}/acknowledge`, { method: "POST" }),

  getSuppliers: (params?: { status?: string; q?: string }) => {
    const sp = new URLSearchParams();
    if (params?.status && params.status !== "ALL") sp.set("status", params.status);
    if (params?.q) sp.set("q", params.q);
    const qs = sp.toString();
    return request<Supplier[]>(`/suppliers${qs ? `?${qs}` : ""}`);
  },
  createSupplier: (body: Record<string, unknown>) =>
    request<Supplier>("/suppliers", { method: "POST", body: JSON.stringify(body) }),
  addInventory: (body: Record<string, unknown>) =>
    request("/inventory", { method: "POST", body: JSON.stringify(body) }),
  updateInventory: (id: string, body: { quantity_on_hand?: number; quantity_delta?: number; min_threshold?: number }) =>
    request(`/inventory/${id}`, { method: "PATCH", body: JSON.stringify(body) }),

  getVehicles: (params?: { status?: string; vehicle_type?: string }) => {
    const sp = new URLSearchParams();
    if (params?.status && params.status !== "ALL") sp.set("status", params.status);
    if (params?.vehicle_type && params.vehicle_type !== "ALL") sp.set("vehicle_type", params.vehicle_type);
    const qs = sp.toString();
    return request<Vehicle[]>(`/vehicles${qs ? `?${qs}` : ""}`);
  },
  updateVehicleStatus: (id: string, status: string) =>
    request<Vehicle>(`/vehicles/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }),

  getOrders: (status?: string) =>
    request<ReliefOrder[]>(`/orders${status && status !== "ALL" ? `?status=${status}` : ""}`),
  createReliefRequest: (body: Record<string, unknown>) =>
    request<{ request_id: string; order_id?: string; status: string; ai_rationale?: string }>("/orders/request", {
      method: "POST",
      body: JSON.stringify(body),
    }),
  approveOrder: (id: string, decision: "approved" | "rejected", notes = "") =>
    request(`/orders/${id}/approve`, {
      method: "POST",
      body: JSON.stringify({ decision, approved_by: "Dr. Kavitha Raman", notes }),
    }),
  updateOrderStatus: (id: string, status: string) =>
    request(`/orders/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }),

  getAgents: () => request<AIAgent[]>("/agents"),
  getAgentLogs: (agentKey?: string) =>
    request<AgentLog[]>(`/agents/logs${agentKey && agentKey !== "ALL" ? `?agent_key=${agentKey}` : ""}`),
  runAgents: (emergencyId: string, autoApprove = false) =>
    request("/agents/run", {
      method: "POST",
      body: JSON.stringify({ emergency_id: emergencyId, auto_approve: autoApprove }),
    }),

  triggerSimulation: (scenario: "flood" | "cyclone", speed = 2, autoApprove = false) =>
    request<{ emergency_id: string; request_id: string; title: string; status: string }>("/simulation/trigger", {
      method: "POST",
      body: JSON.stringify({ scenario, speed, auto_approve: autoApprove }),
    }),
  setSimulationSpeed: (speed: number) =>
    request("/simulation/speed", { method: "POST", body: JSON.stringify({ speed }) }),
  resetSimulation: () => request("/simulation/reset", { method: "POST" }),

  getAnalyticsOverview: () => request<AnalyticsOverview>("/analytics/overview"),
};
