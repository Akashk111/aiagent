import type { LucideIcon } from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
  badge?: string;
  description: string;
}

export interface RouteMeta {
  title: string;
  subtitle: string;
  breadcrumb: string;
}

export type MetricAccent = "blue" | "cyan" | "purple" | "amber";

export interface DashboardMetric {
  id: string;
  title: string;
  value: string;
  trendLabel: string;
  subtitle: string;
  accent: MetricAccent;
  icon: LucideIcon;
}
