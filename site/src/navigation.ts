/** Which of the two pages is shown. The address follows, so that Back returns from a result to the first page. */

import { getElement } from "./elements.ts";

type Place = "home" | "example" | "result";

const HASHES: Readonly<Record<Place, string>> = { home: "", example: "#example", result: "#result" };

export class Navigation {
  readonly #home = getElement("home", HTMLDivElement);
  readonly #result = getElement("result", HTMLDivElement);
  /** Shows the content of a place; false if there is none, such as a result after a reload. */
  readonly #fill: (place: Exclude<Place, "home">) => boolean;
  #place: Place = "home";
  /** How far each place was scrolled when it was left. */
  readonly #positions: Record<Place, number> = { home: 0, example: 0, result: 0 };
  #homeFocus: Element | null = null;

  constructor(fillPlace: (place: Exclude<Place, "home">) => boolean) {
    this.#fill = fillPlace;
    history.scrollRestoration = "manual";
    addEventListener("popstate", () => this.showAddress());
  }

  get isHome(): boolean {
    return this.#place === "home";
  }

  /** After a check or a click. A result that was checked again keeps its position. */
  open(place: Place, keepsPosition = false): void {
    if (HASHES[place] !== location.hash) {
      history.pushState({ isFromHome: this.isHome }, "", location.pathname + HASHES[place]);
    }
    this.#leave();
    if (!keepsPosition) this.#positions[place] = 0;
    this.#show(place);
  }

  /** The first page, without a new entry in the history if it is the one before this. */
  goHome(): void {
    if (history.state?.isFromHome) history.back();
    else this.#stayHome();
  }

  showAddress(): void {
    this.#leave();
    if (location.hash === HASHES.example) this.#show("example");
    else if (location.hash === HASHES.result) this.#show("result");
    else this.#show("home");
  }

  /** The first page in the place of a result that is not there. */
  #stayHome(): void {
    if (location.hash === HASHES.example || location.hash === HASHES.result) {
      history.replaceState(null, "", location.pathname);
    }
    this.#show("home");
  }

  #leave(): void {
    this.#positions[this.#place] = scrollY;
    if (this.isHome) this.#homeFocus = document.activeElement;
  }

  #show(place: Place): void {
    if (place !== "home" && !this.#fill(place)) {
      this.#stayHome();
      return;
    }
    const isOther = place !== this.#place;
    this.#place = place;
    this.#home.hidden = place !== "home";
    this.#result.hidden = place === "home";
    if (isOther) this.#moveFocus();
    scrollTo(0, this.#positions[place]);
  }

  #moveFocus(): void {
    if (!this.isHome) getElement("result-heading", HTMLHeadingElement).focus({ preventScroll: true });
    else if (this.#homeFocus instanceof HTMLElement) this.#homeFocus.focus({ preventScroll: true });
  }
}
