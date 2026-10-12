"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import {
  patientRegistrationSchema,
  type PatientRegistrationValues,
} from "@/schemas/auth/register/patient.schema";
import { FormAlert } from "../shared/FormAlert";
import { FormPasswordField } from "../shared/FormPasswordField";
import { FormTextField } from "../shared/FormTextField";
import { SubmitButton } from "../shared/SubmitButton";
import { useRegistrationSubmit } from "./useRegistrationSubmit";

export function PatientRegistrationForm() {
  const { submissionError, submitRegistration } = useRegistrationSubmit();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<PatientRegistrationValues>({
    resolver: zodResolver(patientRegistrationSchema),
    defaultValues: {
      firstName: "",
      lastName: "",
      email: "",
      password: "",
      confirmPassword: "",
    },
  });

  const onSubmit = (values: PatientRegistrationValues) =>
    submitRegistration({
      role: "patient",
      first_name: values.firstName,
      last_name: values.lastName,
      email: values.email,
      password: values.password,
    });

  return (
    <form className="space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
      {submissionError && <FormAlert message={submissionError} />}
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField
          id="patient-first-name"
          label="Prénom"
          autoComplete="given-name"
          error={errors.firstName?.message}
          {...register("firstName")}
        />
        <FormTextField
          id="patient-last-name"
          label="Nom"
          autoComplete="family-name"
          error={errors.lastName?.message}
          {...register("lastName")}
        />
      </div>
      <FormTextField
        id="patient-email"
        label="Adresse e-mail"
        type="email"
        autoComplete="email"
        placeholder="nom@exemple.fr"
        error={errors.email?.message}
        {...register("email")}
      />
      <div className="grid gap-5 sm:grid-cols-2">
        <FormPasswordField
          id="patient-password"
          label="Mot de passe"
          autoComplete="new-password"
          error={errors.password?.message}
          {...register("password")}
        />
        <FormPasswordField
          id="patient-confirm-password"
          label="Confirmer le mot de passe"
          autoComplete="new-password"
          error={errors.confirmPassword?.message}
          {...register("confirmPassword")}
        />
      </div>
      <SubmitButton isSubmitting={isSubmitting} />
    </form>
  );
}
