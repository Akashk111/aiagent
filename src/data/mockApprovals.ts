import type { ApprovalRequest, ApprovalStatus } from "@/types/operations";

export const APPROVAL_STATUS_STYLES: Record<
  ApprovalStatus,
  { badge: string; dot: string }
> = {
  Pending: {
    badge: "border-[#8B5CF6]/40 bg-[#8B5CF6]/15 text-[#c4b5fd]",
    dot: "bg-[#8B5CF6]",
  },
  Approved: {
    badge: "border-[#00D4FF]/40 bg-[#00D4FF]/15 text-[#00D4FF]",
    dot: "bg-[#00D4FF]",
  },
  Rejected: {
    badge: "border-rose-500/35 bg-rose-500/10 text-rose-300",
    dot: "bg-rose-400",
  },
  Modified: {
    badge: "border-[#3987FF]/40 bg-[#3987FF]/15 text-[#60a5fa]",
    dot: "bg-[#3987FF]",
  },
};

export const INITIAL_MOCK_APPROVALS: ApprovalRequest[] = [
  {
    id: "APR-2041",
    customerName: "Rajesh Mehta",
    businessName: "Mehta Textiles, Surat",
    phone: "+91 98250 41238",
    product: "Cotton Shirts (Combed Formal)",
    quantity: 200,
    unit: "pcs",
    unitPrice: 340,
    proposedAmount: 68000,
    requestDate: "04 Dec 2026",
    status: "Pending",
    aiRecommendation:
      "Approve with standard 5% GST. Buyer has 100% on-time payment history across 4 previous orders.",
    reasonForApproval:
      "Bulk discount (6%) applied by AI Copilot to match Surat wholesale benchmark.",
    history: [
      { timestamp: "04 Dec, 10:15 AM", event: "Enquiry received via WhatsApp" },
      {
        timestamp: "04 Dec, 10:19 AM",
        event: "AI Copilot drafted quote #QT-2041",
      },
    ],
  },
  {
    id: "APR-2042",
    customerName: "Suresh Nair",
    businessName: "Shree Infra Builders, Kochi",
    phone: "+91 94471 29054",
    product: "OPC 53 Grade Cement (50 kg)",
    quantity: 150,
    unit: "bags",
    unitPrice: 385,
    proposedAmount: 57750,
    requestDate: "04 Dec 2026",
    status: "Pending",
    aiRecommendation:
      "Approve — sufficient warehouse stock (420 bags) and margin remains above 14%.",
    reasonForApproval:
      "Requested 15-day credit terms exceeding default ₹50,000 threshold.",
    history: [
      { timestamp: "04 Dec, 09:40 AM", event: "PO draft submitted by AI" },
      { timestamp: "04 Dec, 09:42 AM", event: "Flagged for credit-limit sign-off" },
    ],
  },
  {
    id: "APR-2043",
    customerName: "Ananya Agarwal",
    businessName: "Bharat Mart, Jaipur",
    phone: "+91 98290 67112",
    product: "Refined Groundnut Oil (15L Tin)",
    quantity: 60,
    unit: "tins",
    unitPrice: 2280,
    proposedAmount: 136800,
    requestDate: "04 Dec 2026",
    status: "Pending",
    aiRecommendation:
      "Approve or modify unit price to ₹2,310/tin due to today's mandi price uptick.",
    reasonForApproval:
      "High-value order above ₹1,00,000 requires operations lead confirmation.",
    history: [
      { timestamp: "04 Dec, 08:55 AM", event: "WhatsApp bulk enquiry parsed" },
      { timestamp: "04 Dec, 09:00 AM", event: "AI generated wholesale quote" },
    ],
  },
  {
    id: "APR-2044",
    customerName: "Vikramjit Singh",
    businessName: "Punjab Kitchenware, Ludhiana",
    phone: "+91 98140 55421",
    product: "Heavy-Gauge Steel Utensils Set",
    quantity: 80,
    unit: "sets",
    unitPrice: 620,
    proposedAmount: 49600,
    requestDate: "03 Dec 2026",
    status: "Pending",
    aiRecommendation:
      "Approve — repeat catering distributor; dispatch slot available tomorrow.",
    reasonForApproval:
      "Custom packaging request included in quotation remarks.",
    history: [
      { timestamp: "03 Dec, 04:10 PM", event: "Quote drafted by AI Copilot" },
    ],
  },
  {
    id: "APR-2045",
    customerName: "Deepak Kulkarni",
    businessName: "Sahyadri Agro, Nashik",
    phone: "+91 98223 19847",
    product: "Food-Grade HDPE Drums (200L)",
    quantity: 35,
    unit: "drums",
    unitPrice: 1350,
    proposedAmount: 47250,
    requestDate: "03 Dec 2026",
    status: "Pending",
    aiRecommendation:
      "Modify quantity to 30 drums (immediate stock) or split delivery into 2 batches.",
    reasonForApproval:
      "Current Nashik depot stock is 30 drums; 5 units require Pune transfer.",
    history: [
      { timestamp: "03 Dec, 02:20 PM", event: "Inventory check triggered by AI" },
      { timestamp: "03 Dec, 02:22 PM", event: "Pending stock-split approval" },
    ],
  },
  {
    id: "APR-2046",
    customerName: "Priya Chatterjee",
    businessName: "Bengal Spice House, Kolkata",
    phone: "+91 98302 64519",
    product: "Salem Turmeric Powder (50 kg)",
    quantity: 25,
    unit: "sacks",
    unitPrice: 4600,
    proposedAmount: 115000,
    requestDate: "03 Dec 2026",
    status: "Pending",
    aiRecommendation:
      "Approve — COA lab report attached and Erode supplier confirmed dispatch.",
    reasonForApproval:
      "Inter-state freight subsidy (₹2,400) included in proposed quote.",
    history: [
      { timestamp: "03 Dec, 11:30 AM", event: "Supplier rate verified" },
      { timestamp: "03 Dec, 11:35 AM", event: "Awaiting operations approval" },
    ],
  },
  {
    id: "APR-2047",
    customerName: "Kavita Deshmukh",
    businessName: "Annapurna Traders, Pune",
    phone: "+91 97654 88310",
    product: "1121 Steam Basmati Rice (25 kg)",
    quantity: 40,
    unit: "bags",
    unitPrice: 2150,
    proposedAmount: 86000,
    requestDate: "04 Dec 2026",
    status: "Approved",
    aiRecommendation:
      "Approved — loyal B2B partner with zero overdue invoices.",
    reasonForApproval: "Standard recurring monthly restock order.",
    history: [
      { timestamp: "04 Dec, 09:10 AM", event: "Quote drafted by AI Copilot" },
      { timestamp: "04 Dec, 09:20 AM", event: "Approved by Prashanth Hattiyavar" },
    ],
  },
  {
    id: "APR-2048",
    customerName: "Meenakshi Iyer",
    businessName: "Kaveri Supermart, Chennai",
    phone: "+91 98401 73920",
    product: "5-Ply Corrugated Boxes",
    quantity: 1000,
    unit: "boxes",
    unitPrice: 38,
    proposedAmount: 38000,
    requestDate: "04 Dec 2026",
    status: "Approved",
    aiRecommendation: "Approved — NEFT advance already confirmed.",
    reasonForApproval: "Express same-day dispatch clearance.",
    history: [
      { timestamp: "04 Dec, 08:15 AM", event: "Advance payment verified" },
      { timestamp: "04 Dec, 08:30 AM", event: "Approved by Prashanth Hattiyavar" },
    ],
  },
  {
    id: "APR-2049",
    customerName: "Imran Khan",
    businessName: "Deccan Electricals, Hyderabad",
    phone: "+91 99891 30482",
    product: "12W BIS LED Bulbs",
    quantity: 500,
    unit: "pcs",
    unitPrice: 51,
    proposedAmount: 25500,
    requestDate: "02 Dec 2026",
    status: "Rejected",
    aiRecommendation:
      "Reject or counter at ₹58/pc; ₹51/pc falls below cost floor.",
    reasonForApproval: "Below minimum margin threshold (4.2% vs 12% target).",
    rejectionReason: "Unit price ₹51/pc is below wholesale cost floor.",
    history: [
      { timestamp: "02 Dec, 03:00 PM", event: "Counter-offer flagged by AI" },
      { timestamp: "02 Dec, 04:10 PM", event: "Rejected — margin too low" },
    ],
  },
  {
    id: "APR-2050",
    customerName: "Harish Gowda",
    businessName: "Cauvery Hardware, Bengaluru",
    phone: "+91 98452 77031",
    product: "UPVC Schedule 40 Pipes (1 inch)",
    quantity: 300,
    unit: "lengths",
    unitPrice: 165,
    proposedAmount: 49500,
    requestDate: "02 Dec 2026",
    status: "Modified",
    aiRecommendation:
      "Modified quantity from 250 to 300 lengths for full-truck load rate.",
    reasonForApproval: "Quantity tier upgrade requested by buyer.",
    history: [
      { timestamp: "02 Dec, 11:00 AM", event: "Initial quote for 250 lengths" },
      {
        timestamp: "02 Dec, 01:45 PM",
        event: "Modified to 300 lengths & confirmed",
      },
    ],
  },
];
