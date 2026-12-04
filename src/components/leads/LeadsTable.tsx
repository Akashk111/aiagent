"use client";

import { Eye, Phone, SearchX } from "lucide-react";
import { LeadStatusBadge } from "@/components/leads/LeadStatusBadge";
import type { Lead } from "@/types/leads";

interface LeadsTableProps {
  leads: Lead[];
  onViewLead: (lead: Lead) => void;
  onClearFilters: () => void;
}

export function LeadsTable({
  leads,
  onViewLead,
  onClearFilters,
}: LeadsTableProps) {
  if (leads.length === 0) {
    return (
      <div className="glass-card flex flex-col items-center justify-center px-6 py-14 text-center">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-[#3987FF]/30 bg-[#3987FF]/10">
          <SearchX className="h-6 w-6 text-[#00D4FF]" />
        </div>
        <h3 className="mt-4 text-base font-semibold text-white">
          No matching leads found
        </h3>
        <p className="mt-1 max-w-sm text-xs leading-relaxed text-slate-400">
          Try adjusting your customer name, phone number search, or status
          filter to see all active enquiries.
        </p>
        <button
          type="button"
          onClick={onClearFilters}
          className="mt-5 rounded-xl border border-[#3987FF]/40 bg-[#3987FF]/15 px-4 py-2 text-xs font-semibold text-[#00D4FF] transition-colors hover:bg-[#3987FF]/25"
        >
          Clear Filters
        </button>
      </div>
    );
  }

  return (
    <>
      {/* Desktop Table */}
      <div className="glass-card hidden overflow-hidden md:block">
        <div className="overflow-x-auto">
          <table className="w-full border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-white/[0.08] bg-[#080D1B]/60 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                <th className="px-5 py-3.5">Customer Name</th>
                <th className="px-5 py-3.5">Phone Number</th>
                <th className="px-5 py-3.5">Product Interest</th>
                <th className="px-5 py-3.5">Status</th>
                <th className="px-5 py-3.5">Last Contact Date</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.06]">
              {leads.map((lead) => (
                <tr
                  key={lead.id}
                  className="transition-colors hover:bg-white/[0.03]"
                >
                  <td className="px-5 py-4">
                    <p className="font-semibold text-white">
                      {lead.customerName}
                    </p>
                    <p className="text-xs text-slate-400">
                      {lead.businessName}
                    </p>
                  </td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-300">
                    {lead.phone}
                  </td>
                  <td className="px-5 py-4 text-xs font-medium text-slate-200">
                    {lead.productInterest}
                  </td>
                  <td className="px-5 py-4">
                    <LeadStatusBadge status={lead.status} />
                  </td>
                  <td className="px-5 py-4 text-xs text-slate-400">
                    {lead.lastContactDate}
                  </td>
                  <td className="px-5 py-4 text-right">
                    <button
                      type="button"
                      onClick={() => onViewLead(lead)}
                      className="fx-btn inline-flex items-center gap-1.5 rounded-xl border border-primary/40 bg-primary-container/70 px-3 py-1.5 text-xs font-semibold text-on-primary-container transition-all hover:bg-primary hover:text-on-primary"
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

      {/* Mobile Card List */}
      <div className="space-y-3 md:hidden">
        {leads.map((lead) => (
          <div key={lead.id} className="glass-card space-y-3 p-4">
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-white">
                  {lead.customerName}
                </p>
                <p className="text-xs text-slate-400">{lead.businessName}</p>
              </div>
              <LeadStatusBadge status={lead.status} />
            </div>

            <div className="space-y-1 text-xs text-slate-300">
              <p className="flex items-center gap-1.5 font-mono text-slate-400">
                <Phone className="h-3.5 w-3.5 text-[#3987FF]" />
                {lead.phone}
              </p>
              <p className="text-slate-200">{lead.productInterest}</p>
            </div>

            <div className="flex items-center justify-between border-t border-white/[0.06] pt-3">
              <span className="text-[11px] text-slate-400">
                Last contact: {lead.lastContactDate}
              </span>
              <button
                type="button"
                onClick={() => onViewLead(lead)}
                className="inline-flex items-center gap-1.5 rounded-xl border border-[#3987FF]/35 bg-[#3987FF]/15 px-3 py-1.5 text-xs font-semibold text-[#00D4FF]"
              >
                <Eye className="h-3.5 w-3.5" />
                View
              </button>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}
