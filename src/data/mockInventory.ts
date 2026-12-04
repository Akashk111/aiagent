import type { InventoryProduct, StockStatus } from "@/types/inventory";

export const INVENTORY_CATEGORIES = [
  "Apparel & Textiles",
  "Food & Groceries",
  "Construction",
  "Home & Kitchen",
  "Electricals",
  "Packaging",
  "Personal Care",
] as const;

export const STOCK_STATUS_OPTIONS: Array<"All" | StockStatus> = [
  "All",
  "In Stock",
  "Low Stock",
  "Out of Stock",
];

export const STOCK_STATUS_STYLES: Record<
  StockStatus,
  { badge: string; dot: string }
> = {
  "In Stock": {
    badge: "border-emerald-500/40 bg-emerald-500/15 text-emerald-300",
    dot: "bg-emerald-400",
  },
  "Low Stock": {
    badge: "border-amber-500/40 bg-amber-500/15 text-amber-300",
    dot: "bg-amber-400",
  },
  "Out of Stock": {
    badge: "border-rose-500/35 bg-rose-500/10 text-rose-300",
    dot: "bg-rose-400",
  },
};

export function getStockStatus(
  availableQuantity: number,
  minStockLevel: number
): StockStatus {
  if (availableQuantity <= 0) return "Out of Stock";
  if (availableQuantity <= minStockLevel) return "Low Stock";
  return "In Stock";
}

export const INITIAL_MOCK_INVENTORY: InventoryProduct[] = [
  {
    id: "SKU-1001",
    name: "Cotton Shirts",
    category: "Apparel & Textiles",
    description: "Combed 100% cotton formal shirts, assorted M/L/XL sizes.",
    availableQuantity: 420,
    minStockLevel: 80,
    unit: "pcs",
    unitPrice: 340,
    supplierName: "Arvind Mills Surat",
    lastUpdated: "04 Dec 2026",
  },
  {
    id: "SKU-1002",
    name: "Basmati Rice",
    category: "Food & Groceries",
    description: "1121 Steam Basmati Rice in 25 kg moisture-proof PP bags.",
    availableQuantity: 185,
    minStockLevel: 40,
    unit: "bags",
    unitPrice: 2150,
    supplierName: "Karnal Agro Exports",
    lastUpdated: "04 Dec 2026",
  },
  {
    id: "SKU-1003",
    name: "Cooking Oil",
    category: "Food & Groceries",
    description: "Refined groundnut cooking oil in 15L sealed food-grade tins.",
    availableQuantity: 32,
    minStockLevel: 40,
    unit: "tins",
    unitPrice: 2280,
    supplierName: "Saurashtra Oil Mills",
    lastUpdated: "04 Dec 2026",
  },
  {
    id: "SKU-1004",
    name: "Cement Bags",
    category: "Construction",
    description: "OPC 53 Grade high-strength cement in 50 kg bags.",
    availableQuantity: 360,
    minStockLevel: 100,
    unit: "bags",
    unitPrice: 385,
    supplierName: "Narmada Cement Depot",
    lastUpdated: "03 Dec 2026",
  },
  {
    id: "SKU-1005",
    name: "Steel Utensils",
    category: "Home & Kitchen",
    description: "Heavy-gauge 304 stainless steel commercial thali & bowl sets.",
    availableQuantity: 95,
    minStockLevel: 25,
    unit: "sets",
    unitPrice: 620,
    supplierName: "Jagadhri Metal Works",
    lastUpdated: "03 Dec 2026",
  },
  {
    id: "SKU-1006",
    name: "Wheat Flour",
    category: "Food & Groceries",
    description: "Chakki fresh MP Sharbati whole wheat atta (50 kg sacks).",
    availableQuantity: 28,
    minStockLevel: 35,
    unit: "sacks",
    unitPrice: 1740,
    supplierName: "Indore Grain Syndicate",
    lastUpdated: "03 Dec 2026",
  },
  {
    id: "SKU-1007",
    name: "LED Bulbs",
    category: "Electricals",
    description: "12W BIS-certified cool white LED bulbs for commercial use.",
    availableQuantity: 0,
    minStockLevel: 100,
    unit: "pcs",
    unitPrice: 58,
    supplierName: "Bhiwandi Lighting Corp",
    lastUpdated: "02 Dec 2026",
  },
  {
    id: "SKU-1008",
    name: "Paper Packaging Boxes",
    category: "Packaging",
    description: "5-ply heavy-duty corrugated shipping cartons (18x14x12 in).",
    availableQuantity: 850,
    minStockLevel: 200,
    unit: "boxes",
    unitPrice: 38,
    supplierName: "Vapi Paper Packaging",
    lastUpdated: "02 Dec 2026",
  },
  {
    id: "SKU-1009",
    name: "Plastic Containers",
    category: "Packaging",
    description: "Food-grade 20L airtight HDPE storage containers with lids.",
    availableQuantity: 24,
    minStockLevel: 30,
    unit: "units",
    unitPrice: 210,
    supplierName: "Rajkot Polymers",
    lastUpdated: "01 Dec 2026",
  },
  {
    id: "SKU-1010",
    name: "Cotton Fabric",
    category: "Apparel & Textiles",
    description: "60-inch width unbleached greige cotton fabric rolls (50m).",
    availableQuantity: 0,
    minStockLevel: 20,
    unit: "rolls",
    unitPrice: 4850,
    supplierName: "Erode Loom Co-op",
    lastUpdated: "01 Dec 2026",
  },
  {
    id: "SKU-1011",
    name: "Turmeric Powder",
    category: "Food & Groceries",
    description: "High-curcumin Salem turmeric powder in 50 kg export sacks.",
    availableQuantity: 64,
    minStockLevel: 20,
    unit: "sacks",
    unitPrice: 4600,
    supplierName: "Erode Spice Traders",
    lastUpdated: "30 Nov 2026",
  },
  {
    id: "SKU-1012",
    name: "Soap Products",
    category: "Personal Care",
    description: "Herbal neem & sandalwood bathing soap bars (carton of 72).",
    availableQuantity: 18,
    minStockLevel: 25,
    unit: "cartons",
    unitPrice: 1520,
    supplierName: "Mysore Botanicals",
    lastUpdated: "30 Nov 2026",
  },
];
