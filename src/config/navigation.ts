import {
  LayoutDashboard,
  Users,
  Package,
  ShoppingCart,
  CheckSquare,
  Settings,
} from "lucide-react";
import type { NavItem, RouteMeta } from "@/types/navigation";

export const NAV_ITEMS: NavItem[] = [
  {
    label: "Dashboard",
    href: "/dashboard",
    icon: LayoutDashboard,
    description: "Operations overview and live MSME pulse",
  },
  {
    label: "Leads",
    href: "/leads",
    icon: Users,
    badge: "28",
    description: "Customer enquiries & WhatsApp/email leads",
  },
  {
    label: "Inventory",
    href: "/inventory",
    icon: Package,
    badge: "04",
    description: "Stock levels, SKUs & reorder alerts",
  },
  {
    label: "Orders",
    href: "/orders",
    icon: ShoppingCart,
    description: "Purchase orders, dispatches & invoices",
  },
  {
    label: "Approvals",
    href: "/approvals",
    icon: CheckSquare,
    badge: "06",
    description: "AI-drafted actions awaiting human sign-off",
  },
  {
    label: "Settings",
    href: "/settings",
    icon: Settings,
    description: "Workspace preferences, GST & integrations",
  },
];

export const ROUTE_META: Record<string, RouteMeta> = {
  "/dashboard": {
    title: "Dashboard",
    subtitle: "Operations Overview",
    breadcrumb: "Dashboard",
  },
  "/leads": {
    title: "Leads",
    subtitle: "Enquiry Pipeline",
    breadcrumb: "Leads",
  },
  "/inventory": {
    title: "Inventory",
    subtitle: "Stock & Reorder Control",
    breadcrumb: "Inventory",
  },
  "/orders": {
    title: "Orders",
    subtitle: "Fulfillment & Payments",
    breadcrumb: "Orders",
  },
  "/approvals": {
    title: "Approvals",
    subtitle: "Human-in-the-Loop Queue",
    breadcrumb: "Approvals",
  },
  "/settings": {
    title: "Settings",
    subtitle: "Workspace Configuration",
    breadcrumb: "Settings",
  },
};
