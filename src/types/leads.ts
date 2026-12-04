export type LeadStatus = "New" | "Quoted" | "Ordered" | "Lost";

export interface ChatMessage {
  id: string;
  sender: "customer" | "business";
  text: string;
  timestamp: string;
}

export interface AiQuoteDraft {
  productName: string;
  quantity: number;
  unit: string;
  unitPrice: number;
  gstPercent: number;
  totalAmount: number;
}

export interface Lead {
  id: string;
  customerName: string;
  businessName: string;
  phone: string;
  productInterest: string;
  status: LeadStatus;
  lastContactDate: string;
  messages: ChatMessage[];
  quoteDraft?: AiQuoteDraft;
  notes: string[];
}
