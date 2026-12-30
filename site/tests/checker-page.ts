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

export class CheckerPage {
  readonly page: Page;
  readonly state: Locator;
  readonly heading: Locator;
  readonly texts: Locator;

  constructor(page: Page) {
    this.page = page;
    this.state = page.getByRole("status");
    this.heading = page.locator("#result-heading");
    this.texts = page.locator("#texts > li");
  }

  async open(path = "en/"): Promise<void> {
    await this.page.goto(path);
  }

  async choose(...files: readonly string[]): Promise<void> {
    await this.page.getByLabel(en.choose.button).setInputFiles([...files]);
  }

  async expectResultFor(files: string): Promise<void> {
    await expect(this.heading).toHaveText(`Result for ${files}`, { timeout: CHECK_TIMEOUT });
  }

  /** The number beside a kind of finding, such as "errors". */
  async count(kind: RegExp): Promise<number> {
    const choice = this.page.locator(".choice").filter({ has: this.page.getByText(kind) });
    return Number(await choice.locator(".choice-count").textContent());
  }

  async allowClipboard(): Promise<void> {
    await this.page.context().grantPermissions(["clipboard-read", "clipboard-write"]);
  }

  async readClipboard(): Promise<string> {
    return this.page.evaluate(() => navigator.clipboard.readText());
  }

  async copyFindings(): Promise<string> {
    await this.allowClipboard();
    await this.page.getByRole("button", { name: en.copy.findings }).click();
    await expect(this.page.getByRole("button", { name: en.copy.done })).toBeVisible();
    return this.readClipboard();
  }
}
