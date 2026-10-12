import { HeartPulse, Hospital, Stethoscope, UserRound } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import type { UserRole } from "@/types/auth";

export interface RoleConfiguration {
  role: UserRole;
  name: string;
  title: string;
  description: string;
  selectionDescription: string;
  loginPath: `/login/${UserRole}`;
  destinationPath: `/${UserRole}`;
  icon: LucideIcon;
  accentClass: string;
  iconBackgroundClass: string;
}

export const roleConfig: Record<UserRole, RoleConfiguration> = {
  medecin: {
    role: "medecin",
    name: "Médecin",
    title: "Espace Médecin",
    description:
      "Accédez aux alertes de pénurie et aux outils d’aide à la substitution.",
    selectionDescription:
      "Anticipez les pénuries et accompagnez vos décisions thérapeutiques.",
    loginPath: "/login/medecin",
    destinationPath: "/medecin",
    icon: Stethoscope,
    accentClass: "text-blue-700",
    iconBackgroundClass: "bg-blue-50 ring-blue-100",
  },
  pharmacie: {
    role: "pharmacie",
    name: "Pharmacie",
    title: "Espace Pharmacie",
    description:
      "Signalez vos niveaux de stock et consultez les alertes de disponibilité.",
    selectionDescription:
      "Partagez vos disponibilités et consultez les tensions d’approvisionnement.",
    loginPath: "/login/pharmacie",
    destinationPath: "/pharmacie",
    icon: Hospital,
    accentClass: "text-teal-700",
    iconBackgroundClass: "bg-teal-50 ring-teal-100",
  },
  patient: {
    role: "patient",
    name: "Patient",
    title: "Espace Patient",
    description:
      "Consultez les informations concernant la disponibilité de vos traitements.",
    selectionDescription:
      "Restez informé sur la disponibilité de vos traitements essentiels.",
    loginPath: "/login/patient",
    destinationPath: "/patient",
    icon: UserRound,
    accentClass: "text-emerald-700",
    iconBackgroundClass: "bg-emerald-50 ring-emerald-100",
  },
};

export const roles = Object.values(roleConfig);

export const brandIcon = HeartPulse;
