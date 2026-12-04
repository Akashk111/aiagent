"use client";

export default function GlobalError({
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <html lang="en" className="dark">
      <body className="flex min-h-screen items-center justify-center bg-[#080D1B] p-6 text-white antialiased">
        <div className="w-full max-w-md space-y-4 rounded-2xl border border-white/[0.1] bg-[#10182B] p-6 text-center shadow-2xl">
          <h2 className="text-lg font-bold text-white">
            Application Error
          </h2>
          <p className="text-xs leading-relaxed text-slate-400">
            AI Operations Copilot encountered an unexpected error. Click below
            to reload the workspace.
          </p>
          <button
            type="button"
            onClick={() => reset()}
            className="rounded-xl bg-[#3987FF] px-4 py-2 text-xs font-semibold text-white hover:bg-[#3987FF]/90"
          >
            Reload Application
          </button>
        </div>
      </body>
    </html>
  );
}
