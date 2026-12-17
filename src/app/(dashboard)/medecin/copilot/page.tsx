import type { Metadata } from "next";
import { CopilotChat } from "@/components/medecin/CopilotChat";
export const metadata: Metadata = { title: "MediRadar Copilot" };
export default async function CopilotPage({ searchParams }: { searchParams: Promise<{ medicine?: string; region?: string }> }) {
  const context = await searchParams;
  return <CopilotChat medicine={context.medicine} region={context.region} />;
}
