from datetime import datetime, timedelta, timezone
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import (
    AIAgent,
    AffectedZone,
    AgentExecutionLog,
    Alert,
    Delivery,
    Driver,
    Emergency,
    InventoryItem,
    Order,
    ReliefRequest,
    Route,
    Shelter,
    Supplier,
    User,
    Vehicle,
)
from app.services.weather_service import make_circle_polygon


async def seed_initial_data(db: AsyncSession) -> None:
    """Seed realistic Chennai Coastal Disaster Command baseline if DB is empty."""
    existing_agents = await db.execute(select(AIAgent))
    if existing_agents.scalars().first() is not None:
        return

    now = datetime.now(timezone.utc)

    # 1. Users
    admin_user = User(
        id="user-admin-01",
        name="Dr. Kavitha Raman",
        email="command@reliefnet.ai",
        role="ADMIN",
        organization="State Emergency Operations Center (SEOC)",
    )
    db.add(admin_user)

    # 2. 6 Specialised AI Agents
    agents = [
        AIAgent(
            id="agent-master",
            agent_key="master_coordinator",
            display_name="Master Coordinator Agent",
            role_description="Orchestrates all specialist agents, synthesizes findings, enforces approval gates, and commits relief workflows.",
            status="ACTIVE",
            current_task="Monitoring regional telemetry & standing by for dispatch triggers",
            tasks_completed=14,
            last_active_at=now - timedelta(minutes=8),
        ),
        AIAgent(
            id="agent-weather",
            agent_key="weather_agent",
            display_name="Weather Intelligence Agent",
            role_description="Polls Open-Meteo & storm sensors, scores road-corridor risk, and delineates flood/cyclone hazard polygons.",
            status="ACTIVE",
            current_task="Streaming live rainfall & wind telemetry for Chennai Coastal Basin",
            tasks_completed=22,
            last_active_at=now - timedelta(minutes=3),
        ),
        AIAgent(
            id="agent-inventory",
            agent_key="inventory_agent",
            display_name="Inventory Agent",
            role_description="Evaluates regional supplier depots, verifies safe-zone stock, and resolves split-fulfillment allocations.",
            status="IDLE",
            current_task="Inventory pools synchronized across 5 regional depots",
            tasks_completed=19,
            last_active_at=now - timedelta(minutes=12),
        ),
        AIAgent(
            id="agent-fleet",
            agent_key="fleet_agent",
            display_name="Fleet Management Agent",
            role_description="Matches available heavy trucks, 4x4 vans, and cold-chain units by payload capacity and proximity.",
            status="IDLE",
            current_task="Tracking 6 regional relief vehicles and driver readiness",
            tasks_completed=17,
            last_active_at=now - timedelta(minutes=10),
        ),
        AIAgent(
            id="agent-route",
            agent_key="route_agent",
            display_name="Route Optimization Agent",
            role_description="Computes safe OSRM driving routes and dynamically generates bypass detours around flooded polygons.",
            status="IDLE",
            current_task="Road graph ready for hazard-intersection analysis",
            tasks_completed=16,
            last_active_at=now - timedelta(minutes=11),
        ),
        AIAgent(
            id="agent-order",
            agent_key="order_agent",
            display_name="Emergency Order Agent",
            role_description="Generates structured relief orders, executes atomic inventory locks, and coordinates multi-leg deliveries.",
            status="IDLE",
            current_task="Awaiting coordinated dispatch plans",
            tasks_completed=14,
            last_active_at=now - timedelta(minutes=14),
        ),
    ]
    db.add_all(agents)

    # 3. Suppliers (5 Chennai regional hubs)
    suppliers = [
        Supplier(
            id="sup-central",
            name="Central Metro Relief Depot",
            supplier_type="DEPOT",
            address="Egmore Logistics Park, Chennai",
            lat=13.0732,
            lng=80.2609,
            contact_phone="+91-44-2819-4100",
            status="AVAILABLE",
        ),
        Supplier(
            id="sup-north",
            name="Ambattur Industrial Hub",
            supplier_type="WAREHOUSE",
            address="Ambattur Industrial Estate, Chennai",
            lat=13.1143,
            lng=80.1548,
            contact_phone="+91-44-2625-8820",
            status="AVAILABLE",
        ),
        Supplier(
            id="sup-west",
            name="Porur Medical & Cold Chain",
            supplier_type="PHARMA",
            address="Mount Poonamallee Rd, Porur",
            lat=13.0382,
            lng=80.1565,
            contact_phone="+91-44-2476-9090",
            status="AVAILABLE",
        ),
        Supplier(
            id="sup-south",
            name="Tambaram South Supply Base",
            supplier_type="DEPOT",
            address="GST Road, Tambaram",
            lat=12.9249,
            lng=80.1000,
            contact_phone="+91-44-2226-3311",
            status="AVAILABLE",
        ),
        Supplier(
            id="sup-east",
            name="OMR Coastal Logistics Center",
            supplier_type="VENDOR",
            address="Perungudi Industrial Corridor, OMR",
            lat=12.9654,
            lng=80.2461,
            contact_phone="+91-44-2496-7744",
            status="LIMITED",
        ),
    ]
    db.add_all(suppliers)

    # 4. Inventory Items
    inventory_items = [
        # Central Depot
        InventoryItem(id="inv-1", supplier_id="sup-central", item_name="Potable Water Cases (24x500ml)", category="WATER", unit="cases", quantity_on_hand=1200, quantity_reserved=150, min_threshold=200),
        InventoryItem(id="inv-2", supplier_id="sup-central", item_name="Ready-to-Eat Meal Packs", category="FOOD", unit="packs", quantity_on_hand=950, quantity_reserved=100, min_threshold=200),
        InventoryItem(id="inv-3", supplier_id="sup-central", item_name="Thermal Emergency Blankets", category="BLANKETS", unit="units", quantity_on_hand=600, quantity_reserved=50, min_threshold=150),
        InventoryItem(id="inv-4", supplier_id="sup-central", item_name="First-Aid & Trauma Kits", category="MEDICINE", unit="kits", quantity_on_hand=320, quantity_reserved=40, min_threshold=100),
        # Ambattur Hub
        InventoryItem(id="inv-5", supplier_id="sup-north", item_name="Potable Water Cases (24x500ml)", category="WATER", unit="cases", quantity_on_hand=1800, quantity_reserved=0, min_threshold=250),
        InventoryItem(id="inv-6", supplier_id="sup-north", item_name="Dry Ration Family Kits", category="FOOD", unit="packs", quantity_on_hand=1400, quantity_reserved=0, min_threshold=250),
        InventoryItem(id="inv-7", supplier_id="sup-north", item_name="Thermal Emergency Blankets", category="BLANKETS", unit="units", quantity_on_hand=900, quantity_reserved=0, min_threshold=150),
        InventoryItem(id="inv-8", supplier_id="sup-north", item_name="ORS & Antibiotic Relief Packs", category="MEDICINE", unit="kits", quantity_on_hand=450, quantity_reserved=0, min_threshold=100),
        # Porur Medical
        InventoryItem(id="inv-9", supplier_id="sup-west", item_name="Insulin & Cold-Chain Vaccines", category="MEDICINE", unit="kits", quantity_on_hand=520, quantity_reserved=20, min_threshold=120),
        InventoryItem(id="inv-10", supplier_id="sup-west", item_name="Potable Water Cases (24x500ml)", category="WATER", unit="cases", quantity_on_hand=700, quantity_reserved=0, min_threshold=150),
        InventoryItem(id="inv-11", supplier_id="sup-west", item_name="Ready-to-Eat Meal Packs", category="FOOD", unit="packs", quantity_on_hand=500, quantity_reserved=0, min_threshold=150),
        # Tambaram South
        InventoryItem(id="inv-12", supplier_id="sup-south", item_name="Potable Water Cases (24x500ml)", category="WATER", unit="cases", quantity_on_hand=1100, quantity_reserved=0, min_threshold=200),
        InventoryItem(id="inv-13", supplier_id="sup-south", item_name="Dry Ration Family Kits", category="FOOD", unit="packs", quantity_on_hand=820, quantity_reserved=0, min_threshold=180),
        InventoryItem(id="inv-14", supplier_id="sup-south", item_name="Thermal Emergency Blankets", category="BLANKETS", unit="units", quantity_on_hand=550, quantity_reserved=0, min_threshold=120),
        # OMR East (Includes an intentional low-stock item for alert visibility)
        InventoryItem(id="inv-15", supplier_id="sup-east", item_name="First-Aid & Trauma Kits", category="MEDICINE", unit="kits", quantity_on_hand=65, quantity_reserved=10, min_threshold=100),
        InventoryItem(id="inv-16", supplier_id="sup-east", item_name="Solar Lanterns & Power Banks", category="OTHER", unit="units", quantity_on_hand=240, quantity_reserved=0, min_threshold=60),
    ]
    db.add_all(inventory_items)

    # 5. Shelters (6 emergency shelters across Chennai)
    shelters = [
        Shelter(
            id="shl-velachery",
            name="Velachery Municipal Relief Camp",
            address="100 Feet Bypass Rd, Velachery, Chennai",
            lat=12.9815,
            lng=80.2180,
            capacity_people=800,
            current_occupancy=640,
            contact_name="M. Sundaram",
            status="CRITICAL_NEED",
        ),
        Shelter(
            id="shl-adyar",
            name="Adyar Govt Higher Secondary Shelter",
            address="LB Road, Adyar, Chennai",
            lat=13.0012,
            lng=80.2565,
            capacity_people=600,
            current_occupancy=410,
            contact_name="P. Lakshmi",
            status="OPEN",
        ),
        Shelter(
            id="shl-mylapore",
            name="Mylapore Community Hall Camp",
            address="Luz Church Rd, Mylapore, Chennai",
            lat=13.0339,
            lng=80.2676,
            capacity_people=450,
            current_occupancy=210,
            contact_name="S. Karthik",
            status="OPEN",
        ),
        Shelter(
            id="shl-ennore",
            name="Ennore Coastal Cyclone Shelter",
            address="Ennore High Rd, North Chennai",
            lat=13.2146,
            lng=80.3204,
            capacity_people=1000,
            current_occupancy=520,
            contact_name="R. Velmurugan",
            status="OPEN",
        ),
        Shelter(
            id="shl-chromepet",
            name="Chromepet Polytechnic Relief Center",
            address="Station Rd, Chromepet, Chennai",
            lat=12.9516,
            lng=80.1462,
            capacity_people=550,
            current_occupancy=180,
            contact_name="N. Divya",
            status="OPEN",
        ),
    ]
    db.add_all(shelters)

    # 6. Drivers & Vehicles (6 units stationed near depots)
    drivers = [
        Driver(id="drv-1", name="Rajesh Kumar", phone="+91-98401-11220", license_number="TN-09-2016-4412", status="ON_DUTY", experience_years=9),
        Driver(id="drv-2", name="Aravind Swamy", phone="+91-98401-33440", license_number="TN-02-2018-7821", status="ON_DUTY", experience_years=7),
        Driver(id="drv-3", name="Meena Devi", phone="+91-98402-55661", license_number="TN-10-2019-1190", status="ON_DUTY", experience_years=6),
        Driver(id="drv-4", name="Senthil Nathan", phone="+91-98403-77882", license_number="TN-11-2015-9943", status="ON_DUTY", experience_years=11),
        Driver(id="drv-5", name="Vikram Prabhu", phone="+91-98404-99003", license_number="TN-01-2020-3210", status="ON_DUTY", experience_years=4),
        Driver(id="drv-6", name="Deepak Rajan", phone="+91-98405-22334", license_number="TN-07-2017-6542", status="OFF_DUTY", experience_years=8),
    ]
    db.add_all(drivers)

    vehicles = [
        Vehicle(id="veh-1", callsign="TRK-104", vehicle_type="HEAVY_TRUCK", driver_id="drv-1", capacity_kg=6000, current_lat=13.0745, current_lng=80.2580, heading=180.0, speed_kmh=0.0, fuel_pct=94, status="AVAILABLE"),
        Vehicle(id="veh-2", callsign="VAN-208", vehicle_type="RELIEF_VAN", driver_id="drv-2", capacity_kg=2500, current_lat=13.1120, current_lng=80.1590, heading=90.0, speed_kmh=0.0, fuel_pct=88, status="AVAILABLE"),
        Vehicle(id="veh-3", callsign="MED-301", vehicle_type="COLD_CHAIN", driver_id="drv-3", capacity_kg=3000, current_lat=13.0395, current_lng=80.1585, heading=120.0, speed_kmh=0.0, fuel_pct=96, status="AVAILABLE"),
        Vehicle(id="veh-4", callsign="TRK-412", vehicle_type="HEAVY_TRUCK", driver_id="drv-4", capacity_kg=7500, current_lat=12.9270, current_lng=80.1040, heading=45.0, speed_kmh=0.0, fuel_pct=91, status="AVAILABLE"),
        Vehicle(id="veh-5", callsign="VAN-505", vehicle_type="RELIEF_VAN", driver_id="drv-5", capacity_kg=2200, current_lat=13.0710, current_lng=80.2640, heading=210.0, speed_kmh=0.0, fuel_pct=82, status="AVAILABLE"),
        Vehicle(id="veh-6", callsign="TRK-609", vehicle_type="HEAVY_TRUCK", driver_id="drv-6", capacity_kg=5500, current_lat=12.9680, current_lng=80.2440, heading=0.0, speed_kmh=0.0, fuel_pct=45, status="MAINTENANCE"),
    ]
    db.add_all(vehicles)

    # 7. Historical / Baseline Completed Emergency + Order so Analytics & Map have rich initial context
    hist_emergency = Emergency(
        id="emg-baseline-01",
        title="Ennore Coastal Tidal Surge Watch",
        disaster_type="CYCLONE",
        severity="MEDIUM",
        status="CONTAINED",
        description="Elevated tidal surge near North Chennai harbour; preventive relief kits delivered.",
        epicenter_lat=13.2100,
        epicenter_lng=80.3250,
        is_simulated=False,
        started_at=now - timedelta(hours=3),
    )
    db.add(hist_emergency)

    hist_zone = AffectedZone(
        id="zone-baseline-01",
        emergency_id="emg-baseline-01",
        name="Ennore Tidal Buffer",
        zone_type="HIGH_WIND",
        polygon_geojson=make_circle_polygon(13.2100, 80.3250, radius_deg=0.012),
        risk_score=58,
        weather_snapshot={"rainfall_mm_hr": 32.4, "wind_speed_kmh": 64.0},
    )
    db.add(hist_zone)

    hist_req = ReliefRequest(
        id="req-baseline-01",
        emergency_id="emg-baseline-01",
        shelter_id="shl-ennore",
        created_by="user-admin-01",
        requested_items=[
            {"category": "WATER", "item_name": "Potable Water Cases", "quantity": 150},
            {"category": "FOOD", "item_name": "Ready-to-Eat Meal Packs", "quantity": 100},
        ],
        urgency="MEDIUM",
        status="FULFILLED",
        created_at=now - timedelta(hours=2, minutes=40),
    )
    db.add(hist_req)

    hist_route = Route(
        id="rte-baseline-01",
        origin_lat=13.0732,
        origin_lng=80.2609,
        dest_lat=13.2146,
        dest_lng=80.3204,
        polyline_geojson={
            "type": "LineString",
            "coordinates": [
                [80.2609, 13.0732],
                [80.2780, 13.1050],
                [80.2920, 13.1450],
                [80.3090, 13.1850],
                [80.3204, 13.2146],
            ],
        },
        distance_km=18.4,
        duration_min=32.0,
        avoided_zone_ids=[],
        detour_km=0.0,
        is_safe=True,
    )
    db.add(hist_route)

    hist_order = Order(
        id="ord-baseline-01",
        order_code="ORD-2026-084",
        request_id="req-baseline-01",
        emergency_id="emg-baseline-01",
        status="DELIVERED",
        requires_approval=False,
        approved_by="Dr. Kavitha Raman",
        ai_rationale="Preventive supply dispatch from Central Metro Relief Depot to Ennore Coastal Cyclone Shelter via NH-16 corridor.",
        created_at=now - timedelta(hours=2, minutes=35),
        delivered_at=now - timedelta(hours=1, minutes=50),
    )
    db.add(hist_order)

    hist_delivery = Delivery(
        id="del-baseline-01",
        order_id="ord-baseline-01",
        supplier_id="sup-central",
        vehicle_id="veh-1",
        route_id="rte-baseline-01",
        allocated_items=[
            {"category": "WATER", "item_name": "Potable Water Cases", "quantity": 150},
            {"category": "FOOD", "item_name": "Ready-to-Eat Meal Packs", "quantity": 100},
        ],
        status="DELIVERED",
        progress_pct=100.0,
        eta_minutes=0,
        dispatched_at=now - timedelta(hours=2, minutes=30),
        completed_at=now - timedelta(hours=1, minutes=50),
    )
    db.add(hist_delivery)

    # 8. Initial Alerts & Baseline Agent Logs
    alerts = [
        Alert(
            id="alr-lowstock-01",
            emergency_id=None,
            alert_type="LOW_STOCK",
            severity="WARNING",
            title="Low Medical Stock — OMR Coastal Logistics Center",
            message="First-Aid & Trauma Kits available quantity (55 kits) is below reorder threshold (100 kits).",
            is_acknowledged=False,
            created_at=now - timedelta(minutes=25),
        ),
        Alert(
            id="alr-weather-01",
            emergency_id="emg-baseline-01",
            alert_type="WEATHER",
            severity="INFO",
            title="Coastal Wind Advisory — North Chennai",
            message="Sustained coastal gusts at 64 km/h near Ennore; preventive order ORD-2026-084 delivered.",
            is_acknowledged=True,
            acknowledged_by="user-admin-01",
            created_at=now - timedelta(hours=2),
        ),
    ]
    db.add_all(alerts)

    seed_logs = [
        AgentExecutionLog(
            id="log-seed-01",
            run_id="run-baseline-01",
            agent_id="agent-master",
            order_id="ord-baseline-01",
            emergency_id="emg-baseline-01",
            message_type="DECISION",
            target_agent="order_agent",
            summary="Validated preventive dispatch ORD-2026-084 to Ennore Coastal Cyclone Shelter (Confidence: 96%).",
            payload={"confidence": 0.96, "order_code": "ORD-2026-084"},
            duration_ms=420,
            created_at=now - timedelta(hours=2, minutes=35),
        ),
        AgentExecutionLog(
            id="log-seed-02",
            run_id="run-baseline-01",
            agent_id="agent-weather",
            emergency_id="emg-baseline-01",
            message_type="FINDING",
            target_agent="master_coordinator",
            summary="Open-Meteo telemetry confirmed 64 km/h gusts along Ennore coast; risk score 58/100.",
            payload={"risk_score": 58, "wind_speed_kmh": 64.0},
            duration_ms=310,
            created_at=now - timedelta(hours=2, minutes=38),
        ),
    ]
    db.add_all(seed_logs)

    await db.commit()


async def reset_database_to_seed(db: AsyncSession) -> None:
    """Clear all operational records and re-seed clean hackathon demo state."""
    for model in [
        AgentExecutionLog,
        Delivery,
        Order,
        Route,
        ReliefRequest,
        Alert,
        AffectedZone,
        Emergency,
        InventoryItem,
        Vehicle,
        Driver,
        Shelter,
        Supplier,
        AIAgent,
        User,
    ]:
        await db.execute(delete(model))
    await db.commit()
    await seed_initial_data(db)
