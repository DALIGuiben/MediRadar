import { z } from "zod";

export const baseRegistrationFields = {
  firstName: z.string().min(2, "Le prénom doit contenir au moins 2 caractères."),
  lastName: z.string().min(2, "Le nom doit contenir au moins 2 caractères."),
  email: z.string().email("Saisissez une adresse e-mail valide."),
  password: z
    .string()
    .min(12, "Le mot de passe doit contenir au moins 12 caractères.").max(128, "128 caractères maximum."),
  confirmPassword: z.string().min(1, "Confirmez votre mot de passe."),
};

export const passwordsMatch = (
  values: { password: string; confirmPassword: string },
) => values.password === values.confirmPassword;
