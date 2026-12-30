import { expect, test } from "@playwright/test";

const filename = "01-versailles-appartement.pdf";
const answer = { answer: "L’appartement à Versailles comprend 2 chambres. Source : 01-versailles-appartement.pdf, page 1.", retrieved_passages: [{ filename, page: 1, text: "Il comprend 3 pièces principales, dont 2 chambres." }] };

test("initial fields, new logo and keyboard access", async ({ page }) => {
  await page.goto("/documents");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Aller à l’assistant" })).toBeFocused();
  await expect(page.getByLabel("Document immobilier", { exact: true })).toHaveValue("");
  await expect(page.getByRole("button", { name: "Poser la question" })).toBeDisabled();
  await page.getByLabel("Document immobilier", { exact: true }).selectOption(filename);
  await page.getByLabel("Votre question", { exact: true }).fill("   ");
  await expect(page.getByRole("button", { name: "Poser la question" })).toBeDisabled();
  expect(await page.getByRole("img", { name: "EstateAI", exact: true }).evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0)).toBeTruthy();
});

test("loading, answer with evidence, mobile layout and stale-result clearing", async ({ page }, testInfo) => {
  let release!: () => void;
  const wait = new Promise<void>(resolve => { release = resolve; });
  await page.route("**/api/documents/ask", async route => { await wait; await route.fulfill({ json: answer }); });
  await page.goto("/documents");
  await page.getByLabel("Document immobilier", { exact: true }).selectOption(filename);
  await page.getByLabel("Votre question", { exact: true }).fill("Combien de chambres possède l’appartement à Versailles ?");
  await page.getByRole("button", { name: "Poser la question" }).click();
  await expect(page.getByRole("button", { name: "Recherche en cours…" })).toBeDisabled();
  await expect(page.getByRole("status")).toContainText("Nous consultons");
  release();
  const result = page.getByRole("region", { name: "Réponse", exact: true });
  await expect(result).toBeFocused();
  await expect(result).toContainText("2 chambres");
  await expect(result).toContainText(`${filename} · page 1`);
  await page.screenshot({ path: testInfo.outputPath("documents-desktop.png"), fullPage: true });
  for (const width of [390, 320]) {
    await page.setViewportSize({ width, height: 844 });
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  }
  await page.screenshot({ path: testInfo.outputPath("documents-mobile.png"), fullPage: true });
  await page.getByLabel("Votre question", { exact: true }).fill("Quel prix ?");
  await expect(result).toHaveCount(0);
  await page.getByRole("button", { name: "Poser la question" }).click();
  await expect(result).toBeVisible();
  await page.getByLabel("Document immobilier", { exact: true }).selectOption("02-sartrouville-maison.pdf");
  await expect(result).toHaveCount(0);
});

test("outage retry keeps inputs and missing information remains a normal result", async ({ page }) => {
  let calls = 0;
  await page.route("**/api/documents/ask", route => {
    calls++;
    return route.fulfill(calls === 1 ? { status: 503, json: { detail: { code: "document_assistant_unavailable" } } } : {
      json: { answer: "Je ne trouve pas cette information dans les extraits fournis.", retrieved_passages: [] },
    });
  });
  await page.goto("/documents");
  await page.getByLabel("Document immobilier", { exact: true }).selectOption(filename);
  await page.getByLabel("Votre question", { exact: true }).fill("Année de construction ?");
  await page.getByRole("button", { name: "Poser la question" }).click();
  await expect(page.getByRole("alert", { name: "Réponse indisponible" })).toBeVisible();
  await expect(page.getByLabel("Votre question", { exact: true })).toHaveValue("Année de construction ?");
  await page.getByRole("button", { name: "Réessayer" }).click();
  await expect(page.getByRole("region", { name: "Information non trouvée" })).toBeVisible();
  await page.getByRole("button", { name: "Reformuler la question" }).click();
  await expect(page.getByLabel("Votre question", { exact: true })).toBeFocused();
});

test("real API returns cited evidence through the Next proxy", { tag: "@v1" }, async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto("/documents");
  await page.getByLabel("Document immobilier", { exact: true }).selectOption(filename);
  await page.getByLabel("Votre question", { exact: true }).fill("Combien de chambres possède l’appartement à Versailles ?");
  await page.getByRole("button", { name: "Poser la question" }).click();
  const result = page.getByRole("region", { name: "Réponse", exact: true });
  const reply = result.locator("p").first();
  await expect(reply).toContainText(/(?:2|deux) chambres/i, { timeout: 140_000 });
  await expect(reply).toContainText(filename);
  await expect(reply).toContainText(/page 1\b/i);
  await expect(result).toContainText(`${filename} · page 1`);
});

test("real assistant abstains when the construction year is absent", { tag: "@v1" }, async ({ page }) => {
  test.setTimeout(150_000);
  await page.goto("/documents");
  await page.getByLabel("Document immobilier", { exact: true }).selectOption("02-sartrouville-maison.pdf");
  await page.getByLabel("Votre question", { exact: true }).fill("En quelle année la maison à Sartrouville a-t-elle été construite ?");
  await page.getByRole("button", { name: "Poser la question" }).click();
  const result = page.getByRole("region", { name: "Information non trouvée" });
  await expect(result.locator("p").first()).toHaveText("Je ne trouve pas cette information dans les extraits fournis.", { timeout: 140_000 });
});
