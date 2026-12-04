import {
  ORDER_STATUS_STYLES,
  PAYMENT_STATUS_STYLES,
} from "@/data/mockOrders";
import type { OrderPaymentStatus, OrderStatus } from "@/types/operations";

export function OrderStatusBadge({ status }: { status: OrderStatus }) {
  const style = ORDER_STATUS_STYLES[status];

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold ${style.badge}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${style.dot}`} />
      {status}
    </span>
  );
}

export function PaymentStatusBadge({
  status,
}: {
  status: OrderPaymentStatus;
}) {
  const style = PAYMENT_STATUS_STYLES[status];

  return (
    <span
      className={`inline-flex items-center rounded-md border px-2 py-0.5 text-[11px] font-semibold ${style.badge}`}
    >
      {status}
    </span>
  );
}
