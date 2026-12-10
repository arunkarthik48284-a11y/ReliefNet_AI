-- ReliefNet AI: Complete Supabase Migration (15 Tables + RLS + Realtime)
-- Mirrors remote migration `reliefnet_initial_schema` on project `xyqjecpduopoopsjjioo`.

CREATE TABLE IF NOT EXISTS relief_users (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    role VARCHAR(40) NOT NULL DEFAULT 'COORDINATOR',
    organization VARCHAR(150) NOT NULL DEFAULT 'ReliefNet Command',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS emergencies (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    disaster_type VARCHAR(40) NOT NULL DEFAULT 'FLOOD',
    severity VARCHAR(20) NOT NULL DEFAULT 'CRITICAL',
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    description TEXT NOT NULL DEFAULT '',
    epicenter_lat DOUBLE PRECISION NOT NULL,
    epicenter_lng DOUBLE PRECISION NOT NULL,
    is_simulated BOOLEAN NOT NULL DEFAULT FALSE,
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS affected_zones (
    id VARCHAR(36) PRIMARY KEY,
    emergency_id VARCHAR(36) NOT NULL REFERENCES emergencies(id) ON DELETE CASCADE,
    name VARCHAR(160) NOT NULL,
    zone_type VARCHAR(40) NOT NULL DEFAULT 'FLOODED',
    polygon_geojson JSONB NOT NULL,
    risk_score INTEGER NOT NULL DEFAULT 85,
    weather_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS shelters (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    address VARCHAR(250) NOT NULL,
    lat DOUBLE PRECISION NOT NULL,
    lng DOUBLE PRECISION NOT NULL,
    capacity_people INTEGER NOT NULL DEFAULT 500,
    current_occupancy INTEGER NOT NULL DEFAULT 0,
    contact_name VARCHAR(120) NOT NULL DEFAULT 'Shelter Lead',
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN'
);

CREATE TABLE IF NOT EXISTS alerts (
    id VARCHAR(36) PRIMARY KEY,
    emergency_id VARCHAR(36) REFERENCES emergencies(id) ON DELETE SET NULL,
    alert_type VARCHAR(40) NOT NULL DEFAULT 'WEATHER',
    severity VARCHAR(20) NOT NULL DEFAULT 'WARNING',
    title VARCHAR(180) NOT NULL,
    message TEXT NOT NULL,
    is_acknowledged BOOLEAN NOT NULL DEFAULT FALSE,
    acknowledged_by VARCHAR(36) REFERENCES relief_users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS suppliers (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    supplier_type VARCHAR(40) NOT NULL DEFAULT 'DEPOT',
    address VARCHAR(250) NOT NULL,
    lat DOUBLE PRECISION NOT NULL,
    lng DOUBLE PRECISION NOT NULL,
    contact_phone VARCHAR(40) NOT NULL DEFAULT '+91-44-000000',
    status VARCHAR(30) NOT NULL DEFAULT 'AVAILABLE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS inventory (
    id VARCHAR(36) PRIMARY KEY,
    supplier_id VARCHAR(36) NOT NULL REFERENCES suppliers(id) ON DELETE CASCADE,
    item_name VARCHAR(140) NOT NULL,
    category VARCHAR(40) NOT NULL DEFAULT 'WATER',
    unit VARCHAR(40) NOT NULL DEFAULT 'cases',
    quantity_on_hand INTEGER NOT NULL DEFAULT 0,
    quantity_reserved INTEGER NOT NULL DEFAULT 0,
    min_threshold INTEGER NOT NULL DEFAULT 100,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS drivers (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    phone VARCHAR(40) NOT NULL,
    license_number VARCHAR(60) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'ON_DUTY',
    experience_years INTEGER NOT NULL DEFAULT 5
);

CREATE TABLE IF NOT EXISTS vehicles (
    id VARCHAR(36) PRIMARY KEY,
    callsign VARCHAR(50) UNIQUE NOT NULL,
    vehicle_type VARCHAR(40) NOT NULL DEFAULT 'HEAVY_TRUCK',
    driver_id VARCHAR(36) REFERENCES drivers(id) ON DELETE SET NULL,
    capacity_kg INTEGER NOT NULL DEFAULT 4000,
    current_lat DOUBLE PRECISION NOT NULL,
    current_lng DOUBLE PRECISION NOT NULL,
    heading DOUBLE PRECISION NOT NULL DEFAULT 0,
    speed_kmh DOUBLE PRECISION NOT NULL DEFAULT 0,
    fuel_pct INTEGER NOT NULL DEFAULT 95,
    status VARCHAR(30) NOT NULL DEFAULT 'AVAILABLE'
);

CREATE TABLE IF NOT EXISTS relief_requests (
    id VARCHAR(36) PRIMARY KEY,
    emergency_id VARCHAR(36) NOT NULL REFERENCES emergencies(id) ON DELETE CASCADE,
    shelter_id VARCHAR(36) NOT NULL REFERENCES shelters(id) ON DELETE CASCADE,
    created_by VARCHAR(36) REFERENCES relief_users(id) ON DELETE SET NULL,
    requested_items JSONB NOT NULL DEFAULT '[]'::jsonb,
    urgency VARCHAR(20) NOT NULL DEFAULT 'HIGH',
    status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS routes (
    id VARCHAR(36) PRIMARY KEY,
    origin_lat DOUBLE PRECISION NOT NULL,
    origin_lng DOUBLE PRECISION NOT NULL,
    dest_lat DOUBLE PRECISION NOT NULL,
    dest_lng DOUBLE PRECISION NOT NULL,
    polyline_geojson JSONB NOT NULL,
    blocked_polyline_geojson JSONB,
    distance_km DOUBLE PRECISION NOT NULL,
    duration_min DOUBLE PRECISION NOT NULL,
    avoided_zone_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    detour_km DOUBLE PRECISION NOT NULL DEFAULT 0,
    is_safe BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS orders (
    id VARCHAR(36) PRIMARY KEY,
    order_code VARCHAR(40) UNIQUE NOT NULL,
    request_id VARCHAR(36) NOT NULL REFERENCES relief_requests(id) ON DELETE CASCADE,
    emergency_id VARCHAR(36) NOT NULL REFERENCES emergencies(id) ON DELETE CASCADE,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    requires_approval BOOLEAN NOT NULL DEFAULT TRUE,
    approved_by VARCHAR(120),
    ai_rationale TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    delivered_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS deliveries (
    id VARCHAR(36) PRIMARY KEY,
    order_id VARCHAR(36) NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    supplier_id VARCHAR(36) NOT NULL REFERENCES suppliers(id) ON DELETE CASCADE,
    vehicle_id VARCHAR(36) NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
    route_id VARCHAR(36) NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    allocated_items JSONB NOT NULL DEFAULT '[]'::jsonb,
    status VARCHAR(30) NOT NULL DEFAULT 'SCHEDULED',
    progress_pct DOUBLE PRECISION NOT NULL DEFAULT 0,
    eta_minutes INTEGER NOT NULL DEFAULT 15,
    dispatched_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS ai_agents (
    id VARCHAR(36) PRIMARY KEY,
    agent_key VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    role_description TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'IDLE',
    current_task VARCHAR(250) NOT NULL DEFAULT 'Standing by',
    tasks_completed INTEGER NOT NULL DEFAULT 0,
    last_active_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS agent_execution_logs (
    id VARCHAR(36) PRIMARY KEY,
    run_id VARCHAR(36) NOT NULL,
    agent_id VARCHAR(36) NOT NULL REFERENCES ai_agents(id) ON DELETE CASCADE,
    order_id VARCHAR(36) REFERENCES orders(id) ON DELETE SET NULL,
    emergency_id VARCHAR(36) REFERENCES emergencies(id) ON DELETE SET NULL,
    message_type VARCHAR(30) NOT NULL DEFAULT 'TASK',
    target_agent VARCHAR(60),
    summary TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    duration_ms INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_affected_zones_emergency ON affected_zones(emergency_id);
CREATE INDEX IF NOT EXISTS idx_inventory_supplier ON inventory(supplier_id);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_deliveries_order ON deliveries(order_id);
CREATE INDEX IF NOT EXISTS idx_agent_logs_run ON agent_execution_logs(run_id);

ALTER TABLE relief_users ENABLE ROW LEVEL SECURITY;
ALTER TABLE emergencies ENABLE ROW LEVEL SECURITY;
ALTER TABLE affected_zones ENABLE ROW LEVEL SECURITY;
ALTER TABLE shelters ENABLE ROW LEVEL SECURITY;
ALTER TABLE alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE inventory ENABLE ROW LEVEL SECURITY;
ALTER TABLE drivers ENABLE ROW LEVEL SECURITY;
ALTER TABLE vehicles ENABLE ROW LEVEL SECURITY;
ALTER TABLE relief_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE routes ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE deliveries ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_execution_logs ENABLE ROW LEVEL SECURITY;

DO $$
DECLARE
    t TEXT;
BEGIN
    FOREACH t IN ARRAY ARRAY['emergencies','affected_zones','vehicles','orders','deliveries','alerts','ai_agents','agent_execution_logs']
    LOOP
        BEGIN
            EXECUTE format('ALTER PUBLICATION supabase_realtime ADD TABLE %I', t);
        EXCEPTION WHEN duplicate_object THEN
            NULL;
        END;
    END LOOP;
END $$;
