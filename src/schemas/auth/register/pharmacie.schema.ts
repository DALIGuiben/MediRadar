import { z } from "zod";
import { baseRegistrationFields, passwordsMatch } from "./common.schema";

export const pharmacieRegistrationSchema = z
  .object({
    ...baseRegistrationFields,
    pharmacyName: z.string().min(2, "Le nom de la pharmacie est requis."),
    licenseNumber: z.string().min(3, "Le numéro de licence est requis."),
    address: z.string().min(5, "L’adresse complète est requise."),
    city: z.string().min(2, "La ville est requise."),
    latitude: z.number().nullable(),
    longitude: z.number().nullable(),
  })
  .refine((value) => value.latitude !== null && value.longitude !== null, {
    path: ["latitude"], message: "Choisissez l’emplacement exact dans les résultats Google Maps.",
  })
  .refine(passwordsMatch, {
    path: ["confirmPassword"],
    message: "Les mots de passe ne correspondent pas.",
  });

export type PharmacieRegistrationValues = z.infer<
  typeof pharmacieRegistrationSchema
>;
