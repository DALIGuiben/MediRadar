"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import {
  Activity,
  LayoutDashboard,
  Pill,
  TriangleAlert,
  History,
  Bell,
  Menu,
  X,
  MessageSquareText,
  UserRound,
  ScanLine,
  MapPin,
  Navigation,
} from "lucide-react";
import { LogoutButton } from "./LogoutButton";
import type { SessionUser } from "@/services/server-api";

export function PortalShell({
  user,
  children,
}: {
  user: SessionUser;
  children: React.ReactNode;
}) {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const pharmacy = user.role === "pharmacy";
  const root = pharmacy ? "/pharmacie" : "/patient";
  const label = pharmacy ? "Pharmacie" : "Patient";
  const nav = [
    { href: root, label: pharmacy ? "Tableau de bord" : "Vue d’ensemble", icon: LayoutDashboard },
    {
      href: root + (pharmacy ? "/stock" : "/traitements"),
      label: pharmacy ? "Stock" : "Mes traitements",
      icon: Pill,
    },
    ...(!pharmacy ? [{ href: "/communaute", label: "Communauté", icon: MessageSquareText }] : []),
    ...(!pharmacy ? [{ href: "/patient/scanner", label: "Scanner mon ordonnance", icon: ScanLine }] : []),
    ...(!pharmacy ? [{ href: "/patient/pharmacies", label: "Trouver une pharmacie", icon: Navigation }] : []),
    ...(pharmacy ? [{ href: "/pharmacie/localisation", label: "Ma localisation", icon: MapPin }] : []),
    { href: root + "/alertes", label: "Alertes", icon: TriangleAlert },
    ...(pharmacy
      ? [
          {
            href: root + "/historique",
            label: "Historique du stock",
            icon: History,
          },
        ]
      : []),
    { href: root + "/notifications", label: "Notifications", icon: Bell },
    ...(!pharmacy ? [{ href: root + "/profil", label: "Mon profil", icon: UserRound }] : []),
  ];
  const links = (
    <nav aria-label={`Navigation ${label.toLowerCase()}`}>
      {nav.map(({ href, label, icon: Icon }) => (
        <Link
          key={href}
          href={href}
          onClick={() => setOpen(false)}
          className={`doctor-nav-link ${path === href || (href !== root && path.startsWith(`${href}/`)) ? "is-active" : ""}`}
          aria-current={path === href || (href !== root && path.startsWith(`${href}/`)) ? "page" : undefined}
        >
          <Icon size={19} />
          {label}
        </Link>
      ))}
    </nav>
  );
  return (
    <div className="doctor-workspace">
      <a className="skip-link" href="#portal-main">
        Aller au contenu
      </a>
      <aside className="doctor-sidebar">
        <Link href={root} className="doctor-brand">
          <span>
            <Activity size={25} />
          </span>
          MediRadar.
        </Link>
        <p className="workspace-label">ESPACE {label.toUpperCase()}</p>
        {links}
        <div className="sidebar-bottom">
          <LogoutButton />
          <p className="sidebar-version">PFA · Données fictives</p>
        </div>
      </aside>
      <div className="doctor-body">
        <header className="doctor-header">
          <div className="header-title">
            <button
              className="icon-button menu-toggle"
              aria-label="Ouvrir le menu"
              aria-expanded={open}
              onClick={() => setOpen(!open)}
            >
              {open ? <X /> : <Menu />}
            </button>
            <strong>Espace {label.toLowerCase()}</strong>
          </div>
          <div className="doctor-profile">
            <span className="avatar">
              {user.first_name[0]}
              {user.last_name[0]}
            </span>
            <div>
              <strong>
                {user.first_name} {user.last_name}
              </strong>
              <span>{label}</span>
            </div>
          </div>
        </header>
        {open && (
          <div className="panel portal-mobile-nav">
            {links}
            <LogoutButton />
          </div>
        )}
        <main id="portal-main" className="doctor-main">
          {children}
        </main>
        <footer className="doctor-footer">
          <span>MediRadar · Veille & continuité des soins</span>
          <span>Démonstration · Données fictives</span>
        </footer>
      </div>
    </div>
  );
}
