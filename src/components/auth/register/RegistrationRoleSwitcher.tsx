"use client";

import { Hospital, Stethoscope, UserRound } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import type { RegistrationRole } from "@/types/auth";

interface RoleOption {
  role: RegistrationRole;
  label: string;
  icon: LucideIcon;
}

const roleOptions: RoleOption[] = [
  { role: "patient", label: "Patient", icon: UserRound },
  { role: "pharmacie", label: "Pharmacie", icon: Hospital },
  { role: "medecin", label: "Médecin", icon: Stethoscope },
];

interface RegistrationRoleSwitcherProps {
  selectedRole: RegistrationRole;
  onRoleChange: (role: RegistrationRole) => void;
}

export function RegistrationRoleSwitcher({
  selectedRole,
  onRoleChange,
}: RegistrationRoleSwitcherProps) {
  return (
    <fieldset>
      <legend className="auth-label">Je crée un compte en tant que</legend>
      <div className="mt-3 grid grid-cols-3 gap-2" role="group">
        {roleOptions.map(({ role, label, icon: Icon }) => {
          const isSelected = selectedRole === role;
          return (
            <button
              key={role}
              type="button"
              aria-pressed={isSelected}
              onClick={() => onRoleChange(role)}
              className={`flex min-h-20 flex-col items-center justify-center gap-2 rounded-xl border px-2 text-xs font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 focus-visible:ring-offset-2 sm:text-sm ${
                isSelected
                  ? "border-blue-700 bg-blue-50 text-blue-800"
                  : "border-slate-200 bg-white text-slate-600 hover:border-blue-300 hover:text-blue-700"
              }`}
            >
              <Icon aria-hidden="true" className="size-5" />
              {label}
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
