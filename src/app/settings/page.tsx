"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  BellRing,
  CheckCircle2,
  RotateCcw,
  Save,
  Shield,
  Store,
  User,
} from "lucide-react";
import { DEMO_USER } from "@/config/user";

interface WorkspaceSettings {
  fullName: string;
  role: string;
  businessName: string;
  gstin: string;
  warehouseCity: string;
  lowStockAlerts: boolean;
  approvalAlerts: boolean;
  dailyDigest: boolean;
  twoFactorDemo: boolean;
}

const DEFAULT_SETTINGS: WorkspaceSettings = {
  fullName: DEMO_USER.fullName,
  role: DEMO_USER.role,
  businessName: "Demo MSME Workspace",
  gstin: "29XXXXX0000X1Z5",
  warehouseCity: "Bengaluru, Karnataka",
  lowStockAlerts: true,
  approvalAlerts: true,
  dailyDigest: true,
  twoFactorDemo: false,
};

const STORAGE_KEY = "aetherops_demo_settings_v1";

export default function SettingsPage() {
  const [settings, setSettings] = useState<WorkspaceSettings>(DEFAULT_SETTINGS);
  const [savedMessage, setSavedMessage] = useState<string | null>(null);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as Partial<WorkspaceSettings>;
        setSettings((prev) => ({ ...prev, ...parsed }));
      }
    } catch {
      // Ignore storage errors in restricted environments
    }
  }, []);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
      setSavedMessage("Demo workspace settings saved locally.");
    } catch {
      setSavedMessage("Settings updated for current session.");
    }
  };

  const handleReset = () => {
    setSettings(DEFAULT_SETTINGS);
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore storage errors
    }
    setSavedMessage("Settings reset to demo defaults.");
  };

  return (
    <form onSubmit={handleSave} className="mx-auto max-w-5xl space-y-6">
      {/* Profile Header Card */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="glass-card fx-card flex flex-col justify-between gap-5 p-6 sm:flex-row sm:items-center"
      >
        <div className="flex items-center gap-5">
          <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-full border-2 border-primary bg-gradient-to-br from-primary via-tertiary to-secondary text-lg font-bold text-white shadow-glow-purple sm:h-20 sm:w-20 sm:text-xl">
            {DEMO_USER.initials}
          </div>
          <div className="space-y-1">
            <h2 className="font-headline text-xl font-bold text-on-surface sm:text-2xl">
              {settings.fullName}
            </h2>
            <p className="text-xs text-on-surface-variant sm:text-sm">
              {settings.role} • {settings.businessName}
            </p>
            <span className="inline-block rounded-full bg-primary-container px-3 py-0.5 text-[11px] font-semibold text-on-primary-container">
              Demo Workspace
            </span>
          </div>
        </div>

        <button
          type="button"
          onClick={handleReset}
          className="fx-btn inline-flex items-center gap-2 self-start rounded-xl border border-outline-variant bg-surface-container-high px-4 py-2 text-xs font-semibold text-on-surface hover:border-primary/50 sm:self-auto"
        >
          <RotateCcw className="h-3.5 w-3.5 text-secondary" />
          Reset defaults
        </button>
      </motion.section>

      {savedMessage && (
        <div className="flex items-center justify-between gap-3 rounded-2xl border border-secondary/35 bg-secondary-container/70 px-4 py-3 text-xs font-medium text-on-secondary-container">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-secondary" />
            <span>{savedMessage}</span>
          </div>
          <button
            type="button"
            onClick={() => setSavedMessage(null)}
            className="text-on-surface-variant hover:text-on-surface"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Personal & Business Information Grid */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <article className="glass-card fx-card space-y-4 p-6">
          <header className="flex items-center gap-2.5 border-b border-outline-variant pb-3">
            <User className="h-5 w-5 text-primary" />
            <h3 className="font-headline text-base font-semibold text-on-surface">
              Profile Information
            </h3>
          </header>

          <label className="block space-y-1.5">
            <span className="text-xs font-medium text-on-surface-variant">
              Full Name
            </span>
            <input
              type="text"
              value={settings.fullName}
              onChange={(e) =>
                setSettings((prev) => ({ ...prev, fullName: e.target.value }))
              }
              className="w-full rounded-xl border border-outline-variant bg-surface-container-low px-3.5 py-2.5 text-sm text-on-surface focus:border-primary focus:outline-none"
            />
          </label>

          <label className="block space-y-1.5">
            <span className="text-xs font-medium text-on-surface-variant">
              Role
            </span>
            <input
              type="text"
              value={settings.role}
              onChange={(e) =>
                setSettings((prev) => ({ ...prev, role: e.target.value }))
              }
              className="w-full rounded-xl border border-outline-variant bg-surface-container-low px-3.5 py-2.5 text-sm text-on-surface focus:border-primary focus:outline-none"
            />
          </label>
        </article>

        <article className="glass-card fx-card space-y-4 p-6">
          <header className="flex items-center gap-2.5 border-b border-outline-variant pb-3">
            <Store className="h-5 w-5 text-secondary" />
            <h3 className="font-headline text-base font-semibold text-on-surface">
              Business Information (Demo)
            </h3>
          </header>

          <label className="block space-y-1.5">
            <span className="text-xs font-medium text-on-surface-variant">
              Business Name
            </span>
            <input
              type="text"
              value={settings.businessName}
              onChange={(e) =>
                setSettings((prev) => ({
                  ...prev,
                  businessName: e.target.value,
                }))
              }
              className="w-full rounded-xl border border-outline-variant bg-surface-container-low px-3.5 py-2.5 text-sm text-on-surface focus:border-primary focus:outline-none"
            />
          </label>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <label className="block space-y-1.5">
              <span className="text-xs font-medium text-on-surface-variant">
                Sample GSTIN
              </span>
              <input
                type="text"
                value={settings.gstin}
                onChange={(e) =>
                  setSettings((prev) => ({ ...prev, gstin: e.target.value }))
                }
                className="w-full rounded-xl border border-outline-variant bg-surface-container-low px-3.5 py-2.5 font-mono text-xs text-on-surface focus:border-primary focus:outline-none"
              />
            </label>

            <label className="block space-y-1.5">
              <span className="text-xs font-medium text-on-surface-variant">
                Warehouse City
              </span>
              <input
                type="text"
                value={settings.warehouseCity}
                onChange={(e) =>
                  setSettings((prev) => ({
                    ...prev,
                    warehouseCity: e.target.value,
                  }))
                }
                className="w-full rounded-xl border border-outline-variant bg-surface-container-low px-3.5 py-2.5 text-sm text-on-surface focus:border-primary focus:outline-none"
              />
            </label>
          </div>
        </article>
      </section>

      {/* Notification & Appearance/Security Preferences */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <article className="glass-card fx-card space-y-4 p-6">
          <header className="flex items-center gap-2.5 border-b border-outline-variant pb-3">
            <BellRing className="h-5 w-5 text-tertiary" />
            <h3 className="font-headline text-base font-semibold text-on-surface">
              Notification Preferences
            </h3>
          </header>

          <label className="flex cursor-pointer items-center justify-between gap-4">
            <div>
              <p className="text-sm font-semibold text-on-surface">
                Low-Stock Alerts
              </p>
              <p className="text-xs text-on-surface-variant">
                Highlight SKUs below minimum stock threshold
              </p>
            </div>
            <input
              type="checkbox"
              checked={settings.lowStockAlerts}
              onChange={(e) =>
                setSettings((prev) => ({
                  ...prev,
                  lowStockAlerts: e.target.checked,
                }))
              }
              className="h-5 w-5 rounded border-outline-variant bg-surface-container-low text-primary focus:ring-primary"
            />
          </label>

          <label className="flex cursor-pointer items-center justify-between gap-4">
            <div>
              <p className="text-sm font-semibold text-on-surface">
                Approval Requests
              </p>
              <p className="text-xs text-on-surface-variant">
                Show badge count for pending AI quotation approvals
              </p>
            </div>
            <input
              type="checkbox"
              checked={settings.approvalAlerts}
              onChange={(e) =>
                setSettings((prev) => ({
                  ...prev,
                  approvalAlerts: e.target.checked,
                }))
              }
              className="h-5 w-5 rounded border-outline-variant bg-surface-container-low text-primary focus:ring-primary"
            />
          </label>

          <label className="flex cursor-pointer items-center justify-between gap-4">
            <div>
              <p className="text-sm font-semibold text-on-surface">
                Daily AI Digest
              </p>
              <p className="text-xs text-on-surface-variant">
                Morning summary of revenue and pending tasks
              </p>
            </div>
            <input
              type="checkbox"
              checked={settings.dailyDigest}
              onChange={(e) =>
                setSettings((prev) => ({
                  ...prev,
                  dailyDigest: e.target.checked,
                }))
              }
              className="h-5 w-5 rounded border-outline-variant bg-surface-container-low text-primary focus:ring-primary"
            />
          </label>
        </article>

        <article className="glass-card fx-card space-y-4 p-6">
          <header className="flex items-center gap-2.5 border-b border-outline-variant pb-3">
            <Shield className="h-5 w-5 text-success" />
            <h3 className="font-headline text-base font-semibold text-on-surface">
              Appearance &amp; Demo Controls
            </h3>
          </header>

          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="text-sm font-semibold text-on-surface">
                Theme Mode
              </p>
              <p className="text-xs text-on-surface-variant">
                AetherOps Midnight Purple dark theme active
              </p>
            </div>
            <span className="rounded-full bg-primary-container px-3 py-1 text-xs font-semibold text-on-primary-container">
              Midnight Purple
            </span>
          </div>

          <label className="flex cursor-pointer items-center justify-between gap-4">
            <div>
              <p className="text-sm font-semibold text-on-surface">
                Two-Factor Prompt (Demo UI)
              </p>
              <p className="text-xs text-on-surface-variant">
                UI preference only — real authentication is not connected
              </p>
            </div>
            <input
              type="checkbox"
              checked={settings.twoFactorDemo}
              onChange={(e) =>
                setSettings((prev) => ({
                  ...prev,
                  twoFactorDemo: e.target.checked,
                }))
              }
              className="h-5 w-5 rounded border-outline-variant bg-surface-container-low text-primary focus:ring-primary"
            />
          </label>
        </article>
      </section>

      {/* Save Changes Footer */}
      <footer className="flex items-center justify-end">
        <button
          type="submit"
          className="fx-btn inline-flex items-center gap-2 rounded-xl bg-primary px-6 py-2.5 text-xs font-semibold text-on-primary shadow-glow-purple transition-opacity hover:opacity-90"
        >
          <Save className="h-4 w-4" />
          Save changes
        </button>
      </footer>
    </form>
  );
}
