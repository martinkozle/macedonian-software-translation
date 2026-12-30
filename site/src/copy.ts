/** Buttons that copy a text. */

const CONFIRMATION_TIME = 2000;

interface CopyTexts {
  readonly done: string;
  readonly failed: string;
}

/** Copies when the button is clicked and says so in the button, which is a live region in the page. */
export function enableCopyButton(button: HTMLButtonElement, getText: () => string, texts: CopyTexts): void {
  const label = button.textContent;
  let timer = 0;
  button.addEventListener("click", async () => {
    const isCopied = await copy(getText());
    button.textContent = isCopied ? texts.done : texts.failed;
    clearTimeout(timer);
    timer = window.setTimeout(() => {
      button.textContent = label;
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
