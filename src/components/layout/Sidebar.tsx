"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  ChevronLeft,
  ChevronRight,
  Sparkles,
  X,
} from "lucide-react";
import { NAV_ITEMS } from "@/config/navigation";
import { DEMO_USER } from "@/config/user";
import { useApprovals } from "@/context/ApprovalsContext";
import { useAuth } from "@/context/AuthContext";

interface SidebarProps {
  isCollapsed: boolean;
  onToggleCollapse: () => void;
  isMobileOpen: boolean;
  onCloseMobile: () => void;
}

export function Sidebar({
  isCollapsed,
  onToggleCollapse,
  isMobileOpen,
  onCloseMobile,
}: SidebarProps) {
  const pathname = usePathname();
  const { pendingCount } = useApprovals();
  const { user } = useAuth();

  const displayName = user?.name || DEMO_USER.fullName;
  const displayRole = user?.role || DEMO_USER.role;
  const displayInitials = user?.initials || DEMO_USER.initials;

  return (
    <>
      {/* Mobile Backdrop */}
      {isMobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-surface/80 backdrop-blur-sm lg:hidden"
          onClick={onCloseMobile}
          aria-hidden="true"
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex flex-col bg-surface-container-low/95 backdrop-blur-md border-r border-outline-variant transition-all duration-300 ease-out lg:static lg:translate-x-0 ${
          isMobileOpen ? "translate-x-0" : "-translate-x-full"
        } ${isCollapsed ? "lg:w-20" : "lg:w-64"} w-72 shrink-0`}
      >
        {/* Brand Header */}
        <div className="flex h-16 items-center justify-between border-b border-outline-variant px-4">
          <Link
            href="/dashboard"
            onClick={onCloseMobile}
            className="flex items-center gap-3 overflow-hidden"
          >
            <div className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-primary via-tertiary to-secondary text-on-primary shadow-md shadow-primary/25">
              <Sparkles className="h-5 w-5 text-white" />
              <span className="absolute -bottom-0.5 -right-0.5 h-2.5 w-2.5 rounded-full border-2 border-surface-container-low bg-secondary" />
            </div>

            {!isCollapsed && (
              <div className="flex flex-col leading-tight">
                <span className="font-headline text-base font-semibold tracking-tight text-on-surface">
                  AetherOps
                </span>
                <span className="text-[11px] font-medium text-secondary">
                  AI Copilot
                </span>
              </div>
            )}
          </Link>

          {/* Mobile Close Button */}
          <button
            type="button"
            onClick={onCloseMobile}
            className="rounded-lg p-1.5 text-on-surface-variant transition-colors hover:bg-surface-container hover:text-on-surface lg:hidden"
            aria-label="Close navigation menu"
          >
            <X className="h-5 w-5" />
          </button>

          {/* Desktop Collapse Button */}
          <button
            type="button"
            onClick={onToggleCollapse}
            className="hidden h-7 w-7 items-center justify-center rounded-lg border border-outline-variant bg-surface-container text-on-surface-variant transition-all hover:border-primary/50 hover:text-on-surface lg:flex"
            aria-label={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {isCollapsed ? (
              <ChevronRight className="h-4 w-4" />
            ) : (
              <ChevronLeft className="h-4 w-4" />
            )}
          </button>
        </div>

        {/* Navigation Links */}
        <nav
          aria-label="Main navigation"
          className="flex-1 space-y-1.5 overflow-y-auto px-3 py-5"
        >
          {!isCollapsed && (
            <p className="mb-3 px-3 text-[11px] font-semibold uppercase tracking-wider text-on-surface-variant/70">
              Operations Suite
            </p>
          )}

          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive =
              pathname === item.href || pathname.startsWith(`${item.href}/`);
            const badgeValue =
              item.href === "/approvals"
                ? String(pendingCount).padStart(2, "0")
                : item.badge;

            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={onCloseMobile}
                title={isCollapsed ? item.label : undefined}
                aria-current={isActive ? "page" : undefined}
                className={`group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-semibold transition-all duration-150 ${
                  isActive
                    ? "bg-primary-container text-on-primary-container border border-primary/40 shadow-glow-purple"
                    : "text-on-surface-variant border border-transparent hover:bg-surface-container hover:text-on-surface"
                } ${isCollapsed ? "lg:justify-center lg:px-2" : ""}`}
              >
                {isActive && (
                  <span className="absolute left-0 top-1/2 h-5 w-1 -translate-y-1/2 rounded-r-full bg-gradient-to-b from-secondary to-primary" />
                )}

                <Icon
                  className={`h-5 w-5 shrink-0 transition-colors duration-150 ${
                    isActive
                      ? "text-secondary"
                      : "text-on-surface-variant group-hover:text-primary"
                  }`}
                />

                {!isCollapsed && (
                  <>
                    <span className="flex-1 truncate">{item.label}</span>
                    {badgeValue && (
                      <span
                        className={`rounded-full px-2 py-0.5 font-mono text-[11px] font-semibold tabular-nums ${
                          isActive
                            ? "bg-primary text-on-primary"
                            : "bg-surface-container-high text-on-surface-variant group-hover:text-on-surface"
                        }`}
                      >
                        {badgeValue}
                      </span>
                    )}
                  </>
                )}
              </Link>
            );
          })}
        </nav>

        {/* User Profile Footer */}
        <div className="border-t border-outline-variant p-3">
          <Link
            href="/settings"
            onClick={onCloseMobile}
            className={`flex items-center gap-3 rounded-xl border border-outline-variant/60 bg-surface-container/70 p-2.5 transition-colors hover:border-primary/40 hover:bg-surface-container ${
              isCollapsed ? "justify-center" : ""
            }`}
          >
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-primary via-tertiary to-secondary text-xs font-bold text-white">
              {displayInitials}
            </div>
            {!isCollapsed && (
              <div className="min-w-0">
                <p className="truncate text-xs font-semibold text-on-surface">
                  {displayName}
                </p>
                <p className="truncate text-[11px] text-on-surface-variant">
                  {displayRole}
                </p>
              </div>
            )}
          </Link>
        </div>
      </aside>
    </>
  );
}
