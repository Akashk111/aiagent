"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  Clock,
  Download,
  Eye,
  Filter,
  RotateCcw,
  Search,
  SearchX,
  ShoppingCart,
  XCircle,
} from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import {
  OrderStatusBadge,
  PaymentStatusBadge,
} from "@/components/orders/OrderStatusBadge";
import { OrderDetailModal } from "@/components/orders/OrderDetailModal";
import { formatINR } from "@/data/dashboardAnalytics";
import { downloadCsv } from "@/lib/csv";
import {
  INITIAL_MOCK_ORDERS,
  ORDER_STATUS_OPTIONS,
  PAYMENT_STATUS_OPTIONS,
} from "@/data/mockOrders";
import type { DashboardMetric } from "@/types/navigation";
import type {
  OrderPaymentStatus,
  OrderRecord,
  OrderStatus,
} from "@/types/operations";

export default function OrdersPage() {
  const [orders, setOrders] = useState<OrderRecord[]>(INITIAL_MOCK_ORDERS);
  const [searchQuery, setSearchQuery] = useState("");
  const [orderStatusFilter, setOrderStatusFilter] = useState<
    "All" | OrderStatus
  >("All");
  const [paymentFilter, setPaymentFilter] = useState<
    "All" | OrderPaymentStatus
  >("All");
  const [selectedOrderId, setSelectedOrderId] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const selectedOrder = useMemo(
    () => orders.find((o) => o.id === selectedOrderId) ?? null,
    [orders, selectedOrderId]
  );

  const filteredOrders = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return orders.filter((order) => {
      const matchesQuery =
        q === "" ||
        order.id.toLowerCase().includes(q) ||
        order.customerName.toLowerCase().includes(q) ||
        order.businessName.toLowerCase().includes(q);
      const matchesStatus =
        orderStatusFilter === "All" ||
        order.orderStatus === orderStatusFilter;
      const matchesPayment =
        paymentFilter === "All" || order.paymentStatus === paymentFilter;
      return matchesQuery && matchesStatus && matchesPayment;
    });
  }, [orders, searchQuery, orderStatusFilter, paymentFilter]);

  const summaryMetrics: DashboardMetric[] = useMemo(() => {
    const total = orders.length;
    const processing = orders.filter(
      (o) => o.orderStatus === "Processing" || o.orderStatus === "Confirmed"
    ).length;
    const completed = orders.filter(
      (o) => o.orderStatus === "Delivered"
    ).length;
    const cancelled = orders.filter(
      (o) => o.orderStatus === "Cancelled"
    ).length;

    return [
      {
        id: "total-orders",
        title: "Total Orders",
        value: String(total).padStart(2, "0"),
        trendLabel: "All B2B POs",
        subtitle: "Active & historical orders",
        accent: "blue",
        icon: ShoppingCart,
      },
      {
        id: "processing-orders",
        title: "Processing",
        value: String(processing).padStart(2, "0"),
        trendLabel: "In fulfillment",
        subtitle: "Processing & confirmed",
        accent: "purple",
        icon: Clock,
      },
      {
        id: "completed-orders",
        title: "Completed",
        value: String(completed).padStart(2, "0"),
        trendLabel: "Delivered",
        subtitle: "Successfully fulfilled",
        accent: "cyan",
        icon: CheckCircle2,
      },
      {
        id: "cancelled-orders",
        title: "Cancelled",
        value: String(cancelled).padStart(2, "0"),
        trendLabel: "Closed",
        subtitle: "Cancelled orders",
        accent: "amber",
        icon: XCircle,
      },
    ];
  }, [orders]);

  const hasActiveFilters =
    searchQuery.trim() !== "" ||
    orderStatusFilter !== "All" ||
    paymentFilter !== "All";

  const handleClearFilters = () => {
    setSearchQuery("");
    setOrderStatusFilter("All");
    setPaymentFilter("All");
  };

  const handleUpdateOrderStatus = (
    orderId: string,
    nextStatus: OrderStatus
  ) => {
    setOrders((prev) =>
      prev.map((order) =>
        order.id === orderId
          ? {
              ...order,
              orderStatus: nextStatus,
              timeline: [
                ...order.timeline,
                {
                  label: `Status updated to ${nextStatus}`,
                  timestamp: "Just now",
                  completed: true,
                },
              ],
            }
          : order
      )
    );
  };

  const handleExportCsv = () => {
    if (filteredOrders.length === 0) {
      setToast("No orders available to export.");
      return;
    }

    const headers = [
      "Order ID",
      "Customer Name",
      "Product",
      "Quantity",
      "Total Amount",
      "Order Date",
      "Payment Status",
      "Order Status",
    ];

    const rows = filteredOrders.map((order) => [
      order.id,
      order.customerName,
      order.product,
      `${order.quantity} ${order.unit}`,
      order.totalAmount,
      order.orderDate,
      order.paymentStatus,
      order.orderStatus,
    ]);

    downloadCsv("msme-orders-export.csv", headers, rows);
    setToast(
      `Exported ${filteredOrders.length} order${
        filteredOrders.length === 1 ? "" : "s"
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
            Orders &amp; Receivables
          </h2>
          <p className="text-sm text-on-surface-variant">
            Track B2B purchase orders, dispatch progress, and payment statuses.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2.5 self-start sm:self-auto">
          <div className="inline-flex items-center gap-2 rounded-full border border-primary/40 bg-primary-container/70 px-3.5 py-1.5 text-xs font-medium text-secondary">
            <ShoppingCart className="h-3.5 w-3.5" />
            <span className="font-mono tabular-nums">{filteredOrders.length} orders</span>
          </div>
          <button
            type="button"
            onClick={handleExportCsv}
            disabled={filteredOrders.length === 0}
            className="fx-btn inline-flex items-center justify-center gap-2 rounded-xl border border-secondary/40 bg-secondary-container/70 px-4 py-2.5 text-xs font-semibold text-on-secondary-container transition-colors hover:bg-secondary hover:text-on-secondary disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Download className="h-4 w-4" />
            Export to CSV
          </button>
        </div>
      </motion.section>

      {/* Export / Action Notification */}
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
        aria-label="Orders summary"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
      >
        {summaryMetrics.map((metric, idx) => (
          <MetricCard key={metric.id} metric={metric} index={idx} />
        ))}
      </section>

      {/* Search & Filters */}
      <section
        aria-label="Search and filter orders"
        className="glass-card flex flex-col gap-3 p-4 lg:flex-row lg:items-center lg:justify-between"
      >
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by Order ID or Customer Name..."
            className="w-full rounded-xl border border-white/[0.08] bg-[#080D1B]/80 py-2.5 pl-10 pr-4 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none sm:text-sm"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative flex items-center">
            <Filter className="pointer-events-none absolute left-3 h-3.5 w-3.5 text-[#00D4FF]" />
            <select
              value={orderStatusFilter}
              onChange={(e) =>
                setOrderStatusFilter(e.target.value as "All" | OrderStatus)
              }
              aria-label="Filter by order status"
              className="rounded-xl border border-white/[0.08] bg-[#080D1B]/80 py-2.5 pl-9 pr-8 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none sm:text-sm"
            >
              {ORDER_STATUS_OPTIONS.map((status) => (
                <option key={status} value={status} className="bg-[#10182B]">
                  {status === "All" ? "Order Status: All" : status}
                </option>
              ))}
            </select>
          </div>

          <select
            value={paymentFilter}
            onChange={(e) =>
              setPaymentFilter(e.target.value as "All" | OrderPaymentStatus)
            }
            aria-label="Filter by payment status"
            className="rounded-xl border border-white/[0.08] bg-[#080D1B]/80 px-3.5 py-2.5 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none sm:text-sm"
          >
            {PAYMENT_STATUS_OPTIONS.map((p) => (
              <option key={p} value={p} className="bg-[#10182B]">
                {p === "All" ? "Payment: All" : p}
              </option>
            ))}
          </select>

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
      {filteredOrders.length === 0 ? (
        <div className="glass-card flex flex-col items-center justify-center px-6 py-14 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-[#3987FF]/30 bg-[#3987FF]/10">
            <SearchX className="h-6 w-6 text-[#00D4FF]" />
          </div>
          <h3 className="mt-4 text-base font-semibold text-white">
            No matching orders found
          </h3>
          <p className="mt-1 max-w-sm text-xs text-slate-400">
            Adjust your Order ID search or status filters to view matching
            orders.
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
          {/* Desktop Orders Table */}
          <div className="glass-card hidden overflow-hidden md:block">
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left text-sm">
                <thead>
                  <tr className="border-b border-white/[0.08] bg-[#080D1B]/60 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    <th className="px-4 py-3.5">Order ID</th>
                    <th className="px-4 py-3.5">Customer</th>
                    <th className="px-4 py-3.5">Product</th>
                    <th className="px-4 py-3.5">Quantity</th>
                    <th className="px-4 py-3.5">Total Amount</th>
                    <th className="px-4 py-3.5">Order Date</th>
                    <th className="px-4 py-3.5">Payment Status</th>
                    <th className="px-4 py-3.5">Order Status</th>
                    <th className="px-4 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/[0.06]">
                  {filteredOrders.map((order) => (
                    <tr
                      key={order.id}
                      onClick={() => setSelectedOrderId(order.id)}
                      className="cursor-pointer transition-colors hover:bg-white/[0.03]"
                    >
                      <td className="px-4 py-4 font-mono text-xs font-semibold text-[#00D4FF]">
                        {order.id}
                      </td>
                      <td className="px-4 py-4">
                        <p className="font-semibold text-white">
                          {order.customerName}
                        </p>
                        <p className="text-xs text-slate-400">
                          {order.businessName}
                        </p>
                      </td>
                      <td className="px-4 py-4 text-xs text-slate-200">
                        {order.product}
                      </td>
                      <td className="px-4 py-4 text-xs text-slate-300">
                        {order.quantity} {order.unit}
                      </td>
                      <td className="px-4 py-4 text-xs font-bold text-white">
                        {formatINR(order.totalAmount)}
                      </td>
                      <td className="px-4 py-4 text-xs text-slate-400">
                        {order.orderDate}
                      </td>
                      <td className="px-4 py-4">
                        <PaymentStatusBadge status={order.paymentStatus} />
                      </td>
                      <td className="px-4 py-4">
                        <OrderStatusBadge status={order.orderStatus} />
                      </td>
                      <td className="px-4 py-4 text-right">
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            setSelectedOrderId(order.id);
                          }}
                          className="inline-flex items-center gap-1.5 rounded-xl border border-[#3987FF]/35 bg-[#3987FF]/15 px-3 py-1.5 text-xs font-semibold text-[#00D4FF] transition-all hover:border-[#00D4FF]/60 hover:bg-[#3987FF]/25 hover:text-white"
                        >
                          <Eye className="h-3.5 w-3.5" />
                          View
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Mobile Orders Cards */}
          <div className="space-y-3 md:hidden">
            {filteredOrders.map((order) => (
              <div
                key={order.id}
                onClick={() => setSelectedOrderId(order.id)}
                className="glass-card cursor-pointer space-y-3 p-4"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="font-mono text-xs font-semibold text-[#00D4FF]">
                      {order.id}
                    </span>
                    <p className="text-sm font-semibold text-white">
                      {order.customerName}
                    </p>
                    <p className="text-xs text-slate-400">
                      {order.businessName}
                    </p>
                  </div>
                  <OrderStatusBadge status={order.orderStatus} />
                </div>

                <div className="flex items-center justify-between text-xs text-slate-300">
                  <span>
                    {order.product} ({order.quantity} {order.unit})
                  </span>
                  <span className="font-bold text-white">
                    {formatINR(order.totalAmount)}
                  </span>
                </div>

                <div className="flex items-center justify-between border-t border-white/[0.06] pt-3">
                  <PaymentStatusBadge status={order.paymentStatus} />
                  <span className="text-[11px] text-slate-400">
                    {order.orderDate}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {/* Order Details Modal */}
      <OrderDetailModal
        order={selectedOrder}
        onClose={() => setSelectedOrderId(null)}
        onUpdateStatus={handleUpdateOrderStatus}
      />
    </div>
  );
}
