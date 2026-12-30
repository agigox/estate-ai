import { expect, test, type Page } from "@playwright/test";

async function fillProperty(page: Page) {
  await page.getByLabel("Commune", { exact: true }).selectOption("78646");
  await page.getByLabel("Surface bâtie (m²)", { exact: true }).fill("72");
  await page.getByLabel("Pièces principales", { exact: true }).fill("3");
  await page.getByRole("checkbox").nth(0).check();
  await page.getByRole("checkbox").nth(1).check();
}

test("initial state, keyboard access, required fields and explicit confirmations", async ({ page }) => {
  let requests = 0;
  page.on("request", (r) => { if (r.url().endsWith("/api/predict")) requests++; });
  await page.goto("/simulateur");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Aller au simulateur" })).toBeFocused();
  await expect(page.getByRole("checkbox").nth(0)).not.toBeChecked();
  await expect(page.getByRole("checkbox").nth(1)).not.toBeChecked();
  await expect(page.getByRole("heading", { name: "Deux scénarios, un même bien" })).toHaveCount(0);
  await page.getByRole("button", { name: "Lancer les simulations" }).click();
  await expect(page.getByLabel("Commune", { exact: true })).toBeFocused();
  await fillProperty(page);
  await page.getByRole("checkbox").nth(0).uncheck();
  await page.getByRole("button", { name: "Lancer les simulations" }).click();
  await expect(page.getByRole("checkbox").nth(0)).toBeFocused();
  expect(requests).toBe(0);
});

test("real API prediction on desktop and mobile, no stale result after edits", { tag: "@v1" }, async ({ page }, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/simulateur");
  await fillProperty(page);
  const prediction = page.waitForResponse(response => new URL(response.url()).pathname === "/api/predict");
  await page.getByRole("button", { name: "Lancer les simulations" }).click();
  const response = await prediction;
  expect(response.status()).toBe(200);
  // This reference case is frozen with the V1 artifact in docs/api-prototype-contract.md.
  const prices = [526274.55, 498349.90];
  expect(await response.json()).toMatchObject({
    model_version: "dvf-demo-v1",
    scenarios: [
      { dependency_recorded: false, estimated_transaction_price_eur: prices[0] },
      { dependency_recorded: true, estimated_transaction_price_eur: prices[1] },
    ],
  });
  const result = page.getByRole("region", { name: "Deux scénarios, un même bien" });
  await expect(result).toBeVisible();
  await expect(result).toBeFocused();
  const euros = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR", maximumFractionDigits: 0 });
  await expect(result.locator("dd")).toHaveText(prices.map(price => euros.format(price)));
  await expect(result).toContainText("ni un intervalle de confiance");
  await page.screenshot({ path: testInfo.outputPath("desktop.png"), fullPage: true });
  for (const width of [390, 320]) {
    await page.setViewportSize({ width, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy();
    await expect(page.getByRole("button", { name: "Lancer les simulations" })).toBeEnabled();
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: testInfo.outputPath("mobile.png"), fullPage: true });
  await page.getByLabel("Surface bâtie (m²)", { exact: true }).fill("73");
  await expect(result).toHaveCount(0);
  expect(errors).toEqual([]);
});

test("pending state prevents duplicate requests; outage allows retry with preserved inputs", async ({ page }) => {
  let release!: () => void;
  const wait = new Promise<void>((resolve) => { release = resolve; });
  await page.route("**/api/predict", async (route) => {
    await wait;
    await route.fulfill({ status: 503, json: { detail: { code: "service_unavailable" } } });
  });
  await page.goto("/simulateur");
  await fillProperty(page);
  await page.getByRole("button", { name: "Lancer les simulations" }).click();
  await expect(page.getByRole("button", { name: "Calcul en cours…" })).toBeDisabled();
  await expect(page.getByRole("status")).toContainText("Nous préparons les deux simulations");
  release();
  await expect(page.getByRole("alert", { name: "Service momentanément indisponible" })).toBeVisible();
  await expect(page.getByLabel("Surface bâtie (m²)", { exact: true })).toHaveValue("72");
  await page.unroute("**/api/predict");
  await page.getByRole("button", { name: "Réessayer" }).click();
  await expect(page.getByRole("region", { name: "Deux scénarios, un même bien" })).toBeVisible();
});

test("real unsupported area is explained without displaying an estimate", { tag: "@v1" }, async ({ page }) => {
  await page.goto("/simulateur");
  await fillProperty(page);
  await page.getByLabel("Surface bâtie (m²)", { exact: true }).fill("999999");
  await page.getByRole("button", { name: "Lancer les simulations" }).click();
  await expect(page.getByRole("alert", { name: "Bien non couvert" })).toContainText("Cette surface dépasse le périmètre");
  await expect(page.locator("dd")).toHaveCount(0);
  await page.getByRole("button", { name: "Modifier les informations" }).click();
  await expect(page.getByLabel("Commune", { exact: true })).toBeFocused();
});

test("invalid response cannot produce a fabricated price", async ({ page }) => {
  await page.route("**/api/predict", (route) => route.fulfill({ json: { scenarios: [{ price: 999 }] } }));
  await page.goto("/simulateur");
  await fillProperty(page);
  await page.getByRole("button", { name: "Lancer les simulations" }).click();
  await expect(page.getByRole("alert", { name: "Service momentanément indisponible" })).toBeVisible();
  await expect(page.locator("dd")).toHaveCount(0);
});
