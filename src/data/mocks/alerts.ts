import type { ShortageAlert } from "@/types/doctor";
import { medicines } from "./medicines";

const rows = [
  ["metformin", "Tunis", 92, 14, 7, 3, 34],
  ["amlodipine", "Tunis", 78, 9, 5, 8, 22],
  ["insulin", "Ariana", 87, 12, 6, 2, 28],
  ["salbutamol", "Ben Arous", 84, 11, 4, 3, 31],
  ["levothyroxine", "Manouba", 66, 6, 8, 9, 16],
  ["amoxicillin", "Sousse", 55, 4, 6, 12, 12],
  ["omeprazole", "Sfax", 43, 3, 4, 18, 8],
  ["paracetamol", "Tunis", 28, 1, 3, 24, 4],
] as const;

export const alerts: ShortageAlert[] = rows.map(
  ([medicineId, region, score, affected, low, available, increase], index) => {
    const medicine = medicines.find((item) => item.id === medicineId)!;
    return {
      id: `alert-${String(index + 1).padStart(3, "0")}`,
      medicineId,
      medicine: medicine.name,
      activeIngredient: medicine.activeIngredient,
      region,
      riskScore: score,
      level:
        score >= 80
          ? "critical"
          : score >= 60
            ? "high"
            : score >= 40
              ? "moderate"
              : "low",
      stockStatus:
        score >= 80
          ? "Stock très faible"
          : score >= 60
            ? "Disponibilité limitée"
            : "Disponibilité à surveiller",
      affectedPharmacies: affected,
      lowStockPharmacies: low,
      availablePharmacies: available,
      detectedAt: `2026-10-12T${index === 0 ? "08:30" : index === 1 ? "10:10" : "09:15"}:00+01:00`,
      prescriptionIncrease: increase,
      history: [38, 42, 48, 57, 68, 81, 92].map((value, day) => ({
        date: `${String(day + 6).padStart(2, "0")} oct.`,
        score: Math.round((value * score) / 92),
      })),
    };
  },
);
