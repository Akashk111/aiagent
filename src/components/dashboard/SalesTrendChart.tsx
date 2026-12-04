"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { BarChart3 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { DAILY_SALES_30D, formatINR } from "@/data/dashboardAnalytics";

interface TooltipPayloadItem {
  value: number;
  payload: {
    date: string;
    sales: number;
    orders: number;
  };
}

function CustomSalesTooltip({
  active,
  payload,
}: {
  active?: boolean;
  payload?: TooltipPayloadItem[];
}) {
  if (!active || !payload || payload.length === 0) return null;
  const item = payload[0].payload;

  return (
    <div className="rounded-xl border border-primary/40 bg-surface/95 px-3.5 py-2.5 shadow-glow-purple backdrop-blur-xl">
      <p className="font-mono text-xs font-medium text-on-surface-variant">{item.date}</p>
      <p className="mt-1 font-mono text-sm font-bold text-secondary tabular-nums">
        {formatINR(item.sales)}
      </p>
      <p className="text-[11px] text-on-surface">{item.orders} orders fulfilled</p>
    </div>
  );
}

export function SalesTrendChart() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.05 }}
      className="glass-card fx-card relative overflow-hidden p-5 sm:p-6"
    >
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#3987FF]/30 bg-[#3987FF]/15">
            <BarChart3 className="h-5 w-5 text-[#00D4FF]" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-white">
              Sales Trend (Last 30 Days)
            </h3>
            <p className="text-xs text-slate-400">
              Daily revenue performance across B2B & retail orders
            </p>
          </div>
        </div>
        <span className="rounded-full border border-[#00D4FF]/25 bg-[#00D4FF]/10 px-3 py-1 text-xs font-medium text-[#00D4FF]">
          30-Day View
        </span>
      </div>

      <div className="h-72 w-full">
        {mounted ? (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={DAILY_SALES_30D}
              margin={{ top: 8, right: 8, left: 0, bottom: 0 }}
            >
              <defs>
                <linearGradient id="salesBarGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#00D4FF" stopOpacity={0.95} />
                  <stop offset="100%" stopColor="#8B5CF6" stopOpacity={0.75} />
                </linearGradient>
              </defs>
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="rgba(148, 163, 184, 0.1)"
                vertical={false}
              />
              <XAxis
                dataKey="date"
                tick={{ fill: "#94A3B8", fontSize: 11 }}
                axisLine={{ stroke: "rgba(148, 163, 184, 0.15)" }}
                tickLine={false}
                interval={4}
              />
              <YAxis
                tick={{ fill: "#94A3B8", fontSize: 11 }}
                axisLine={false}
                tickLine={false}
                tickFormatter={(val: number) => `₹${(val / 1000).toFixed(0)}k`}
                width={48}
              />
              <Tooltip
                content={<CustomSalesTooltip />}
                cursor={{ fill: "rgba(57, 135, 255, 0.08)" }}
              />
              <Bar
                dataKey="sales"
                fill="url(#salesBarGrad)"
                radius={[6, 6, 0, 0]}
                maxBarSize={18}
              />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-full w-full animate-pulse rounded-xl bg-white/[0.03]" />
        )}
      </div>
    </motion.div>
  );
}
