"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Sparkles } from "lucide-react";
import { useAuth } from "@/context/AuthContext";

export function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuth();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.replace("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading || !isAuthenticated) {
    return (
      <div className="flex min-h-screen w-full flex-col items-center justify-center gap-3 bg-surface text-on-surface">
        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-primary via-tertiary to-secondary shadow-glow-purple">
          <Sparkles className="h-6 w-6 animate-pulse text-white" />
        </div>
        <p className="text-xs font-medium text-on-surface-variant">
          Verifying AetherOps session...
        </p>
      </div>
    );
  }

  return <>{children}</>;
}
