"use client";

import { useState } from "react";
import dynamic from "next/dynamic";
import { motion } from "framer-motion";
import { MousePointer2, Sparkles } from "lucide-react";
import { DEMO_USER } from "@/config/user";

const AssistantOrbScene = dynamic(
  () =>
    import("@/components/assistant/AssistantOrbScene").then(
      (mod) => mod.AssistantOrbScene
    ),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-full w-full items-center justify-center">
        <div className="h-28 w-28 animate-pulse rounded-full bg-gradient-to-br from-[#3987FF]/40 via-[#00D4FF]/30 to-[#8B5CF6]/40 blur-md" />
      </div>
    ),
  }
);

export function AssistantOrbCard() {
  const [isHovered, setIsHovered] = useState(false);

  return (
    <motion.section
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.1 }}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      className="glass-card fx-card relative overflow-hidden p-6 sm:p-8"
      aria-label="3D AI Operations Assistant"
    >
      {/* Ambient Radial Glows */}
      <div
        className="pointer-events-none absolute -left-16 top-1/2 h-64 w-64 -translate-y-1/2 rounded-full bg-[#3987FF]/15 blur-3xl transition-opacity duration-500"
        style={{ opacity: isHovered ? 0.95 : 0.65 }}
        aria-hidden="true"
      />
      <div
        className="pointer-events-none absolute right-0 top-0 h-56 w-56 rounded-full bg-[#8B5CF6]/15 blur-3xl"
        aria-hidden="true"
      />

      <div className="relative grid grid-cols-1 items-center gap-8 lg:grid-cols-12">
        {/* Left: 3D Orb Viewport */}
        <div className="relative mx-auto flex h-64 w-full max-w-sm items-center justify-center sm:h-72 lg:col-span-5">
          {/* Subtle Ring Backdrop */}
          <div
            className={`pointer-events-none absolute h-48 w-48 rounded-full border border-[#00D4FF]/20 transition-transform duration-700 ${
              isHovered ? "scale-110 border-[#00D4FF]/40" : "scale-100"
            }`}
            aria-hidden="true"
          />
          <div
            className="pointer-events-none absolute h-56 w-56 rounded-full bg-gradient-to-tr from-[#3987FF]/20 via-[#00D4FF]/10 to-[#8B5CF6]/20 blur-2xl"
            aria-hidden="true"
          />

          <AssistantOrbScene isHovered={isHovered} />
        </div>

        {/* Right: Status Label & Greeting */}
        <div className="space-y-4 lg:col-span-7">
          <div className="inline-flex items-center gap-2.5 rounded-full border border-[#00D4FF]/30 bg-[#080D1B]/80 px-3.5 py-1.5 shadow-glow-cyan">
            <span className="relative flex h-2.5 w-2.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-[#00D4FF] opacity-75" />
              <span className="relative inline-flex h-2.5 w-2.5 rounded-full bg-[#00D4FF]" />
            </span>
            <span className="text-xs font-semibold tracking-wide text-[#00D4FF]">
              AI Assistant Online
            </span>
          </div>

          <div className="space-y-2">
            <h3 className="font-headline text-xl font-bold tracking-tight text-on-surface sm:text-2xl">
              Namaste, {DEMO_USER.displayName} — Your Operations Copilot is Ready.
            </h3>
            <p className="max-w-xl text-sm leading-relaxed text-on-surface-variant">
              I&apos;m actively watching today&apos;s 28 customer enquiries, 6
              pending approvals, and 4 low-stock alerts so your team can move
              faster without manual follow-ups.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <div className="inline-flex items-center gap-2 rounded-xl border border-white/[0.08] bg-[#080D1B]/70 px-3.5 py-2 text-xs text-slate-300">
              <MousePointer2 className="h-3.5 w-3.5 text-[#3987FF]" />
              <span>Move cursor over the orb to interact</span>
            </div>
            <div className="inline-flex items-center gap-2 rounded-xl border border-[#8B5CF6]/25 bg-[#8B5CF6]/10 px-3.5 py-2 text-xs text-[#c4b5fd]">
              <Sparkles className="h-3.5 w-3.5" />
              <span>3D Neural Core • Live Telemetry</span>
            </div>
          </div>
        </div>
      </div>
    </motion.section>
  );
}
