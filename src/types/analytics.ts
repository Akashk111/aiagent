import type { MetricAccent } from "@/types/navigation";

export interface DailySalesPoint {
  date: string;
  sales: number;
  orders: number;
}

export interface TopProductPoint {
  name: string;
  revenue: number;
  percentage: number;
  color: string;
}

export interface PaymentStatusPoint {
  status: "Paid" | "Pending" | "Overdue";
  amount: number;
  count: number;
  percentage: number;
  color: string;
}

export type ActivityCategory = "enquiry" | "order" | "approval" | "payment";

export interface BusinessActivityItem {
  id: string;
  category: ActivityCategory;
  title: string;
  detail: string;
  timestamp: string;
  amount?: string;
  accent: MetricAccent;
}
