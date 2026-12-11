import { Suspense, lazy } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { useWebSocketSync } from "@/hooks/useWebSocketSync";
import { AppShell } from "@/components/layout/AppShell";

const LandingPage = lazy(() => import("@/pages/LandingPage").then((m) => ({ default: m.LandingPage })));
const DashboardPage = lazy(() => import("@/pages/DashboardPage").then((m) => ({ default: m.DashboardPage })));
const LiveMapPage = lazy(() => import("@/pages/LiveMapPage").then((m) => ({ default: m.LiveMapPage })));
const AgentCenterPage = lazy(() => import("@/pages/AgentCenterPage").then((m) => ({ default: m.AgentCenterPage })));
const InventoryPage = lazy(() => import("@/pages/InventoryPage").then((m) => ({ default: m.InventoryPage })));
const FleetPage = lazy(() => import("@/pages/FleetPage").then((m) => ({ default: m.FleetPage })));
const OrdersPage = lazy(() => import("@/pages/OrdersPage").then((m) => ({ default: m.OrdersPage })));
const AnalyticsPage = lazy(() => import("@/pages/AnalyticsPage").then((m) => ({ default: m.AnalyticsPage })));

function PageLoader() {
  return (
    <div role="status" className="flex h-64 items-center justify-center text-xs font-mono text-cyan-300">
      Loading ReliefNet AI module...
    </div>
  );
}

function AppRoutes() {
  useWebSocketSync();

  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route element={<AppShell />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/map" element={<LiveMapPage />} />
          <Route path="/agents" element={<AgentCenterPage />} />
          <Route path="/inventory" element={<InventoryPage />} />
          <Route path="/fleet" element={<FleetPage />} />
          <Route path="/orders" element={<OrdersPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}

export function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}

export default App;
