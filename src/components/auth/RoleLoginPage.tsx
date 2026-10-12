import { roleConfig } from "@/config/roles";
import type { UserRole } from "@/types/auth";
import { LoginForm } from "./LoginForm";

interface RoleLoginPageProps {
  role: UserRole;
}

export function RoleLoginPage({ role }: RoleLoginPageProps) {
  const config = roleConfig[role];

  return (
    <LoginForm
      role={config.role}
      title={config.title}
      description={config.description}
    />
  );
}
