import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { useWebSocketSync } from "@/hooks/useWebSocketSync";
import { AppShell } from "@/components/layout/AppShell";
import { LandingPage } from "@/pages/LandingPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { LiveMapPage } from "@/pages/LiveMapPage";
import { AgentCenterPage } from "@/pages/AgentCenterPage";
import { InventoryPage } from "@/pages/InventoryPage";
import { FleetPage } from "@/pages/FleetPage";
import { OrdersPage } from "@/pages/OrdersPage";
import { AnalyticsPage } from "@/pages/AnalyticsPage";

function AppRoutes() {
  useWebSocketSync();

  return (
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
