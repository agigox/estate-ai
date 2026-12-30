import { expect, test } from "@playwright/test";

test("homepage links, active navigation and logo destinations", { tag: "@v1" }, async ({ page }, testInfo) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Deux outils pour avancer.");
  const nav = page.getByRole("navigation", { name: "Navigation principale" });
  await expect(nav.getByRole("link", { name: "Accueil", exact: true })).toHaveAttribute("aria-current", "page");
  await page.setViewportSize({ width: 1440, height: 1100 });
  await page.screenshot({ path: testInfo.outputPath("home-desktop.png"), fullPage: true });
  await page.getByRole("link", { name: "Ouvrir le simulateur", exact: true }).click();
  await expect(page).toHaveURL(/\/simulateur$/);
  await expect(nav.getByRole("link", { name: "Simulateur", exact: true })).toHaveAttribute("aria-current", "page");
  await expect(nav.getByRole("link", { name: "Assistant documentaire" })).not.toHaveAttribute("aria-current");
  await page.getByRole("link", { name: "EstateAI — accueil" }).click();
  await expect(page).toHaveURL("/");
  await page.getByRole("link", { name: "Interroger un document", exact: true }).click();
  await expect(page).toHaveURL(/\/documents$/);
  await expect(nav.getByRole("link", { name: "Assistant documentaire" })).toHaveAttribute("aria-current", "page");
  await expect(nav.getByRole("link", { name: "Simulateur", exact: true })).not.toHaveAttribute("aria-current");
  await page.getByRole("link", { name: "EstateAI — accueil" }).click();
  await expect(page).toHaveURL("/");
  await nav.getByRole("link", { name: "Simulateur", exact: true }).click();
  await nav.getByRole("link", { name: "Assistant documentaire" }).click();
  await expect(page).toHaveURL(/\/documents$/);
});

test("mobile menu supports all pages, dismissal and keyboard focus", { tag: "@v1" }, async ({ page }, testInfo) => {
  for (const width of [390, 320]) {
    await page.setViewportSize({ width, height: 844 });
    for (const path of ["/", "/simulateur", "/documents"]) {
      await page.goto(path);
      const menu = page.getByRole("button", { name: "Menu", exact: true });
      await expect(menu).toHaveAttribute("aria-expanded", "false");
      await expect(page.getByRole("navigation")).toHaveCount(0);
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
      if (width === 390 && path === "/") await page.screenshot({ path: testInfo.outputPath("home-mobile.png"), fullPage: true });
      await menu.click();
      const dialog = page.getByRole("dialog", { name: "Menu de navigation" });
      await expect(dialog).toBeVisible();
      await expect(menu).toHaveAttribute("aria-expanded", "true");
      const nav = dialog.getByRole("navigation");
      await expect(nav.locator('[aria-current="page"]')).toHaveCount(1);
      for (const link of await nav.getByRole("link").all()) {
        const rect = await link.boundingBox();
        expect(rect!.height).toBeGreaterThanOrEqual(44);
        expect(rect!.x + rect!.width).toBeLessThanOrEqual(width);
      }
      if (width === 390 && path === "/") await page.screenshot({ path: testInfo.outputPath("menu-mobile.png") });
      await expect(dialog.getByRole("button", { name: "Fermer" })).toBeFocused();
      await page.keyboard.press("Tab");
      await expect(dialog.getByRole("link", { name: "EstateAI — accueil" })).toBeFocused();
      await page.keyboard.press("Escape");
      await expect(dialog).not.toBeVisible();
      await expect(menu).toBeFocused();
      await menu.click();
      await dialog.getByRole("button", { name: "Fermer" }).click();
      await expect(menu).toBeFocused();
    }
  }
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Aller au contenu" })).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "EstateAI — accueil" })).toBeFocused();
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("link", { name: "Simulateur", exact: true }).click();
  await expect(page).toHaveURL(/\/simulateur$/);
  await expect(dialog).not.toBeVisible();
  await page.getByRole("button", { name: "Menu", exact: true }).click();
  await page.setViewportSize({ width: 1200, height: 900 });
  await expect(dialog).not.toBeVisible();
  await expect(page.getByRole("navigation")).toBeVisible();
});
