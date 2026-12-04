import Link from "next/link";
import { ArrowLeft, Compass } from "lucide-react";

export default function NotFound() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center p-4">
      <div className="glass-card w-full max-w-md space-y-5 p-6 text-center sm:p-8">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl border border-[#3987FF]/35 bg-[#3987FF]/15">
          <Compass className="h-6 w-6 text-[#00D4FF]" />
        </div>
        <div className="space-y-1.5">
          <p className="font-mono text-xs font-semibold text-[#00D4FF]">
            404 • ROUTE NOT FOUND
          </p>
          <h2 className="text-lg font-bold text-white sm:text-xl">
            Page Not Found
          </h2>
          <p className="text-xs leading-relaxed text-slate-400">
            The requested page could not be found in AI Operations Copilot.
          </p>
        </div>
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-[#3987FF] to-[#00D4FF] px-4 py-2 text-xs font-semibold text-white transition-opacity hover:opacity-90"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Dashboard
        </Link>
      </div>
    </div>
  );
}
