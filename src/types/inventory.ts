export type StockStatus = "In Stock" | "Low Stock" | "Out of Stock";

export type InventorySortBy =
  | "name-asc"
  | "name-desc"
  | "stock-asc"
  | "stock-desc";

export interface InventoryProduct {
  id: string;
  name: string;
  category: string;
  description: string;
  availableQuantity: number;
  minStockLevel: number;
  unit: string;
  unitPrice: number;
  supplierName: string;
  lastUpdated: string;
}
