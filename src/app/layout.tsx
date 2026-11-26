import type { Metadata } from "next";
import "./globals.css";
import "./(dashboard)/medecin/doctor.css";

export const metadata: Metadata = {
  icons: { icon: "/doctor-icon.svg" },
  title: {
    default: "MediRadar",
    template: "%s | MediRadar",
  },
  description:
    "Système intelligent de détection précoce des pénuries de médicaments",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
