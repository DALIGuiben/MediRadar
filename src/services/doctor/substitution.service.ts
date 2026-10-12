import { medicines } from "@/data/mocks/medicines";
import { patients } from "@/data/mocks/patients";
import type { Alternative } from "@/types/doctor";

export const substitutionService = {
  // Future FastAPI integration: GET /api/v1/doctor/medicines
  async getMedicines() {
    return medicines;
  },
  async getMedicineById(id: string) {
    return medicines.find((medicine) => medicine.id === id);
  },
  // Future FastAPI integration: POST /api/v1/doctor/substitutions/search
  // Fixed teaching scenario only: no clinical matching or interaction calculation.
  async getAlternatives(
    medicineId: string,
    patientId: string,
  ): Promise<Alternative[]> {
    await new Promise((resolve) => setTimeout(resolve, 450));
    if (
      !patients.some((patient) => patient.id === patientId) ||
      medicineId !== "metformin"
    )
      return [];
    return [
      {
        id: "alt-1",
        name: "Metformine 1000 mg",
        activeIngredient: "Metformine",
        therapeuticClass: "Antidiabétique",
        reason: "Même principe actif",
        availability: "Bonne — donnée fictive",
        status: "À vérifier",
        blocked: false,
        warnings: [
          {
            severity: "info",
            message:
              "Option de démonstration, non personnalisée au dossier du patient.",
          },
          {
            severity: "warning",
            message:
              "Dosage différent : aucune équivalence de dose n’est calculée.",
          },
          {
            severity: "warning",
            message:
              "Validation médicale requise : vérifier les allergies, traitements et conditions pertinentes.",
          },
        ],
      },
      {
        id: "alt-2",
        name: "Alternative thérapeutique B",
        activeIngredient: "Non renseigné — scénario fictif",
        therapeuticClass: "Antidiabétique",
        reason: "Même classe thérapeutique — exemple fictif",
        availability: "À confirmer",
        status: "Vérification clinique nécessaire",
        blocked: true,
        warnings: [
          {
            severity: "warning",
            message:
              "Interaction potentielle avec un traitement existant — scénario simulé, non évalué.",
          },
          {
            severity: "critical",
            message:
              "Contre-indication simulée : allergie potentielle. Sélection bloquée dans ce scénario.",
          },
        ],
      },
    ];
  },
};
