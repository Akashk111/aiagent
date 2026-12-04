"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { AlertCircle, PackagePlus, Save, X } from "lucide-react";
import { INVENTORY_CATEGORIES } from "@/data/mockInventory";
import type { InventoryProduct } from "@/types/inventory";

interface ProductFormModalProps {
  isOpen: boolean;
  editingProduct: InventoryProduct | null;
  existingIds: string[];
  onClose: () => void;
  onSave: (product: InventoryProduct, isEdit: boolean) => void;
}

export function ProductFormModal({
  isOpen,
  editingProduct,
  existingIds,
  onClose,
  onSave,
}: ProductFormModalProps) {
  const isEdit = Boolean(editingProduct);

  const [name, setName] = useState("");
  const [id, setId] = useState("");
  const [category, setCategory] = useState<string>(INVENTORY_CATEGORIES[0]);
  const [description, setDescription] = useState("");
  const [quantity, setQuantity] = useState("0");
  const [minStock, setMinStock] = useState("20");
  const [unit, setUnit] = useState("pcs");
  const [unitPrice, setUnitPrice] = useState("");
  const [supplierName, setSupplierName] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!isOpen) return;
    setError(null);
    if (editingProduct) {
      setName(editingProduct.name);
      setId(editingProduct.id);
      setCategory(editingProduct.category);
      setDescription(editingProduct.description);
      setQuantity(String(editingProduct.availableQuantity));
      setMinStock(String(editingProduct.minStockLevel));
      setUnit(editingProduct.unit);
      setUnitPrice(String(editingProduct.unitPrice));
      setSupplierName(editingProduct.supplierName);
    } else {
      setName("");
      setId("");
      setCategory(INVENTORY_CATEGORIES[0]);
      setDescription("");
      setQuantity("0");
      setMinStock("20");
      setUnit("pcs");
      setUnitPrice("");
      setSupplierName("");
    }
  }, [isOpen, editingProduct]);

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmedName = name.trim();
    const trimmedId = id.trim().toUpperCase();
    const trimmedDesc = description.trim();
    const trimmedSupplier = supplierName.trim();
    const trimmedUnit = unit.trim() || "pcs";

    if (
      !trimmedName ||
      !trimmedId ||
      !category ||
      !trimmedDesc ||
      !trimmedSupplier
    ) {
      setError("Please fill in all required product fields.");
      return;
    }

    if (
      !isEdit &&
      existingIds.some((existing) => existing.toUpperCase() === trimmedId)
    ) {
      setError(`Product ID "${trimmedId}" already exists.`);
      return;
    }

    const parsedQty = Number(quantity);
    const parsedMin = Number(minStock);
    const parsedPrice = Number(unitPrice);

    if (Number.isNaN(parsedQty) || parsedQty < 0) {
      setError("Available quantity must be zero or greater.");
      return;
    }

    if (Number.isNaN(parsedMin) || parsedMin < 0) {
      setError("Minimum stock level must be zero or greater.");
      return;
    }

    if (Number.isNaN(parsedPrice) || parsedPrice <= 0) {
      setError("Unit price must be greater than zero.");
      return;
    }

    const todayLabel = new Date().toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });

    onSave(
      {
        id: trimmedId,
        name: trimmedName,
        category,
        description: trimmedDesc,
        availableQuantity: parsedQty,
        minStockLevel: parsedMin,
        unit: trimmedUnit,
        unitPrice: parsedPrice,
        supplierName: trimmedSupplier,
        lastUpdated: todayLabel,
      },
      isEdit
    );
    onClose();
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm sm:p-6"
      role="dialog"
      aria-modal="true"
      aria-labelledby="product-modal-title"
    >
      <motion.div
        initial={{ opacity: 0, scale: 0.97, y: 8 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.2 }}
        className="flex max-h-[92vh] w-full max-w-2xl flex-col overflow-hidden rounded-2xl border border-outline-variant bg-surface-container shadow-2xl"
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/[0.08] bg-[#080D1B]/80 px-5 py-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-[#3987FF]/35 bg-[#3987FF]/15">
              <PackagePlus className="h-4 w-4 text-[#00D4FF]" />
            </div>
            <div>
              <h2
                id="product-modal-title"
                className="text-base font-bold text-white sm:text-lg"
              >
                {isEdit ? "Edit Product" : "Add New Product"}
              </h2>
              <p className="text-xs text-slate-400">
                {isEdit
                  ? "Update SKU stock levels, pricing, or supplier details"
                  : "Register a new SKU in your MSME inventory"}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-white/[0.08] bg-white/[0.04] p-2 text-slate-400 transition-colors hover:text-white"
            aria-label="Close product form"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Form Body */}
        <form
          onSubmit={handleSubmit}
          className="flex-1 space-y-4 overflow-y-auto p-5 sm:p-6"
        >
          {error && (
            <div className="flex items-center gap-2 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3.5 py-2.5 text-xs font-medium text-rose-300">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Product Name *
              </label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g., Cotton Shirts"
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Product ID *
              </label>
              <input
                type="text"
                required
                disabled={isEdit}
                value={id}
                onChange={(e) => setId(e.target.value)}
                placeholder="e.g., SKU-1013"
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 font-mono text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none disabled:cursor-not-allowed disabled:opacity-60"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Category *
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white focus:border-[#3987FF] focus:outline-none"
              >
                {INVENTORY_CATEGORIES.map((cat) => (
                  <option key={cat} value={cat} className="bg-[#10182B]">
                    {cat}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Supplier Name *
              </label>
              <input
                type="text"
                required
                value={supplierName}
                onChange={(e) => setSupplierName(e.target.value)}
                placeholder="e.g., Arvind Mills Surat"
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Available Quantity *
              </label>
              <input
                type="number"
                min={0}
                required
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white focus:border-[#3987FF] focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Minimum Stock Level *
              </label>
              <input
                type="number"
                min={0}
                required
                value={minStock}
                onChange={(e) => setMinStock(e.target.value)}
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white focus:border-[#3987FF] focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Unit Price (₹) *
              </label>
              <input
                type="number"
                min={1}
                step="any"
                required
                value={unitPrice}
                onChange={(e) => setUnitPrice(e.target.value)}
                placeholder="e.g., 340"
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">
                Unit Label
              </label>
              <input
                type="text"
                value={unit}
                onChange={(e) => setUnit(e.target.value)}
                placeholder="pcs, bags, tins..."
                className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] px-3.5 py-2.5 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">
              Description *
            </label>
            <textarea
              rows={2}
              required
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Short product specification or packaging details..."
              className="w-full rounded-xl border border-white/[0.1] bg-[#080D1B] p-3 text-xs text-white placeholder-slate-500 focus:border-[#3987FF] focus:outline-none"
            />
          </div>

          {/* Footer */}
          <div className="flex justify-end gap-2.5 border-t border-white/[0.08] pt-4">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-white/[0.1] bg-white/[0.04] px-4 py-2 text-xs font-semibold text-slate-300 hover:text-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-[#3987FF] to-[#00D4FF] px-4 py-2 text-xs font-semibold text-white transition-opacity hover:opacity-90"
            >
              <Save className="h-3.5 w-3.5" />
              {isEdit ? "Save Changes" : "Add Product"}
            </button>
          </div>
        </form>
      </motion.div>
    </div>
  );
}
