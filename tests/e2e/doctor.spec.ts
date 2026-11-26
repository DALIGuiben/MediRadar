import { test as base, expect } from "@playwright/test";
import { signIn, makeSelectable } from "./auth";

base.beforeEach(async ({ page }) => {
  await signIn(page);
});

const test = base.extend<{ browserChecks: void }>({
  browserChecks: [
    async ({ page }, use) => {
      const errors: string[] = [];
      const directDatabaseCalls: string[] = [];
      page.on("pageerror", (error) => errors.push(error.message));
      page.on("console", (message) => {
        if (message.type() === "error") errors.push(message.text());
      });
      page.on("request", (request) => {
        if (new URL(request.url()).hostname.endsWith("supabase.co"))
          directDatabaseCalls.push(request.url());
      });
      await use();
      expect(errors, "No browser runtime or console errors").toEqual([]);
      expect(
        directDatabaseCalls,
        "The browser never accesses Supabase directly",
      ).toEqual([]);
    },
    { auto: true },
  ],
});

test("dashboard and all sidebar destinations", async ({ page }) => {
  await page.goto("/medecin");
  await expect(
    page.getByRole("heading", { name: "Bonjour Dr. Mohamed Ali" }),
  ).toBeVisible();
  await expect(page.locator(".stat-card")).toHaveCount(4);
  await expect(page.locator(".shortage-card")).toHaveCount(3);
  await expect(page.getByRole("img", { name: /Metformine/ })).toBeVisible();
  for (const [label, title] of [
    ["Alertes de pénurie", "Alertes de pénurie"],
    ["Substitutions", "Assistant de substitution"],
    ["Patients", "Patients"],
    ["Tableau de bord", "Bonjour Dr. Mohamed Ali"],
  ]) {
    await page
      .getByRole("navigation", { name: "Navigation médecin" })
      .getByRole("link", { name: label, exact: true })
      .click();
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(title);
    await expect(
      page
        .getByRole("navigation")
        .getByRole("link", { name: label, exact: true }),
    ).toHaveAttribute("aria-current", "page");
  }
  await page.screenshot({
    path: "test-results/doctor-desktop.png",
    fullPage: true,
  });
});

test("alerts combine search, severity and region and recover from an empty result", async ({
  page,
}) => {
  await page.goto("/medecin/alertes");
  await page
    .getByRole("combobox", { name: "Niveau", exact: true })
    .selectOption("critical");
  await expect(page.getByRole("status")).toContainText("3 alertes");
  await page
    .getByRole("combobox", { name: "Région", exact: true })
    .selectOption("Tunis");
  await expect(page.getByRole("status")).toContainText("1 alerte");
  await page.getByLabel("Rechercher un médicament").fill("metformine");
  await page.getByRole("link", { name: "Consulter Metformine 850 mg" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Metformine 850 mg",
  );
  await expect(
    page.getByRole("heading", { name: "Pourquoi cette alerte ?" }),
  ).toBeVisible();
  await expect(page.getByRole("meter")).toHaveAttribute("aria-valuenow", "92");
  await page.getByRole("link", { name: "Rechercher une alternative" }).click();
  await expect(
    page.getByRole("radio", { name: /Metformine 850 mg/ }),
  ).toBeChecked();
  await page.goto("/medecin/alertes");
  await page.getByLabel("Rechercher un médicament").fill("introuvable");
  await expect(
    page.getByRole("heading", { name: "Aucune alerte trouvée." }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Réinitialiser les filtres" }).click();
  await expect(page.getByRole("status")).toContainText("8 alertes");
});

test("patient search, detail and context passed to the assistant", async ({
  page,
}) => {
  await page.goto("/medecin/patients");
  await page.getByLabel("Rechercher un patient").fill("PAT-2026-0018");
  await expect(page.getByRole("status")).toContainText("1 dossier");
  await page.getByRole("link", { name: "Consulter Ahmed Ben Salah" }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    "Ahmed Ben Salah",
  );
  await expect(page.getByText("Pénicilline", { exact: true })).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Historique récent" }),
  ).toBeVisible();
  await page
    .getByRole("listitem")
    .filter({ hasText: "Metformine 850 mg" })
    .getByRole("link", { name: "Évaluer une alternative" })
    .click();
  await expect(
    page.getByRole("radio", { name: /Metformine 850 mg/ }),
  ).toBeChecked();
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await expect(
    page.getByRole("radio", { name: /Ahmed Ben Salah/ }),
  ).toBeChecked();
  await page.goto("/medecin/patients");
  await page.getByLabel("Rechercher un patient").fill("inconnu");
  await expect(
    page.getByRole("heading", { name: "Aucun patient trouvé." }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Effacer la recherche" }).click();
  await expect(page.getByRole("status")).toContainText("8 dossiers");
});

test("substitution requires patient review, displays loading, supports ignore, cancel and explicit confirmation", async ({
  page,
}) => {
  await page.goto("/medecin/substitutions");
  await expect(
    page.getByRole("button", { name: "Continuer", exact: true }),
  ).toBeDisabled();
  await page.getByLabel("Rechercher un médicament").fill("introuvable");
  await expect(
    page.getByRole("heading", { name: "Aucun médicament trouvé." }),
  ).toBeVisible();
  await page.getByLabel("Rechercher un médicament").fill("metformine");
  await page.getByRole("radio", { name: /Metformine 850 mg/ }).check();
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await page.getByLabel("Nom ou identifiant patient").fill("inconnu");
  await expect(
    page.getByRole("heading", { name: "Aucun patient trouvé." }),
  ).toBeVisible();
  await page.getByLabel("Nom ou identifiant patient").fill("Ahmed");
  await page.getByRole("radio", { name: /Ahmed Ben Salah/ }).check();
  await expect(page.getByText("Pénicilline", { exact: true })).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Rechercher les alternatives" }),
  ).toBeDisabled();
  await page.getByRole("checkbox").check();
  await page
    .getByRole("button", { name: "Rechercher les alternatives" })
    .click();
  await expect(page.getByRole("status")).toContainText(
    "Recherche des alternatives",
  );
  const first = page
    .getByRole("article")
    .filter({ has: page.getByRole("heading", { name: "Metformine 1000 mg" }) });
  const blocked = page.getByRole("article").filter({
    has: page.getByRole("heading", { name: "Alternative thérapeutique B" }),
  });
  await makeSelectable(page);
  if (!(await blocked.count()))
    await page.getByRole("button", { name: /Réafficher/ }).click();
  await expect(
    blocked.getByRole("button", { name: "Sélectionner cette alternative" }),
  ).toBeDisabled();
  await blocked.getByRole("button", { name: "Rejeter" }).click();
  await expect(blocked).toHaveCount(0);
  await page.getByRole("button", { name: /Réafficher/ }).click();
  await expect(blocked).toBeVisible();
  await first
    .getByRole("button", { name: "Sélectionner cette alternative" })
    .click();
  const modal = page.getByRole("dialog", { name: "Confirmer la sélection ?" });
  await expect(modal).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(modal).toHaveCount(0);
  await expect(
    first.getByRole("button", { name: "Sélectionner cette alternative" }),
  ).toBeFocused();
  await first
    .getByRole("button", { name: "Sélectionner cette alternative" })
    .click();
  await modal.getByRole("button", { name: "Annuler", exact: true }).click();
  await expect(page.getByText(/décision enregistrée/i)).toHaveCount(0);
  await first
    .getByRole("button", { name: "Sélectionner cette alternative" })
    .click();
  await modal.getByRole("button", { name: "Confirmer", exact: true }).click();
  await expect(page.getByRole("status")).toContainText("décision enregistrée");
  await expect(page.getByRole("status")).toContainText(
    "Aucune prescription créée",
  );
  await page.screenshot({
    path: "test-results/doctor-substitution.png",
    fullPage: true,
  });
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Continuer", exact: true }),
  ).toBeDisabled();
});

test("unsupported medicine returns an empty state and changing patient resets review", async ({
  page,
}) => {
  await page.goto(
    "/medecin/substitutions?medicine=amlodipine&patient=PAT-2026-0018",
  );
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await page.getByRole("checkbox").check();
  await page.getByRole("radio", { name: /Sarra Mansouri/ }).check();
  await expect(page.getByRole("checkbox")).not.toBeChecked();
  await page.getByRole("checkbox").check();
  await page
    .getByRole("button", { name: "Rechercher les alternatives" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Aucune alternative trouvée." }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Nouvelle recherche" }).click();
  await expect(page.getByRole("radio", { name: /Amlodipine/ })).toBeChecked();
});

test("mobile and tablet routes do not overflow; drawer and dialogs are keyboard accessible", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const routes = [
    "/medecin",
    "/medecin/alertes",
    "/medecin/alertes/alert-001",
    "/medecin/substitutions",
    "/medecin/patients",
    "/medecin/patients/PAT-2026-0018",
  ];
  for (const route of routes) {
    await page.goto(route);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= window.innerWidth,
      ),
    ).toBe(true);
  }
  await page.getByRole("button", { name: "Ouvrir le menu" }).click();
  const drawer = page.getByRole("dialog", { name: "Menu médecin" });
  await expect(drawer).toBeVisible();
  await drawer.getByRole("link", { name: "Alertes de pénurie" }).click();
  await expect(drawer).not.toBeVisible();
  await expect(page.getByRole("table")).not.toBeVisible();
  await expect(page.locator(".mobile-cards .shortage-card")).toHaveCount(8);
  await page.getByRole("button", { name: "Ouvrir le menu" }).click();
  await page.keyboard.press("Escape");
  await expect(
    page.getByRole("button", { name: "Ouvrir le menu" }),
  ).toBeFocused();
  await page.goto("/medecin");
  await page.screenshot({
    path: "test-results/doctor-mobile.png",
    fullPage: true,
  });
  await page.setViewportSize({ width: 768, height: 1024 });
  await expect(
    page.getByRole("button", { name: "Ouvrir le menu" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
});

test("substitution remains usable at 320px and confirmation retains keyboard focus", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 740 });
  await page.goto(
    "/medecin/substitutions?medicine=metformin&patient=PAT-2026-0018",
  );
  await page.getByRole("button", { name: "Continuer", exact: true }).click();
  await page.getByRole("checkbox").check();
  await page
    .getByRole("button", { name: "Rechercher les alternatives" })
    .click();
  const alternative = page
    .getByRole("article")
    .filter({ has: page.getByRole("heading", { name: "Metformine 1000 mg" }) });
  await makeSelectable(page);
  await alternative
    .getByRole("button", { name: "Sélectionner cette alternative" })
    .click();
  const modal = page.getByRole("dialog", { name: "Confirmer la sélection ?" });
  await expect(modal).toBeVisible();
  for (let index = 0; index < 5; index += 1) {
    await page.keyboard.press("Tab");
    expect(
      await modal.evaluate((dialog) => dialog.contains(document.activeElement)),
    ).toBe(true);
  }
  await modal.getByRole("button", { name: "Confirmer", exact: true }).click();
  await expect(page.getByRole("status")).toBeFocused();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
});

test("notification filter, settings and logout dialogs", async ({ page }) => {
  await page.goto("/medecin");
  await page
    .getByRole("button", {
      name: "Afficher les notifications",
    })
    .click();
  await page
    .getByRole("link", { name: "Consulter les alertes critiques" })
    .click();
  await expect(
    page.getByRole("combobox", { name: "Niveau", exact: true }),
  ).toHaveValue("critical");
  await page.getByRole("button", { name: "Paramètres", exact: true }).click();
  await expect(page.getByRole("dialog")).toContainText(
    "Aucun paramètre de compte n’est enregistré",
  );
  await page.getByRole("button", { name: "Compris" }).click();
  await page.getByRole("button", { name: "Déconnexion", exact: true }).click();
  await expect(page.getByRole("dialog")).toContainText(
    "Quitter l’espace médecin",
  );
  await page.getByRole("button", { name: "Annuler", exact: true }).click();
});

base(
  "invalid detail identifiers show a useful missing-record state",
  async ({ page }) => {
    // Missing routes intentionally return 404; inspect their UI without the console fixture.
    for (const route of [
      "/medecin/alertes/inconnu",
      "/medecin/patients/inconnu",
    ]) {
      const response = await page.goto(route);
      expect([200, 404]).toContain(response?.status());
      await expect(
        page.getByRole("heading", { name: "Dossier introuvable" }),
      ).toBeVisible();
      await expect(
        page.getByRole("link", { name: "Retour au tableau de bord" }),
      ).toBeVisible();
    }
  },
);

base(
  "substitution API failure offers retry and recovers with live database results",
  async ({ page }) => {
    const runtimeErrors: string[] = [];
    page.on("pageerror", (error) => runtimeErrors.push(error.message));
    await page.route("**/api/backend/doctor/substitutions?**", (route) =>
      route.fulfill({
        status: 503,
        contentType: "application/json",
        headers: { "Access-Control-Allow-Origin": "http://localhost:3000" },
        body: JSON.stringify({ detail: "Database temporarily unavailable" }),
      }),
    );
    await page.goto(
      "/medecin/substitutions?medicine=metformin&patient=PAT-2026-0018",
    );
    await page.getByRole("button", { name: "Continuer", exact: true }).click();
    await page.getByRole("checkbox").check();
    await page
      .getByRole("button", { name: "Rechercher les alternatives" })
      .click();
    await expect(
      page.getByText("Impossible de charger les alternatives."),
    ).toBeVisible();
    await page.unroute("**/api/backend/doctor/substitutions?**");
    await page.getByRole("button", { name: "Réessayer" }).click();
    await expect(
      page.getByRole("heading", { name: "Metformine 1000 mg" }),
    ).toBeVisible();
    await makeSelectable(page);
    await page.route("**/api/backend/doctor/substitutions/decisions", (route) =>
      route.fulfill({
        status: 503,
        contentType: "application/json",
        body: JSON.stringify({ detail: "Decision temporarily unavailable" }),
      }),
    );
    await page.getByRole("button", { name: "Sélectionner cette alternative" }).first().click();
    const dialog = page.getByRole("dialog");
    await dialog.getByRole("button", { name: "Confirmer", exact: true }).click();
    await expect(dialog.getByRole("alert")).toHaveText("Decision temporarily unavailable");
    await page.unroute("**/api/backend/doctor/substitutions/decisions");
    await dialog.getByRole("button", { name: "Confirmer", exact: true }).click();
    await expect(dialog).toHaveCount(0);
    await expect(page.getByRole("status")).toContainText("décision enregistrée");
    expect(runtimeErrors).toEqual([]);
  },
);
