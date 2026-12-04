"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  ArrowRight,
  Bell,
  CheckSquare,
  ChevronRight,
  LogOut,
  Menu,
  Sparkles,
} from "lucide-react";
import { ROUTE_META } from "@/config/navigation";
import { DEMO_USER } from "@/config/user";
import { useApprovals } from "@/context/ApprovalsContext";
import { useAuth } from "@/context/AuthContext";
import { formatINR } from "@/data/dashboardAnalytics";

interface TopBarProps {
  onOpenMobileMenu: () => void;
}

export function TopBar({ onOpenMobileMenu }: TopBarProps) {
  const pathname = usePathname();
  const router = useRouter();
  const { pendingApprovals, pendingCount, lastSyncedLabel } = useApprovals();
  const { user, logout } = useAuth();
  const [isNotifOpen, setIsNotifOpen] = useState(false);

  const displayName = user?.name || DEMO_USER.fullName;
  const displayRole = user?.role || DEMO_USER.role;
  const displayInitials = user?.initials || DEMO_USER.initials;

  const handleSignOut = async () => {
    await logout();
    router.replace("/login");
  };

  const meta = ROUTE_META[pathname] ?? {
    title: "Dashboard",
    subtitle: "Operations Overview",
    breadcrumb: "Dashboard",
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 shrink-0 items-center justify-between border-b border-outline-variant bg-surface/85 px-4 backdrop-blur-md sm:px-6 lg:px-8">
      {/* Left: Mobile Hamburger + Breadcrumb & Title */}
      <div className="flex items-center gap-3 sm:gap-4">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          className="flex h-10 w-10 items-center justify-center rounded-xl border border-outline-variant bg-surface-container text-on-surface transition-colors hover:bg-surface-container-high lg:hidden"
          aria-label="Open navigation menu"
        >
          <Menu className="h-5 w-5" />
        </button>

        <div className="flex flex-col">
          <div className="flex items-center gap-1.5 text-xs text-on-surface-variant">
            <span className="hidden sm:inline">AetherOps Copilot</span>
            <ChevronRight className="hidden h-3.5 w-3.5 text-outline sm:inline" />
            <span className="font-medium text-secondary">
              {meta.breadcrumb}
            </span>
          </div>
          <h1 className="font-headline text-base font-semibold tracking-tight text-on-surface sm:text-lg">
            {meta.title}
          </h1>
        </div>
      </div>

      {/* Right: Demo Mode Pill + Notifications + Profile Avatar */}
      <div className="relative flex items-center gap-2.5 sm:gap-4">
        <div className="hidden items-center gap-2 rounded-full border border-primary/35 bg-surface-container px-3 py-1.5 text-xs font-medium text-on-surface md:flex">
          <Sparkles className="h-3.5 w-3.5 text-secondary" />
          <span>Demo Mode</span>
        </div>

        {/* Notifications Trigger */}
        <div className="relative">
          <button
            type="button"
            onClick={() => setIsNotifOpen((prev) => !prev)}
            className="relative flex h-10 w-10 items-center justify-center rounded-xl border border-outline-variant bg-surface-container text-on-surface-variant transition-colors hover:bg-surface-container-high hover:text-on-surface"
            aria-label="Notifications"
            aria-expanded={isNotifOpen}
          >
            <Bell className="h-4 w-4" />
            {pendingCount > 0 && (
              <span className="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-primary px-1 font-mono text-[10px] font-bold text-on-primary ring-2 ring-surface">
                {pendingCount}
              </span>
            )}
          </button>

          {/* Notification Panel Dropdown */}
          {isNotifOpen && (
            <>
              <div
                className="fixed inset-0 z-40"
                onClick={() => setIsNotifOpen(false)}
                aria-hidden="true"
              />
              <div className="absolute right-0 z-50 mt-2 w-80 overflow-hidden rounded-2xl border border-outline-variant bg-surface-container/95 shadow-2xl backdrop-blur-xl sm:w-96">
                <div className="flex items-center justify-between border-b border-outline-variant px-4 py-3">
                  <div className="flex items-center gap-2">
                    <CheckSquare className="h-4 w-4 text-secondary" />
                    <span className="text-xs font-semibold text-on-surface">
                      Pending Approvals ({pendingCount})
                    </span>
                  </div>
                  <span className="font-mono text-[10px] text-on-surface-variant">
                    {lastSyncedLabel}
                  </span>
                </div>

                <div className="max-h-72 divide-y divide-outline-variant overflow-y-auto">
                  {pendingApprovals.length > 0 ? (
                    pendingApprovals.slice(0, 5).map((item) => (
                      <Link
                        key={item.id}
                        href="/approvals"
                        onClick={() => setIsNotifOpen(false)}
                        className="flex items-start justify-between gap-3 px-4 py-3 transition-colors hover:bg-surface-container-high"
                      >
                        <div className="space-y-0.5">
                          <p className="text-xs font-semibold text-on-surface">
                            <span className="font-mono text-secondary">
                              {item.id}
                            </span>{" "}
                            • {item.customerName}
                          </p>
                          <p className="text-[11px] text-on-surface-variant">
                            {item.product} ({item.quantity} {item.unit})
                          </p>
                        </div>
                        <span className="shrink-0 font-mono text-xs font-bold text-secondary tabular-nums">
                          {formatINR(item.proposedAmount)}
                        </span>
                      </Link>
                    ))
                  ) : (
                    <p className="px-4 py-6 text-center text-xs text-on-surface-variant">
                      All approval requests have been processed.
                    </p>
                  )}
                </div>

                <div className="border-t border-outline-variant bg-surface-container-low p-2.5">
                  <Link
                    href="/approvals"
                    onClick={() => setIsNotifOpen(false)}
                    className="flex items-center justify-center gap-1.5 rounded-xl py-1.5 text-xs font-semibold text-secondary transition-colors hover:bg-primary/15"
                  >
                    <span>Open Approvals Queue</span>
                    <ArrowRight className="h-3.5 w-3.5" />
                  </Link>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Profile Avatar & Sign Out */}
        <div className="flex items-center gap-2">
          <Link
            href="/settings"
            className="flex items-center gap-2.5 rounded-full border border-outline-variant bg-surface-container py-1 pl-1.5 pr-3 transition-colors hover:bg-surface-container-high"
          >
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-primary via-tertiary to-secondary text-xs font-bold text-white">
              {displayInitials}
            </div>
            <div className="hidden flex-col leading-tight sm:flex">
              <span className="text-xs font-semibold text-on-surface">
                {displayName}
              </span>
              <span className="text-[10px] text-on-surface-variant">
                {displayRole}
              </span>
            </div>
          </Link>

          <button
            type="button"
            onClick={handleSignOut}
            title="Sign Out"
            aria-label="Sign Out"
            className="inline-flex h-9 items-center gap-1.5 rounded-xl border border-outline-variant bg-surface-container px-2.5 text-xs font-semibold text-on-surface-variant transition-colors hover:border-error/40 hover:bg-error-container/50 hover:text-on-error-container sm:px-3"
          >
            <LogOut className="h-3.5 w-3.5" />
            <span className="hidden md:inline">Sign Out</span>
          </button>
        </div>
      </div>
    </header>
  );
}
