import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";
import { AuthProvider } from "@/context/AuthContext";
import { DashboardShell } from "@/components/layout/DashboardShell";

const geistSans = localFont({
  src: "./fonts/GeistVF.woff",
  variable: "--font-body",
  weight: "100 900",
});

const geistDisplay = localFont({
  src: "./fonts/GeistVF.woff",
  variable: "--font-display",
  weight: "100 900",
});

const geistMono = localFont({
  src: "./fonts/GeistMonoVF.woff",
  variable: "--font-mono",
  weight: "100 900",
});

export const metadata: Metadata = {
  title: "AetherOps | AI Operations Copilot for Indian MSMEs",
  description:
    "Intelligent operations copilot for Indian MSMEs — manage enquiries, approvals, orders, and inventory from one unified command center.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${geistDisplay.variable} ${geistSans.variable} ${geistMono.variable} antialiased bg-surface text-on-surface font-body min-h-screen selection:bg-primary/30 selection:text-on-surface`}
      >
        <AuthProvider>
          <DashboardShell>{children}</DashboardShell>
        </AuthProvider>
      </body>
    </html>
  );
}
