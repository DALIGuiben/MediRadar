import { z } from "zod";
import { baseRegistrationFields, passwordsMatch } from "./common.schema";

export const pharmacieRegistrationSchema = z
  .object({
    ...baseRegistrationFields,
    pharmacyName: z.string().min(2, "Le nom de la pharmacie est requis."),
    licenseNumber: z.string().min(3, "Le numéro de licence est requis."),
    address: z.string().min(5, "L’adresse complète est requise."),
  })
  .refine(passwordsMatch, {
    path: ["confirmPassword"],
    message: "Les mots de passe ne correspondent pas.",
  });

export type PharmacieRegistrationValues = z.infer<
  typeof pharmacieRegistrationSchema
>;
