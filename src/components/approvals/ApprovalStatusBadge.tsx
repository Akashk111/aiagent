import { APPROVAL_STATUS_STYLES } from "@/data/mockApprovals";
import type { ApprovalStatus } from "@/types/operations";

export function ApprovalStatusBadge({ status }: { status: ApprovalStatus }) {
  const style = APPROVAL_STATUS_STYLES[status];

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold ${style.badge}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${style.dot}`} />
      {status}
    </span>
  );
}
