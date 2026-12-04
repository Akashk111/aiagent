"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  Clock,
  MapPin,
  Package,
  Phone,
  X,
} from "lucide-react";
import {
  OrderStatusBadge,
  PaymentStatusBadge,
} from "@/components/orders/OrderStatusBadge";
import { formatINR } from "@/data/dashboardAnalytics";
import type { OrderRecord, OrderStatus } from "@/types/operations";

const UPDATABLE_STATUSES: OrderStatus[] = [
  "Processing",
  "Confirmed",
  "Shipped",
  "Delivered",
  "Cancelled",
];

interface OrderDetailModalProps {
  order: OrderRecord | null;
  onClose: () => void;
  onUpdateStatus: (orderId: string, nextStatus: OrderStatus) => void;
}

export function OrderDetailModal({
  order,
  onClose,
  onUpdateStatus,
}: OrderDetailModalProps) {
  const [selectedStatus, setSelectedStatus] =
    useState<OrderStatus>("Processing");
  const [statusSaved, setStatusSaved] = useState(false);

  useEffect(() => {
    if (order) {
      setSelectedStatus(order.orderStatus);
      setStatusSaved(false);
    }
  }, [order]);

  if (!order) return null;

  const subtotal = order.quantity * order.unitPrice;
  const gstAmount = Math.round((subtotal * order.gstPercent) / 100);

  const handleApplyStatus = () => {
    onUpdateStatus(order.id, selectedStatus);
    setStatusSaved(true);
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="order-modal-title"
    >
      <motion.div
        initial={{ opacity: 0, scale: 0.97, y: 8 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.2 }}
        className="flex max-h-[92vh] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-outline-variant bg-surface-container shadow-2xl"
      >
        {/* Header */}
        <div className="flex items-start justify-between gap-4 border-b border-white/[0.08] bg-[#080D1B]/80 px-5 py-4 sm:px-6">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="font-mono text-xs font-semibold text-[#00D4FF]">
                {order.id}
              </span>
              <OrderStatusBadge status={order.orderStatus} />
              <PaymentStatusBadge status={order.paymentStatus} />
            </div>
            <h2
              id="order-modal-title"
              className="text-lg font-bold text-white"
            >
              {order.customerName} — {order.businessName}
            </h2>
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-400">
              <span className="flex items-center gap-1 font-mono text-slate-300">
                <Phone className="h-3.5 w-3.5 text-[#3987FF]" />
                {order.phone}
              </span>
              <span className="flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5 text-[#8B5CF6]" />
                {order.city}
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-2 text-slate-400 transition-colors hover:text-white"
            aria-label="Close order details"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 space-y-4 overflow-y-auto p-5 sm:p-6">
          {statusSaved && (
            <div className="flex items-center gap-2 rounded-xl border border-[#00D4FF]/30 bg-[#00D4FF]/10 px-3.5 py-2.5 text-xs font-medium text-[#00D4FF]">
              <CheckCircle2 className="h-4 w-4 shrink-0" />
              <span>Order status updated to {order.orderStatus} (mock).</span>
            </div>
          )}

          {/* Product & Price Breakdown */}
          <div className="rounded-2xl border border-white/[0.08] bg-[#080D1B]/70 p-4">
            <div className="mb-3 flex items-center gap-2 text-xs font-semibold text-white">
              <Package className="h-4 w-4 text-[#00D4FF]" />
              <span>Product &amp; Price Breakdown</span>
            </div>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Product</span>
                <span className="font-semibold text-white">
                  {order.product}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Quantity</span>
                <span className="text-slate-200">
                  {order.quantity} {order.unit} × {formatINR(order.unitPrice)}
                </span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">Subtotal</span>
                <span className="text-slate-200">{formatINR(subtotal)}</span>
              </div>
              <div className="flex justify-between gap-2">
                <span className="text-slate-400">
                  GST ({order.gstPercent}%)
                </span>
                <span className="text-slate-200">{formatINR(gstAmount)}</span>
              </div>
              <div className="flex justify-between gap-2 border-t border-white/[0.08] pt-2 text-sm font-bold">
                <span className="text-slate-200">Total Amount</span>
                <span className="text-[#00D4FF]">
                  {formatINR(order.totalAmount)}
                </span>
              </div>
            </div>
          </div>

          {/* Order Timeline */}
          <div className="rounded-2xl border border-white/[0.08] bg-[#080D1B]/60 p-4">
            <p className="mb-3 flex items-center gap-1.5 text-xs font-semibold text-white">
              <Clock className="h-3.5 w-3.5 text-[#8B5CF6]" />
              Order Timeline
            </p>
            <ul className="space-y-2.5">
              {order.timeline.map((step, idx) => (
                <li
                  key={`${order.id}-step-${idx}`}
                  className="flex items-center justify-between gap-3 text-xs"
                >
                  <div className="flex items-center gap-2.5">
                    <span
                      className={`h-2.5 w-2.5 rounded-full ${
                        step.completed
                          ? "bg-[#00D4FF] shadow-glow-cyan"
                          : "bg-slate-600"
                      }`}
                    />
                    <span
                      className={
                        step.completed
                          ? "font-medium text-white"
                          : "text-slate-400"
                      }
                    >
                      {step.label}
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-400">
                    {step.timestamp}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          {/* Update Order Status */}
          <div className="flex flex-col gap-3 rounded-2xl border border-[#3987FF]/30 bg-[#3987FF]/10 p-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <p className="text-xs font-semibold text-white">
                Update Order Status (Mock)
              </p>
              <p className="text-[11px] text-slate-400">
                Simulate fulfillment progress locally
              </p>
            </div>
            <div className="flex items-center gap-2">
              <select
                value={selectedStatus}
                onChange={(e) =>
                  setSelectedStatus(e.target.value as OrderStatus)
                }
                aria-label="Update order status"
                className="rounded-xl border border-white/[0.1] bg-[#080D1B] px-3 py-2 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none"
              >
                {UPDATABLE_STATUSES.map((st) => (
                  <option key={st} value={st} className="bg-[#10182B]">
                    {st}
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={handleApplyStatus}
                className="rounded-xl bg-gradient-to-r from-[#3987FF] to-[#00D4FF] px-4 py-2 text-xs font-semibold text-white transition-opacity hover:opacity-90"
              >
                Update
              </button>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
