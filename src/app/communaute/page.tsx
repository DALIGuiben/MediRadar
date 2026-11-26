import { requireUser } from "@/services/server-api";
import { CommunityClient } from "@/components/community/CommunityClient";
import { PortalShell } from "@/components/portal/PortalShell";
export const metadata = { title: "Communauté MediRadar" };
export default async function CommunityPage() {
  const user = await requireUser();
  const page = <CommunityClient />;
  // The community route lives outside the patient route group. Keep patients
  // in their authenticated portal shell when they visit it.
  return user.role === "patient" ? <PortalShell user={user}>{page}</PortalShell> : page;
}
