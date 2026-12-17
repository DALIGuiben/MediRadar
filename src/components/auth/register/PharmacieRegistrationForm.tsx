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
import { useState } from "react";
import { PharmacyLocationPicker } from "./PharmacyLocationPicker";

export function PharmacieRegistrationForm() {
  const [location, setLocation] = useState<{ address: string; city: string; latitude: number; longitude: number } | null>(null);
  const { submissionError, submitRegistration } = useRegistrationSubmit();
  const {
    register,
    setValue,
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
      city: "",
      latitude: null,
      longitude: null,
      password: "",
      confirmPassword: "",
    },
  });

  const onSubmit = (values: PharmacieRegistrationValues) => {
    if (!location) return;
    return submitRegistration({
      role: "pharmacie",
      first_name: values.firstName,
      last_name: values.lastName,
      email: values.email,
      password: values.password,
      pharmacy_name: values.pharmacyName,
      license_number: values.licenseNumber,
      address: location.address,
      city: location.city,
      latitude: location.latitude,
      longitude: location.longitude,
    });
  };

  return (
    <form className="space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
      {submissionError && <FormAlert message={submissionError} />}
      <PharmacyLocationPicker onPick={(place) => {
        setLocation(place);
        setValue("address", place.address, { shouldValidate: true });
        setValue("city", place.city, { shouldValidate: true });
        setValue("latitude", place.latitude, { shouldValidate: true });
        setValue("longitude", place.longitude, { shouldValidate: true });
      }} />
      <FormTextField id="pharmacie-name" label="Nom de la pharmacie" autoComplete="organization" error={errors.pharmacyName?.message} {...register("pharmacyName")} />
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField id="pharmacie-first-name" label="Prénom du responsable" autoComplete="given-name" error={errors.firstName?.message} {...register("firstName")} />
        <FormTextField id="pharmacie-last-name" label="Nom du responsable" autoComplete="family-name" error={errors.lastName?.message} {...register("lastName")} />
      </div>
      <FormTextField id="pharmacie-email" label="Adresse e-mail professionnelle" type="email" autoComplete="email" placeholder="contact@pharmacie.fr" error={errors.email?.message} {...register("email")} />
      <div className="grid gap-5 sm:grid-cols-2">
        <FormTextField id="pharmacie-license" label="Numéro de licence" autoComplete="off" error={errors.licenseNumber?.message} {...register("licenseNumber")} />
        <FormTextField id="pharmacie-address" label="Adresse exacte (depuis Google Maps)" autoComplete="street-address" readOnly placeholder="Sélectionnez d’abord une position sur la carte" error={errors.address?.message} {...register("address")} />
      </div>
      <div className="grid gap-5 sm:grid-cols-2">
        <FormPasswordField id="pharmacie-password" label="Mot de passe" autoComplete="new-password" error={errors.password?.message} {...register("password")} />
        <FormPasswordField id="pharmacie-confirm-password" label="Confirmer le mot de passe" autoComplete="new-password" error={errors.confirmPassword?.message} {...register("confirmPassword")} />
      </div>
      <SubmitButton isSubmitting={isSubmitting} />
    </form>
  );
}
