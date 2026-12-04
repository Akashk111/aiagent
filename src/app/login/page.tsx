"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  AlertCircle,
  ArrowRight,
  Eye,
  EyeOff,
  Loader2,
  Lock,
  MessageSquare,
  Sparkles,
} from "lucide-react";
import { AmbientFX } from "@/components/layout/AmbientFX";
import { useAuth } from "@/context/AuthContext";

export default function LoginPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading, login } = useAuth();

  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [infoNote, setInfoNote] = useState<string | null>(null);

  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      router.replace("/dashboard");
    }
  }, [isAuthenticated, isLoading, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfoNote(null);
    setIsSubmitting(true);

    try {
      await login({ identifier, password });
      router.replace("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid credentials");
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleFillDemo = () => {
    setIdentifier("+91 98450 11223");
    setPassword("demo1234");
    setError(null);
    setInfoNote("Demo credentials filled. Click Sign In to enter AetherOps.");
  };

  return (
    <div className="relative flex min-h-screen w-full items-center justify-center overflow-hidden bg-surface px-4 py-10 text-on-surface">
      <AmbientFX />

      <motion.div
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="glass-card fx-card relative z-10 w-full max-w-md space-y-6 p-6 sm:p-8"
      >
        {/* Brand Header */}
        <div className="flex flex-col items-center space-y-3 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-primary via-tertiary to-secondary shadow-glow-purple">
            <Sparkles className="h-6 w-6 text-white" />
          </div>
          <div className="space-y-1">
            <h1 className="font-headline text-2xl font-bold tracking-tight text-on-surface">
              Sign in to AetherOps
            </h1>
            <p className="text-xs text-on-surface-variant sm:text-sm">
              AI Operations Copilot for Indian MSMEs
            </p>
          </div>
        </div>

        {/* Error / Info Alerts */}
        {error && (
          <div
            role="alert"
            className="flex items-center gap-2 rounded-xl border border-error/40 bg-error-container/70 px-3.5 py-2.5 text-xs font-medium text-on-error-container"
          >
            <AlertCircle className="h-4 w-4 shrink-0 text-error" />
            <span>{error}</span>
          </div>
        )}

        {infoNote && !error && (
          <div className="rounded-xl border border-secondary/35 bg-secondary-container/60 px-3.5 py-2.5 text-xs text-on-secondary-container">
            {infoNote}
          </div>
        )}

        {/* Login Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="block space-y-1.5">
            <span className="text-xs font-medium text-on-surface-variant">
              WhatsApp Number or Email
            </span>
            <div className="relative">
              <MessageSquare className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-secondary" />
              <input
                type="text"
                required
                autoComplete="username"
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="+91 98450 11223 or you@business.in"
                className="w-full rounded-xl border border-outline-variant bg-surface-container-low py-2.5 pl-10 pr-4 text-sm text-on-surface placeholder-on-surface-variant/60 focus:border-primary focus:outline-none"
              />
            </div>
          </label>

          <label className="block space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-on-surface-variant">
                Password
              </span>
              <button
                type="button"
                onClick={() =>
                  setInfoNote(
                    "Demo Mode: Use 'Fill Demo Credentials' or any password (4+ chars) to sign in."
                  )
                }
                className="text-xs font-medium text-secondary hover:underline"
              >
                Forgot password?
              </button>
            </div>
            <div className="relative">
              <Lock className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-primary" />
              <input
                type={showPassword ? "text" : "password"}
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                className="w-full rounded-xl border border-outline-variant bg-surface-container-low py-2.5 pl-10 pr-10 text-sm text-on-surface placeholder-on-surface-variant/60 focus:border-primary focus:outline-none"
              />
              <button
                type="button"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-on-surface"
              >
                {showPassword ? (
                  <EyeOff className="h-4 w-4" />
                ) : (
                  <Eye className="h-4 w-4" />
                )}
              </button>
            </div>
          </label>

          <button
            type="submit"
            disabled={isSubmitting}
            className="fx-btn flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-primary via-tertiary to-primary px-5 py-3 text-sm font-semibold text-white shadow-glow-purple transition-opacity hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Signing In...</span>
              </>
            ) : (
              <>
                <span>Sign In</span>
                <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </form>

        {/* Demo Helper & Sign Up Note */}
        <div className="space-y-3 border-t border-outline-variant pt-4 text-center">
          <button
            type="button"
            onClick={handleFillDemo}
            className="w-full rounded-xl border border-outline-variant bg-surface-container-low px-4 py-2 text-xs font-semibold text-secondary transition-colors hover:border-secondary/50 hover:bg-surface-container-high"
          >
            Fill Demo Credentials (Prashanth Hattiyavar)
          </button>

          <p className="text-xs text-on-surface-variant">
            Don&apos;t have an account?{" "}
            <button
              type="button"
              onClick={() =>
                setInfoNote(
                  "Self-serve MSME onboarding is coming soon. Use Demo Credentials above to explore."
                )
              }
              className="font-semibold text-primary hover:underline"
            >
              Sign up
            </button>
          </p>
        </div>
      </motion.div>
    </div>
  );
}
