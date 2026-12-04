"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  Clock,
  Edit3,
  Eye,
  RefreshCw,
  XCircle,
} from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { ApprovalStatusBadge } from "@/components/approvals/ApprovalStatusBadge";
import { ApprovalDetailModal } from "@/components/approvals/ApprovalDetailModal";
import { useApprovals } from "@/context/ApprovalsContext";
import { formatINR } from "@/data/dashboardAnalytics";
import type { DashboardMetric } from "@/types/navigation";

export default function ApprovalsPage() {
  const {
    approvals,
    lastSyncedLabel,
    approveRequest,
    rejectRequest,
    modifyRequest,
  } = useApprovals();

  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [toast, setToast] = useState<string | null>(null);

  const selectedRequest = useMemo(
    () => approvals.find((a) => a.id === selectedId) ?? null,
    [approvals, selectedId]
  );

  const summaryMetrics: DashboardMetric[] = useMemo(() => {
    const pending = approvals.filter((a) => a.status === "Pending").length;
    const approved = approvals.filter((a) => a.status === "Approved").length;
    const rejected = approvals.filter((a) => a.status === "Rejected").length;
    const modified = approvals.filter((a) => a.status === "Modified").length;

    return [
      {
        id: "pending-approvals",
        title: "Total Pending Approvals",
        value: String(pending).padStart(2, "0"),
        trendLabel: "Action required",
        subtitle: "AI drafts awaiting sign-off",
        accent: "purple",
        icon: Clock,
      },
      {
        id: "approved-today",
        title: "Approved Today",
        value: String(approved).padStart(2, "0"),
        trendLabel: "Ready for dispatch",
        subtitle: "Cleared by operations lead",
        accent: "cyan",
        icon: CheckCircle2,
      },
      {
        id: "rejected-requests",
        title: "Rejected Requests",
        value: String(rejected).padStart(2, "0"),
        trendLabel: "Margin protected",
        subtitle: "Declined with reason",
        accent: "amber",
        icon: XCircle,
      },
      {
        id: "modified-requests",
        title: "Modified Requests",
        value: String(modified).padStart(2, "0"),
        trendLabel: "Updated terms",
        subtitle: "Quantity or rate adjusted",
        accent: "blue",
        icon: Edit3,
      },
    ];
  }, [approvals]);

  const handleApprove = (id: string) => {
    approveRequest(id);
    setToast(`Request ${id} approved and queued for customer dispatch.`);
  };

  const handleReject = (id: string, reason: string) => {
    rejectRequest(id, reason);
    setToast(`Request ${id} rejected.`);
  };

  const handleModify = (
    id: string,
    qty: number,
    unitPrice: number,
    total: number
  ) => {
    modifyRequest(id, qty, unitPrice, total);
    setToast(`Request ${id} modified to ${formatINR(total)}.`);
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
            Human-in-the-Loop Approvals
          </h2>
          <p className="text-sm text-on-surface-variant">
            Review, approve, modify, or reject AI-drafted quotes and purchase
            orders.
          </p>
        </div>

        <div className="inline-flex items-center gap-2 self-start rounded-full border border-secondary/35 bg-surface-container-low px-3.5 py-1.5 font-mono text-xs text-on-surface-variant sm:self-auto">
          <RefreshCw className="h-3.5 w-3.5 text-secondary" />
          <span>{lastSyncedLabel}</span>
        </div>
      </motion.section>

      {/* Action Confirmation Notification */}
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
        aria-label="Approvals summary"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
      >
        {summaryMetrics.map((metric, idx) => (
          <MetricCard key={metric.id} metric={metric} index={idx} />
        ))}
      </section>

      {/* Desktop Approvals Table */}
      <div className="glass-card hidden overflow-hidden md:block">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-white/[0.08] bg-[#080D1B]/60 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                <th className="px-4 py-3.5">Request ID</th>
                <th className="px-4 py-3.5">Customer Name</th>
                <th className="px-4 py-3.5">Product</th>
                <th className="px-4 py-3.5">Quantity</th>
                <th className="px-4 py-3.5">Proposed Amount</th>
                <th className="px-4 py-3.5">Request Date</th>
                <th className="px-4 py-3.5">Status</th>
                <th className="px-4 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.06]">
              {approvals.map((req) => (
                <tr
                  key={req.id}
                  className="transition-colors hover:bg-white/[0.03]"
                >
                  <td className="px-4 py-4 font-mono text-xs font-semibold text-[#00D4FF]">
                    {req.id}
                  </td>
                  <td className="px-4 py-4">
                    <p className="font-semibold text-white">
                      {req.customerName}
                    </p>
                    <p className="text-xs text-slate-400">{req.businessName}</p>
                  </td>
                  <td className="px-4 py-4 text-xs text-slate-200">
                    {req.product}
                  </td>
                  <td className="px-4 py-4 text-xs text-slate-300">
                    {req.quantity} {req.unit}
                  </td>
                  <td className="px-4 py-4 text-xs font-bold text-white">
                    {formatINR(req.proposedAmount)}
                  </td>
                  <td className="px-4 py-4 text-xs text-slate-400">
                    {req.requestDate}
                  </td>
                  <td className="px-4 py-4">
                    <ApprovalStatusBadge status={req.status} />
                  </td>
                  <td className="px-4 py-4 text-right">
                    <button
                      type="button"
                      onClick={() => setSelectedId(req.id)}
                      className="fx-btn inline-flex items-center gap-1.5 rounded-xl border border-primary/40 bg-primary-container/70 px-3 py-1.5 text-xs font-semibold text-on-primary-container transition-all hover:bg-primary hover:text-on-primary"
                    >
                      <Eye className="h-3.5 w-3.5" />
                      View Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Mobile Approvals Cards */}
      <div className="space-y-3 md:hidden">
        {approvals.map((req) => (
          <div key={req.id} className="glass-card space-y-3 p-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="font-mono text-xs font-semibold text-[#00D4FF]">
                  {req.id}
                </span>
                <p className="text-sm font-semibold text-white">
                  {req.customerName}
                </p>
                <p className="text-xs text-slate-400">{req.businessName}</p>
              </div>
              <ApprovalStatusBadge status={req.status} />
            </div>
            <div className="flex items-center justify-between text-xs text-slate-300">
              <span>
                {req.product} ({req.quantity} {req.unit})
              </span>
              <span className="font-bold text-white">
                {formatINR(req.proposedAmount)}
              </span>
            </div>
            <div className="flex items-center justify-between border-t border-white/[0.06] pt-3">
              <span className="text-[11px] text-slate-400">
                {req.requestDate}
              </span>
              <button
                type="button"
                onClick={() => setSelectedId(req.id)}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#3987FF]/35 bg-[#3987FF]/15 px-3 py-1.5 text-xs font-semibold text-[#00D4FF]"
              >
                <Eye className="h-3.5 w-3.5" />
                View Details
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Detail & Action Modal */}
      <ApprovalDetailModal
        request={selectedRequest}
        onClose={() => setSelectedId(null)}
        onApprove={handleApprove}
        onReject={handleReject}
        onModify={handleModify}
      />
    </div>
  );
}
