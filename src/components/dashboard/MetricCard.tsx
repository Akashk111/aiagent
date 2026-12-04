"use client";

import { motion } from "framer-motion";
import type { DashboardMetric, MetricAccent } from "@/types/navigation";

const ACCENT_STYLES: Record<
  MetricAccent,
  {
    iconBg: string;
    iconColor: string;
    badgeBg: string;
    hoverBorder: string;
    glow: string;
  }
> = {
  blue: {
    iconBg: "bg-tertiary-container border-tertiary/35",
    iconColor: "text-on-tertiary-container",
    badgeBg: "bg-tertiary-container/80 text-on-tertiary-container",
    hoverBorder: "hover:border-tertiary/55",
    glow: "from-tertiary/20",
  },
  purple: {
    iconBg: "bg-primary-container border-primary/40",
    iconColor: "text-on-primary-container",
    badgeBg: "bg-primary-container/80 text-on-primary-container",
    hoverBorder: "hover:border-primary/55",
    glow: "from-primary/20",
  },
  cyan: {
    iconBg: "bg-secondary-container border-secondary/35",
    iconColor: "text-secondary",
    badgeBg: "bg-secondary-container/80 text-on-secondary-container",
    hoverBorder: "hover:border-secondary/55",
    glow: "from-secondary/20",
  },
  amber: {
    iconBg: "bg-warning-container border-warning/35",
    iconColor: "text-warning",
    badgeBg: "bg-warning-container/80 text-on-warning-container",
    hoverBorder: "hover:border-warning/55",
    glow: "from-warning/20",
  },
};

interface MetricCardProps {
  metric: DashboardMetric;
  index: number;
}

export function MetricCard({ metric, index }: MetricCardProps) {
  const Icon = metric.icon;
  const style = ACCENT_STYLES[metric.accent];

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.22, delay: index * 0.04 }}
      className={`glass-card fx-card group relative overflow-hidden p-5 ${style.hoverBorder}`}
    >
      {/* Subtle Top-Right Accent Glow */}
      <div
        className={`pointer-events-none absolute -right-10 -top-10 h-28 w-28 rounded-full bg-gradient-to-br ${style.glow} to-transparent opacity-60 blur-2xl transition-opacity duration-300 group-hover:opacity-100`}
        aria-hidden="true"
      />

      <div className="relative flex items-start justify-between gap-4">
        <div className="space-y-1">
          <p className="text-xs font-semibold uppercase tracking-wider text-on-surface-variant">
            {metric.title}
          </p>
          <p className="font-headline text-2xl font-bold tracking-tight text-on-surface tabular-nums sm:text-3xl">
            {metric.value}
          </p>
        </div>

        <div
          className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border ${style.iconBg}`}
        >
          <Icon className={`h-5 w-5 ${style.iconColor}`} />
        </div>
      </div>

      <div className="relative mt-4 flex items-center justify-between gap-2 border-t border-outline-variant pt-3">
        <span className="text-xs text-on-surface-variant">{metric.subtitle}</span>
        <span
          className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${style.badgeBg}`}
        >
          {metric.trendLabel}
        </span>
      </div>
    </motion.div>
  );
}
