import { useEffect, useState } from "react";
import { Download } from "lucide-react";
import {
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "@/lib/api";
import { useCommandStore } from "@/store/useCommandStore";
import type { AnalyticsOverview } from "@/types";
import { Badge, Button, Card, CardContent, CardHeader } from "@/components/ui/primitives";

const COLORS = ["#06B6D4", "#3B82F6", "#10B981", "#F59E0B", "#EF4444"];

export function AnalyticsPage() {
  const orders = useCommandStore((s) => s.orders);
  const [data, setData] = useState<AnalyticsOverview | null>(null);

  useEffect(() => {
    api.getAnalyticsOverview().then(setData);
  }, [orders.length]);

  const exportCsv = () => {
    if (!data) return;
    const rows = [
      ["Emergency", "Type", "Severity", "Status", "Orders", "Delivered", "Units Allocated", "Hazards Avoided"],
      ...data.emergency_reports.map((r) => [
        r.title,
        r.disaster_type,
        r.severity,
        r.status,
        r.orders_count,
        r.delivered_count,
        r.units_allocated,
        r.hazards_avoided,
      ]),
    ];
    const csv = rows.map((r) => r.map((v) => `"${v}"`).join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "reliefnet_emergency_report.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!data) {
    return <div className="text-xs text-slate-400">Loading emergency analytics...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-lg font-bold text-white">Analytics & Incident Reports</h1>
          <p className="text-xs text-slate-400">
            Supply chain throughput, delivery SLA performance, supplier contribution & fleet utilization
          </p>
        </div>
        <Button variant="outline" onClick={exportCsv}>
          <Download className="h-4 w-4" /> Export CSV Report
        </Button>
      </div>

      {/* KPI Summary */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="p-4">
          <div className="text-xs text-slate-400">Total Supplies Distributed</div>
          <div className="mt-2 text-2xl font-bold font-mono text-cyan-400">
            {data.summary.total_supplies_distributed.toLocaleString()}
          </div>
        </Card>
        <Card className="p-4">
          <div className="text-xs text-slate-400">Successful Deliveries</div>
          <div className="mt-2 text-2xl font-bold font-mono text-emerald-400">
            {data.summary.successful_deliveries}/{data.summary.total_orders} ({data.summary.success_rate_pct}%)
          </div>
        </Card>
        <Card className="p-4">
          <div className="text-xs text-slate-400">Avg Delivery Time</div>
          <div className="mt-2 text-2xl font-bold font-mono text-white">
            {data.summary.avg_delivery_time_min} min
          </div>
        </Card>
        <Card className="p-4">
          <div className="text-xs text-slate-400">Active Fleet Utilization</div>
          <div className="mt-2 text-2xl font-bold font-mono text-blue-400">
            {data.summary.vehicle_utilization_pct}%
          </div>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <h2 className="text-sm font-semibold text-white">Supplies Distributed by Category</h2>
          </CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.supplies_by_category}>
                <XAxis dataKey="category" stroke="#64748B" fontSize={11} />
                <YAxis stroke="#64748B" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#111827", borderColor: "#1F2937", fontSize: "12px" }} />
                <Bar dataKey="units" fill="#06B6D4" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <h2 className="text-sm font-semibold text-white">Supplier Contribution Share</h2>
          </CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data.supplier_contribution}
                  dataKey="units"
                  nameKey="supplier"
                  cx="50%"
                  cy="50%"
                  innerRadius={55}
                  outerRadius={90}
                  paddingAngle={4}
                >
                  {data.supplier_contribution.map((_, idx) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "#111827", borderColor: "#1F2937", fontSize: "12px" }} />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Emergency-Wise Reports Table */}
      <Card>
        <CardHeader>
          <h2 className="text-sm font-semibold text-white">Emergency-Wise Coordination Report</h2>
        </CardHeader>
        <CardContent className="p-0 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 bg-[#0D1526] text-slate-400">
              <tr>
                <th className="px-5 py-3 font-medium">Emergency Incident</th>
                <th className="px-4 py-3 font-medium">Type</th>
                <th className="px-4 py-3 font-medium">Severity</th>
                <th className="px-4 py-3 font-medium">Orders</th>
                <th className="px-4 py-3 font-medium">Units Allocated</th>
                <th className="px-4 py-3 font-medium">Hazards Avoided</th>
                <th className="px-5 py-3 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.emergency_reports.map((rep) => (
                <tr key={rep.emergency_id} className="hover:bg-slate-800/30">
                  <td className="px-5 py-3 font-semibold text-white">{rep.title}</td>
                  <td className="px-4 py-3 font-mono">{rep.disaster_type}</td>
                  <td className="px-4 py-3">
                    <Badge tone={rep.severity === "CRITICAL" ? "red" : "orange"}>{rep.severity}</Badge>
                  </td>
                  <td className="px-4 py-3 font-mono">
                    {rep.delivered_count}/{rep.orders_count}
                  </td>
                  <td className="px-4 py-3 font-mono text-cyan-300">{rep.units_allocated.toLocaleString()}</td>
                  <td className="px-4 py-3 font-mono text-emerald-400">{rep.hazards_avoided}</td>
                  <td className="px-5 py-3">
                    <Badge tone={rep.status === "ACTIVE" ? "red" : "green"}>{rep.status}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
