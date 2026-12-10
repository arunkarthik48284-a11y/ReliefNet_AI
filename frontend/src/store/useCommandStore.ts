import { create } from "zustand";
import { api } from "@/lib/api";
import type {
  AIAgent,
  AgentLog,
  AlertItem,
  DashboardKPIs,
  MapState,
  ReliefOrder,
} from "@/types";

export interface ToastNotice {
  id: string;
  title: string;
  message: string;
  severity: "INFO" | "WARNING" | "CRITICAL" | string;
}

interface CommandStore {
  kpis: DashboardKPIs;
  alerts: AlertItem[];
  mapState: MapState;
  agents: AIAgent[];
  agentLogs: AgentLog[];
  orders: ReliefOrder[];
  simSpeed: number;
  autoApproveDemo: boolean;
  wsConnected: boolean;
  simulating: boolean;
  toasts: ToastNotice[];

  setWsConnected: (connected: boolean) => void;
  setSimSpeed: (speed: number) => void;
  setAutoApproveDemo: (val: boolean) => void;
  dismissToast: (id: string) => void;
  pushToast: (toast: Omit<ToastNotice, "id">) => void;

  refreshAll: () => Promise<void>;
  refreshOrders: () => Promise<void>;
  refreshMap: () => Promise<void>;
  handleWsEvent: (event: { type: string; data: Record<string, unknown> }) => void;
}

const emptyKpis: DashboardKPIs = {
  active_emergencies: 0,
  affected_zones: 0,
  active_deliveries: 0,
  delivered_orders: 0,
  available_vehicles: 0,
  total_vehicles: 0,
  total_available_units: 0,
  low_stock_items: 0,
  unread_alerts: 0,
  pending_approvals: 0,
  active_agents: 0,
};

const emptyMap: MapState = {
  emergencies: [],
  suppliers: [],
  shelters: [],
  vehicles: [],
  routes: [],
};

export const useCommandStore = create<CommandStore>((set, get) => ({
  kpis: emptyKpis,
  alerts: [],
  mapState: emptyMap,
  agents: [],
  agentLogs: [],
  orders: [],
  simSpeed: 2,
  autoApproveDemo: false,
  wsConnected: false,
  simulating: false,
  toasts: [],

  setWsConnected: (connected) => set({ wsConnected: connected }),
  setSimSpeed: (speed) => set({ simSpeed: speed }),
  setAutoApproveDemo: (val) => set({ autoApproveDemo: val }),
  dismissToast: (id) => set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
  pushToast: (toast) => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
    set((s) => ({ toasts: [{ ...toast, id }, ...s.toasts].slice(0, 4) }));
    setTimeout(() => {
      get().dismissToast(id);
    }, 5500);
  },

  refreshAll: async () => {
    try {
      const [summary, mapState, agents, agentLogs, orders] = await Promise.all([
        api.getDashboardSummary(),
        api.getMapState(),
        api.getAgents(),
        api.getAgentLogs(),
        api.getOrders(),
      ]);
      set({
        kpis: summary.kpis,
        alerts: summary.alerts,
        mapState,
        agents,
        agentLogs,
        orders,
      });
    } catch {
      // Keep current state on transient poll error
    }
  },

  refreshOrders: async () => {
    const [summary, orders] = await Promise.all([api.getDashboardSummary(), api.getOrders()]);
    set({ kpis: summary.kpis, alerts: summary.alerts, orders });
  },

  refreshMap: async () => {
    const mapState = await api.getMapState();
    set({ mapState });
  },

  handleWsEvent: (event) => {
    const { type, data } = event;

    if (type === "vehicle.telemetry") {
      set((s) => ({
        mapState: {
          ...s.mapState,
          vehicles: s.mapState.vehicles.map((v) =>
            v.id === data.vehicle_id
              ? {
                  ...v,
                  current_lat: (data.lat as number) ?? v.current_lat,
                  current_lng: (data.lng as number) ?? v.current_lng,
                  heading: (data.heading as number) ?? v.heading,
                  speed_kmh: (data.speed_kmh as number) ?? v.speed_kmh,
                  progress_pct: (data.progress_pct as number) ?? v.progress_pct,
                  eta_minutes: (data.eta_minutes as number) ?? v.eta_minutes,
                  status: (data.status as string) ?? v.status,
                }
              : v
          ),
        },
      }));
      return;
    }

    if (type === "agent.status") {
      set((s) => ({
        agents: s.agents.map((a) =>
          a.agent_key === data.agent_key
            ? {
                ...a,
                status: data.status as string,
                current_task: data.current_task as string,
                tasks_completed: (data.tasks_completed as number) ?? a.tasks_completed,
                last_active_at: (data.last_active_at as string) ?? a.last_active_at,
              }
            : a
        ),
      }));
      return;
    }

    if (type === "agent.log") {
      const log = data as unknown as AgentLog;
      set((s) => ({
        agentLogs: [log, ...s.agentLogs.filter((l) => l.id !== log.id)].slice(0, 100),
      }));
      return;
    }

    if (type === "alert.created") {
      const alert = data as unknown as AlertItem;
      set((s) => ({
        alerts: [alert, ...s.alerts.filter((a) => a.id !== alert.id)].slice(0, 20),
        kpis: { ...s.kpis, unread_alerts: s.kpis.unread_alerts + 1 },
      }));
      get().pushToast({
        title: alert.title,
        message: alert.message,
        severity: alert.severity,
      });
      return;
    }

    if (type === "order.updated" || type === "hazard.updated" || type === "simulation.reset" || type === "inventory.updated") {
      void get().refreshAll();
    }
  },
}));
