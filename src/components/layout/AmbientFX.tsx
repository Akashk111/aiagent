"use client";

import { useEffect, useRef } from "react";

export function AmbientFX() {
  const spotlightRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const reduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;
    const coarse = window.matchMedia("(pointer: coarse)").matches;
    if (reduced || coarse) return;

    let rafId: number | null = null;
    let mx = 0;
    let my = 0;

    const handleMouseMove = (e: MouseEvent) => {
      mx = e.clientX;
      my = e.clientY;
      if (rafId !== null) return;
      rafId = requestAnimationFrame(() => {
        if (spotlightRef.current) {
          spotlightRef.current.style.opacity = "1";
          spotlightRef.current.style.transform = `translate3d(${mx - 210}px, ${my - 210}px, 0)`;
        }
        rafId = null;
      });
    };

    const handleMouseLeave = () => {
      if (spotlightRef.current) {
        spotlightRef.current.style.opacity = "0";
      }
    };

    window.addEventListener("mousemove", handleMouseMove, { passive: true });
    document.addEventListener("mouseleave", handleMouseLeave);

    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
      document.removeEventListener("mouseleave", handleMouseLeave);
      if (rafId !== null) cancelAnimationFrame(rafId);
    };
  }, []);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 z-0 overflow-hidden"
    >
      <div
        className="fx-ambient-1 absolute -left-24 -top-32 h-[480px] w-[480px] rounded-full opacity-20 blur-3xl"
        style={{
          background:
            "radial-gradient(circle, #8B5CF6 0%, #6366F1 45%, transparent 72%)",
        }}
      />
      <div
        className="fx-ambient-2 absolute bottom-[-140px] right-[-100px] h-[520px] w-[520px] rounded-full opacity-20 blur-3xl"
        style={{
          background:
            "radial-gradient(circle, #00D4FF 0%, #C084FC 48%, transparent 75%)",
        }}
      />
      <div
        ref={spotlightRef}
        className="pointer-events-none fixed h-[420px] w-[420px] rounded-full opacity-0 transition-opacity duration-300"
        style={{
          transform: "translate3d(-999px, -999px, 0)",
          background:
            "radial-gradient(circle, rgba(139, 92, 246, 0.13) 0%, rgba(0, 212, 255, 0.07) 38%, transparent 74%)",
        }}
      />
    </div>
  );
}
