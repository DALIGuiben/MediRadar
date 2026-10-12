import type {
  LoginCredentials,
  LoginResponse,
  RegistrationPayload,
  RegistrationResponse,
} from "@/types/auth";

const MOCK_DELAY_MS = 800;
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

async function parseErrorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string };
    return body.detail ?? "La connexion a échoué.";
  } catch {
    return "La connexion a échoué.";
  }
}

export const authService = {
  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      throw new Error(await parseErrorMessage(response));
    }

    return (await response.json()) as LoginResponse;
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
