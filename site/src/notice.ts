/** The bar over a result that tells what happens with other files, while the result stays. */

import { type Choice, describeChoice } from "./choice.ts";
import type { SourceFile } from "./files.ts";
import { type Html, html, NOTHING } from "./html.ts";
import { icon } from "./icons.ts";
import { renderName } from "./panel.ts";
import { type Language, TEXTS } from "./text.ts";

/** Nothing if no file was chosen. */
export function renderNotice(language: Language, choice: Choice): Html {
  if (choice.kind === "empty") return NOTHING;
  const { panel } = TEXTS[language];
  const { heading, detail } = describeChoice(language, choice);
  const isBusy = choice.kind === "waiting" || choice.kind === "checking";
  const isReloadNeeded = choice.kind === "refused" && choice.refusal.remedy === "reload";
  const label = choice.kind === "refused" ? panel.another : panel.button;
  return html`
    <div class="wrap ${choice.kind}">
      <p><b>${heading}</b> ${filesOf(choice).map(({ name }) => renderName(name))} ${detail}</p>
      ${
        isBusy
          ? NOTHING
          : html`<button type="button" class="outline" data-action="${isReloadNeeded ? "reload" : "choose-file"}">${isReloadNeeded ? panel.reload : label}</button>
      <button type="button" class="close" data-action="start-over" aria-label="${panel.close}">${icon("close")}</button>`
      }
    </div>`;
}

function filesOf(choice: Exclude<Choice, { kind: "empty" }>): readonly SourceFile[] {
  return choice.kind === "needs-other" ? [choice.file] : choice.files;
}
