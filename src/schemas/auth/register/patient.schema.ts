import { z } from "zod";
import { baseRegistrationFields, passwordsMatch } from "./common.schema";

export const patientRegistrationSchema = z
  .object(baseRegistrationFields)
  .refine(passwordsMatch, {
    path: ["confirmPassword"],
    message: "Les mots de passe ne correspondent pas.",
  });

export type PatientRegistrationValues = z.infer<
  typeof patientRegistrationSchema
>;
