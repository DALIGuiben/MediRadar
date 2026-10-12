import type {
  LoginCredentials,
  LoginResponse,
  RegistrationPayload,
  RegistrationResponse,
} from "@/types/auth";

const MOCK_DELAY_MS = 800;

export const authService = {
  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    await new Promise((resolve) => setTimeout(resolve, MOCK_DELAY_MS));

    // FastAPI integration point:
    // return fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/login`, {
    //   method: "POST",
    //   headers: { "Content-Type": "application/json" },
    //   body: JSON.stringify(credentials),
    // }).then((response) => response.json() as Promise<LoginResponse>);

    return {
      access_token: "mock-access-token",
      token_type: "bearer",
      user: {
        id: "mock-patient-id",
        email: credentials.email,
        // The FastAPI response will provide the real account role.
        role: "patient",
      },
    };
  },

  async register(payload: RegistrationPayload): Promise<RegistrationResponse> {
    await new Promise((resolve) => setTimeout(resolve, MOCK_DELAY_MS));

    // FastAPI integration point:
    // return fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/register`, {
    //   method: "POST",
    //   headers: { "Content-Type": "application/json" },
    //   body: JSON.stringify(payload),
    // }).then((response) => response.json() as Promise<RegistrationResponse>);

    return {
      id: `mock-${payload.role}-id`,
      email: payload.email,
      role: payload.role,
    };
  },
};
