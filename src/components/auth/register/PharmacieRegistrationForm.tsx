"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import {
  pharmacieRegistrationSchema,
  type PharmacieRegistrationValues,
} from "@/schemas/auth/register/pharmacie.schema";
import { FormAlert } from "../shared/FormAlert";
import { FormPasswordField } from "../shared/FormPasswordField";
import { FormTextField } from "../shared/FormTextField";
import { SubmitButton } from "../shared/SubmitButton";
import { useRegistrationSubmit } from "./useRegistrationSubmit";

export function PharmacieRegistrationForm() {
  const { submissionError, submitRegistration } = useRegistrationSubmit();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<PharmacieRegistrationValues>({
    resolver: zodResolver(pharmacieRegistrationSchema),
    defaultValues: {
      firstName: "",
      lastName: "",
      email: "",
      pharmacyName: "",
      licenseNumber: "",
      address: "",
      password: "",
      confirmPassword: "",
    },
  });

  const onSubmit = (values: PharmacieRegistrationValues) =>
    submitRegistration({
      role: "pharmacie",
      first_name: values.firstName,
      last_name: values.lastName,
      email: values.email,
      password: values.password,
      pharmacy_name: values.pharmacyName,
      license_number: values.licenseNumber,
      address: values.address,
    });

  return (
    <form className="space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
      {submissionError && <FormAlert message={submissionError} />}
      <FormTextField id="pharmacie-name" label="Nom de la pharmacie" autoComplete="organization" error={errors.pharmacyName?.message} {...register("pharmacyName")} />
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField id="pharmacie-first-name" label="Prénom du responsable" autoComplete="given-name" error={errors.firstName?.message} {...register("firstName")} />
        <FormTextField id="pharmacie-last-name" label="Nom du responsable" autoComplete="family-name" error={errors.lastName?.message} {...register("lastName")} />
      </div>
      <FormTextField id="pharmacie-email" label="Adresse e-mail professionnelle" type="email" autoComplete="email" placeholder="contact@pharmacie.fr" error={errors.email?.message} {...register("email")} />
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField id="pharmacie-license" label="Numéro de licence" autoComplete="off" error={errors.licenseNumber?.message} {...register("licenseNumber")} />
        <FormTextField id="pharmacie-address" label="Adresse" autoComplete="street-address" error={errors.address?.message} {...register("address")} />
      </div>
      <div className="grid gap-5 sm:grid-cols-2">
        <FormPasswordField id="pharmacie-password" label="Mot de passe" autoComplete="new-password" error={errors.password?.message} {...register("password")} />
        <FormPasswordField id="pharmacie-confirm-password" label="Confirmer le mot de passe" autoComplete="new-password" error={errors.confirmPassword?.message} {...register("confirmPassword")} />
      </div>
      <SubmitButton isSubmitting={isSubmitting} />
    </form>
  );
}
