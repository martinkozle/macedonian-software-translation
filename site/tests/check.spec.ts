/** Checking files: the real checker runs in the browser. */

import { expect, test } from "@playwright/test";
import en from "../text/en.json" with { type: "json" };
import { CheckerPage, fixture } from "./checker-page.ts";
import { runCheck } from "./command-line.ts";

let checker: CheckerPage;

test.beforeEach(async ({ page }) => {
  checker = new CheckerPage(page);
  await checker.open();
});

test("a .po file gives the same findings as check.py", async () => {
  const expected = runCheck(fixture("typical.po"));
  expect(expected.errors).toBeGreaterThan(0);
  await checker.choose(fixture("typical.po"));
  await checker.expectResultFor("typical.po");

  await expect(checker.page.locator("#summary")).toHaveText(
    `${expected.texts} texts checked, 1 without a translation.`,
  );
  expect(await checker.count(/^errors?$/)).toBe(expected.errors);
  expect(await checker.count(/^warnings?$/)).toBe(expected.warnings);
  expect(await checker.count(/^words?$/)).toBe(expected.words);

  const prompt = await checker.copyFindings();
  const findings = prompt.split("\n").filter((line) => /^(error|warning): /.test(line));
  expect(findings.sort()).toEqual([...expected.findings].sort());
});

test("a dropped file waits until the checker is loaded", async ({ page }) => {
  await page.evaluate(() => {
    const files = new DataTransfer();
    files.items.add(new File(['msgid "Add"\nmsgstr "Додади"\n'], "dropped.po"));
    document.body.dispatchEvent(
      new DragEvent("drop", { dataTransfer: files, bubbles: true, cancelable: true }),
    );
  });
  await expect(checker.state).toHaveText(en.state.waiting.replace("{files}", "dropped.po"));
  await checker.expectResultFor("dropped.po");
  await expect(checker.texts.locator("mark")).toHaveText("Додади");
});

for (const file of ["typical.xlf", "typical.tsv"]) {
  test(`${file} is checked`, async () => {
    await checker.choose(fixture(file));
    await checker.expectResultFor(file);
    await expect(checker.texts.locator("mark")).toHaveText("Додади");
  });
}

test("two Android files are checked, although both are called strings.xml", async () => {
  await checker.choose(fixture("values-mk/strings.xml"));
  await expect(checker.state).toHaveText(en.state.needsEnglish.replace("{file}", "strings.xml"));
  await checker.choose(fixture("values/strings.xml"));
  await checker.expectResultFor("strings.xml");
  await expect(checker.texts.locator("mark")).toHaveText("Додади");
});

test("two JSON files are put in the right order", async () => {
  await checker.choose(fixture("translation.json"), fixture("source.json"));
  await checker.expectResultFor("source.json, translation.json");
  await expect(checker.texts.first().locator(".english")).toHaveText("Settings");
  await expect(checker.texts.first().locator(".macedonian")).toHaveText("Подешавања");
  expect(await checker.count(/^errors$/)).toBe(2);
});

test("after one JSON file the page asks for the other language", async () => {
  await checker.choose(fixture("translation.json"));
  await expect(checker.state).toHaveText(en.state.needsEnglish.replace("{file}", "translation.json"));
  await checker.choose(fixture("source.json"));
  await checker.expectResultFor("source.json, translation.json");
});

test("a broken file gives the message of the checker", async () => {
  await checker.choose(fixture("source.json"), fixture("broken.json"));
  await expect(checker.state).toHaveText(/cannot be read: .*broken\.json/, { timeout: 30_000 });
  await expect(checker.page.locator("#problem")).toHaveText(/line \d/);
  await expect(checker.heading).toHaveText(en.result.example);
});

test("the page says so if Python does not load", async ({ page }) => {
  await page.context().route("**/pyodide.asm.wasm", (route) => route.abort());
  await page.reload();
  await expect(checker.state).toHaveText(en.state.loadFailed);
});

test("an unknown type of file is refused", async () => {
  await checker.choose(fixture("../page.spec.ts"));
  await expect(checker.state).toHaveText(en.state.unknownType.replace("{file}", "page.spec.ts"));
});

test("an earlier result goes when the next file cannot be checked", async () => {
  await checker.choose(fixture("typical.po"));
  await checker.expectResultFor("typical.po");
  await checker.choose(fixture("../page.spec.ts"));
  await expect(checker.heading).toBeHidden();
});

test("a translation without findings is not called good", async () => {
  await checker.choose(fixture("source.json"), fixture("clean.json"));
  await checker.expectResultFor("source.json, clean.json");
  await expect(checker.page.getByText(en.result.nothingMeaning)).toBeVisible();
  await expect(checker.texts).toHaveCount(0);
});

test("the choice of a kind hides the other findings, with the keyboard too", async ({ page }) => {
  await expect(checker.texts).toHaveCount(11);
  await expect(async () => {
    await page.getByRole("radio").first().focus();
    await page.keyboard.press("ArrowRight");
    await expect(checker.texts).toHaveCount(6, { timeout: 500 });
  }).toPass();
  await expect(checker.texts.locator(".level").filter({ hasNotText: /^error$/ })).toHaveCount(0);
});

test("a long result is shown in parts", async ({ page }) => {
  const entries = Array.from(
    { length: 450 },
    (_, index) => `msgid "Add ${index}"\nmsgstr "Додади ${index}"\n`,
  );
  const file = { name: "long.po", mimeType: "text/plain", buffer: Buffer.from(entries.join("\n")) };
  await page.getByLabel(en.choose.button).setInputFiles(file);
  await checker.expectResultFor("long.po");
  await expect(checker.texts).toHaveCount(100);
  await page.getByRole("button", { name: "Show 350 more texts" }).click();
  await expect(checker.texts).toHaveCount(200);
  await expect(page.getByRole("combobox", { name: en.result.message })).toBeVisible();
});

test("the prompt for the skill is copied", async ({ page }) => {
  await checker.allowClipboard();
  await page.locator("#copy-prompt").click();
  await expect(page.locator("#copy-prompt")).toHaveText(en.copy.done);
  const copied = await checker.readClipboard();
  expect(copied).toBe(await page.locator(".copyable pre").first().textContent());
});
