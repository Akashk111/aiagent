"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { PieChart as PieChartIcon } from "lucide-react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { TOP_PRODUCTS_REVENUE, formatINR } from "@/data/dashboardAnalytics";

interface ProductTooltipPayload {
  payload: {
    name: string;
    revenue: number;
    percentage: number;
    color: string;
  };
}

function CustomProductTooltip({
  active,
  payload,
}: {
  active?: boolean;
  payload?: ProductTooltipPayload[];
}) {
  if (!active || !payload || payload.length === 0) return null;
  const item = payload[0].payload;

  return (
    <div className="rounded-xl border border-[#8B5CF6]/35 bg-[#080D1B]/95 px-3.5 py-2.5 shadow-glow-purple backdrop-blur-xl">
      <p className="text-xs font-semibold text-white">{item.name}</p>
      <p className="mt-1 text-sm font-bold text-[#00D4FF]">
        {formatINR(item.revenue)}
      </p>
      <p className="text-[11px] text-slate-300">{item.percentage}% of top SKUs</p>
    </div>
  );
}

export function TopProductsChart() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.1 }}
      className="glass-card fx-card flex flex-col justify-between p-5 sm:p-6"
    >
      <div className="mb-4 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#8B5CF6]/30 bg-[#8B5CF6]/15">
          <PieChartIcon className="h-5 w-5 text-[#8B5CF6]" />
        </div>
        <div>
          <h3 className="text-base font-semibold text-white">
            Top 5 Products by Revenue
          </h3>
          <p className="text-xs text-slate-400">
            Highest contributing MSME inventory lines
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 items-center gap-4 sm:grid-cols-2">
        <div className="h-56 w-full">
          {mounted ? (
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={TOP_PRODUCTS_REVENUE}
                  dataKey="revenue"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={82}
                  stroke="#080D1B"
                  strokeWidth={2}
                >
                  {TOP_PRODUCTS_REVENUE.map((entry) => (
                    <Cell key={entry.name} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip content={<CustomProductTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-full w-full animate-pulse rounded-xl bg-white/[0.03]" />
          )}
        </div>

        <ul className="space-y-2.5">
          {TOP_PRODUCTS_REVENUE.map((product) => (
            <li
              key={product.name}
              className="flex items-center justify-between gap-2 rounded-lg border border-white/[0.05] bg-[#080D1B]/50 px-3 py-2 text-xs"
            >
              <div className="flex items-center gap-2 truncate">
                <span
                  className="h-2.5 w-2.5 shrink-0 rounded-full"
                  style={{ backgroundColor: product.color }}
                />
                <span className="truncate font-medium text-slate-200">
                  {product.name}
                </span>
              </div>
              <div className="shrink-0 text-right">
                <span className="font-semibold text-white">
                  {formatINR(product.revenue)}
                </span>
                <span className="ml-1.5 text-[11px] text-slate-400">
                  ({product.percentage}%)
                </span>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </motion.div>
  );
}
