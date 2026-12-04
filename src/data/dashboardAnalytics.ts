import type {
  BusinessActivityItem,
  DailySalesPoint,
  PaymentStatusPoint,
  TopProductPoint,
} from "@/types/analytics";

export const DAILY_SALES_30D: DailySalesPoint[] = [
  { date: "Nov 05", sales: 5400, orders: 4 },
  { date: "Nov 06", sales: 6800, orders: 5 },
  { date: "Nov 07", sales: 4900, orders: 3 },
  { date: "Nov 08", sales: 7200, orders: 6 },
  { date: "Nov 09", sales: 8900, orders: 7 },
  { date: "Nov 10", sales: 6100, orders: 5 },
  { date: "Nov 11", sales: 7500, orders: 6 },
  { date: "Nov 12", sales: 9200, orders: 8 },
  { date: "Nov 13", sales: 8400, orders: 7 },
  { date: "Nov 14", sales: 6300, orders: 5 },
  { date: "Nov 15", sales: 10500, orders: 9 },
  { date: "Nov 16", sales: 9800, orders: 8 },
  { date: "Nov 17", sales: 7100, orders: 6 },
  { date: "Nov 18", sales: 8600, orders: 7 },
  { date: "Nov 19", sales: 9400, orders: 8 },
  { date: "Nov 20", sales: 11200, orders: 9 },
  { date: "Nov 21", sales: 8800, orders: 7 },
  { date: "Nov 22", sales: 7900, orders: 6 },
  { date: "Nov 23", sales: 9600, orders: 8 },
  { date: "Nov 24", sales: 6700, orders: 5 },
  { date: "Nov 25", sales: 10200, orders: 8 },
  { date: "Nov 26", sales: 11800, orders: 10 },
  { date: "Nov 27", sales: 9100, orders: 7 },
  { date: "Nov 28", sales: 8300, orders: 7 },
  { date: "Nov 29", sales: 10900, orders: 9 },
  { date: "Nov 30", sales: 12400, orders: 10 },
  { date: "Dec 01", sales: 9500, orders: 8 },
  { date: "Dec 02", sales: 11400, orders: 9 },
  { date: "Dec 03", sales: 10800, orders: 9 },
  { date: "Dec 04", sales: 12800, orders: 11 },
];

export const TOP_PRODUCTS_REVENUE: TopProductPoint[] = [
  {
    name: "Cotton Shirts",
    revenue: 68400,
    percentage: 27.8,
    color: "#3987FF",
  },
  {
    name: "Basmati Rice",
    revenue: 56200,
    percentage: 22.9,
    color: "#00D4FF",
  },
  {
    name: "Cement Bags",
    revenue: 49500,
    percentage: 20.1,
    color: "#8B5CF6",
  },
  {
    name: "Cooking Oil",
    revenue: 41200,
    percentage: 16.8,
    color: "#38BDF8",
  },
  {
    name: "Steel Utensils",
    revenue: 30500,
    percentage: 12.4,
    color: "#A78BFA",
  },
];

export const PAYMENT_STATUS_DATA: PaymentStatusPoint[] = [
  {
    status: "Paid",
    amount: 200000,
    count: 34,
    percentage: 81.4,
    color: "#00D4FF",
  },
  {
    status: "Pending",
    amount: 31200,
    count: 5,
    percentage: 12.7,
    color: "#3987FF",
  },
  {
    status: "Overdue",
    amount: 14600,
    count: 3,
    percentage: 5.9,
    color: "#8B5CF6",
  },
];

export const RECENT_ACTIVITIES: BusinessActivityItem[] = [
  {
    id: "act-1",
    category: "enquiry",
    title: "New Customer Enquiry",
    detail: "Mehta Textiles (Surat) requested bulk quote for 200 Cotton Shirts",
    timestamp: "12 mins ago",
    accent: "blue",
  },
  {
    id: "act-2",
    category: "order",
    title: "Order Received",
    detail: "PO #ORD-4821 confirmed by Annapurna Traders for Basmati Rice",
    timestamp: "38 mins ago",
    amount: "₹24,500",
    accent: "cyan",
  },
  {
    id: "act-3",
    category: "approval",
    title: "Quote Awaiting Approval",
    detail: "AI Copilot drafted GST quotation #QT-109 for Shree Infra Builders",
    timestamp: "1 hour ago",
    amount: "₹18,200",
    accent: "purple",
  },
  {
    id: "act-4",
    category: "payment",
    title: "Payment Received",
    detail: "UPI / NEFT settlement cleared from Kaveri Supermart",
    timestamp: "3 hours ago",
    amount: "₹32,400",
    accent: "cyan",
  },
  {
    id: "act-5",
    category: "enquiry",
    title: "New Customer Enquiry",
    detail: "Bharat Mart enquired about 15L Cooking Oil tins & delivery ETA",
    timestamp: "Yesterday, 5:40 PM",
    accent: "blue",
  },
];

export function formatINR(value: number): string {
  return `₹${value.toLocaleString("en-IN")}`;
}
