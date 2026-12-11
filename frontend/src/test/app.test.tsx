import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { LandingPage } from "@/pages/LandingPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { AgentCenterPage } from "@/pages/AgentCenterPage";
import { FleetPage } from "@/pages/FleetPage";
import { resolveWebSocketUrl } from "@/hooks/useWebSocketSync";

vi.mock("@/components/map/EmergencyMapCanvas", () => ({
  EmergencyMapCanvas: () => <div role="region" aria-label="Interactive emergency operations map" />,
}));

describe("ReliefNet AI Frontend Accessibility & Core Flows", () => {
  it("renders LandingPage with semantic landmarks, h1, skip link, and interactive agent explorer", () => {
    render(
      <MemoryRouter>
        <LandingPage />
      </MemoryRouter>
    );

    expect(screen.getByRole("link", { name: /skip to main content/i })).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: /landing navigation/i })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(/Coordinate Life-Saving Relief Supplies/i);
    expect(screen.getByRole("img", { name: /animated logistics map/i })).toBeInTheDocument();

    const weatherBtn = screen.getByRole("button", { name: /Weather Intelligence/i });
    fireEvent.click(weatherBtn);
    expect(weatherBtn).toHaveAttribute("aria-pressed", "true");
  });

  it("renders DashboardPage with level-1 heading and operational KPIs", () => {
    render(
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    );

    expect(screen.getByRole("heading", { level: 1, name: /Emergency Command Dashboard/i })).toBeInTheDocument();
    expect(screen.getByText(/Active Emergencies/i)).toBeInTheDocument();
    expect(screen.getByText(/Available Vehicles/i)).toBeInTheDocument();
    expect(screen.getByRole("region", { name: /Interactive emergency operations map/i })).toBeInTheDocument();
  });

  it("renders AgentCenterPage with accessible tabs and agent filter select", () => {
    render(
      <MemoryRouter>
        <AgentCenterPage />
      </MemoryRouter>
    );

    expect(screen.getByRole("heading", { level: 1, name: /AI Agent Command Center/i })).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: /Agent-to-Agent Communication/i })).toHaveAttribute("aria-selected", "true");
    const logsTab = screen.getByRole("tab", { name: /Execution & Tool Logs/i });
    fireEvent.click(logsTab);
    expect(logsTab).toHaveAttribute("aria-selected", "true");
    expect(screen.getByLabelText(/Filter logs by agent/i)).toBeInTheDocument();
  });

  it("renders FleetPage with pressed filter buttons", () => {
    render(
      <MemoryRouter>
        <FleetPage />
      </MemoryRouter>
    );

    expect(screen.getByRole("heading", { level: 1, name: /Fleet & Driver Operations/i })).toBeInTheDocument();
    const availBtn = screen.getByRole("button", { name: "AVAILABLE" });
    fireEvent.click(availBtn);
    expect(availBtn).toHaveAttribute("aria-pressed", "true");
  });

  it("resolves WebSocket URL properly for dev and production", () => {
    const url = resolveWebSocketUrl();
    expect(url).toMatch(/\/ws\/live$/);
  });
});
