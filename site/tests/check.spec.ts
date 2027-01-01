/** Checking files: the real checker runs in the browser. */

import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";
import en from "../text/en.json" with { type: "json" };
import { CheckerPage, fixture, poFile, textFile } from "./checker-page.ts";
import { runCheck } from "./command-line.ts";

let checker: CheckerPage;

test.beforeEach(async ({ page }) => {
  checker = new CheckerPage(page);
  await checker.open();
});

test("a .po file gives the same findings as check.py", async ({ page }) => {
  const expected = runCheck(fixture("typical.po"));
  expect(expected.errors).toBeGreaterThan(0);
  await checker.choose(fixture("typical.po"));
  await checker.expectResultFor("typical.po");

  await expect(page.locator("#summary")).toHaveText(
    new RegExp(`of ${expected.texts} texts, 1 without a translation$`),
  );
  expect(await checker.count("error")).toBe(expected.errors);
  expect(await checker.count("warning")).toBe(expected.warnings);

  const prompt = await checker.copyWith(page.locator("#copy-findings"));
  expect(readFindings(prompt)).toEqual([...expected.findings].sort());
  // check.py counts the words, the page the texts that have them.
  expect(prompt.match(/^term: /gm)).toHaveLength(expected.words);
});

/** The lines of check.py from the prompt, which writes a message once and under it the keys. */
function readFindings(prompt: string): string[] {
  const lines = prompt.split("\n\n").flatMap((block) => {
    const [message = "", ...texts] = block.split("\n");
    const [, level, words = ""] = /^(error|warning): (.*?)(?:; write „.*“)?$/.exec(message) ?? [];
    const keys = texts.filter((line) => line.startsWith("- ")).map((line) => line.slice(2));
    return level ? keys.map((key) => `${level}: ${key}: ${words}`) : [];
  });
  return lines.sort();
}

test("a file dropped anywhere waits until the checker is loaded", async ({ page }) => {
  await page.evaluate(() => {
    const files = new DataTransfer();
    files.items.add(new File(['msgid "Add"\nmsgstr "Додади"\n'], "dropped.po"));
    const options = { dataTransfer: files, bubbles: true, cancelable: true };
    document.querySelector("footer")?.dispatchEvent(new DragEvent("drop", options));
  });
  await checker.expectPanel(en.panel.waiting, "dropped.po");
  await checker.expectResultFor("dropped.po");
  await expect(checker.marks).toHaveText("Додади");
});

for (const file of ["typical.xlf", "typical.tsv"]) {
  test(`${file} is checked`, async () => {
    await checker.choose(fixture(file));
    await checker.expectResultFor(file);
    await expect(checker.marks).toHaveText("Додади");
  });
}

test("two Android files are checked, although both are called strings.xml", async () => {
  await checker.choose(fixture("values-mk/strings.xml"));
  await checker.expectPanel(en.panel.needsEnglish, "strings.xml");
  await checker.choose(fixture("values/strings.xml"));
  await checker.expectResultFor("strings.xml");
  await expect(checker.marks).toHaveText("Додади");
});

test("two Markdown files are checked paragraph by paragraph", async ({ page }) => {
  await checker.choose(fixture("guide.mk.md"), fixture("guide.md"));
  await checker.expectResultFor("guide.md, guide.mk.md");
  await expect(checker.rows).toHaveCount(2);
  await expect(checker.marks).toHaveText(["Додади", "Избриши албумот"]);
  await expect(page.locator("#result .row .key")).toHaveText(["line 1", "line 8"]);
  const expected = runCheck(fixture("guide.md"), fixture("guide.mk.md"));
  expect(readFindings(await checker.copyWith(page.locator("#copy-findings")))).toEqual(
    [...expected.findings].sort(),
  );
});

test("the Macedonian page names the line of a paragraph in Macedonian", async ({ page }) => {
  await checker.open("");
  await checker.choose(fixture("guide.mk.md"), fixture("guide.md"));
  await checker.expectResultFor("guide.md, guide.mk.md");
  await expect(page.locator("#result .row .key").first()).toHaveText("ред 1");
});

test("two JSON files are put in the right order", async () => {
  await checker.choose(fixture("translation.json"), fixture("source.json"));
  await checker.expectResultFor("source.json, translation.json");
  await expect(checker.rows.first().locator(".english > span")).toHaveText("Settings");
  await expect(checker.marks.first()).toHaveText("Подешавања");
  expect(await checker.count("error")).toBe(2);
});

test("after one JSON file the page asks for the other language", async ({ page }) => {
  await checker.choose(fixture("source.json"));
  await checker.expectPanel(en.panel.needsMacedonian, "source.json");
  await page.getByRole("button", { name: en.panel.startOver }).click();
  await expect(checker.panel).not.toContainText("source.json");
  await checker.choose(fixture("translation.json"));
  await checker.expectPanel(en.panel.needsEnglish, "translation.json");
  await checker.choose(fixture("source.json"));
  await checker.expectResultFor("source.json, translation.json");
});

test("of two files the broken one is shown, with the message of the checker", async () => {
  await checker.choose(fixture("source.json"), fixture("broken.json"));
  await checker.expectPanel(en.refusal.unreadable, "broken.json");
  await expect(checker.panel.locator(".detail")).toHaveText(/line \d/);
  await expect(checker.panel.locator(".page")).toHaveCount(1);
});

test("the line that cannot be read is marked in the drawn file", async () => {
  const lines = ['msgid "Open"', 'msgstr "Отвори"', "", 'msgid "Add"', 'msgstr "Додај', "", 'msgid "Save"'];
  await checker.chooseWritten(textFile("wrong.po", lines.join("\n")));
  await checker.expectPanel(en.refusal.unreadable, "Line 5");
  await expect(checker.panel.locator(".page mark")).toHaveText('msgstr "Додај');
});

for (const width of [360, 768, 1280]) {
  test(`${width} px: a file with a long name stays inside the panel`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    const name = `${"translation-".repeat(5)}mk`;
    const readRight = (selector: string) =>
      checker.panel
        .locator(selector)
        .evaluateAll((elements) =>
          Math.max(...elements.map((element) => element.getBoundingClientRect().right)),
        );
    const expectInside = async (): Promise<void> => {
      expect(await readRight(".page")).toBeLessThanOrEqual(await readRight(".files"));
      expect(await readRight(".file-name")).toBeLessThan(await readRight(".page"));
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width);
    };
    await checker.chooseWritten(textFile(`${name}.json`, '{"open": "Отвори"}'));
    await checker.expectPanel(en.panel.needsEnglish, ".json");
    await expectInside();
    await checker.chooseWritten(textFile(`${name}.docx`, ""));
    await checker.expectPanel(en.refusal.unknownType, ".docx");
    await expectInside();
  });
}

test("a file over the page covers it with the place to drop it", async ({ page }) => {
  const drag = (type: string) =>
    page.evaluate((name) => {
      const dataTransfer = new DataTransfer();
      dataTransfer.items.add(new File([""], "mk.po"));
      document.body.dispatchEvent(new DragEvent(name, { dataTransfer, bubbles: true, cancelable: true }));
    }, type);
  const target = page.getByText(en.panel.release);
  await expect(target).toBeHidden();
  await drag("dragover");
  await expect(target).toBeVisible();
  await drag("dragleave");
  await expect(target).toBeHidden();
});

test("the page says so if Python does not load", async ({ page }) => {
  await page.context().route("**/pyodide.asm.wasm", (route) => route.abort());
  await page.reload();
  await checker.expectPanel(en.refusal.loadFailed, en.refusal.loadFailedMeaning);
  await expect(page.locator("#status")).toContainText(en.refusal.loadFailed);
});

const REFUSED = [
  {
    name: "an unknown type of file",
    files: [{ name: "notes.docx", text: "" }],
    heading: en.refusal.unknownType,
    detail: "strings.xml",
  },
  {
    name: "a German translation",
    files: [
      {
        name: "de.po",
        text: 'msgid ""\nmsgstr "Language: de\\n"\n\nmsgid "Open file"\nmsgstr "Datei öffnen"\n',
      },
    ],
    heading: en.refusal.unreadable,
    detail: "The translation is not in Macedonian; the file says de",
  },
  {
    name: "a file with a wrong line",
    files: [{ name: "wrong.po", text: 'msgid "Add"\nmsgstr "Додади"\nthis is no line of a .po file\n' }],
    heading: en.refusal.unreadable,
    detail: "Line 3 is not correct",
  },
  {
    name: "a file without translated texts",
    files: [{ name: "empty.po", text: 'msgid "Add"\nmsgstr ""\n' }],
    heading: en.refusal.untranslated,
    detail: "1",
  },
  {
    name: "two files that have both languages",
    files: [
      { name: "a.po", text: "" },
      { name: "b.po", text: "" },
    ],
    heading: en.refusal.tooMany,
    detail: "b.po",
  },
  {
    name: "two files of different projects",
    files: [
      { name: "en.json", text: '{"open": "Open"}' },
      { name: "mk.json", text: '{"close": "Затвори"}' },
    ],
    heading: en.refusal.unreadable,
    detail: "no key in common",
  },
  {
    name: "two texts with different paragraphs",
    files: [
      { name: "en.txt", text: "Add\n\nOpen" },
      { name: "mk.txt", text: "Додај" },
    ],
    heading: en.refusal.unreadable,
    detail: "the Macedonian one 1",
  },
  {
    name: "a Markdown file and a JSON file",
    files: [
      { name: "en.md", text: "Add" },
      { name: "mk.json", text: '{"add": "Додај"}' },
    ],
    heading: en.refusal.tooMany,
    detail: en.refusal.noPair,
  },
] as const;

for (const { name, files, heading, detail } of REFUSED) {
  test(`${name}: the page says why there is no result`, async () => {
    await checker.chooseWritten(...files.map((file) => textFile(file.name, file.text)));
    await checker.expectPanel(heading, detail);
  });
}

test("of two Macedonian files one stays, and the English one is asked for", async () => {
  await checker.choose(fixture("translation.json"), fixture("clean.json"));
  await checker.expectPanel(en.panel.needsEnglish, en.panel.bothMacedonian);
  await checker.choose(fixture("source.json"));
  await expect(checker.heading).toContainText("source.json", { timeout: 30_000 });
});

test("a wrong file leaves the earlier result in its place", async ({ page }) => {
  await checker.choose(fixture("typical.po"));
  await checker.expectResultFor("typical.po");
  await checker.chooseWritten(textFile("notes.docx", ""));
  await expect(checker.notice).toContainText(en.refusal.unknownType);
  await expect(checker.notice).toContainText("notes.docx");
  await expect(checker.heading).toHaveText("typical.po");
  await page.getByRole("button", { name: en.panel.close }).click();
  await expect(checker.notice).toBeEmpty();
});

test("a translation without findings is not called good", async ({ page }) => {
  await checker.choose(fixture("source.json"), fixture("clean.json"));
  await checker.expectResultFor("source.json, clean.json");
  await expect(page.getByText(en.result.nothingMeaning)).toBeVisible();
  await expect(checker.rows).toHaveCount(0);
  expect(await checker.copyWith(page.locator("#copy-review"))).toContain("source.json, clean.json");
});

test("the text of a file is never HTML", async ({ page }) => {
  const text = '<img src=x onerror="document.title=1"> Додади';
  await checker.chooseWritten(
    poFile("<b>name</b>.po", [['<img src=x onerror="document.title=1"> Add', text]]),
  );
  await checker.expectResultFor("<b>name</b>.po");
  await expect(checker.rows.first().locator(".macedonian")).toContainText(text);
  await expect(page.locator("#result img, #result b:text('name')")).toHaveCount(0);
  await expect(page).toHaveTitle(en.page.title);
});

test.describe("a long result", () => {
  const pairs = [
    ...Array.from({ length: 60 }, (_, index) => [`Add ${index}`, `Додади ${index}`] as const),
    ["Settings", "Подешавања"],
    ["Still running", "Сеуште работи"],
    ["Save the changes?", "Да се зачуваат промените."],
  ] as const;

  test.beforeEach(async () => {
    await checker.chooseWritten(poFile("long.po", pairs));
    await checker.expectResultFor("long.po");
  });

  test("is grouped by rule, with the correction in the heading", async ({ page }) => {
    await expect(checker.rows).toHaveCount(60);
    const correction = page.locator("#group .corrections li");
    await expect(correction.locator("del")).toHaveText("Додади");
    await expect(correction).toContainText("Додај");
    // Rules with one finding are together on one page.
    await page.locator("#rules").getByRole("button", { name: en.result.single }).first().click();
    await expect(checker.rows).toHaveCount(2);
    await expect(checker.marks).toHaveText(["Подешавања", "Сеуште"]);
  });

  test("can be read with the keyboard", async ({ page }) => {
    const rules = page.locator("#rules button");
    await rules.first().focus();
    await page.keyboard.press("ArrowDown");
    await expect(rules.nth(1)).toBeFocused();
    await expect(rules.nth(1)).toHaveAttribute("aria-current", "true");
    await expect(checker.rows).toHaveCount(2);
  });

  test("can be filtered and searched, and only what is shown is copied", async ({ page }) => {
    await checker.filter("warning").click();
    await expect(page.locator("#rules")).toContainText(en.result.warningMeaning);
    await expect(checker.rows).toHaveCount(await checker.count("warning"));
    await page.locator('#result [data-level=""]').click();
    await page.getByRole("searchbox").fill("подешавања");
    await expect(checker.rows).toHaveCount(1);
    await expect(page.locator("#group-title")).toHaveText("1 text, 1 finding");
    expect(await checker.count("error")).toBe(1);
    const prompt = await checker.copyWith(page.locator("#copy-findings"));
    expect(prompt).toContain("Подешавања");
    expect(prompt).not.toContain("Додади");
    await page.getByRole("searchbox").fill("нема таков текст");
    await expect(page.locator("#group")).toContainText(en.result.noMatch);
    await page.getByRole("button", { name: en.result.clearSearch }).click();
    await expect(page.getByRole("searchbox")).toBeFocused();
    await expect(checker.rows).toHaveCount(60);
  });

  test("a level opens its first rule, or keeps the open one if it belongs to it", async ({ page }) => {
    const chosen = page.locator('#rules [aria-current="true"]');
    const rules = page.locator("#rules button");
    await rules.nth(1).click();
    const rule = (await chosen.textContent()) ?? "";
    await checker.filter("error").click();
    await expect(chosen).toHaveText(rule);
    await checker.filter("warning").click();
    await expect(rules.first()).toHaveAttribute("aria-current", "true");
  });

  test("the chosen rule stays in sight in the list", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 480 });
    const next = page.locator('#group header [data-turn="1"]');
    await page.locator("#rules button").first().click();
    while (await next.isEnabled()) {
      await next.click();
      await expect(page.locator('#rules [aria-current="true"]')).toBeInViewport({ ratio: 0.99 });
    }
  });

  test("the numbers on the levels are the sums of their rules", async ({ page }) => {
    const readNumbers = async (selector: string) =>
      (await page.locator(selector).allTextContents()).map(Number);
    const sum = (numbers: readonly number[]) => numbers.reduce((total, number) => total + number, 0);
    const [all = 0, ...levels] = await readNumbers("#result [data-level] b");
    expect(sum(levels)).toBe(all);
    expect(await readNumbers("#rules h2 span")).toEqual(levels);
    expect(sum(await readNumbers("#rules .count"))).toBe(all);
    await expect(page.locator("#copy-findings")).toContainText(`(${all})`);
  });

  test("shows a text with several findings once in a search", async ({ page }) => {
    await page.getByRole("searchbox").fill("зачуваат");
    await expect(checker.rows).toHaveCount(1);
    expect(await checker.count("warning")).toBe(2);
    await expect(page.locator("#group-title")).toHaveText("1 text, 2 findings");
  });

  test("keeps the chosen rule after Back and Forward, and after a correction", async ({ page }) => {
    const chosen = page.locator('#rules [aria-current="true"]');
    await page.locator("#rules button").nth(1).click();
    const rule = await chosen.textContent();
    await page.goBack();
    await expect(page.locator("#home")).toBeVisible();
    await page.goForward();
    await expect(chosen).toHaveText(rule ?? "");

    const corrected = pairs.map(([english, text]) => [english, text.replace("Додади 1", "Додај 1")] as const);
    await checker.chooseWritten(poFile("long.po", corrected));
    await expect(page.locator(".change-of-count")).toBeVisible({ timeout: 30_000 });
    await expect(chosen).toHaveText(rule ?? "");
  });

  test("can be downloaded as a table", async ({ page }) => {
    await page.getByRole("searchbox").fill("подешавања");
    const download = page.waitForEvent("download");
    await page.getByRole("button", { name: en.result.download }).click();
    const file = await download;
    expect(file.suggestedFilename()).toBe("long.po.csv");
    const [heading, first = "", ...others] = readFileSync(await file.path(), "utf8")
      .trimEnd()
      .split("\r\n");
    expect(heading).toBe('\uFEFF"kind","key","English","Macedonian","message","suggestion"');
    expect(first).toMatch(/^"error","[^"]*","Settings","Подешавања",".*","Поставки"$/);
    expect(others).toEqual([]);
  });

  test("has its list of rules behind a button in a narrow window", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    const open = page.locator("#open-rules");
    await expect(page.locator("#rules")).toBeHidden();
    await open.click();
    await page.locator("#rules button").nth(1).click();
    await expect(page.locator("#rules")).toBeHidden();
    await expect(open).toBeFocused();
    await expect(checker.rows).toHaveCount(2);
  });
});

test("Back returns from a result to the first page, and Forward to the result", async ({ page }) => {
  await checker.choose(fixture("typical.tsv"));
  await checker.expectResultFor("typical.tsv");
  await expect(page).toHaveURL(/#result$/);
  await expect(checker.heading).toBeFocused();
  await page.goBack();
  await expect(page.locator("#home")).toBeVisible();
  await expect(page).not.toHaveURL(/#/);
  await page.goForward();
  await checker.expectResultFor("typical.tsv");
  await page.getByRole("button", { name: en.result.home }).click();
  await expect(page.locator("#home")).toBeVisible();
});

test("the way back from the example ends at its link", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 500 });
  const link = page.locator('a[href="#example"]');
  await link.scrollIntoViewIfNeeded();
  const position = await page.evaluate(() => scrollY);
  expect(position).toBeGreaterThan(0);
  await link.click();
  await expect(checker.heading).toHaveText(en.example.report);
  await page.getByRole("button", { name: en.result.home }).click();
  await expect(link).toBeFocused();
  expect(await page.evaluate(() => scrollY)).toBe(position);
});
