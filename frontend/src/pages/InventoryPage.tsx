import { useEffect, useState } from "react";
import { AlertTriangle, MapPin, PackagePlus, Plus, Search } from "lucide-react";
import { api } from "@/lib/api";
import { useCommandStore } from "@/store/useCommandStore";
import type { Supplier } from "@/types";
import { Badge, Button, Card, CardContent, CardHeader } from "@/components/ui/primitives";

export function InventoryPage() {
  const pushToast = useCommandStore((s) => s.pushToast);
  const refreshAll = useCommandStore((s) => s.refreshAll);

  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [addModalOpen, setAddModalOpen] = useState(false);

  const [newItem, setNewItem] = useState({
    supplier_id: "",
    item_name: "",
    category: "WATER",
    unit: "cases",
    quantity_on_hand: 250,
    min_threshold: 100,
  });

  const loadSuppliers = async () => {
    const data = await api.getSuppliers({ status: statusFilter, q: search });
    setSuppliers(data);
    if (!newItem.supplier_id && data[0]) {
      setNewItem((prev) => ({ ...prev, supplier_id: data[0].id }));
    }
  };

  useEffect(() => {
    void loadSuppliers();
  }, [statusFilter, search]);

  const handleDelta = async (itemId: string, delta: number) => {
    await api.updateInventory(itemId, { quantity_delta: delta });
    await loadSuppliers();
    await refreshAll();
    pushToast({
      title: "Inventory Updated",
      message: `Adjusted stock by ${delta > 0 ? `+${delta}` : delta} units.`,
      severity: "INFO",
    });
  };

  const handleAddItem = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.addInventory(newItem);
    setAddModalOpen(false);
    setNewItem({ ...newItem, item_name: "", quantity_on_hand: 250 });
    await loadSuppliers();
    await refreshAll();
    pushToast({ title: "Supply Item Added", message: "New inventory SKU registered for AI matching.", severity: "INFO" });
  };

  const lowStockCount = suppliers.reduce(
    (acc, s) => acc + s.inventory_items.filter((i) => i.is_low_stock).length,
    0
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-lg font-bold text-white">Inventory & Regional Suppliers</h1>
          <p className="text-xs text-slate-400">
            Live depot availability, reserved allocations, and low-stock monitoring
          </p>
        </div>
        <Button onClick={() => setAddModalOpen(true)}>
          <PackagePlus className="h-4 w-4" /> Add Supply Item
        </Button>
      </div>

      {lowStockCount > 0 && (
        <Card className="border-amber-500/40 bg-amber-500/10 p-4 flex items-center gap-3 text-xs text-amber-200">
          <AlertTriangle className="h-5 w-5 text-amber-400 shrink-0" />
          <span>
            <strong>{lowStockCount} SKU(s)</strong> are currently below reorder threshold. Use <strong>+100 Restock</strong>{" "}
            below to replenish regional hubs.
          </span>
        </Card>
      )}

      {/* Search & Filter Bar */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[220px] max-w-md">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search supplier name or location..."
            className="h-9 w-full rounded-lg border border-slate-800 bg-[#111827] pl-9 pr-3 text-xs text-slate-100 placeholder:text-slate-500 focus:border-cyan-500 focus:outline-none"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="h-9 rounded-lg border border-slate-800 bg-[#111827] px-3 text-xs text-slate-200"
        >
          <option value="ALL">All Statuses</option>
          <option value="AVAILABLE">Available</option>
          <option value="LIMITED">Limited</option>
          <option value="OFFLINE">Offline</option>
        </select>
      </div>

      {/* Supplier Inventory Cards */}
      <div className="space-y-4">
        {suppliers.map((sup) => (
          <Card key={sup.id}>
            <CardHeader className="flex-wrap gap-3">
              <div>
                <div className="flex items-center gap-2.5">
                  <h2 className="text-sm font-bold text-white">{sup.name}</h2>
                  <Badge tone="cyan">{sup.supplier_type}</Badge>
                  <Badge tone={sup.status === "AVAILABLE" ? "green" : sup.status === "LIMITED" ? "orange" : "red"}>
                    {sup.status}
                  </Badge>
                </div>
                <div className="mt-1 flex items-center gap-3 text-xs text-slate-400">
                  <span className="flex items-center gap-1">
                    <MapPin className="h-3.5 w-3.5 text-cyan-400" /> {sup.address}
                  </span>
                  <span className="font-mono text-slate-500">{sup.contact_phone}</span>
                </div>
              </div>
              <div className="text-right font-mono text-xs text-slate-400">
                {sup.lat.toFixed(4)}, {sup.lng.toFixed(4)}
              </div>
            </CardHeader>

            <CardContent className="p-0 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 bg-[#0D1526] text-slate-400">
                  <tr>
                    <th className="px-5 py-3 font-medium">Item</th>
                    <th className="px-4 py-3 font-medium">Category</th>
                    <th className="px-4 py-3 font-medium">On Hand</th>
                    <th className="px-4 py-3 font-medium">Reserved</th>
                    <th className="px-4 py-3 font-medium">Available</th>
                    <th className="px-4 py-3 font-medium">Status</th>
                    <th className="px-5 py-3 text-right font-medium">Quick Adjust</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {sup.inventory_items.map((item) => (
                    <tr key={item.id} className="hover:bg-slate-800/30">
                      <td className="px-5 py-3 font-medium text-slate-100">{item.item_name}</td>
                      <td className="px-4 py-3">
                        <Badge tone="neutral">{item.category}</Badge>
                      </td>
                      <td className="px-4 py-3 font-mono tabular-nums">{item.quantity_on_hand}</td>
                      <td className="px-4 py-3 font-mono tabular-nums text-amber-300">{item.quantity_reserved}</td>
                      <td className="px-4 py-3 font-mono tabular-nums font-bold text-cyan-300">
                        {item.quantity_available} {item.unit}
                      </td>
                      <td className="px-4 py-3">
                        {item.is_low_stock ? (
                          <Badge tone="orange">LOW STOCK</Badge>
                        ) : (
                          <Badge tone="green">HEALTHY</Badge>
                        )}
                      </td>
                      <td className="px-5 py-3 text-right space-x-1.5">
                        <Button variant="outline" size="sm" onClick={() => handleDelta(item.id, 100)}>
                          <Plus className="h-3 w-3" /> 100
                        </Button>
                        <Button variant="ghost" size="sm" onClick={() => handleDelta(item.id, -50)}>
                          -50
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Add Inventory Modal */}
      {addModalOpen && (
        <div className="fixed inset-0 z-[1300] flex items-center justify-center bg-black/70 p-4">
          <Card className="w-full max-w-md p-6 space-y-4 border-slate-700">
            <h3 className="text-base font-bold text-white">Add Regional Supply Stock</h3>
            <form onSubmit={handleAddItem} className="space-y-3 text-xs">
              <div>
                <label className="block text-slate-400 mb-1">Supplier Depot</label>
                <select
                  value={newItem.supplier_id}
                  onChange={(e) => setNewItem({ ...newItem, supplier_id: e.target.value })}
                  className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                >
                  {suppliers.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-slate-400 mb-1">Item Name</label>
                <input
                  required
                  value={newItem.item_name}
                  onChange={(e) => setNewItem({ ...newItem, item_name: e.target.value })}
                  placeholder="e.g., High-Energy Biscuit Cartons"
                  className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-400 mb-1">Category</label>
                  <select
                    value={newItem.category}
                    onChange={(e) => setNewItem({ ...newItem, category: e.target.value })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  >
                    <option value="WATER">WATER</option>
                    <option value="FOOD">FOOD</option>
                    <option value="MEDICINE">MEDICINE</option>
                    <option value="BLANKETS">BLANKETS</option>
                    <option value="OTHER">OTHER</option>
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 mb-1">Quantity</label>
                  <input
                    type="number"
                    min={1}
                    value={newItem.quantity_on_hand}
                    onChange={(e) => setNewItem({ ...newItem, quantity_on_hand: Number(e.target.value) })}
                    className="h-9 w-full rounded-md border border-slate-700 bg-slate-900 px-3 text-slate-100"
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2 pt-3">
                <Button type="button" variant="ghost" onClick={() => setAddModalOpen(false)}>
                  Cancel
                </Button>
                <Button type="submit">Save Stock</Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}
