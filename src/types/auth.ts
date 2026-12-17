export type UserRole = "doctor" | "pharmacy" | "patient";

export interface LoginCredentials {
  email: string;
  password: string;
  remember_me?: boolean;
}

export interface LoginResponse {
  user: {
    id: string;
    email: string;
    role: UserRole;
  };
}

interface BaseRegistrationPayload {
  first_name: string;
  last_name: string;
  email: string;
  password: string;
}

export interface PatientRegistrationPayload extends BaseRegistrationPayload {
  role: "patient";
}

export interface MedecinRegistrationPayload extends BaseRegistrationPayload {
  role: "medecin";
  professional_id: string;
  specialty: string;
}

export interface PharmacieRegistrationPayload extends BaseRegistrationPayload {
  role: "pharmacie";
  pharmacy_name: string;
  license_number: string;
  address: string;
  city: string;
  latitude: number;
  longitude: number;
}

export type RegistrationPayload =
  | PatientRegistrationPayload
  | MedecinRegistrationPayload
  | PharmacieRegistrationPayload;

export type RegistrationRole = RegistrationPayload["role"];

export interface RegistrationResponse {
  id: string;
  email: string;
  role: UserRole;
}
