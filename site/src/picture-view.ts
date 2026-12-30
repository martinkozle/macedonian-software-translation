/** The picture on the first page: moves from mistake to mistake and shows the corrected version. */

import { type Box, type CalloutPlace, placeCallout } from "./callout-place.ts";
import { getElement } from "./elements.ts";
import { fill, formatNumber, type Language, TEXTS } from "./text.ts";

/** In a narrow window the callout has a fixed place; its tip reaches a text that is not farther than this. */
const REACH = 32;

export class PictureView {
  readonly #language: Language;
  readonly #picture = getElement("picture", HTMLDivElement);
  readonly #window = getElement("window", HTMLDivElement);
  readonly #phone = getElement("phone", HTMLDivElement);
  readonly #callout = getElement("callout", HTMLDivElement);
  readonly #position = getElement("position", HTMLSpanElement);
  #step = 0;

  constructor(language: Language) {
    this.#language = language;
    getElement("home", HTMLDivElement).addEventListener("click", (event) => {
      if (event.target instanceof Element) this.#handleClick(event.target.closest("button"));
    });
    // Another width can hide a marked word, and moves the others.
    new ResizeObserver(() => this.#update()).observe(this.#picture);
    void document.fonts.ready.then(() => this.#update());
  }

  #handleClick(button: HTMLButtonElement | null): void {
    if (!button) return;
    const { step, move, view, count } = button.dataset;
    if (step !== undefined) this.#step = Number(step);
    else if (move !== undefined) this.#move(Number(move));
    else if (view !== undefined) this.#choose("view", view);
    else if (count !== undefined) this.#choose("count", count);
    else return;
    this.#update();
    // Once on a phone; from then on the whole picture is visible and nothing moves.
    if (move !== undefined) this.#picture.scrollIntoView({ block: "nearest" });
  }

  #choose(name: "view" | "count", value: string): void {
    this.#picture.dataset[name] = value;
    for (const button of document.querySelectorAll<HTMLButtonElement>(`button[data-${name}]`)) {
      button.setAttribute("aria-pressed", String(button.dataset[name] === value));
    }
  }

  #move(distance: number): void {
    const steps = this.#visibleSteps();
    const index = steps.indexOf(this.#step) + distance;
    this.#step = steps[(index + steps.length) % steps.length] ?? 0;
  }

  /** The words that this width shows, in the order of the steps. */
  #visibleSteps(): number[] {
    return this.#visibleSpots()
      .map((spot) => Number(spot.dataset.step))
      .sort((first, second) => first - second);
  }

  #visibleSpots(): HTMLButtonElement[] {
    return [...this.#picture.querySelectorAll<HTMLButtonElement>(".spot")].filter(isVisible);
  }

  #update(): void {
    const spots = this.#visibleSpots();
    if (spots.length === 0) return; // corrected, or another page is shown
    const steps = this.#visibleSteps();
    if (!steps.includes(this.#step)) this.#step = steps[0] ?? 0;
    for (const spot of spots) spot.setAttribute("aria-pressed", String(this.#isCurrent(spot)));
    this.#position.textContent = fill(TEXTS[this.#language].example.position, {
      number: formatNumber(this.#language, steps.indexOf(this.#step) + 1),
      total: formatNumber(this.#language, steps.length),
    });
    const current = spots.find((spot) => this.#isCurrent(spot));
    if (!current) return;
    this.#showNote(current);
    this.#placeCallout(current);
  }

  #isCurrent(spot: HTMLElement): boolean {
    return spot.dataset.step === String(this.#step);
  }

  #showNote(spot: HTMLElement): void {
    for (const note of this.#callout.querySelectorAll<HTMLElement>("[data-note]")) {
      note.inert = note.dataset.note !== spot.dataset.step;
    }
    this.#callout.className = spot.className.replace("spot", "callout");
  }

  #placeCallout(spot: HTMLElement): void {
    const isFixed = getComputedStyle(this.#callout).position === "relative";
    const place = isFixed ? this.#findTip(spot) : this.#findPlace(spot);
    this.#callout.classList.add("placed");
    this.#callout.style.translate = isFixed || !place ? "" : `${place.left}px ${place.top}px`;
    if (!place) return;
    this.#callout.style.setProperty("--tip", `${place.tip}px`);
    this.#callout.classList.add(place.side);
  }

  #findPlace(spot: HTMLElement): CalloutPlace {
    const text = spot.closest("p") ?? spot;
    const texts = [...this.#picture.querySelectorAll(".window p, .phone p")].filter(isVisible);
    const controls = this.#picture.querySelectorAll(".storage, .keys, .ring");
    return placeCallout(sizeOf(this.#callout), {
      word: this.#boxOf(spot),
      text: this.#boxOf(contentOf(text)),
      words: this.#visibleSpots()
        .filter((other) => !this.#isCurrent(other))
        .map((other) => this.#boxOf(other)),
      labels: [
        ...texts
          .filter((other) => other !== text && !this.#callout.contains(other))
          .map((other) => this.#boxOf(contentOf(other))),
        ...[...controls].filter(isVisible).map((control) => this.#boxOf(control)),
      ],
      phone: this.#phone.contains(spot) || !isVisible(this.#phone) ? null : this.#boxOf(this.#phone),
      window: sizeOf(this.#window),
    });
  }

  /** Only the tip moves; there is none if another text stands between the callout and the word. */
  #findTip(spot: HTMLElement): CalloutPlace | null {
    const callout = this.#boxOf(this.#callout);
    const text = this.#boxOf(contentOf(spot.closest("p") ?? spot));
    const word = this.#boxOf(spot);
    const place = {
      left: callout.left,
      top: callout.top,
      tip: word.left + word.width / 2 - callout.left,
    };
    const isNear = (distance: number): boolean => distance >= 0 && distance <= REACH;
    if (isNear(callout.top - text.top - text.height)) return { ...place, side: "under" };
    if (isNear(text.top - callout.top - callout.height)) return { ...place, side: "above" };
    return null;
  }

  #boxOf(target: Element | Range): Box {
    const { left, top, width, height } = target.getBoundingClientRect();
    const window = this.#window.getBoundingClientRect();
    return { left: left - window.left, top: top - window.top, width, height };
  }
}

function isVisible(element: Element): boolean {
  return element.checkVisibility();
}

/** The letters and signs in an element, which can be wider than they are. */
function contentOf(element: Element): Range {
  const range = new Range();
  range.selectNodeContents(element);
  return range;
}

function sizeOf(element: HTMLElement): Pick<Box, "width" | "height"> {
  const { width, height } = element.getBoundingClientRect();
  return { width, height };
}
