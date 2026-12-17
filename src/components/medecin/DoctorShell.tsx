"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import {
  Activity,
  Bot,
  Bell,
  ChevronRight,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquareText,
  Pill,
  Settings,
  ShieldCheck,
  Stethoscope,
  TriangleAlert,
  Users,
  X,
} from "lucide-react";
import { Modal, trapDialogFocus } from "./Modal";
import type { DoctorContext } from "@/types/doctor";
import { formatDate } from "./format";
import { LogoutButton } from "@/components/portal/LogoutButton";
import { Notifications } from "@/components/portal/Notifications";
const navigation = [
  { href: "/medecin", label: "Tableau de bord", icon: LayoutDashboard },
  {
    href: "/medecin/alertes",
    label: "Alertes de pénurie",
    icon: TriangleAlert,
  },
  { href: "/medecin/signalements", label: "Réviser les signalements", icon: MessageSquareText },
  { href: "/medecin/copilot", label: "Assistant IA", icon: Bot },
  { href: "/medecin/substitutions", label: "Substitutions", icon: Pill },
  { href: "/medecin/patients", label: "Patients", icon: Users },
  { href: "/communaute", label: "Communauté", icon: MessageSquareText },
];
function SidebarContent({
  close,
  onSettings,
  onLogout,
}: {
  close: () => void;
  onSettings: () => void;
  onLogout: () => void;
}) {
  const path = usePathname();
  return (
    <>
      <Link href="/medecin" className="doctor-brand" onClick={close}>
        <span>
          <Activity size={25} />
        </span>
        MediRadar<span className="brand-period">.</span>
      </Link>
      <div className="workspace-label">
        <Stethoscope size={16} /> ESPACE MÉDECIN
      </div>
      <p className="nav-caption">VOTRE ESPACE</p>
      <nav aria-label="Navigation médecin">
        {navigation.map(({ href, label, icon: Icon }) => {
          const active =
            href === "/medecin" ? path === href : path.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              onClick={close}
              className={`doctor-nav-link ${active ? "is-active" : ""}`}
              aria-current={active ? "page" : undefined}
            >
              <Icon size={19} />
              <span>{label}</span>
              {active && <ChevronRight size={15} />}
            </Link>
          );
        })}
      </nav>
      <div className="sidebar-bottom">
        <div className="sidebar-note">
          <ShieldCheck size={21} />
          <strong>Éclairer vos décisions.</strong>
          <p>Anticiper les pénuries, préserver la continuité des soins.</p>
        </div>
        <button onClick={onSettings} className="doctor-nav-link">
          <Settings size={19} />
          Paramètres
        </button>
        <button onClick={onLogout} className="doctor-nav-link">
          <LogOut size={19} />
          Déconnexion
        </button>
        <div className="sidebar-version">
          <span className="status-dot" />
          Prototype · Démonstration
        </div>
      </div>
    </>
  );
}
export function DoctorShell({
  children,
  doctor,
}: {
  children: ReactNode;
  doctor?: DoctorContext;
}) {
  const doctorName = doctor
    ? `Dr. ${doctor.firstName} ${doctor.lastName}`
    : "Profil indisponible";
  const path = usePathname();
  const current = [...navigation]
    .reverse()
    .find((item) => path.startsWith(item.href));
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [modal, setModal] = useState<
    "settings" | "logout" | "notifications" | null
  >(null);
  const drawer = useRef<HTMLDialogElement>(null);
  const menuButton = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (drawerOpen) drawer.current?.showModal();
    else drawer.current?.close();
  }, [drawerOpen]);
  function closeDrawer() {
    setDrawerOpen(false);
    if (drawerOpen) menuButton.current?.focus();
  }
  function openModal(value: typeof modal) {
    closeDrawer();
    setModal(value);
  }
  const sidebarProps = {
    close: closeDrawer,
    onSettings: () => openModal("settings"),
    onLogout: () => openModal("logout"),
  };
  return (
    <div className="doctor-workspace">
      <a className="skip-link" href="#doctor-main">
        Aller au contenu
      </a>
      <aside className="doctor-sidebar">
        <SidebarContent {...sidebarProps} />
      </aside>
      <dialog
        className="doctor-drawer"
        ref={drawer}
        aria-label="Menu médecin"
        onKeyDown={trapDialogFocus}
        onCancel={(event) => {
          event.preventDefault();
          closeDrawer();
        }}
        onClick={(event) => {
          if (event.target === event.currentTarget) closeDrawer();
        }}
      >
        <button
          className="icon-button drawer-close"
          aria-label="Fermer le menu"
          onClick={closeDrawer}
        >
          <X />
        </button>
        <SidebarContent {...sidebarProps} />
      </dialog>
      <div className="doctor-body">
        <header className="doctor-header">
          <div className="header-title">
            <button
              ref={menuButton}
              className="icon-button menu-toggle"
              aria-label="Ouvrir le menu"
              aria-expanded={drawerOpen}
              onClick={() => setDrawerOpen(true)}
            >
              <Menu size={21} />
            </button>
            <span>Espace médecin</span>
            <ChevronRight size={14} aria-hidden="true" />
            <strong>{current?.label}</strong>
          </div>
          <div className="header-actions">
            <button
              className="icon-button notification-button"
              aria-label="Afficher les notifications"
              onClick={() => setModal("notifications")}
            >
              <Bell size={20} />
              <span />
            </button>
            <div className="doctor-profile">
              <span className="avatar">
                {doctor ? `${doctor.firstName[0]}${doctor.lastName[0]}` : "—"}
              </span>
              <div>
                <strong>{doctorName}</strong>
                <span>{doctor?.specialty}</span>
              </div>
            </div>
          </div>
        </header>
        <main id="doctor-main" className="doctor-main">
          {children}
        </main>
        <footer className="doctor-footer">
          <span>MediRadar · Veille & continuité des soins</span>
          <span>
            Données fictives
            {doctor?.dataUpdatedAt
              ? ` · ${formatDate(doctor.dataUpdatedAt)}`
              : ""}
          </span>
        </footer>
      </div>
      {modal === "settings" && (
        <Modal
          title="Paramètres de démonstration"
          onClose={() => setModal(null)}
        >
          <p>
            Profil : {doctorName} · {doctor?.specialty}
          </p>
          <p className="muted">
            Langue : français · Région de référence :{" "}
            {doctor?.referenceRegion ?? "Indisponible"}.
          </p>
          <p className="muted">
            Ce prototype utilise uniquement des données fictives. Aucun
            paramètre de compte n’est enregistré.
          </p>
          <button className="button" onClick={() => setModal(null)}>
            Compris
          </button>
        </Modal>
      )}
      {modal === "logout" && (
        <Modal
          title="Quitter l’espace médecin ?"
          onClose={() => setModal(null)}
        >
          <p>
            Vous allez revenir à la page de connexion. Vos décisions
            enregistrées restent disponibles dans le dossier.
          </p>
          <div className="button-row">
            <button
              className="button button-secondary"
              onClick={() => setModal(null)}
            >
              Annuler
            </button>
            <LogoutButton />
          </div>
        </Modal>
      )}
      {modal === "notifications" && (
        <Modal title="Notifications" onClose={() => setModal(null)}>
          <p>
            {doctor
              ? `${doctor.criticalAlerts} alertes critiques sont à examiner.`
              : "Données indisponibles."}
          </p>
          <Notifications />
          <Link
            className="button"
            href="/medecin/alertes?level=critical"
            onClick={() => setModal(null)}
          >
            Consulter les alertes critiques
          </Link>
        </Modal>
      )}
    </div>
  );
}
