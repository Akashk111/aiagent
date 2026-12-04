"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  Clock,
  Edit3,
  Phone,
  Sparkles,
  X,
  XCircle,
} from "lucide-react";
import { ApprovalStatusBadge } from "@/components/approvals/ApprovalStatusBadge";
import { formatINR } from "@/data/dashboardAnalytics";
import type { ApprovalRequest } from "@/types/operations";

interface ApprovalDetailModalProps {
  request: ApprovalRequest | null;
  onClose: () => void;
  onApprove: (id: string) => void;
  onReject: (id: string, reason: string) => void;
  onModify: (
    id: string,
    quantity: number,
    unitPrice: number,
    proposedAmount: number
  ) => void;
}

export function ApprovalDetailModal({
  request,
  onClose,
  onApprove,
  onReject,
  onModify,
}: ApprovalDetailModalProps) {
  const [mode, setMode] = useState<"view" | "reject" | "modify">("view");
  const [rejectReason, setRejectReason] = useState("");
  const [editQty, setEditQty] = useState("");
  const [editUnitPrice, setEditUnitPrice] = useState("");
  const [editTotal, setEditTotal] = useState("");

  useEffect(() => {
    if (request) {
      setMode("view");
      setRejectReason("");
      setEditQty(String(request.quantity));
      setEditUnitPrice(String(request.unitPrice));
      setEditTotal(String(request.proposedAmount));
    }
  }, [request]);

  if (!request) return null;

  const handleQtyOrPriceChange = (nextQtyStr: string, nextPriceStr: string) => {
    setEditQty(nextQtyStr);
    setEditUnitPrice(nextPriceStr);
    const q = Number(nextQtyStr);
    const p = Number(nextPriceStr);
    if (!Number.isNaN(q) && !Number.isNaN(p) && q >= 0 && p >= 0) {
      setEditTotal(String(Math.round(q * p)));
    }
  };

  const handleRejectSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const reason = rejectReason.trim();
    if (!reason) return;
    onReject(request.id, reason);
    onClose();
  };

  const handleModifySubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = Number(editQty);
    const p = Number(editUnitPrice);
    const t = Number(editTotal);
    if (
      Number.isNaN(q) ||
      Number.isNaN(p) ||
      Number.isNaN(t) ||
      q <= 0 ||
      p <= 0 ||
      t <= 0
    ) {
      return;
    }
    onModify(request.id, q, p, t);
    onClose();
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="approval-modal-title"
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
                {request.id}
              </span>
              <ApprovalStatusBadge status={request.status} />
            </div>
            <h2
              id="approval-modal-title"
              className="text-lg font-bold text-white"
            >
              {request.customerName} — {request.businessName}
            </h2>
            <p className="flex items-center gap-1.5 font-mono text-xs text-slate-400">
              <Phone className="h-3.5 w-3.5 text-[#3987FF]" />
              {request.phone}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-2 text-slate-400 transition-colors hover:text-white"
            aria-label="Close approval details"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 space-y-4 overflow-y-auto p-5 sm:p-6">
          {/* Product & Financial Breakdown */}
          <div className="grid grid-cols-2 gap-3 rounded-2xl border border-white/[0.08] bg-[#080D1B]/70 p-4 sm:grid-cols-4">
            <div className="col-span-2 sm:col-span-4">
              <p className="text-[11px] uppercase tracking-wider text-slate-400">
                Product Details
              </p>
              <p className="mt-0.5 text-sm font-semibold text-white">
                {request.product}
              </p>
            </div>
            <div>
              <p className="text-[11px] text-slate-400">Quantity</p>
              <p className="text-sm font-semibold text-white">
                {request.quantity} {request.unit}
              </p>
            </div>
            <div>
              <p className="text-[11px] text-slate-400">Unit Price</p>
              <p className="text-sm font-semibold text-white">
                {formatINR(request.unitPrice)}
              </p>
            </div>
            <div>
              <p className="text-[11px] text-slate-400">Total Amount</p>
              <p className="text-sm font-bold text-[#00D4FF]">
                {formatINR(request.proposedAmount)}
              </p>
            </div>
            <div>
              <p className="text-[11px] text-slate-400">Request Date</p>
              <p className="text-sm font-medium text-slate-200">
                {request.requestDate}
              </p>
            </div>
          </div>

          {/* AI Recommendation & Reason */}
          <div className="space-y-3 rounded-2xl border border-[#8B5CF6]/30 bg-gradient-to-br from-[#8B5CF6]/10 via-[#080D1B]/70 to-[#3987FF]/10 p-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-[#c4b5fd]">
              <Sparkles className="h-4 w-4 text-[#00D4FF]" />
              <span>AI-Generated Recommendation</span>
            </div>
            <p className="text-xs leading-relaxed text-slate-200">
              {request.aiRecommendation}
            </p>
            <div className="border-t border-white/[0.08] pt-2.5">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Reason for Approval
              </p>
              <p className="mt-1 text-xs text-slate-300">
                {request.reasonForApproval}
              </p>
            </div>
            {request.rejectionReason && (
              <div className="border-t border-rose-500/20 pt-2.5">
                <p className="text-[11px] font-semibold uppercase tracking-wider text-rose-300">
                  Rejection Reason
                </p>
                <p className="mt-1 text-xs text-rose-200">
                  {request.rejectionReason}
                </p>
              </div>
            )}
          </div>

          {/* Request History */}
          <div className="rounded-2xl border border-white/[0.08] bg-[#080D1B]/60 p-4">
            <p className="mb-2.5 flex items-center gap-1.5 text-xs font-semibold text-white">
              <Clock className="h-3.5 w-3.5 text-[#3987FF]" />
              Request History
            </p>
            <ul className="space-y-2">
              {request.history.map((entry, idx) => (
                <li
                  key={`${request.id}-hist-${idx}`}
                  className="flex items-center justify-between gap-2 text-xs"
                >
                  <span className="text-slate-300">{entry.event}</span>
                  <span className="shrink-0 text-[11px] text-slate-500">
                    {entry.timestamp}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          {/* Reject Form */}
          {mode === "reject" && (
            <form
              onSubmit={handleRejectSubmit}
              className="space-y-3 rounded-2xl border border-rose-500/35 bg-rose-500/10 p-4"
            >
              <label className="block text-xs font-semibold text-rose-200">
                Reason for Rejection
              </label>
              <textarea
                rows={2}
                required
                value={rejectReason}
                onChange={(e) => setRejectReason(e.target.value)}
                placeholder="Enter reason (e.g., margin below threshold, out of stock)..."
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] p-2.5 text-xs text-white placeholder-slate-500 focus:border-rose-400 focus:outline-none"
              />
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setMode("view")}
                  className="rounded-xl px-3 py-1.5 text-xs text-slate-300 hover:text-white"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-rose-500 px-4 py-1.5 text-xs font-semibold text-white hover:bg-rose-600"
                >
                  Confirm Reject
                </button>
              </div>
            </form>
          )}

          {/* Modify Form */}
          {mode === "modify" && (
            <form
              onSubmit={handleModifySubmit}
              className="space-y-3 rounded-2xl border border-[#3987FF]/40 bg-[#3987FF]/10 p-4"
            >
              <p className="text-xs font-semibold text-[#00D4FF]">
                Modify Request Terms
              </p>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
                <div>
                  <label className="mb-1 block text-[11px] text-slate-300">
                    Quantity ({request.unit})
                  </label>
                  <input
                    type="number"
                    min={1}
                    required
                    value={editQty}
                    onChange={(e) =>
                      handleQtyOrPriceChange(e.target.value, editUnitPrice)
                    }
                    className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3 py-2 text-xs text-white focus:border-[#3987FF] focus:outline-none"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-[11px] text-slate-300">
                    Unit Price (₹)
                  </label>
                  <input
                    type="number"
                    min={1}
                    required
                    value={editUnitPrice}
                    onChange={(e) =>
                      handleQtyOrPriceChange(editQty, e.target.value)
                    }
                    className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3 py-2 text-xs text-white focus:border-[#3987FF] focus:outline-none"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-[11px] text-slate-300">
                    Total Amount (₹)
                  </label>
                  <input
                    type="number"
                    min={1}
                    required
                    value={editTotal}
                    onChange={(e) => setEditTotal(e.target.value)}
                    className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3 py-2 text-xs text-white focus:border-[#3987FF] focus:outline-none"
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setMode("view")}
                  className="rounded-xl px-3 py-1.5 text-xs text-slate-300 hover:text-white"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-gradient-to-r from-[#3987FF] to-[#00D4FF] px-4 py-1.5 text-xs font-semibold text-white"
                >
                  Save Changes
                </button>
              </div>
            </form>
          )}
        </div>

        {/* Footer Actions */}
        {mode === "view" && (
          <div className="flex flex-wrap items-center justify-end gap-2.5 border-t border-white/[0.08] bg-[#080D1B]/80 px-5 py-3.5 sm:px-6">
            <button
              type="button"
              onClick={() => setMode("modify")}
              className="inline-flex items-center gap-1.5 rounded-xl border border-[#3987FF]/40 bg-[#3987FF]/15 px-3.5 py-2 text-xs font-semibold text-[#60a5fa] transition-colors hover:bg-[#3987FF]/25"
            >
              <Edit3 className="h-3.5 w-3.5" />
              Modify
            </button>
            <button
              type="button"
              onClick={() => setMode("reject")}
              className="inline-flex items-center gap-1.5 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3.5 py-2 text-xs font-semibold text-rose-300 transition-colors hover:bg-rose-500/20"
            >
              <XCircle className="h-3.5 w-3.5" />
              Reject
            </button>
            <button
              type="button"
              onClick={() => {
                onApprove(request.id);
                onClose();
              }}
              className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-[#3987FF] to-[#00D4FF] px-4 py-2 text-xs font-semibold text-white transition-opacity hover:opacity-90"
            >
              <CheckCircle2 className="h-3.5 w-3.5" />
              Approve
            </button>
          </div>
        )}
      </motion.div>
    </div>
  );
}
