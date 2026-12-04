"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Calendar,
  CheckCircle2,
  FileText,
  MessageSquare,
  PackageCheck,
  Phone,
  Send,
  Sparkles,
  StickyNote,
  X,
  XCircle,
} from "lucide-react";
import { LeadStatusBadge } from "@/components/leads/LeadStatusBadge";
import { formatINR } from "@/data/dashboardAnalytics";
import type { Lead, LeadStatus } from "@/types/leads";

interface LeadDetailModalProps {
  lead: Lead | null;
  onClose: () => void;
  onSendMessage: (leadId: string, text: string) => void;
  onUpdateStatus: (leadId: string, status: LeadStatus) => void;
  onAddNote: (leadId: string, note: string) => void;
}

export function LeadDetailModal({
  lead,
  onClose,
  onSendMessage,
  onUpdateStatus,
  onAddNote,
}: LeadDetailModalProps) {
  const [messageInput, setMessageInput] = useState("");
  const [showNoteInput, setShowNoteInput] = useState(false);
  const [noteInput, setNoteInput] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);

  useEffect(() => {
    setMessageInput("");
    setShowNoteInput(false);
    setNoteInput("");
    setFeedback(null);
  }, [lead?.id]);

  if (!lead) return null;

  const handleSendChat = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = messageInput.trim();
    if (!trimmed) return;
    onSendMessage(lead.id, trimmed);
    setMessageInput("");
  };

  const handleSaveNote = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = noteInput.trim();
    if (!trimmed) return;
    onAddNote(lead.id, trimmed);
    setNoteInput("");
    setShowNoteInput(false);
    setFeedback("Internal note saved to lead.");
  };

  const handleSendQuote = () => {
    onUpdateStatus(lead.id, "Quoted");
    setFeedback("Quote sent (mock) — lead status updated to Quoted.");
  };

  const handleMarkLost = () => {
    onUpdateStatus(lead.id, "Lost");
    setFeedback("Lead marked as Lost.");
  };

  const handleConvertToOrder = () => {
    onUpdateStatus(lead.id, "Ordered");
    setFeedback(
      "Lead converted to Order (mock) — ready for Stage 5 Orders & Approvals."
    );
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="lead-modal-title"
    >
      <motion.div
        initial={{ opacity: 0, scale: 0.97, y: 8 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.2 }}
        className="relative flex max-h-[92vh] w-full max-w-4xl flex-col overflow-hidden rounded-2xl border border-outline-variant bg-surface-container shadow-2xl"
      >
        {/* Modal Header */}
        <div className="flex items-start justify-between gap-4 border-b border-white/[0.08] bg-[#080D1B]/80 px-5 py-4 sm:px-6">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2.5">
              <h2
                id="lead-modal-title"
                className="text-lg font-bold text-white sm:text-xl"
              >
                {lead.customerName}
              </h2>
              <LeadStatusBadge status={lead.status} />
            </div>
            <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-slate-400">
              <span>{lead.businessName}</span>
              <span className="flex items-center gap-1 font-mono text-slate-300">
                <Phone className="h-3.5 w-3.5 text-[#3987FF]" />
                {lead.phone}
              </span>
              <span className="flex items-center gap-1">
                <Calendar className="h-3.5 w-3.5 text-[#8B5CF6]" />
                Last contact: {lead.lastContactDate}
              </span>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-2 text-slate-400 transition-colors hover:text-white"
            aria-label="Close lead details"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Action Feedback Banner */}
        {feedback && (
          <div className="flex items-center gap-2 border-b border-[#00D4FF]/25 bg-[#00D4FF]/10 px-5 py-2.5 text-xs font-medium text-[#00D4FF] sm:px-6">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>{feedback}</span>
          </div>
        )}

        {/* Modal Body */}
        <div className="grid flex-1 grid-cols-1 gap-5 overflow-y-auto p-5 sm:p-6 lg:grid-cols-12">
          {/* Left: WhatsApp-Style Chat */}
          <div className="flex flex-col rounded-2xl border border-white/[0.08] bg-[#080D1B]/70 lg:col-span-7">
            <div className="flex items-center justify-between border-b border-white/[0.08] px-4 py-3">
              <div className="flex items-center gap-2">
                <MessageSquare className="h-4 w-4 text-[#00D4FF]" />
                <span className="text-xs font-semibold text-white">
                  WhatsApp Conversation
                </span>
              </div>
              <span className="text-[11px] text-slate-400">
                Interest: {lead.productInterest}
              </span>
            </div>

            <div className="flex-1 space-y-3 overflow-y-auto p-4 max-h-72 sm:max-h-80">
              {lead.messages.map((msg) => {
                const isBusiness = msg.sender === "business";
                return (
                  <div
                    key={msg.id}
                    className={`flex ${
                      isBusiness ? "justify-end" : "justify-start"
                    }`}
                  >
                    <div
                      className={`max-w-[82%] rounded-2xl px-3.5 py-2.5 text-xs leading-relaxed ${
                        isBusiness
                          ? "rounded-br-sm border border-[#3987FF]/35 bg-gradient-to-br from-[#3987FF]/25 to-[#00D4FF]/15 text-white"
                          : "rounded-bl-sm border border-white/[0.08] bg-[#162038] text-slate-200"
                      }`}
                    >
                      <p>{msg.text}</p>
                      <p
                        className={`mt-1 text-[10px] ${
                          isBusiness ? "text-right text-[#67e8f9]" : "text-slate-400"
                        }`}
                      >
                        {msg.timestamp}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>

            <form
              onSubmit={handleSendChat}
              className="flex items-center gap-2 border-t border-white/[0.08] p-3"
            >
              <input
                type="text"
                value={messageInput}
                onChange={(e) => setMessageInput(e.target.value)}
                placeholder="Type a WhatsApp reply..."
                className="flex-1 rounded-xl border border-white/[0.08] bg-[#10182B] px-3.5 py-2 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none"
              />
              <button
                type="submit"
                className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-[#3987FF] to-[#00D4FF] px-3.5 py-2 text-xs font-semibold text-white transition-opacity hover:opacity-90"
              >
                <Send className="h-3.5 w-3.5" />
                Send
              </button>
            </form>
          </div>

          {/* Right: AI Quote Draft, Actions & Notes */}
          <div className="flex flex-col gap-4 lg:col-span-5">
            {/* AI-Generated Quote Draft */}
            <div className="rounded-2xl border border-[#8B5CF6]/30 bg-gradient-to-br from-[#8B5CF6]/10 via-[#080D1B]/80 to-[#3987FF]/10 p-4">
              <div className="mb-3 flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#c4b5fd]">
                  <Sparkles className="h-3.5 w-3.5 text-[#00D4FF]" />
                  AI-Generated Quote Draft
                </span>
                <FileText className="h-4 w-4 text-slate-400" />
              </div>

              {lead.quoteDraft ? (
                <div className="space-y-2 text-xs">
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-400">Product</span>
                    <span className="text-right font-medium text-white">
                      {lead.quoteDraft.productName}
                    </span>
                  </div>
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-400">Quantity</span>
                    <span className="font-medium text-slate-200">
                      {lead.quoteDraft.quantity} {lead.quoteDraft.unit}
                    </span>
                  </div>
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-400">Unit Price</span>
                    <span className="font-medium text-slate-200">
                      {formatINR(lead.quoteDraft.unitPrice)}
                    </span>
                  </div>
                  <div className="flex justify-between gap-2">
                    <span className="text-slate-400">GST</span>
                    <span className="font-medium text-slate-200">
                      {lead.quoteDraft.gstPercent}%
                    </span>
                  </div>
                  <div className="flex justify-between gap-2 border-t border-white/[0.08] pt-2 text-sm font-bold">
                    <span className="text-slate-200">Total Amount</span>
                    <span className="text-[#00D4FF]">
                      {formatINR(lead.quoteDraft.totalAmount)}
                    </span>
                  </div>
                </div>
              ) : (
                <p className="text-xs text-slate-400">
                  No AI quote draft generated for this enquiry yet.
                </p>
              )}

              {/* Action Buttons */}
              <div className="mt-4 grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={handleSendQuote}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-[#3987FF]/40 bg-[#3987FF]/20 px-3 py-2 text-xs font-semibold text-white transition-colors hover:bg-[#3987FF]/35"
                >
                  <Send className="h-3.5 w-3.5 text-[#00D4FF]" />
                  Send Quote
                </button>
                <button
                  type="button"
                  onClick={handleConvertToOrder}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-[#00D4FF]/40 bg-[#00D4FF]/15 px-3 py-2 text-xs font-semibold text-[#00D4FF] transition-colors hover:bg-[#00D4FF]/25"
                >
                  <PackageCheck className="h-3.5 w-3.5" />
                  Convert to Order
                </button>
                <button
                  type="button"
                  onClick={handleMarkLost}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3 py-2 text-xs font-semibold text-rose-300 transition-colors hover:bg-rose-500/20"
                >
                  <XCircle className="h-3.5 w-3.5" />
                  Mark Lost
                </button>
                <button
                  type="button"
                  onClick={() => setShowNoteInput((prev) => !prev)}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-white/[0.1] bg-white/[0.04] px-3 py-2 text-xs font-semibold text-slate-200 transition-colors hover:bg-white/[0.08]"
                >
                  <StickyNote className="h-3.5 w-3.5 text-[#8B5CF6]" />
                  Add Note
                </button>
              </div>
            </div>

            {/* Notes Section */}
            <div className="rounded-2xl border border-white/[0.08] bg-[#080D1B]/60 p-4">
              <p className="mb-2 text-xs font-semibold text-white">
                Internal Notes
              </p>

              {showNoteInput && (
                <form onSubmit={handleSaveNote} className="mb-3 space-y-2">
                  <textarea
                    rows={2}
                    value={noteInput}
                    onChange={(e) => setNoteInput(e.target.value)}
                    placeholder="Add follow-up reminder or buyer preference..."
                    className="w-full rounded-xl border border-white/[0.1] bg-[#10182B] p-2.5 text-xs text-white placeholder-slate-500 focus:border-[#8B5CF6] focus:outline-none"
                  />
                  <div className="flex justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setShowNoteInput(false)}
                      className="rounded-lg px-2.5 py-1 text-xs text-slate-400 hover:text-white"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      className="rounded-lg bg-[#8B5CF6] px-3 py-1 text-xs font-semibold text-white hover:opacity-90"
                    >
                      Save Note
                    </button>
                  </div>
                </form>
              )}

              {lead.notes.length > 0 ? (
                <ul className="space-y-1.5 text-xs text-slate-300">
                  {lead.notes.map((note, idx) => (
                    <li
                      key={`${lead.id}-note-${idx}`}
                      className="rounded-lg border border-white/[0.05] bg-[#10182B]/70 px-3 py-2"
                    >
                      {note}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-slate-500">No notes added yet.</p>
              )}
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
