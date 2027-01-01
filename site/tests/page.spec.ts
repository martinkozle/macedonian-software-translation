/** The page itself: what is there before a file is chosen, in both languages. */

import { gzipSync } from "node:zlib";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";
import { readMistakes } from "../build/handbook.ts";
import correctedExample from "../example/mk.corrected.json" with { type: "json" };
import { formatNumber } from "../src/text.ts";
import en from "../text/en.json" with { type: "json" };
import mk from "../text/mk.json" with { type: "json" };
import { CheckerPage, fixture } from "./checker-page.ts";

const PAGES = [
  { language: "mk", path: "", text: mk, otherPath: /\/en\/$/ },
  { language: "en", path: "en/", text: en, otherPath: "/" },
] as const;

/** Everything except Python, which loads after the page. */
const SIZE_LIMIT = 400_000;

async function findViolations(page: Page): Promise<unknown[]> {
  const { violations } = await new AxeBuilder({ page }).analyze();
  return violations.map(({ id, nodes }) => ({ id, nodes: nodes.map((node) => node.html) }));
}

for (const { language, path, text, otherPath } of PAGES) {
  test(`${language}: the page can be read without JavaScript`, async ({ browser, baseURL }) => {
    const context = await browser.newContext({ javaScriptEnabled: false, baseURL: baseURL ?? "" });
    const page = await context.newPage();
    await page.goto(path);
    await expect(page.locator("html")).toHaveAttribute("lang", language);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(text.page.title);
    await expect(page.locator("noscript p")).toBeVisible();
    await expect(page.locator("#picture .spot").filter({ hasText: "сеуште" })).toBeVisible();
    for (const heading of [text.agent.heading, text.glossary.heading, text.handbook.mistakes]) {
      await expect(page.getByRole("heading", { name: heading })).toBeVisible();
    }
    await expect(page.locator(".prompt pre")).toBeVisible();
    await expect(page.getByRole("button", { name: text.copy.button })).toHaveCount(0);
    await context.close();
  });

  test(`${language}: the link leads to the other language`, async ({ page }) => {
    await page.goto(path);
    await page.getByRole("link", { name: text.page.otherLanguage }).click();
    await expect(page).toHaveURL(otherPath);
  });

  for (const colorScheme of ["light", "dark"] as const) {
    test(`${language}, ${colorScheme}: axe finds nothing`, async ({ page }) => {
      await page.emulateMedia({ colorScheme, reducedMotion: "reduce" });
      await page.goto(path);
      expect(await findViolations(page)).toEqual([]);
      await page.locator('button[data-view="corrected"]').click();
      expect(await findViolations(page)).toEqual([]);
      await page.goto(`${path}#example`);
      await page.reload(); // only the part after # is another one, so goto does not load the page
      await expect(page.locator("#result .row").first()).toBeVisible();
      expect(await findViolations(page)).toEqual([]);
    });
  }

  test(`${language}: nothing is wider than a narrow window`, async ({ page }) => {
    const readWidth = () => page.evaluate(() => document.documentElement.scrollWidth);
    for (const width of [320, 360]) {
      await page.setViewportSize({ width, height: 740 });
      await page.goto(path);
      expect(await readWidth()).toBe(width);
      await page.locator('a[href="#example"]').click();
      await expect(page.locator("#result .row").first()).toBeVisible();
      expect(await readWidth()).toBe(width);
    }
  });
}

test("axe finds nothing in a result that is grouped by rule", async ({ page }) => {
  const checker = new CheckerPage(page);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await checker.open("");
  const entries = Array.from({ length: 40 }, (_, index) => `Add ${index}\tДодади датотека ${index}`);
  const buffer = Buffer.from(entries.join("\n"));
  await page.locator("#files").setInputFiles({ name: "long.tsv", mimeType: "text/plain", buffer });
  await checker.expectResultFor("long.tsv");
  await expect(page.locator("#rules button").first()).toBeVisible();
  expect(await findViolations(page)).toEqual([]);
});

test("the picture goes from mistake to mistake", async ({ page }) => {
  await page.goto("en/");
  const callout = page.locator("#callout");
  const next = page.getByRole("button", { name: en.example.next });
  await expect(callout.locator(".note:visible")).toContainText("Преземањето");
  const total = await page.locator("#picture .spot:visible").count();
  for (let number = 2; number <= total; number += 1) {
    await next.click();
    await expect(page.locator("#position")).toHaveText(`${number} of ${total}`);
    await expect(page.locator('#picture .spot[aria-pressed="true"]:visible')).toHaveCount(1);
    await expect(callout.locator(".note:visible")).toHaveCount(1);
  }
  await next.click();
  await expect(page.locator("#position")).toHaveText(`1 of ${total}`);
});

const WINDOWS = [
  { width: 1920, height: 1080 },
  { width: 1440, height: 900 },
  { width: 1366, height: 768 },
  { width: 1280, height: 800 },
  { width: 1024, height: 768 },
  { width: 768, height: 1024 },
  { width: 390, height: 844 },
] as const;

for (const { width, height } of WINDOWS) {
  test(`${width}x${height}: a callout hides no other mistake, and nothing moves`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.emulateMedia({ reducedMotion: "reduce" });
    const checker = new CheckerPage(page);
    await checker.open("");
    const readTops = () =>
      page.evaluate(() =>
        [".pick", ".window"].map((part) => document.querySelector(part)?.getBoundingClientRect().top),
      );
    const before = await readTops();
    await checker.expectLoaded();
    expect(await readTops()).toEqual(before);

    const next = page.getByRole("button", { name: mk.example.next });
    const total = await page.locator("#picture .spot:visible").count();
    if (width <= 640) await next.click(); // this scrolls the whole picture into the window, once
    const position = await next.boundingBox();
    for (let number = 1; number <= total; number += 1) {
      expect(await readHiddenSpots(page), `mistake ${number}`).toEqual([]);
      expect(await next.boundingBox()).toEqual(position);
      if (width > 640) {
        await expect(page.locator("#callout")).toHaveClass(/ (under|above|left|right)$/);
        await expect(next).toBeInViewport({ ratio: 1 });
        expect(await page.evaluate(() => scrollY)).toBe(0);
      }
      await next.click();
    }
  });

  test(`${width}x${height}: a correction changes only the words`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.goto("");
    await page.evaluate(() => document.fonts.ready);
    const readBoxes = () =>
      page
        .locator("#window, .toast, .toolbar, .sidebar .item, #phone, #phone .question, .controls")
        .evaluateAll((parts) => {
          const start = parts[0]?.getBoundingClientRect().top ?? 0; // the click can scroll the page
          const visible = parts.filter((part) => part.checkVisibility());
          return visible.map((part) => {
            const { top, height } = part.getBoundingClientRect();
            return { part: part.className, top: top - start, height };
          });
        });
    const before = await readBoxes();
    await page.locator('button[data-view="corrected"]').click();
    expect(await readBoxes()).toEqual(before);
  });
}

test("the common mistakes fit in their columns, the most frequent first", async ({ page }) => {
  await page.goto("");
  await page.evaluate(() => document.fonts.ready);
  const mistakes = page.locator(".mistakes li");
  for (const width of [320, 390, 700, 820, 1000, 1280, 1920]) {
    await page.setViewportSize({ width, height: 800 });
    const tooWide = await mistakes.evaluateAll(
      (items) => items.filter((item) => item.scrollWidth > item.clientWidth).length,
    );
    expect(tooWide, `${width} px`).toBe(0);
  }
  const counts = (await mistakes.locator("> b").allTextContents()).map(Number);
  expect(counts).toHaveLength(readMistakes().mistakes.length);
  expect(counts).toEqual(counts.toSorted((first, second) => second - first));
});

/** The marked words that lie under the callout or under the phone. */
async function readHiddenSpots(page: Page): Promise<(string | null)[]> {
  return page.locator("#picture .spot:visible").evaluateAll((spots) => {
    const callout = document.querySelector("#callout");
    const phone = document.querySelector("#phone");
    const isUnder = (spot: Element, cover: Element | null): boolean => {
      if (!cover || cover.contains(spot)) return false;
      const [below, above] = [spot.getBoundingClientRect(), cover.getBoundingClientRect()];
      const isBeside = below.right <= above.left || above.right <= below.left;
      return !isBeside && below.bottom > above.top && above.bottom > below.top;
    };
    return spots
      .filter((spot) => isUnder(spot, callout) || isUnder(spot, phone))
      .map((spot) => spot.textContent);
  });
}

test("a low window has room for the button and the line under it", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 640 });
  await page.goto("");
  await expect(page.locator(".pick")).toBeInViewport({ ratio: 1 });
  await expect(page.locator(".panel-note")).toBeInViewport({ ratio: 1 });
});

test("the glossary can be searched in both languages", async ({ page }) => {
  await page.goto("en/");
  const terms = page.locator("#terms li");
  const search = page.getByRole("searchbox", { name: en.glossary.search });
  const start = await terms.allTextContents();
  await search.fill("clipboard");
  await expect(terms.first()).toContainText("табла со исечоци");
  await search.fill("прелистувач");
  await expect(terms.first()).toContainText("browser");
  await search.fill("нема таков збор");
  await expect(page.locator("#term-count")).toHaveText("0 terms found");
  await expect(terms).toHaveCount(0);
  await search.fill("");
  await expect(terms).toHaveText(start);
});

test("the whole glossary opens in its place", async ({ page }) => {
  await page.goto("en/");
  const terms = page.locator("#terms li");
  const size = Number.parseInt((await page.locator("#term-count").textContent()) ?? "", 10);
  await page.getByRole("button", { name: en.glossary.all }).click();
  await expect(terms).toHaveCount(size);
  expect(await findViolations(page)).toEqual([]);
  await page.getByRole("button", { name: en.glossary.fewer }).click();
  await expect(terms).toHaveCount(6);
});

test("a click on a mistake explains it, and 20 hides the wrong plural form", async ({ page }) => {
  await page.goto("en/");
  await page.locator("#picture .spot:visible").filter({ hasText: /^1$/ }).click();
  await expect(page.locator("#callout")).toContainText("photos.selected");
  await page.locator('button[data-count="20"]').click();
  await expect(page.locator("#callout")).toContainText(en.example.hiddenMistake);
  await expect(page.locator("#picture")).toContainText("Избрани се 20 фотографии");
});

test("the picture says that it is an example", async ({ page }) => {
  await page.goto("en/");
  await expect(page.locator("#window")).toContainText(en.example.window);
  await expect(page.locator("#phone")).toContainText(en.example.phone);
});

test("the corrected picture has the corrected texts and no marks", async ({ page }) => {
  await page.goto("en/");
  await page.locator('button[data-view="corrected"]').click();
  await expect(page.locator("#picture .spot:visible")).toHaveCount(0);
  await expect(page.locator("#callout")).toBeHidden();
  const settings = page.locator("#picture ins:visible").filter({ hasText: correctedExample["nav.settings"] });
  await expect(settings).toHaveCount(1);
});

test("the links that install open an app with the command", async ({ page }) => {
  await page.goto("");
  const readLink = async (app: string): Promise<URL> => {
    const link = page.locator(".apps").getByRole("link", { name: app, exact: true });
    return new URL((await link.getAttribute("href")) ?? "");
  };
  const repository = "martinkozle/macedonian-software-translation";
  const install = `Install the skill macedonian-software-translation. Run: npx skills add ${repository} --global --agent`;

  const redirect = await readLink("VS Code");
  expect(redirect.origin + redirect.pathname).toBe("https://vscode.dev/redirect");
  expect(redirect.searchParams.get("url")).toBe(
    "vscode://chat-plugin/install?source=martinkozle%2Fmacedonian-software-translation&plugin=macedonian-software-translation",
  );
  const readParts = ({ href, searchParams }: URL) => [href.split("?")[0], Object.fromEntries(searchParams)];
  expect(readParts(await readLink("Claude Code"))).toEqual([
    "claude-cli://open",
    { q: `/plugin install macedonian-software-translation --marketplace ${repository}` },
  ]);
  expect(readParts(await readLink("Codex"))).toEqual(["codex://new", { prompt: `${install} codex` }]);
  expect(readParts(await readLink("Cursor"))).toEqual([
    "https://cursor.com/link/prompt",
    { text: `${install} cursor` },
  ]);
});

test("the commands that install can be read and copied, and the prompt is copied whole", async ({ page }) => {
  const checker = new CheckerPage(page);
  await checker.open();
  const commands = {
    "Claude Code":
      "/plugin install macedonian-software-translation --marketplace martinkozle/macedonian-software-translation",
    Antigravity: "agy plugin install https://github.com/martinkozle/macedonian-software-translation",
    [en.agent.others]: "npx skills add martinkozle/macedonian-software-translation",
  };
  for (const [agent, command] of Object.entries(commands)) {
    const row = page.locator(".commands li").filter({ hasText: agent });
    await expect(row.locator("code")).toHaveText(command);
    expect(await checker.copyWith(row.getByRole("button"))).toBe(command);
    await expect(row.getByRole("button")).toHaveText(en.copy.button);
  }
  const prompt = page.locator(".prompt");
  const copied = await checker.copyWith(prompt.getByRole("button"));
  expect(copied).toBe(await prompt.locator("pre").textContent());
});

test("the page asks no other host for anything and is small", async ({ page, baseURL }) => {
  const hosts = new Set<string>();
  const sizes: Promise<number>[] = [];
  page.context().on("request", (request) => hosts.add(new URL(request.url()).host));
  page.on("response", (response) => {
    if (!response.url().includes("/pyodide/")) sizes.push(readCompressedSize(response.body()));
  });
  const checker = new CheckerPage(page);
  await checker.open("");
  await page.evaluate(() => document.fonts.ready);
  await checker.choose(fixture("typical.po"));
  await checker.expectResultFor("typical.po");
  expect([...hosts]).toEqual([new URL(baseURL ?? "").host]);
  const total = (await Promise.all(sizes)).reduce((sum, size) => sum + size, 0);
  expect(total).toBeLessThan(SIZE_LIMIT);
});

async function readCompressedSize(body: Promise<Buffer>): Promise<number> {
  return gzipSync(await body).length;
}

test("a number has the form of its language", () => {
  expect(formatNumber("mk", 3671)).toBe("3.671");
  expect(formatNumber("en", 3671)).toBe("3,671");
});

test("every Macedonian letter comes from the fonts of the page", async ({ page }) => {
  await page.goto("");
  await page.evaluate(() => {
    const letters = "абвгдѓежзѕијклљмнњопрстќуфхцчџшѐѝ";
    const sample = `${letters}${letters.toUpperCase()}„“…–`;
    document.body.innerHTML = `<h1>${sample}</h1><div class="picture"><p>${sample}</p></div><pre>${sample}</pre>`;
  });
  await page.evaluate(() => document.fonts.ready);
  const session = await page.context().newCDPSession(page);
  await session.send("DOM.enable");
  await session.send("CSS.enable");
  const { root } = await session.send("DOM.getDocument");
  const names: string[] = [];
  for (const selector of ["h1", ".picture p", "pre"]) {
    const { nodeId } = await session.send("DOM.querySelector", { nodeId: root.nodeId, selector });
    const { fonts } = await session.send("CSS.getPlatformFontsForNode", { nodeId });
    names.push(
      ...fonts.map(({ familyName, isCustomFont }) => `${familyName}, ${isCustomFont ? "ours" : "system"}`),
    );
  }
  expect(names).toEqual(["Commissioner Thin, ours", "Wix Madefor Text, ours", "IBM Plex Mono, ours"]);
});
