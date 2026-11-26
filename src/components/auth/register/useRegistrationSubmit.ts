"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { authService } from "@/services/auth.service";
import type { RegistrationPayload } from "@/types/auth";

export function useRegistrationSubmit() {
  const router = useRouter();
  const [submissionError, setSubmissionError] = useState<string | null>(null);

  const submitRegistration = async (payload: RegistrationPayload) => {
    setSubmissionError(null);

    try {
      await authService.register(payload);
      router.push("/login?registered=1");
    } catch (error) {
      setSubmissionError(
        error instanceof Error ? error.message : "La création du compte a échoué. Réessayez dans quelques instants.",
      );
    }
  };

  return { submissionError, submitRegistration };
}
