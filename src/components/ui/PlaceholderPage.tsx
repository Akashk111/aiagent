"use client";

import { motion } from "framer-motion";
import type { LucideIcon } from "lucide-react";
import { Layers } from "lucide-react";

interface PlaceholderPageProps {
  title: string;
  description: string;
  icon: LucideIcon;
  stageLabel?: string;
}

export function PlaceholderPage({
  title,
  description,
  icon: Icon,
  stageLabel = "Upcoming Module",
}: PlaceholderPageProps) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="glass-card relative overflow-hidden p-6 sm:p-10"
    >
      <div
        className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-[#3987FF]/10 blur-3xl"
        aria-hidden="true"
      />
      <div
        className="pointer-events-none absolute -bottom-16 -left-16 h-56 w-56 rounded-full bg-[#8B5CF6]/10 blur-3xl"
        aria-hidden="true"
      />

      <div className="relative flex flex-col items-start gap-5 sm:flex-row sm:items-center">
        <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl border border-[#3987FF]/30 bg-gradient-to-br from-[#3987FF]/20 to-[#8B5CF6]/20 shadow-glow-blue">
          <Icon className="h-7 w-7 text-[#00D4FF]" />
        </div>

        <div className="space-y-2">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-[#8B5CF6]/30 bg-[#8B5CF6]/10 px-3 py-1 text-xs font-medium text-[#c4b5fd]">
            <Layers className="h-3.5 w-3.5" />
            {stageLabel}
          </span>
          <h2 className="text-xl font-semibold tracking-tight text-white sm:text-2xl">
            {title}
          </h2>
          <p className="max-w-2xl text-sm leading-relaxed text-slate-400">
            {description}
          </p>
        </div>
      </div>
    </motion.section>
  );
}
