import { requireRole } from "@/services/server-api";
import { PortalShell } from "@/components/portal/PortalShell";
export default async function Layout({ children }: { children: React.ReactNode }) {
  const user = await requireRole("pharmacy");
  return <PortalShell user={user}>{children}</PortalShell>;
}
