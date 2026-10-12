import { z } from "zod";
import { baseRegistrationFields, passwordsMatch } from "./common.schema";

export const medecinRegistrationSchema = z
  .object({
    ...baseRegistrationFields,
    professionalId: z
      .string()
      .min(3, "Le numéro professionnel est requis."),
    specialty: z.string().min(2, "La spécialité est requise."),
  })
  .refine(passwordsMatch, {
    path: ["confirmPassword"],
    message: "Les mots de passe ne correspondent pas.",
  });

export type MedecinRegistrationValues = z.infer<
  typeof medecinRegistrationSchema
>;
