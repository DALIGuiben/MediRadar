import { apiRequest } from "./api";
import type {
  LoginCredentials,
  LoginResponse,
  RegistrationPayload,
  RegistrationResponse,
} from "@/types/auth";
export const authService = {
  login: (credentials: LoginCredentials) =>
    apiRequest<LoginResponse>("/auth/login", "POST", credentials),
  logout: () => apiRequest<void>("/auth/logout", "POST"),
  register: (payload: RegistrationPayload) =>
    apiRequest<RegistrationResponse>("/auth/register", "POST", {
      ...payload,
      role:
        payload.role === "medecin"
          ? "doctor"
          : payload.role === "pharmacie"
            ? "pharmacy"
            : "patient",
    }),
};
