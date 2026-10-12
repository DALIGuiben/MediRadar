import type { Patient } from "@/types/doctor";
import { medicines } from "./medicines";

const rows = [
  [
    "0018",
    "Ahmed",
    "Ben Salah",
    58,
    ["metformin", "amlodipine", "atorvastatin"],
    ["Pénicilline"],
    ["Diabète de type 2", "Hypertension"],
  ],
  [
    "0031",
    "Sarra",
    "Mansouri",
    46,
    ["levothyroxine", "omeprazole"],
    [],
    ["Hypothyroïdie"],
  ],
  [
    "0042",
    "Youssef",
    "Trabelsi",
    65,
    ["insulin", "amlodipine"],
    ["Sulfamides"],
    ["Diabète", "Hypertension"],
  ],
  ["0056", "Inès", "Gharbi", 34, ["salbutamol"], [], ["Asthme"]],
  [
    "0063",
    "Leïla",
    "Haddad",
    52,
    ["metformin", "atorvastatin"],
    [],
    ["Diabète de type 2"],
  ],
  [
    "0074",
    "Karim",
    "Bouzid",
    41,
    ["omeprazole"],
    ["Pénicilline"],
    ["Reflux gastro-œsophagien"],
  ],
  ["0085", "Nour", "Ayari", 29, ["levothyroxine"], [], ["Hypothyroïdie"]],
  [
    "0096",
    "Hatem",
    "Saïdi",
    72,
    ["amlodipine", "atorvastatin"],
    [],
    ["Hypertension"],
  ],
] as const;

export const patients: Patient[] = rows.map(
  ([id, firstName, lastName, age, treatments, allergies, conditions]) => ({
    id: `PAT-2026-${id}`,
    firstName,
    lastName,
    age,
    allergies: [...allergies],
    conditions: [...conditions],
    activeTreatments: treatments.map((medicineId) => ({
      medicineId,
      name: medicines.find((medicine) => medicine.id === medicineId)!.name,
    })),
    history: [
      {
        date: "2026-10-12T09:00:00+01:00",
        description: "Disponibilité des traitements consultée dans MediRadar.",
      },
      {
        date: "2026-10-10T14:30:00+01:00",
        description:
          "Liste des traitements et allergies revue — dossier de démonstration.",
      },
    ],
  }),
);
