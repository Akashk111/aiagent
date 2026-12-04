"use client";

import { motion } from "framer-motion";
import {
  Activity,
  CheckSquare,
  IndianRupee,
  MessageSquareText,
  ShoppingCart,
} from "lucide-react";
import { RECENT_ACTIVITIES } from "@/data/dashboardAnalytics";
import type { ActivityCategory } from "@/types/analytics";

const CATEGORY_ICON: Record<
  ActivityCategory,
  { icon: typeof Activity; bg: string; color: string }
> = {
  enquiry: {
    icon: MessageSquareText,
    bg: "bg-[#3987FF]/15 border-[#3987FF]/30",
    color: "text-[#3987FF]",
  },
  order: {
    icon: ShoppingCart,
    bg: "bg-[#00D4FF]/15 border-[#00D4FF]/30",
    color: "text-[#00D4FF]",
  },
  approval: {
    icon: CheckSquare,
    bg: "bg-[#8B5CF6]/15 border-[#8B5CF6]/30",
    color: "text-[#8B5CF6]",
  },
  payment: {
    icon: IndianRupee,
    bg: "bg-emerald-500/15 border-emerald-500/30",
    color: "text-emerald-400",
  },
};

export function RecentActivityFeed() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.2 }}
      className="glass-card fx-card flex flex-col p-5 sm:p-6"
    >
      <div className="mb-4 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#3987FF]/30 bg-[#3987FF]/15">
            <Activity className="h-5 w-5 text-[#3987FF]" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-white">
              Recent Business Activity
            </h3>
            <p className="text-xs text-slate-400">
              Live operational events across enquiries, orders & payments
            </p>
          </div>
        </div>
        <span className="rounded-full border border-white/[0.08] bg-white/[0.04] px-2.5 py-1 text-[11px] font-medium text-slate-300">
          Live Feed
        </span>
      </div>

      <ul className="divide-y divide-white/[0.06]">
        {RECENT_ACTIVITIES.map((item) => {
          const style = CATEGORY_ICON[item.category];
          const Icon = style.icon;

          return (
            <li
              key={item.id}
              className="flex items-start justify-between gap-3 py-3 first:pt-1 last:pb-1"
            >
              <div className="flex items-start gap-3">
                <div
                  className={`mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border ${style.bg}`}
                >
                  <Icon className={`h-4 w-4 ${style.color}`} />
                </div>
                <div className="space-y-0.5">
                  <p className="text-xs font-semibold text-white sm:text-sm">
                    {item.title}
                  </p>
                  <p className="text-xs leading-relaxed text-slate-400">
                    {item.detail}
                  </p>
                </div>
              </div>

              <div className="shrink-0 text-right">
                {item.amount && (
                  <p className="text-xs font-bold text-[#00D4FF]">
                    {item.amount}
                  </p>
                )}
                <p className="text-[11px] text-slate-500">{item.timestamp}</p>
              </div>
            </li>
          );
        })}
      </ul>
    </motion.div>
  );
}
