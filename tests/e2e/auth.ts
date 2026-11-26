import { expect, type Page } from "@playwright/test";
import { resolve } from "node:path";
import { loadEnvFile } from "node:process";

loadEnvFile(resolve(process.cwd(), "backend/.env"));
export const demoPassword = process.env.DEMO_PASSWORD!;
if (!demoPassword)
  throw new Error(
    "Run backend/init_local_env.py and seed_platform.py before browser tests.",
  );

export async function signIn(page: Page, email = "medecin@example.com") {
  const response = await page.request.post("/api/backend/auth/login", {
    headers: { Origin: "http://localhost:3000" },
    data: { email, password: demoPassword },
  });
  expect(response.ok(), "Demo login succeeds").toBeTruthy();
}

export async function makeSelectable(page: Page) {
  const option = page
    .getByRole("article")
    .filter({ has: page.getByRole("heading", { name: "Metformine 1000 mg" }) });
  await expect(option).toBeVisible();
  if (
    await option.getByRole("button", { name: "Décision enregistrée" }).count()
  ) {
    await option.getByRole("button", { name: "Rejeter", exact: true }).click();
    await expect(option).toHaveCount(0);
    await page.getByRole("button", { name: /Réafficher/ }).click();
  }
}
