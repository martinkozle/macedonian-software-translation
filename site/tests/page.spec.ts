/** The page itself: what is there before a file is chosen, in both languages. */

import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import en from "../text/en.json" with { type: "json" };
import mk from "../text/mk.json" with { type: "json" };
import { CheckerPage, fixture } from "./checker-page.ts";

const PAGES = [
  { language: "mk", path: "", text: mk, otherPath: /\/en\/$/ },
  { language: "en", path: "en/", text: en, otherPath: /\/macedonian-software-translation\/$/ },
];

for (const { language, path, text, otherPath } of PAGES) {
  test(`${language}: the example is there without JavaScript and Python`, async ({ browser, baseURL }) => {
    const context = await browser.newContext({ javaScriptEnabled: false, baseURL: baseURL ?? "" });
    const page = await context.newPage();
    await page.goto(path);
    await expect(page.locator("html")).toHaveAttribute("lang", language);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(text.page.title);
    await expect(page.getByRole("heading", { name: text.result.example })).toBeVisible();
    await expect(page.locator("#texts mark").first()).toHaveText("Превземањето");
    await expect(page.locator("#texts .level").first()).toHaveText(text.level.error);
    await context.close();
  });

  test(`${language}: the link leads to the other language`, async ({ page }) => {
    await page.goto(path);
    await page.getByRole("link", { name: text.page.otherLanguage }).click();
    await expect(page).toHaveURL(otherPath);
  });

  for (const colorScheme of ["light", "dark"] as const) {
    test(`${language}, ${colorScheme}: axe finds nothing`, async ({ page }) => {
      await page.emulateMedia({ colorScheme });
      await page.goto(path);
      const { violations } = await new AxeBuilder({ page }).analyze();
      expect(violations).toEqual([]);
    });
  }

  test(`${language}: nothing is wider than a narrow window`, async ({ page }) => {
    await page.setViewportSize({ width: 360, height: 740 });
    await page.goto(path);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(360);
  });
}

test("the page asks no other host for anything", async ({ page, baseURL }) => {
  const hosts = new Set<string>();
  page.context().on("request", (request) => hosts.add(new URL(request.url()).host));
  const checker = new CheckerPage(page);
  await checker.open();
  await checker.choose(fixture("typical.po"));
  await checker.expectResultFor("typical.po");
  expect([...hosts]).toEqual([new URL(baseURL ?? "").host]);
});

test("every Macedonian letter comes from the fonts of the page", async ({ page }) => {
  await page.goto("");
  await page.evaluate(() => {
    const letters = "абвгдѓежзѕијклљмнњопрстќуфхцчџшѐѝ";
    document.body.innerHTML = `<div id="sample">
      <p style="font-family: var(--serif)">${letters}${letters.toUpperCase()}„“…–</p>
      <p style="font-family: var(--serif); font-style: italic">${letters}${letters.toUpperCase()}</p>
      <p style="font-family: var(--sans)">${letters}${letters.toUpperCase()}„“…–</p></div>`;
  });
  await page.evaluate(() => document.fonts.ready);
  const session = await page.context().newCDPSession(page);
  await session.send("DOM.enable");
  await session.send("CSS.enable");
  const { root } = await session.send("DOM.getDocument");
  const names = new Set<string>();
  for (const paragraph of [1, 2, 3]) {
    const { nodeId } = await session.send("DOM.querySelector", {
      nodeId: root.nodeId,
      selector: `#sample p:nth-child(${paragraph})`,
    });
    const { fonts } = await session.send("CSS.getPlatformFontsForNode", { nodeId });
    for (const font of fonts) names.add(`${font.familyName}${font.isCustomFont ? "" : " (system)"}`);
  }
  expect(
    [...names].filter((name) => !/^Source (Serif|Sans)/.test(name) || name.endsWith("(system)")),
  ).toEqual([]);
  expect(names.size).toBeGreaterThan(0);
});
