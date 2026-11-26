import { test, expect } from "@playwright/test";
import { demoPassword, signIn } from "./auth";

test("three role logins, protected routes and logout", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.goto("/medecin");
  await expect(page).toHaveURL(/\/login/);
  for (const [email, route, title] of [
    ["medecin@example.com", "/medecin", "Bonjour Dr. Mohamed Ali"],
    ["pharmacie@example.com", "/pharmacie", "Pharmacie Démo 1"],
    ["patient@example.com", "/patient", "Bonjour Ahmed Ben Salah"],
  ]) {
    await page.goto("/login");
    await page.getByLabel("Adresse e-mail", { exact: true }).fill(email);
    await page.getByLabel("Mot de passe", { exact: true }).fill(demoPassword);
    await page
      .getByRole("button", { name: "Se connecter", exact: true })
      .click();
    await expect(page).toHaveURL(new RegExp(route + "$"));
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(title);
    if (route !== "/medecin") {
      await page.goto("/medecin");
      await expect(page).toHaveURL(new RegExp(route + "$"));
    } else {
      await page
        .getByRole("button", { name: "Déconnexion", exact: true })
        .click();
    }
    await page
      .getByRole("button", { name: "Se déconnecter", exact: true })
      .click();
    await expect(page).toHaveURL(/\/login/);
    await page.goto(route);
    await expect(page).toHaveURL(/\/login/);
  }
  expect(errors).toEqual([]);
});

test("pharmacy stock update persists and history and alerts work", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await signIn(page, "pharmacie@example.com");
  const original = (
    await (await page.request.get("/api/backend/pharmacy/stock")).json()
  )[0];
  const id = original.medicine.uuid;
  try {
    await page.goto("/pharmacie/stock");
    await page
      .getByLabel("Rechercher un médicament")
      .fill(original.medicine.name);
    await page
      .getByRole("option")
      .filter({ hasText: original.medicine.name })
      .first()
      .click();
    const form = page.getByRole("form", {
      name: `Stock ${original.medicine.name}`,
    });
    await form
      .getByLabel("Quantité", { exact: true })
      .fill(String(original.quantity + 1));
    const saved = page.waitForResponse(
      (r) =>
        r.url().includes(`/pharmacy/stock/${id}`) &&
        r.request().method() === "PUT",
    );
    await form
      .getByRole("button", { name: "Enregistrer", exact: true })
      .click();
    expect((await saved).ok()).toBeTruthy();
    await page.reload();
    await expect(
      page
        .getByRole("form", { name: `Stock ${original.medicine.name}` })
        .getByLabel("Quantité", { exact: true }),
    ).toHaveValue(String(original.quantity + 1));
    const stored = await (
      await page.request.get(`/api/backend/pharmacy/stock/${id}`)
    ).json();
    expect(stored.quantity).toBe(original.quantity + 1);
    await page.goto("/pharmacie/historique");
    await expect(page.locator(".activity-list li").first()).toContainText(
      original.medicine.name,
    );
    await page.goto("/pharmacie/alertes");
    await expect(
      page.getByRole("heading", { name: "Metformine 850 mg" }),
    ).toBeVisible();
    await page.goto("/pharmacie/notifications");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      "Notifications",
    );
  } finally {
    await page.request.put(`/api/backend/pharmacy/stock/${id}`, {
      headers: { Origin: "http://localhost:3000" },
      data: { quantity: original.quantity, status: original.status },
    });
  }
  expect(errors).toEqual([]);
});

test("patient treatments, safe alerts and notification read state persist", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await signIn(page, "patient@example.com");
  await page.goto("/patient/traitements");
  await expect(
    page.getByRole("heading", { name: "Metformine 850 mg" }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: /modifier|substitut/i }),
  ).toHaveCount(0);
  await page.goto("/patient/alertes");
  await expect(
    page.getByText(/Ne modifiez pas votre traitement seul/),
  ).toBeVisible();
  const notifications = await (
    await page.request.get("/api/backend/notifications")
  ).json();
  const first = notifications[0];
  await page.request.patch(`/api/backend/notifications/${first.id}`, {
    headers: { Origin: "http://localhost:3000" },
    data: { is_read: false },
  });
  try {
    await page.goto("/patient/notifications");
    await page
      .getByRole("button", { name: "Marquer comme lue" })
      .first()
      .click();
    await expect(page.getByText("Lue", { exact: true }).first()).toBeVisible();
    await page.reload();
    const stored = await (
      await page.request.get("/api/backend/notifications")
    ).json();
    expect(stored.find((n: { id: string }) => n.id === first.id).isRead).toBe(
      true,
    );
  } finally {
    await page.request.patch(`/api/backend/notifications/${first.id}`, {
      headers: { Origin: "http://localhost:3000" },
      data: { is_read: first.isRead },
    });
  }
  expect(errors).toEqual([]);
});

test("patient navigation stays available inside Community", async ({ page }) => {
  await signIn(page, "patient@example.com");
  const invalidMedicine = await page.request.post("/api/backend/community/posts", {
    headers: { Origin: "http://localhost:3000" },
    data: {
      medicine_id: "00000000-0000-0000-0000-000000000000",
      post_type: "not_found",
      text: "Vérification du routage de publication.",
    },
  });
  expect(invalidMedicine.status()).toBe(404);
  expect((await invalidMedicine.json()).detail).toMatch(/médicament introuvable/i);
  await page.goto("/patient");
  const navigation = page.getByRole("navigation", { name: "Navigation patient" });
  const communityLink = navigation.getByRole("link", { name: "Communauté", exact: true });
  await expect(communityLink).toBeVisible();
  await communityLink.click();
  await expect(page).toHaveURL(/\/communaute$/);
  await expect(page.getByRole("heading", { name: "Communauté MediRadar" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Navigation patient" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Navigation patient" }).getByRole("link", { name: "Communauté", exact: true })).toHaveAttribute("aria-current", "page");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Ouvrir le menu" }).click();
  await expect(page.getByRole("navigation", { name: "Navigation patient" }).last()).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Navigation patient" }).last().getByRole("link", { name: "Communauté", exact: true })).toBeVisible();
});

test("pharmacy and patient portals fit mobile and tablet screens", async ({
  page,
}) => {
  for (const [email, routes] of [
    [
      "pharmacie@example.com",
      [
        "/pharmacie",
        "/pharmacie/stock",
        "/pharmacie/alertes",
        "/pharmacie/historique",
      ],
    ],
    [
      "patient@example.com",
      [
        "/patient",
        "/patient/traitements",
        "/patient/alertes",
        "/patient/notifications",
      ],
    ],
  ] as const) {
    await signIn(page, email);
    for (const width of [390, 768]) {
      await page.setViewportSize({ width, height: 844 });
      for (const route of routes) {
        await page.goto(route);
        await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
        expect(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        ).toBe(true);
      }
    }
    await page.getByRole("button", { name: "Ouvrir le menu" }).click();
    await expect(page.getByRole("navigation").last()).toBeVisible();
    await page.getByRole("button", { name: "Ouvrir le menu" }).click();
  }
});
