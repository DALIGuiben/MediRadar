import type { Metadata } from "next";
import { LoginForm } from "@/components/auth/login/LoginForm";

export const metadata: Metadata = {
  title: "Connexion",
};

interface LoginPageProps {
  searchParams: Promise<{ registered?: string }>;
}

export default async function LoginPage({ searchParams }: LoginPageProps) {
  const { registered } = await searchParams;
  return <LoginForm accountCreated={registered === "1"} />;
}
