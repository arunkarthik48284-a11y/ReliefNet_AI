export interface DashboardKPIs {
  active_emergencies: number;
  affected_zones: number;
  active_deliveries: number;
  delivered_orders: number;
  available_vehicles: number;
  total_vehicles: number;
  total_available_units: number;
  low_stock_items: number;
  unread_alerts: number;
  pending_approvals: number;
  active_agents: number;
}

export interface AlertItem {
  id: string;
  emergency_id?: string | null;
  alert_type: string;
  severity: "INFO" | "WARNING" | "CRITICAL" | string;
  title: string;
  message: string;
  is_acknowledged: boolean;
  created_at: string;
}

export interface AffectedZone {
  id: string;
  name: string;
  zone_type: string;
  risk_score: number;
  polygon_geojson: {
    type: "Polygon";
    coordinates: number[][][];
  };
  weather_snapshot: Record<string, unknown>;
}

export interface MapEmergency {
  id: string;
  title: string;
  disaster_type: string;
  severity: string;
  status: string;
  epicenter_lat: number;
  epicenter_lng: number;
  is_simulated: boolean;
  zones: AffectedZone[];
}

export interface MapSupplier {
  id: string;
  name: string;
  supplier_type: string;
  address: string;
  lat: number;
  lng: number;
  status: string;
  total_available_units: number;
  categories: string[];
}

export interface MapShelter {
  id: string;
  name: string;
  address: string;
  lat: number;
  lng: number;
  capacity_people: number;
  current_occupancy: number;
  status: string;
}

export interface MapVehicle {
  id: string;
  callsign: string;
  vehicle_type: string;
  capacity_kg: number;
  current_lat: number;
  current_lng: number;
  heading: number;
  speed_kmh: number;
  fuel_pct: number;
  status: string;
  driver_name: string;
  progress_pct: number;
  eta_minutes: number;
}

export interface MapRoute {
  id: string;
  delivery_id: string;
  order_id: string;
  vehicle_id: string;
  delivery_status: string;
  polyline_geojson: {
    type: "LineString";
    coordinates: number[][];
  };
  blocked_polyline_geojson?: {
    type: "LineString";
    coordinates: number[][];
  } | null;
  distance_km: number;
  duration_min: number;
  detour_km: number;
  avoided_zone_ids: string[];
}

export interface MapState {
  emergencies: MapEmergency[];
  suppliers: MapSupplier[];
  shelters: MapShelter[];
  vehicles: MapVehicle[];
  routes: MapRoute[];
}

export interface InventoryItem {
  id: string;
  supplier_id: string;
  item_name: string;
  category: string;
  unit: string;
  quantity_on_hand: number;
  quantity_reserved: number;
  quantity_available: number;
  min_threshold: number;
  is_low_stock: boolean;
  updated_at: string;
}

export interface Supplier {
  id: string;
  name: string;
  supplier_type: string;
  address: string;
  lat: number;
  lng: number;
  contact_phone: string;
  status: string;
  created_at: string;
  inventory_items: InventoryItem[];
}

export interface Driver {
  id: string;
  name: string;
  phone: string;
  license_number: string;
  status: string;
  experience_years: number;
}

export interface Vehicle {
  id: string;
  callsign: string;
  vehicle_type: string;
  driver_id?: string | null;
  capacity_kg: number;
  current_lat: number;
  current_lng: number;
  heading: number;
  speed_kmh: number;
  fuel_pct: number;
  status: string;
  driver?: Driver | null;
  assigned_order_code?: string | null;
  assigned_destination?: string | null;
}

export interface Delivery {
  id: string;
  order_id: string;
  supplier_id: string;
  supplier_name?: string;
  vehicle_id: string;
  vehicle_callsign?: string;
  driver_name?: string;
  route_id: string;
  allocated_items: Array<{
    inventory_id?: string;
    item_name: string;
    category: string;
    unit: string;
    quantity: number;
  }>;
  status: string;
  progress_pct: number;
  eta_minutes: number;
  route?: {
    id: string;
    distance_km: number;
    duration_min: number;
    detour_km: number;
    avoided_zone_ids: string[];
    is_safe: boolean;
  } | null;
}

export interface ReliefOrder {
  id: string;
  order_code: string;
  request_id: string;
  emergency_id: string;
  shelter_name?: string;
  status: string;
  requires_approval: boolean;
  approved_by?: string | null;
  ai_rationale: string;
  created_at: string;
  delivered_at?: string | null;
  deliveries: Delivery[];
}

export interface AIAgent {
  id: string;
  agent_key: string;
  display_name: string;
  role_description: string;
  status: "ACTIVE" | "IDLE" | "PROCESSING" | "ERROR" | string;
  current_task: string;
  tasks_completed: number;
  last_active_at?: string | null;
}

export interface AgentLog {
  id: string;
  run_id: string;
  agent_id: string;
  agent_key?: string | null;
  agent_name?: string | null;
  order_id?: string | null;
  emergency_id?: string | null;
  message_type: string;
  target_agent?: string | null;
  summary: string;
  payload: Record<string, unknown>;
  duration_ms: number;
  created_at: string;
}

export interface AnalyticsOverview {
  summary: {
    total_supplies_distributed: number;
    total_orders: number;
    successful_deliveries: number;
    success_rate_pct: number;
    avg_delivery_time_min: number;
    vehicle_utilization_pct: number;
  };
  supplies_by_category: Array<{ category: string; units: number }>;
  supplier_contribution: Array<{ supplier: string; units: number }>;
  fleet_breakdown: Array<{ status: string; count: number }>;
  emergency_reports: Array<{
    emergency_id: string;
    title: string;
    disaster_type: string;
    severity: string;
    status: string;
    orders_count: number;
    delivered_count: number;
    units_allocated: number;
    hazards_avoided: number;
    started_at: string;
  }>;
}
