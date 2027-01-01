/** Buttons that copy a text. */

const CONFIRMATION_TIME = 2000;

interface CopyTexts {
  readonly done: string;
  readonly failed: string;
}

interface CopyButton {
  readonly button: HTMLButtonElement;
  /** The part with the text, if the button has more than that. */
  readonly label?: HTMLElement;
  readonly getText: () => string;
  /** Asked again after the confirmation, because the label can change meanwhile. */
  readonly getLabel: () => string;
}

/** Copies when the button is clicked and says so in the button, which is a live region in the page. */
export function enableCopyButton(
  { button, label = button, getText, getLabel }: CopyButton,
  texts: CopyTexts,
): void {
  let timer = 0;
  button.addEventListener("click", async () => {
    const isCopied = await copy(getText());
    button.style.minWidth = `${button.offsetWidth}px`; // the shorter answer must not move the page
    label.textContent = isCopied ? texts.done : texts.failed;
    clearTimeout(timer);
    timer = window.setTimeout(() => {
      label.textContent = getLabel();
      button.style.minWidth = "";
    }, CONFIRMATION_TIME);
  });
}

async function copy(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}
