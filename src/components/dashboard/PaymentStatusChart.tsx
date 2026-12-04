"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Wallet } from "lucide-react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { PAYMENT_STATUS_DATA, formatINR } from "@/data/dashboardAnalytics";

interface PaymentTooltipPayload {
  payload: {
    status: string;
    amount: number;
    count: number;
    percentage: number;
  };
}

function CustomPaymentTooltip({
  active,
  payload,
}: {
  active?: boolean;
  payload?: PaymentTooltipPayload[];
}) {
  if (!active || !payload || payload.length === 0) return null;
  const item = payload[0].payload;

  return (
    <div className="rounded-xl border border-[#00D4FF]/35 bg-[#080D1B]/95 px-3.5 py-2.5 shadow-glow-cyan backdrop-blur-xl">
      <p className="text-xs font-semibold text-white">{item.status}</p>
      <p className="mt-1 text-sm font-bold text-[#00D4FF]">
        {formatINR(item.amount)}
      </p>
      <p className="text-[11px] text-slate-300">
        {item.count} invoices • {item.percentage}%
      </p>
    </div>
  );
}

export function PaymentStatusChart() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.15 }}
      className="glass-card fx-card flex flex-col justify-between p-5 sm:p-6"
    >
      <div className="mb-4 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#00D4FF]/30 bg-[#00D4FF]/15">
          <Wallet className="h-5 w-5 text-[#00D4FF]" />
        </div>
        <div>
          <h3 className="text-base font-semibold text-white">Payment Status</h3>
          <p className="text-xs text-slate-400">
            Invoice collection health across Paid, Pending & Overdue
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 items-center gap-4 sm:grid-cols-2">
        <div className="relative h-56 w-full">
          {mounted ? (
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={PAYMENT_STATUS_DATA}
                  dataKey="amount"
                  nameKey="status"
                  cx="50%"
                  cy="50%"
                  innerRadius={52}
                  outerRadius={80}
                  paddingAngle={3}
                  stroke="#080D1B"
                  strokeWidth={2}
                >
                  {PAYMENT_STATUS_DATA.map((entry) => (
                    <Cell key={entry.status} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip content={<CustomPaymentTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full w-full animate-pulse rounded-xl bg-white/[0.03]" />
          )}

          {/* Center Summary */}
          <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
            <span className="text-[11px] uppercase tracking-wider text-slate-400">
              Total Billed
            </span>
            <span className="text-sm font-bold text-white">₹2,45,800</span>
          </div>
        </div>

        <ul className="space-y-3">
          {PAYMENT_STATUS_DATA.map((item) => (
            <li
              key={item.status}
              className="flex items-center justify-between gap-2 rounded-xl border border-white/[0.06] bg-[#080D1B]/60 px-3.5 py-2.5"
            >
              <div className="flex items-center gap-2.5">
                <span
                  className="h-3 w-3 shrink-0 rounded-full"
                  style={{ backgroundColor: item.color }}
                />
                <div>
                  <p className="text-xs font-semibold text-white">
                    {item.status}
                  </p>
                  <p className="text-[11px] text-slate-400">
                    {item.count} invoices
                  </p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-xs font-bold text-white">
                  {formatINR(item.amount)}
                </p>
                <p className="text-[11px] text-slate-400">{item.percentage}%</p>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </motion.div>
  );
}
