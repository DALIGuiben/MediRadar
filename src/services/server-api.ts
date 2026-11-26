import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { ApiError } from "./api-error";
import type { UserRole } from "@/types/auth";
import { roleDestinations } from "@/config/role-destinations";

export async function apiGet<T>(path: string): Promise<T> {
  const jar = await cookies();
  const cookie = ["mediradar_access", "mediradar_refresh"]
    .map((name) => `${name}=${jar.get(name)?.value ?? ""}`)
    .join("; ");
  let response: Response;
  try {
    response = await fetch(
      `${(process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1").replace(/\/$/, "")}${path}`,
      {
        cache: "no-store",
        headers: { Cookie: cookie, Accept: "application/json" },
        signal: AbortSignal.timeout(30_000),
      },
    );
  } catch {
    throw new ApiError(0);
  }
  if (!response.ok) throw new ApiError(response.status);
  return response.json() as Promise<T>;
}

export async function apiFind<T>(path: string): Promise<T | undefined> {
  try {
    return await apiGet<T>(path);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) return undefined;
    throw error;
  }
}

export interface SessionUser {
  id: string;
  email: string;
  role: UserRole;
  first_name: string;
  last_name: string;
}

export async function requireRole(role: UserRole) {
  let user: SessionUser;
  try {
    user = await apiGet<SessionUser>("/auth/me");
  } catch (error) {
    if (error instanceof ApiError && error.status === 401)
      redirect(
        (await cookies()).has("mediradar_refresh") ? "/session" : "/login",
      );
    throw error;
  }
  if (user.role !== role) redirect(roleDestinations[user.role]);
  return user;
}

export async function requireUser() {
  try {
    return await apiGet<SessionUser>("/auth/me");
  } catch (error) {
    if (error instanceof ApiError && error.status === 401)
      redirect((await cookies()).has("mediradar_refresh") ? "/session" : "/login");
    throw error;
  }
}
