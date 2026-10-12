"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import {
  medecinRegistrationSchema,
  type MedecinRegistrationValues,
} from "@/schemas/auth/register/medecin.schema";
import { FormAlert } from "../shared/FormAlert";
import { FormPasswordField } from "../shared/FormPasswordField";
import { FormTextField } from "../shared/FormTextField";
import { SubmitButton } from "../shared/SubmitButton";
import { useRegistrationSubmit } from "./useRegistrationSubmit";

export function MedecinRegistrationForm() {
  const { submissionError, submitRegistration } = useRegistrationSubmit();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<MedecinRegistrationValues>({
    resolver: zodResolver(medecinRegistrationSchema),
    defaultValues: {
      firstName: "",
      lastName: "",
      email: "",
      professionalId: "",
      specialty: "",
      password: "",
      confirmPassword: "",
    },
  });

  const onSubmit = (values: MedecinRegistrationValues) =>
    submitRegistration({
      role: "medecin",
      first_name: values.firstName,
      last_name: values.lastName,
      email: values.email,
      password: values.password,
      professional_id: values.professionalId,
      specialty: values.specialty,
    });

  return (
    <form className="space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
      {submissionError && <FormAlert message={submissionError} />}
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField id="medecin-first-name" label="Prénom" autoComplete="given-name" error={errors.firstName?.message} {...register("firstName")} />
        <FormTextField id="medecin-last-name" label="Nom" autoComplete="family-name" error={errors.lastName?.message} {...register("lastName")} />
      </div>
      <FormTextField id="medecin-email" label="Adresse e-mail professionnelle" type="email" autoComplete="email" placeholder="nom@cabinet.fr" error={errors.email?.message} {...register("email")} />
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField id="medecin-professional-id" label="Numéro professionnel" autoComplete="off" error={errors.professionalId?.message} {...register("professionalId")} />
        <FormTextField id="medecin-specialty" label="Spécialité" autoComplete="organization-title" error={errors.specialty?.message} {...register("specialty")} />
      </div>
      <div className="grid gap-5 sm:grid-cols-2">
        <FormPasswordField id="medecin-password" label="Mot de passe" autoComplete="new-password" error={errors.password?.message} {...register("password")} />
        <FormPasswordField id="medecin-confirm-password" label="Confirmer le mot de passe" autoComplete="new-password" error={errors.confirmPassword?.message} {...register("confirmPassword")} />
      </div>
      <SubmitButton isSubmitting={isSubmitting} />
    </form>
  );
}
