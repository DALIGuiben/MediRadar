import type { Activity } from "@/types/doctor";

export const activities: Activity[] = [
  {
    id: "act-1",
    description: "Le risque de pénurie de l’Amlodipine est passé à 78 %",
    date: "2026-10-12T10:10:00+01:00",
    href: "/medecin/alertes/alert-002",
  },
  {
    id: "act-2",
    description: "Données de disponibilité mises à jour par 5 pharmacies",
    date: "2026-10-12T09:45:00+01:00",
    href: "/medecin/alertes",
  },
  {
    id: "act-3",
    description: "Nouvelle proposition de substitution disponible",
    date: "2026-10-12T09:20:00+01:00",
    href: "/medecin/substitutions?medicine=metformin",
  },
  {
    id: "act-4",
    description: "Alerte critique détectée pour Metformine 850 mg",
    date: "2026-10-12T08:30:00+01:00",
    href: "/medecin/alertes/alert-001",
  },
  {
    id: "act-5",
    description: "Disponibilité de la Lévothyroxine actualisée à Manouba",
    date: "2026-10-11T16:00:00+01:00",
    href: "/medecin/alertes/alert-005",
  },
  {
    id: "act-6",
    description: "Liste des patients suivis mise à jour",
    date: "2026-10-11T11:15:00+01:00",
    href: "/medecin/patients",
  },
];
