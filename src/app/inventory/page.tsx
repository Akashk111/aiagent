"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowUpDown,
  Boxes,
  CheckCircle2,
  Download,
  Edit3,
  Filter,
  Package,
  PackageX,
  Plus,
  RotateCcw,
  Search,
  SearchX,
  Trash2,
} from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { StockStatusBadge } from "@/components/inventory/StockStatusBadge";
import { ProductFormModal } from "@/components/inventory/ProductFormModal";
import { formatINR } from "@/data/dashboardAnalytics";
import { downloadCsv } from "@/lib/csv";
import {
  INITIAL_MOCK_INVENTORY,
  INVENTORY_CATEGORIES,
  STOCK_STATUS_OPTIONS,
  getStockStatus,
} from "@/data/mockInventory";
import type {
  InventoryProduct,
  InventorySortBy,
  StockStatus,
} from "@/types/inventory";
import type { DashboardMetric } from "@/types/navigation";

export default function InventoryPage() {
  const [products, setProducts] = useState<InventoryProduct[]>(
    INITIAL_MOCK_INVENTORY
  );
  const [searchQuery, setSearchQuery] = useState("");
  const [categoryFilter, setCategoryFilter] = useState("All");
  const [statusFilter, setStatusFilter] = useState<"All" | StockStatus>("All");
  const [sortBy, setSortBy] = useState<InventorySortBy>("name-asc");

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingProduct, setEditingProduct] =
    useState<InventoryProduct | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const summaryMetrics: DashboardMetric[] = useMemo(() => {
    const totalProducts = products.length;
    const totalUnits = products.reduce(
      (sum, item) => sum + item.availableQuantity,
      0
    );
    const lowStockCount = products.filter(
      (item) =>
        getStockStatus(item.availableQuantity, item.minStockLevel) ===
        "Low Stock"
    ).length;
    const outOfStockCount = products.filter(
      (item) =>
        getStockStatus(item.availableQuantity, item.minStockLevel) ===
        "Out of Stock"
    ).length;

    return [
      {
        id: "total-products",
        title: "Total Products",
        value: String(totalProducts).padStart(2, "0"),
        trendLabel: "Active SKUs",
        subtitle: "Catalog items tracked",
        accent: "blue",
        icon: Package,
      },
      {
        id: "total-stock-units",
        title: "Total Stock Units",
        value: totalUnits.toLocaleString("en-IN"),
        trendLabel: "Across warehouse",
        subtitle: "Available units on hand",
        accent: "cyan",
        icon: Boxes,
      },
      {
        id: "low-stock-products",
        title: "Low Stock Products",
        value: String(lowStockCount).padStart(2, "0"),
        trendLabel: "Reorder soon",
        subtitle: "At or below min threshold",
        accent: "amber",
        icon: AlertTriangle,
      },
      {
        id: "out-of-stock-products",
        title: "Out of Stock Products",
        value: String(outOfStockCount).padStart(2, "0"),
        trendLabel: "Needs restock",
        subtitle: "Zero units available",
        accent: "purple",
        icon: PackageX,
      },
    ];
  }, [products]);

  const filteredProducts = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();

    const filtered = products.filter((item) => {
      const status = getStockStatus(item.availableQuantity, item.minStockLevel);
      const matchesQuery =
        q === "" ||
        item.name.toLowerCase().includes(q) ||
        item.id.toLowerCase().includes(q);
      const matchesCategory =
        categoryFilter === "All" || item.category === categoryFilter;
      const matchesStatus = statusFilter === "All" || status === statusFilter;

      return matchesQuery && matchesCategory && matchesStatus;
    });

    return [...filtered].sort((a, b) => {
      switch (sortBy) {
        case "name-asc":
          return a.name.localeCompare(b.name);
        case "name-desc":
          return b.name.localeCompare(a.name);
        case "stock-asc":
          return a.availableQuantity - b.availableQuantity;
        case "stock-desc":
          return b.availableQuantity - a.availableQuantity;
      }
    });
  }, [products, searchQuery, categoryFilter, statusFilter, sortBy]);

  const hasActiveFilters =
    searchQuery.trim() !== "" ||
    categoryFilter !== "All" ||
    statusFilter !== "All";

  const handleClearFilters = () => {
    setSearchQuery("");
    setCategoryFilter("All");
    setStatusFilter("All");
    setSortBy("name-asc");
  };

  const handleOpenAdd = () => {
    setEditingProduct(null);
    setIsModalOpen(true);
  };

  const handleOpenEdit = (product: InventoryProduct) => {
    setEditingProduct(product);
    setIsModalOpen(true);
  };

  const handleSaveProduct = (product: InventoryProduct, isEdit: boolean) => {
    if (isEdit) {
      setProducts((prev) =>
        prev.map((item) => (item.id === product.id ? product : item))
      );
      setToast(`Updated ${product.name} (${product.id}).`);
    } else {
      setProducts((prev) => [product, ...prev]);
      setToast(`Added ${product.name} (${product.id}) to inventory.`);
    }
  };

  const handleDeleteProduct = (product: InventoryProduct) => {
    setProducts((prev) => prev.filter((item) => item.id !== product.id));
    setToast(`Removed ${product.name} (${product.id}) from inventory.`);
  };

  const handleExportCsv = () => {
    if (filteredProducts.length === 0) {
      setToast("No inventory records available to export.");
      return;
    }

    const headers = [
      "Product ID",
      "Product Name",
      "SKU",
      "Category",
      "Stock Quantity",
      "Cost Price",
      "Sale Price",
      "Reorder Level",
      "Stock Status",
      "Supplier Name",
    ];

    const rows = filteredProducts.map((item) => [
      item.id,
      item.name,
      item.id,
      item.category,
      item.availableQuantity,
      Math.round(item.unitPrice * 0.78),
      item.unitPrice,
      item.minStockLevel,
      getStockStatus(item.availableQuantity, item.minStockLevel),
      item.supplierName,
    ]);

    downloadCsv("msme-inventory-export.csv", headers, rows);
    setToast(
      `Exported ${filteredProducts.length} inventory record${
        filteredProducts.length === 1 ? "" : "s"
      } to CSV.`
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="glass-card fx-card flex flex-col justify-between gap-4 p-6 sm:flex-row sm:items-center"
      >
        <div className="space-y-1">
          <h2 className="font-headline text-xl font-bold tracking-tight text-on-surface sm:text-2xl">
            Inventory &amp; Stock Control
          </h2>
          <p className="text-sm text-on-surface-variant">
            Monitor SKU stock levels, reorder thresholds, and supplier pricing.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 self-start sm:self-auto">
          <button
            type="button"
            onClick={handleExportCsv}
            disabled={filteredProducts.length === 0}
            className="fx-btn inline-flex items-center justify-center gap-2 rounded-xl border border-secondary/40 bg-secondary-container/70 px-4 py-2.5 text-xs font-semibold text-on-secondary-container transition-colors hover:bg-secondary hover:text-on-secondary disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Download className="h-4 w-4" />
            Export to CSV
          </button>

          <button
            type="button"
            onClick={handleOpenAdd}
            className="fx-btn inline-flex items-center justify-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-xs font-semibold text-on-primary shadow-glow-purple transition-opacity hover:opacity-90"
          >
            <Plus className="h-4 w-4" />
            Add Product
          </button>
        </div>
      </motion.section>

      {/* Feedback Toast */}
      {toast && (
        <div className="flex items-center justify-between gap-3 rounded-2xl border border-[#00D4FF]/35 bg-[#00D4FF]/10 px-4 py-3 text-xs font-medium text-[#00D4FF]">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>{toast}</span>
          </div>
          <button
            type="button"
            onClick={() => setToast(null)}
            className="text-slate-300 hover:text-white"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Summary Cards */}
      <section
        aria-label="Inventory summary"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
      >
        {summaryMetrics.map((metric, idx) => (
          <MetricCard key={metric.id} metric={metric} index={idx} />
        ))}
      </section>

      {/* Search, Filters & Sort */}
      <section
        aria-label="Search and filter inventory"
        className="glass-card flex flex-col gap-3 p-4 xl:flex-row xl:items-center xl:justify-between"
      >
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by product name or product ID..."
            className="w-full rounded-xl border border-white/[0.08] bg-[#080D1B]/80 py-2.5 pl-10 pr-4 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none sm:text-sm"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative flex items-center">
            <Filter className="pointer-events-none absolute left-3 h-3.5 w-3.5 text-[#00D4FF]" />
            <select
              value={categoryFilter}
              onChange={(e) => setCategoryFilter(e.target.value)}
              aria-label="Filter by category"
              className="rounded-xl border border-white/[0.08] bg-[#080D1B]/80 py-2.5 pl-9 pr-8 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none sm:text-sm"
            >
              <option value="All" className="bg-[#10182B]">
                Category: All
              </option>
              {INVENTORY_CATEGORIES.map((cat) => (
                <option key={cat} value={cat} className="bg-[#10182B]">
                  {cat}
                </option>
              ))}
            </select>
          </div>

          <select
            value={statusFilter}
            onChange={(e) =>
              setStatusFilter(e.target.value as "All" | StockStatus)
            }
            aria-label="Filter by stock status"
            className="rounded-xl border border-white/[0.08] bg-[#080D1B]/80 px-3.5 py-2.5 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none sm:text-sm"
          >
            {STOCK_STATUS_OPTIONS.map((st) => (
              <option key={st} value={st} className="bg-[#10182B]">
                {st === "All" ? "Status: All" : st}
              </option>
            ))}
          </select>

          <div className="relative flex items-center">
            <ArrowUpDown className="pointer-events-none absolute left-3 h-3.5 w-3.5 text-[#8B5CF6]" />
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as InventorySortBy)}
              aria-label="Sort products"
              className="rounded-xl border border-white/[0.08] bg-[#080D1B]/80 py-2.5 pl-9 pr-8 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none sm:text-sm"
            >
              <option value="name-asc" className="bg-[#10182B]">
                Name: A → Z
              </option>
              <option value="name-desc" className="bg-[#10182B]">
                Name: Z → A
              </option>
              <option value="stock-asc" className="bg-[#10182B]">
                Stock: Low → High
              </option>
              <option value="stock-desc" className="bg-[#10182B]">
                Stock: High → Low
              </option>
            </select>
          </div>

          {hasActiveFilters && (
            <button
              type="button"
              onClick={handleClearFilters}
              className="inline-flex items-center gap-1.5 rounded-xl border border-white/[0.1] bg-white/[0.04] px-3.5 py-2.5 text-xs font-medium text-slate-300 transition-colors hover:bg-white/[0.08] hover:text-white"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Clear Filters
            </button>
          )}
        </div>
      </section>

      {/* Empty State */}
      {filteredProducts.length === 0 ? (
        <div className="glass-card flex flex-col items-center justify-center px-6 py-14 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-[#3987FF]/30 bg-[#3987FF]/10">
            <SearchX className="h-6 w-6 text-[#00D4FF]" />
          </div>
          <h3 className="mt-4 text-base font-semibold text-white">
            No matching products found
          </h3>
          <p className="mt-1 max-w-sm text-xs text-slate-400">
            Try clearing your search or category/status filters to view all
            inventory items.
          </p>
          <button
            type="button"
            onClick={handleClearFilters}
            className="mt-5 rounded-xl border border-[#3987FF]/40 bg-[#3987FF]/15 px-4 py-2 text-xs font-semibold text-[#00D4FF]"
          >
            Clear Filters
          </button>
        </div>
      ) : (
        <>
          {/* Desktop Inventory Table */}
          <div className="glass-card hidden overflow-hidden md:block">
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-white/[0.08] bg-[#080D1B]/60 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    <th className="px-4 py-3.5">Product ID</th>
                    <th className="px-4 py-3.5">Product Name</th>
                    <th className="px-4 py-3.5">Category</th>
                    <th className="px-4 py-3.5">Available Stock</th>
                    <th className="px-4 py-3.5">Unit Price</th>
                    <th className="px-4 py-3.5">Stock Status</th>
                    <th className="px-4 py-3.5">Last Updated</th>
                    <th className="px-4 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/[0.06]">
                  {filteredProducts.map((product) => {
                    const status = getStockStatus(
                      product.availableQuantity,
                      product.minStockLevel
                    );
                    return (
                      <tr
                        key={product.id}
                        className="transition-colors hover:bg-white/[0.03]"
                      >
                        <td className="px-4 py-4 font-mono text-xs font-semibold text-[#00D4FF]">
                          {product.id}
                        </td>
                        <td className="px-4 py-4">
                          <p className="font-semibold text-white">
                            {product.name}
                          </p>
                          <p className="text-xs text-slate-400">
                            {product.supplierName}
                          </p>
                        </td>
                        <td className="px-4 py-4 text-xs text-slate-300">
                          {product.category}
                        </td>
                        <td className="px-4 py-4">
                          <div className="flex w-36 flex-col gap-1.5">
                            <span className="font-mono text-xs font-semibold text-on-surface tabular-nums">
                              {product.availableQuantity.toLocaleString("en-IN")}{" "}
                              <span className="font-sans font-normal text-on-surface-variant">
                                {product.unit}
                              </span>
                            </span>
                            <div className="h-1.5 w-full overflow-hidden rounded-full bg-surface-container-highest">
                              <div
                                className={`h-full rounded-full ${
                                  status === "Out of Stock"
                                    ? "bg-error"
                                    : status === "Low Stock"
                                      ? "bg-warning"
                                      : "bg-success"
                                }`}
                                style={{
                                  width: `${Math.min(
                                    100,
                                    product.minStockLevel > 0
                                      ? Math.round(
                                          (product.availableQuantity /
                                            (product.minStockLevel * 3)) *
                                            100
                                        )
                                      : product.availableQuantity > 0
                                        ? 100
                                        : 0
                                  )}%`,
                                }}
                              />
                            </div>
                          </div>
                        </td>
                        <td className="px-4 py-4 text-xs font-semibold text-slate-200">
                          {formatINR(product.unitPrice)}
                        </td>
                        <td className="px-4 py-4">
                          <StockStatusBadge status={status} />
                        </td>
                        <td className="px-4 py-4 text-xs text-slate-400">
                          {product.lastUpdated}
                        </td>
                        <td className="px-4 py-4 text-right">
                          <div className="inline-flex items-center gap-2">
                            <button
                              type="button"
                              onClick={() => handleOpenEdit(product)}
                              className="inline-flex items-center gap-1 rounded-xl border border-[#3987FF]/35 bg-[#3987FF]/15 px-2.5 py-1.5 text-xs font-semibold text-[#00D4FF] transition-colors hover:bg-[#3987FF]/25"
                            >
                              <Edit3 className="h-3.5 w-3.5" />
                              Edit
                            </button>
                            <button
                              type="button"
                              onClick={() => handleDeleteProduct(product)}
                              aria-label={`Delete ${product.name}`}
                              className="inline-flex items-center rounded-xl border border-rose-500/30 bg-rose-500/10 p-1.5 text-rose-300 transition-colors hover:bg-rose-500/20"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Mobile Inventory Cards */}
          <div className="space-y-3 md:hidden">
            {filteredProducts.map((product) => {
              const status = getStockStatus(
                product.availableQuantity,
                product.minStockLevel
              );
              return (
                <div key={product.id} className="glass-card space-y-3 p-4">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="font-mono text-xs font-semibold text-[#00D4FF]">
                        {product.id}
                      </span>
                      <p className="text-sm font-semibold text-white">
                        {product.name}
                      </p>
                      <p className="text-xs text-slate-400">
                        {product.category}
                      </p>
                    </div>
                    <StockStatusBadge status={status} />
                  </div>

                  <div className="flex items-center justify-between text-xs text-slate-300">
                    <span>
                      Stock: {product.availableQuantity} {product.unit}
                    </span>
                    <span className="font-bold text-white">
                      {formatINR(product.unitPrice)}
                    </span>
                  </div>

                  <div className="flex items-center justify-between border-t border-white/[0.06] pt-3">
                    <span className="text-[11px] text-slate-400">
                      Updated {product.lastUpdated}
                    </span>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => handleOpenEdit(product)}
                        className="inline-flex items-center gap-1 rounded-xl border border-[#3987FF]/35 bg-[#3987FF]/15 px-3 py-1.5 text-xs font-semibold text-[#00D4FF]"
                      >
                        <Edit3 className="h-3.5 w-3.5" />
                        Edit
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeleteProduct(product)}
                        aria-label={`Delete ${product.name}`}
                        className="inline-flex items-center rounded-xl border border-rose-500/30 bg-rose-500/10 p-1.5 text-rose-300"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}

      {/* Add / Edit Product Modal */}
      <ProductFormModal
        isOpen={isModalOpen}
        editingProduct={editingProduct}
        existingIds={products.map((p) => p.id)}
        onClose={() => setIsModalOpen(false)}
        onSave={handleSaveProduct}
      />
    </div>
  );
}
