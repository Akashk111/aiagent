"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { INITIAL_MOCK_APPROVALS } from "@/data/mockApprovals";
import type { ApprovalRequest } from "@/types/operations";

interface ApprovalsContextValue {
  approvals: ApprovalRequest[];
  pendingApprovals: ApprovalRequest[];
  pendingCount: number;
  lastSyncedLabel: string;
  approveRequest: (id: string) => void;
  rejectRequest: (id: string, reason: string) => void;
  modifyRequest: (
    id: string,
    quantity: number,
    unitPrice: number,
    proposedAmount: number
  ) => void;
}

const ApprovalsContext = createContext<ApprovalsContextValue | null>(null);

export function ApprovalsProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [approvals, setApprovals] = useState<ApprovalRequest[]>(
    INITIAL_MOCK_APPROVALS
  );
  const [lastSyncedLabel, setLastSyncedLabel] = useState<string>(
    "Simulated 10s sync active"
  );

  // Track IDs modified by the user so simulated polling never resets user changes
  const userModifiedIdsRef = useRef<Set<string>>(new Set());

  useEffect(() => {
    const intervalId = setInterval(() => {
      const nowLabel = new Date().toLocaleTimeString("en-IN", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
      setLastSyncedLabel(`Simulated sync • ${nowLabel}`);

      // Safe simulated refresh: preserves all user-modified items and avoids unnecessary rerenders
      setApprovals((prev) => {
        const untouchedMap = new Map(
          INITIAL_MOCK_APPROVALS.map((item) => [item.id, item])
        );
        const next = prev.map((existing) => {
          if (userModifiedIdsRef.current.has(existing.id)) {
            return existing;
          }
          return untouchedMap.get(existing.id) ?? existing;
        });
        const hasDiff = next.some((item, idx) => item !== prev[idx]);
        return hasDiff ? next : prev;
      });
    }, 10000);

    return () => clearInterval(intervalId);
  }, []);

  const approveRequest = useCallback((id: string) => {
    userModifiedIdsRef.current.add(id);
    setApprovals((prev) =>
      prev.map((item) =>
        item.id === id
          ? {
              ...item,
              status: "Approved",
              history: [
                ...item.history,
                {
                  timestamp: "Just now",
                  event: "Approved by Prashanth Hattiyavar",
                },
              ],
            }
          : item
      )
    );
  }, []);

  const rejectRequest = useCallback((id: string, reason: string) => {
    userModifiedIdsRef.current.add(id);
    setApprovals((prev) =>
      prev.map((item) =>
        item.id === id
          ? {
              ...item,
              status: "Rejected",
              rejectionReason: reason,
              history: [
                ...item.history,
                {
                  timestamp: "Just now",
                  event: `Rejected: ${reason}`,
                },
              ],
            }
          : item
      )
    );
  }, []);

  const modifyRequest = useCallback(
    (
      id: string,
      quantity: number,
      unitPrice: number,
      proposedAmount: number
    ) => {
      userModifiedIdsRef.current.add(id);
      setApprovals((prev) =>
        prev.map((item) =>
          item.id === id
            ? {
                ...item,
                quantity,
                unitPrice,
                proposedAmount,
                status: "Modified",
                history: [
                  ...item.history,
                  {
                    timestamp: "Just now",
                    event: `Modified to ${quantity} ${item.unit} @ ₹${unitPrice.toLocaleString("en-IN")}`,
                  },
                ],
              }
            : item
        )
      );
    },
    []
  );

  const pendingApprovals = useMemo(
    () => approvals.filter((item) => item.status === "Pending"),
    [approvals]
  );

  const value = useMemo<ApprovalsContextValue>(
    () => ({
      approvals,
      pendingApprovals,
      pendingCount: pendingApprovals.length,
      lastSyncedLabel,
      approveRequest,
      rejectRequest,
      modifyRequest,
    }),
    [
      approvals,
      pendingApprovals,
      lastSyncedLabel,
      approveRequest,
      rejectRequest,
      modifyRequest,
    ]
  );

  return (
    <ApprovalsContext.Provider value={value}>
      {children}
    </ApprovalsContext.Provider>
  );
}

export function useApprovals() {
  const ctx = useContext(ApprovalsContext);
  if (!ctx) {
    throw new Error("useApprovals must be used within ApprovalsProvider");
  }
  return ctx;
}
