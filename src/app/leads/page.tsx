"use client";

import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  FileText,
  Filter,
  RotateCcw,
  Search,
  Sparkles,
  Users,
} from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { LeadsTable } from "@/components/leads/LeadsTable";
import { LeadDetailModal } from "@/components/leads/LeadDetailModal";
import { INITIAL_MOCK_LEADS, LEAD_STATUS_OPTIONS } from "@/data/mockLeads";
import type { Lead, LeadStatus } from "@/types/leads";
import type { DashboardMetric } from "@/types/navigation";

export default function LeadsPage() {
  const [leads, setLeads] = useState<Lead[]>(INITIAL_MOCK_LEADS);
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<"All" | LeadStatus>("All");
  const [selectedLeadId, setSelectedLeadId] = useState<string | null>(null);

  const selectedLead = useMemo(
    () => leads.find((l) => l.id === selectedLeadId) ?? null,
    [leads, selectedLeadId]
  );

  const filteredLeads = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    return leads.filter((lead) => {
      const matchesStatus =
        statusFilter === "All" || lead.status === statusFilter;
      const matchesQuery =
        query === "" ||
        lead.customerName.toLowerCase().includes(query) ||
        lead.phone.toLowerCase().includes(query) ||
        lead.businessName.toLowerCase().includes(query);
      return matchesStatus && matchesQuery;
    });
  }, [leads, searchQuery, statusFilter]);

  const summaryMetrics: DashboardMetric[] = useMemo(() => {
    const total = leads.length;
    const newCount = leads.filter((l) => l.status === "New").length;
    const quotedCount = leads.filter((l) => l.status === "Quoted").length;
    const convertedCount = leads.filter((l) => l.status === "Ordered").length;

    return [
      {
        id: "total-leads",
        title: "Total Leads",
        value: String(total).padStart(2, "0"),
        trendLabel: "Active pipeline",
        subtitle: "All MSME customer enquiries",
        accent: "blue",
        icon: Users,
      },
      {
        id: "new-leads",
        title: "New Leads",
        value: String(newCount).padStart(2, "0"),
        trendLabel: "Awaiting quote",
        subtitle: "Fresh WhatsApp & web leads",
        accent: "cyan",
        icon: Sparkles,
      },
      {
        id: "quoted-leads",
        title: "Quoted Leads",
        value: String(quotedCount).padStart(2, "0"),
        trendLabel: "Follow-up active",
        subtitle: "GST quotations shared",
        accent: "purple",
        icon: FileText,
      },
      {
        id: "converted-leads",
        title: "Converted Leads",
        value: String(convertedCount).padStart(2, "0"),
        trendLabel: "Ordered",
        subtitle: "Confirmed customer POs",
        accent: "cyan",
        icon: CheckCircle2,
      },
    ];
  }, [leads]);

  const hasActiveFilters = searchQuery.trim() !== "" || statusFilter !== "All";

  const handleClearFilters = () => {
    setSearchQuery("");
    setStatusFilter("All");
  };

  const handleSendMessage = (leadId: string, text: string) => {
    setLeads((prev) =>
      prev.map((lead) =>
        lead.id === leadId
          ? {
              ...lead,
              messages: [
                ...lead.messages,
                {
                  id: `m-${Date.now()}`,
                  sender: "business",
                  text,
                  timestamp: "Just now",
                },
              ],
            }
          : lead
      )
    );
  };

  const handleUpdateStatus = (leadId: string, status: LeadStatus) => {
    setLeads((prev) =>
      prev.map((lead) => (lead.id === leadId ? { ...lead, status } : lead))
    );
  };

  const handleAddNote = (leadId: string, note: string) => {
    setLeads((prev) =>
      prev.map((lead) =>
        lead.id === leadId
          ? { ...lead, notes: [note, ...lead.notes] }
          : lead
      )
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
            Leads &amp; Customer Enquiries
          </h2>
          <p className="text-sm text-on-surface-variant">
            Manage customer enquiries and follow-ups.
          </p>
        </div>
        <div className="inline-flex items-center gap-2 self-start rounded-full border border-primary/40 bg-primary-container/70 px-3.5 py-1.5 text-xs font-medium text-secondary sm:self-auto">
          <Users className="h-3.5 w-3.5" />
          <span className="font-mono tabular-nums">{filteredLeads.length} showing</span>
        </div>
      </motion.section>

      {/* Summary Cards */}
      <section
        aria-label="Leads summary"
        className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4"
      >
        {summaryMetrics.map((metric, idx) => (
          <MetricCard key={metric.id} metric={metric} index={idx} />
        ))}
      </section>

      {/* Search & Status Filters */}
      <section
        aria-label="Search and filter leads"
        className="glass-card flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between"
      >
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by customer name or phone number..."
            className="w-full rounded-xl border border-outline-variant bg-surface-container-low py-2.5 pl-10 pr-4 text-xs text-on-surface placeholder-on-surface-variant/60 focus:border-primary focus:outline-none sm:text-sm"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative flex items-center">
            <Filter className="pointer-events-none absolute left-3 h-3.5 w-3.5 text-[#00D4FF]" />
            <select
              value={statusFilter}
              onChange={(e) =>
                setStatusFilter(e.target.value as "All" | LeadStatus)
              }
              aria-label="Filter leads by status"
              className="rounded-xl border border-white/[0.08] bg-[#080D1B]/80 py-2.5 pl-9 pr-8 text-xs font-medium text-white focus:border-[#3987FF] focus:outline-none sm:text-sm"
            >
              {LEAD_STATUS_OPTIONS.map((status) => (
                <option key={status} value={status} className="bg-[#10182B]">
                  {status === "All" ? "All Statuses" : status}
                </option>
              ))}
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

      {/* Responsive Leads Table */}
      <LeadsTable
        leads={filteredLeads}
        onViewLead={(lead) => setSelectedLeadId(lead.id)}
        onClearFilters={handleClearFilters}
      />

      {/* Lead Details & WhatsApp Modal */}
      <LeadDetailModal
        lead={selectedLead}
        onClose={() => setSelectedLeadId(null)}
        onSendMessage={handleSendMessage}
        onUpdateStatus={handleUpdateStatus}
        onAddNote={handleAddNote}
      />
    </div>
  );
}
