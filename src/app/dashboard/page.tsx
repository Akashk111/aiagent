"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  CheckSquare,
  IndianRupee,
  MessageSquareText,
  Plus,
  Receipt,
  ShoppingBag,
  Sparkles,
  TrendingUp,
  Wallet,
} from "lucide-react";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { AssistantOrbCard } from "@/components/assistant/AssistantOrbCard";
import { SalesTrendChart } from "@/components/dashboard/SalesTrendChart";
import { TopProductsChart } from "@/components/dashboard/TopProductsChart";
import { PaymentStatusChart } from "@/components/dashboard/PaymentStatusChart";
import { RecentActivityFeed } from "@/components/dashboard/RecentActivityFeed";
import { DEMO_USER } from "@/config/user";
import type { DashboardMetric } from "@/types/navigation";

const DASHBOARD_METRICS: DashboardMetric[] = [
  {
    id: "enquiries",
    title: "Today's Enquiries",
    value: "28",
    trendLabel: "+12% vs yesterday",
    subtitle: "WhatsApp, web & email leads",
    accent: "blue",
    icon: MessageSquareText,
  },
  {
    id: "approvals",
    title: "Pending Approvals",
    value: "06",
    trendLabel: "Needs review",
    subtitle: "AI-drafted quotes & POs",
    accent: "purple",
    icon: CheckSquare,
  },
  {
    id: "payments",
    title: "Outstanding Payments",
    value: "₹45,800",
    trendLabel: "5 invoices due",
    subtitle: "Receivables across B2B accounts",
    accent: "cyan",
    icon: IndianRupee,
  },
  {
    id: "stock",
    title: "Low Stock Alerts",
    value: "04",
    trendLabel: "Reorder suggested",
    subtitle: "SKUs below safety threshold",
    accent: "amber",
    icon: AlertTriangle,
  },
];

const ANALYTICS_SUMMARY_METRICS: DashboardMetric[] = [
  {
    id: "total-revenue",
    title: "Total Revenue",
    value: "₹2,45,800",
    trendLabel: "+18.4% this month",
    subtitle: "Gross billed MSME sales",
    accent: "cyan",
    icon: IndianRupee,
  },
  {
    id: "analytics-outstanding",
    title: "Outstanding Payments",
    value: "₹45,800",
    trendLabel: "8 invoices open",
    subtitle: "Pending + overdue receivables",
    accent: "purple",
    icon: Wallet,
  },
  {
    id: "orders-week",
    title: "Orders This Week",
    value: "42",
    trendLabel: "+9 vs last week",
    subtitle: "Confirmed & dispatched POs",
    accent: "blue",
    icon: ShoppingBag,
  },
  {
    id: "conversion-rate",
    title: "Conversion Rate",
    value: "68%",
    trendLabel: "+4.2% uplift",
    subtitle: "Enquiries converted to orders",
    accent: "cyan",
    icon: TrendingUp,
  },
];

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="glass-card fx-card relative overflow-hidden p-6 sm:p-8"
      >
        <div
          className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-primary/20 blur-3xl"
          aria-hidden="true"
        />
        <div
          className="pointer-events-none absolute -bottom-20 left-1/3 h-56 w-56 rounded-full bg-secondary/15 blur-3xl"
          aria-hidden="true"
        />

        <div className="relative flex flex-col justify-between gap-5 lg:flex-row lg:items-center">
          <div className="space-y-2.5">
            <div className="inline-flex items-center gap-2 rounded-full border border-secondary/35 bg-secondary-container/70 px-3 py-1 text-xs font-medium text-secondary">
              <Sparkles className="h-3.5 w-3.5" />
              <span>AetherOps Copilot • Indian MSME Command</span>
            </div>
            <h2 className="font-headline text-2xl font-bold tracking-tight text-on-surface sm:text-3xl">
              Welcome back, {DEMO_USER.displayName}
            </h2>
            <p className="max-w-2xl text-sm leading-relaxed text-on-surface-variant">
              Your AI Operations Copilot monitors customer enquiries, drafts
              quotations and purchase orders for approval, tracks GST-ready
              receivables, and flags low-stock SKUs across your MSME operations
              in real time.
            </p>
          </div>

          <div className="flex shrink-0 flex-wrap items-center gap-3">
            <div className="rounded-xl border border-outline-variant bg-surface-container-low/90 px-4 py-2.5">
              <p className="text-[11px] uppercase tracking-wider text-on-surface-variant">
                Workspace Status
              </p>
              <p className="mt-0.5 flex items-center gap-2 text-xs font-semibold text-on-surface">
                <span className="h-2 w-2 rounded-full bg-success" />
                Frontend Development Complete
              </p>
            </div>
            <Link
              href="/orders"
              className="fx-btn inline-flex items-center gap-2 rounded-xl border border-outline-variant bg-surface-container-high px-4 py-2.5 text-xs font-semibold text-on-surface hover:border-primary/50"
            >
              <Receipt className="h-4 w-4 text-secondary" />
              View orders
            </Link>
            <Link
              href="/inventory"
              className="fx-btn inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-xs font-semibold text-on-primary"
            >
              <Plus className="h-4 w-4" />
              Manage inventory
            </Link>
          </div>
        </div>
      </motion.section>

      {/* Key Operational Metrics */}
      <section aria-label="Key operational metrics">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {DASHBOARD_METRICS.map((metric, index) => (
            <MetricCard key={metric.id} metric={metric} index={index} />
          ))}
        </div>
      </section>

      {/* 3D AI Operations Assistant */}
      <AssistantOrbCard />

      {/* Business Analytics Summary */}
      <section aria-label="Business analytics summary" className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Business Analytics Overview
          </h3>
          <span className="text-xs text-slate-500">Last 30 Days</span>
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {ANALYTICS_SUMMARY_METRICS.map((metric, index) => (
            <MetricCard key={metric.id} metric={metric} index={index} />
          ))}
        </div>
      </section>

      {/* Sales Trend & Top 5 Products */}
      <section
        aria-label="Sales and product analytics"
        className="grid grid-cols-1 gap-6 xl:grid-cols-12"
      >
        <div className="xl:col-span-7">
          <SalesTrendChart />
        </div>
        <div className="xl:col-span-5">
          <TopProductsChart />
        </div>
      </section>

      {/* Payment Status & Recent Business Activity */}
      <section
        aria-label="Payments and recent business activity"
        className="grid grid-cols-1 gap-6 xl:grid-cols-12"
      >
        <div className="xl:col-span-5">
          <PaymentStatusChart />
        </div>
        <div className="xl:col-span-7">
          <RecentActivityFeed />
        </div>
      </section>
    </div>
  );
}
