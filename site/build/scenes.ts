/** The photos in the picture of the app: places and things from Macedonia, drawn as small vector images. */

import { Html, html } from "../src/html.ts";

interface Scene {
  /** The colours of the background, from the top to the bottom. */
  readonly sky: readonly [string, string];
  readonly shapes: string;
}

const WIDTH = 90;
const HEIGHT = 66;

const SCENES = {
  ohrid: {
    sky: ["#f7b267", "#f4845f"],
    shapes: `
      <circle cx="62" cy="27" r="8" fill="#fff1c9"/>
      <path d="M0 38 18 24l13 9 16-15 19 16 24-10v20H0z" fill="#8a4f6d"/>
      <rect y="38" width="90" height="28" fill="#d9705a"/>
      <path d="M50 42h24M46 47h32M54 52h18M58 57h10" stroke="#ffe0ae" stroke-width="1.6"/>
    `,
  },
  kaneo: {
    sky: ["#8fd0ea", "#d8f0f4"],
    shapes: `
      <path d="M0 34 22 22l20 9 22-12 26 13v10H0z" fill="#7fa3b5"/>
      <rect y="38" width="90" height="28" fill="#1f7f9e"/>
      <path d="M90 66V49l-16-5-24 3-17 9-7 10z" fill="#5c7a4a"/>
      <path d="M44 48V35h22v13z" fill="#d9a77a"/>
      <path d="M41 36h28l-6-5H47z" fill="#a8452f"/>
      <path d="M50 31v-8h10v8z" fill="#d9a77a"/>
      <path d="M48 24h14l-7-7z" fill="#a8452f"/>
      <path d="M53 48v-7a2 2 0 0 1 4 0v7z" fill="#5b3324"/>
    `,
  },
  bridge: {
    sky: ["#bcd9e8", "#eef3ea"],
    shapes: `
      <path d="M0 30h10V18h9v12h12V22h13v8h16V14h9v16h21v12H0z" fill="#9fb0ba"/>
      <path d="M0 40q45-17 90 0v10H0z" fill="#c9b793"/>
      <g fill="#4d8f94"><path d="M6 52V47a6 6 0 0 1 12 0v5zM23 52v-7a7 7 0 0 1 14 0v7zM42 52v-8a7 7 0 0 1 14 0v8zM62 52v-6a6 6 0 0 1 12 0v6z"/></g>
      <rect y="50" width="90" height="16" fill="#4d8f94"/>
      <path d="M8 56h20M40 60h26" stroke="#a9d3d0" stroke-width="1.5"/>
    `,
  },
  poppies: {
    sky: ["#a5d8ef", "#f6f2d4"],
    shapes: `
      <path d="M0 32q25-12 48-3t42-4v41H0z" fill="#8fb35c"/>
      <path d="M0 44q40-9 90 0v22H0z" fill="#4f8138"/>
      <g fill="#e23b2e"><circle cx="12" cy="52" r="5"/><circle cx="30" cy="47" r="3.4"/><circle cx="44" cy="56" r="6"/><circle cx="62" cy="48" r="3.6"/><circle cx="76" cy="56" r="5"/><circle cx="24" cy="60" r="4"/></g>
      <g fill="#2b1a12"><circle cx="12" cy="52" r="1.4"/><circle cx="44" cy="56" r="1.7"/><circle cx="76" cy="56" r="1.4"/></g>
    `,
  },
  night: {
    sky: ["#1d2f5c", "#4b5d95"],
    shapes: `
      <circle cx="66" cy="15" r="7" fill="#f6efcf"/>
      <g fill="#fff"><circle cx="14" cy="10" r="1"/><circle cx="32" cy="17" r="1"/><circle cx="46" cy="8" r="1"/><circle cx="82" cy="30" r="1"/></g>
      <path d="M0 66V44l24-23 14 14 14-9 38 26v14z" fill="#0f1c3d"/>
      <path d="m24 21-9 9 6 1 4-3 5 4 4-1z" fill="#dbe4f5"/>
    `,
  },
  peppers: {
    sky: ["#fbe3b5", "#f3c57b"],
    shapes: `
      <path d="M0 52q30-12 90-2v16H0z" fill="#e2a65b"/>
      <g fill="#cf2a1e"><path d="M36 16q11-3 12 8 0 19-9 33-8-14-8-31 0-8 5-10z"/><path d="M69 15q10-2 11 8-1 20-9 34-8-15-8-32 0-8 6-10z"/></g>
      <path d="M53 18q9-2 10 7-1 17-8 30-7-13-7-28 0-7 5-9z" fill="#e8871e"/>
      <path d="m40 16 3-8m13 10 2-7m15 5 3-8" stroke="#3f6b2c" stroke-width="3.4"/>
    `,
  },
  shore: {
    sky: ["#2b2f6b", "#e9825f"],
    shapes: `
      <circle cx="20" cy="22" r="5" fill="#ffe9b8"/>
      <path d="M0 41 14 33l13 5 19-13 17 11 12-6 15 8v8H0z" fill="#54305f"/>
      <rect y="42" width="90" height="24" fill="#352a5e"/>
      <g fill="#ffcf6e"><circle cx="52" cy="40" r=".9"/><circle cx="57" cy="39" r=".9"/><circle cx="62" cy="40" r=".9"/><circle cx="68" cy="39.5" r=".9"/><circle cx="74" cy="40" r=".9"/><circle cx="80" cy="39" r=".9"/></g>
      <path d="M14 46h12M16 50h8M53 45v4M62 45v5M74 45v4" stroke="#ffcf6e" stroke-width="1.2" opacity=".8"/>
    `,
  },
  mountains: {
    sky: ["#cfe8f2", "#fff"],
    shapes: `
      <path d="M0 66V48l28-32 16 17 12-13 34 34v12z" fill="#6f8ea6"/>
      <path d="M28 16 14 32l8-1 5 5 6-6 8 3zM56 20l-9 10 7-1 4 4 9-1z" fill="#fff"/>
      <path d="M0 66V56l12-7 14 7 16-8 20 9 28-6v15z" fill="#2f5b4c"/>
    `,
  },
  boat: {
    sky: ["#6cc3d9", "#c9ecec"],
    shapes: `
      <rect y="28" width="90" height="38" fill="#1b8fa6"/>
      <path d="M6 36h16M58 34h22M10 58h22M56 60h24" stroke="#8ddbe0" stroke-width="1.5"/>
      <path d="M20 44h48l-8 10H29z" fill="#e8b23a"/>
      <path d="M20 44h48l-1.6 2.4H22z" fill="#fff"/>
      <path d="M43 44V16l17 24H43z" fill="#fff"/>
    `,
  },
} as const satisfies Record<string, Scene>;

export type SceneName = keyof typeof SCENES;

/** Every scene once; `renderPhoto` refers to them. */
export function renderSceneDefinitions(): Html {
  const symbols = Object.entries(SCENES).map(
    ([name, { sky, shapes }]) => html`
      <linearGradient id="sky-${name}" x2="0" y2="1"><stop stop-color="${sky[0]}"/><stop offset="1" stop-color="${sky[1]}"/></linearGradient>
      <symbol id="scene-${name}" viewBox="0 0 ${WIDTH} ${HEIGHT}">
        <rect width="${WIDTH}" height="${HEIGHT}" fill="url(#sky-${name})"/>${new Html(shapes)}
      </symbol>`,
  );
  return html`<svg class="scenes" aria-hidden="true">${symbols}</svg>`;
}

/** The photo fills its box. A closer photo shows the same scene from nearer, so that two are not the same. */
export function renderPhoto(name: SceneName, isCloser = false): Html {
  const viewBox = isCloser ? "14 7 62 52" : `0 0 ${WIDTH} ${HEIGHT}`;
  return html`<svg class="photo" viewBox="${viewBox}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#scene-${name}" width="${WIDTH}" height="${HEIGHT}"/></svg>`;
}
