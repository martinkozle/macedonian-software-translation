/** What the tests do on the page and read from it. */

import { join } from "node:path";
import { expect, type Locator, type Page } from "@playwright/test";
import en from "../text/en.json" with { type: "json" };

const FIXTURES = join(import.meta.dirname, "fixtures");

/** Python has to start for each test, which is slow if several start at the same time. */
const CHECK_TIMEOUT = 30_000;

export function fixture(name: string): string {
  return join(FIXTURES, name);
}

/** A .po file that a test writes itself, from pairs of English and Macedonian. */
export function poFile(name: string, pairs: readonly (readonly [english: string, macedonian: string])[]) {
  const entries = pairs.map(
    ([english, macedonian]) => `msgid ${JSON.stringify(english)}\nmsgstr ${JSON.stringify(macedonian)}\n`,
  );
  return textFile(name, entries.join("\n"));
}

export function textFile(name: string, text: string) {
  return { name, mimeType: "text/plain", buffer: Buffer.from(text) };
}

type File = ReturnType<typeof textFile>;

export class CheckerPage {
  readonly page: Page;
  /** The panel that takes the files, and says what is wrong with them. */
  readonly panel: Locator;
  /** The same over a result, which stays. */
  readonly notice: Locator;
  readonly heading: Locator;
  readonly rows: Locator;
  readonly marks: Locator;

  constructor(page: Page) {
    this.page = page;
    this.panel = page.locator("#panel");
    this.notice = page.locator("#notice");
    this.heading = page.locator("#result-heading");
    this.rows = page.locator("#result .row");
    this.marks = page.locator("#result .macedonian mark");
  }

  async open(path = "en/"): Promise<void> {
    await this.page.goto(path);
  }

  async choose(...files: readonly string[]): Promise<void> {
    await this.page.locator("#files").setInputFiles([...files]);
  }

  async chooseWritten(...files: readonly File[]): Promise<void> {
    await this.page.locator("#files").setInputFiles([...files]);
  }

  async expectResultFor(files: string): Promise<void> {
    await expect(this.heading).toHaveText(files, { timeout: CHECK_TIMEOUT });
  }

  /** The first screen has its last look when the checker is loaded. */
  async expectLoaded(): Promise<void> {
    await expect(this.panel.locator(".progress")).toBeHidden({ timeout: CHECK_TIMEOUT });
  }

  async expectPanel(heading: string, detail = ""): Promise<void> {
    // The first heading has other, hidden words for a touch screen.
    const options = { timeout: CHECK_TIMEOUT, useInnerText: true };
    await expect(this.panel.getByRole("heading")).toHaveText(heading, options);
    await expect(this.panel).toContainText(detail);
  }

  filter(level: "error" | "warning" | "term"): Locator {
    return this.page.locator(`#result [data-level="${level}"]`);
  }

  /** The number on the button of a level; 0 if the level has no button. */
  async count(level: "error" | "warning" | "term"): Promise<number> {
    const number = this.filter(level).locator("b");
    return (await number.count()) === 0 ? 0 : Number(await number.textContent());
  }

  async allowClipboard(): Promise<void> {
    await this.page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
  }

  /** Clicks a button that copies, and gives what it copied. */
  async copyWith(button: Locator, confirmation = en.copy.done): Promise<string> {
    await this.allowClipboard();
    await button.click();
    await expect(button).toHaveText(confirmation);
    return this.page.evaluate(() => navigator.clipboard.readText());
  }
}
