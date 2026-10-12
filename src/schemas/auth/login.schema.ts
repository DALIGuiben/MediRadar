import { z } from "zod";

export const loginSchema = z.object({
  email: z
    .string()
    .min(1, "L’adresse e-mail est requise.")
    .email("Saisissez une adresse e-mail valide."),
  password: z
    .string()
    .min(1, "Le mot de passe est requis.")
    .min(6, "Le mot de passe doit contenir au moins 6 caractères."),
  rememberMe: z.boolean(),
});

export type LoginFormValues = z.infer<typeof loginSchema>;
