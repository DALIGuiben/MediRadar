import type { ReactNode } from "react";
import { ApiError } from "@/services/api-error";
import { redirect } from "next/navigation";
import { cookies } from "next/headers";
import { DataError } from "./DataError";

// Handle expected API outages without turning them into rendering exceptions.
export function withDoctorData<Props>(
  Page: (props: Props) => Promise<ReactNode>,
) {
  return async function DoctorDataPage(props: Props) {
    try {
      return await Page(props);
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) redirect((await cookies()).has("mediradar_refresh") ? "/session" : "/login");
      if (error instanceof ApiError) return <DataError />;
      throw error; // Preserve Next.js notFound() and unexpected error boundaries.
    }
  };
}
