/** The few signs of the page, drawn with lines in the colour of the text. */

import { Html } from "./html.ts";

const PATHS = {
  album: '<rect x="2" y="5" width="14" height="11" rx="2"/><path d="M4.5 2h9"/>',
  arrow: '<path d="M2 9h13M10 4l5 5-5 5"/>',
  check: '<path d="m3 9.5 4 4 8-9"/>',
  close: '<path d="m4 4 10 10M14 4 4 14"/>',
  copy: '<rect x="6.5" y="6.5" width="9" height="9" rx="1.5"/><path d="M11.5 2.5H4A1.5 1.5 0 0 0 2.5 4v7.5"/>',
  download: '<path d="M9 2v9M5 7.5 9 11.5l4-4M3 15.5h12"/>',
  external: '<path d="M8 4H4v10h10v-4M11 3h4v4M15 3 8.5 9.5"/>',
  file: '<path d="M4 2h6l4 4v10H4zM10 2v4h4M9 9v4M7 11h4"/>',
  gear: '<path d="M2 5h6m5 0h3M2 13h3m5 0h6"/><circle cx="10.5" cy="5" r="2.3"/><circle cx="7.5" cy="13" r="2.3"/>',
  left: '<path d="M11 3 5 9l6 6"/>',
  list: '<path d="M6 4h10M6 9h10M6 14h10M2 4h.01M2 9h.01M2 14h.01"/>',
  plug: '<path d="M7 3h4v3h4v4h-2v3h2v3H3v-3h2v-3H3V6h4z"/>',
  plus: '<path d="M9 3v12M3 9h12"/>',
  right: '<path d="m7 3 6 6-6 6"/>',
  search: '<circle cx="8" cy="8" r="5"/><path d="m12 12 4 4"/>',
} as const;

type IconName = keyof typeof PATHS;

export function icon(name: IconName): Html {
  return new Html(`<svg class="icon" viewBox="0 0 18 18" aria-hidden="true">${PATHS[name]}</svg>`);
}
