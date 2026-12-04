export type ApprovalStatus = "Pending" | "Approved" | "Rejected" | "Modified";

export interface ApprovalHistoryEntry {
  timestamp: string;
  event: string;
}

export interface ApprovalRequest {
  id: string;
  customerName: string;
  businessName: string;
  phone: string;
  product: string;
  quantity: number;
  unit: string;
  unitPrice: number;
  proposedAmount: number;
  requestDate: string;
  status: ApprovalStatus;
  aiRecommendation: string;
  reasonForApproval: string;
  rejectionReason?: string;
  history: ApprovalHistoryEntry[];
}

export type OrderStatus =
  | "Processing"
  | "Confirmed"
  | "Shipped"
  | "Delivered"
  | "Cancelled";

export type OrderPaymentStatus = "Paid" | "Pending" | "Overdue";

export interface OrderTimelineStep {
  label: string;
  timestamp: string;
  completed: boolean;
}

export interface OrderRecord {
  id: string;
  customerName: string;
  businessName: string;
  phone: string;
  city: string;
  product: string;
  quantity: number;
  unit: string;
  unitPrice: number;
  gstPercent: number;
  totalAmount: number;
  orderDate: string;
  paymentStatus: OrderPaymentStatus;
  orderStatus: OrderStatus;
  timeline: OrderTimelineStep[];
}
