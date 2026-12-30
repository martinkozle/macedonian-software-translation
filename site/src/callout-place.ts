/** Finds the place of the callout beside a marked word, where it hides as little as possible. */

/** Relative to the window in the picture. */
export interface Box {
  readonly left: number;
  readonly top: number;
  readonly width: number;
  readonly height: number;
}

type Size = Pick<Box, "width" | "height">;

interface Surroundings {
  /** The marked word, and the whole text with it, which has to stay readable. */
  readonly word: Box;
  readonly text: Box;
  /** The other marked words. */
  readonly words: readonly Box[];
  /** The other texts and controls of the app. */
  readonly labels: readonly Box[];
  /** The phone, if the word is not in it. */
  readonly phone: Box | null;
  /** Where the callout has to stay. */
  readonly window: Size;
}

/** Where the callout is, seen from the word. */
export type Side = "under" | "above" | "right" | "left";

export interface CalloutPlace {
  readonly left: number;
  readonly top: number;
  readonly side: Side;
  /** How far the tip is from the left end of the callout, or from its top if it stands beside the word. */
  readonly tip: number;
}

/** Between the text and the callout, and between the callout and the edge of the window. */
const DISTANCE = 13;
const MARGIN = 10;
/** Where the tip is under or above a word, if there is room, and how near it can come to a corner. */
const TIP = 70;
const CORNER = 22;
/** Between two places that are tried. */
const STEP = 4;

const COST_OF_WORD = 10_000;
const COST_OF_LABEL = 2_000;
const COST_OF_PHONE = 300;
const COST_OF_SIDE: Readonly<Record<Side, number>> = { under: 0, right: 30, left: 30, above: 60 };

export function placeCallout(size: Size, around: Surroundings): CalloutPlace {
  const places = findPlaces(size, around);
  const costs = places.map((place) => costOf(place, size, around));
  const best = places[costs.indexOf(Math.min(...costs))];
  if (!best) throw new Error("the window in the picture has no room for the callout");
  return best;
}

/** All places from which the tip reaches the word. */
function findPlaces(size: Size, { word, text, window }: Surroundings): CalloutPlace[] {
  const middle = { x: word.left + word.width / 2, y: word.top + word.height / 2 };
  const lefts = steps(middle.x + CORNER - size.width, middle.x - CORNER, window.width - size.width);
  const tops = steps(middle.y + CORNER - size.height, middle.y - CORNER, window.height - size.height);
  const [under, above] = [text.top + text.height + DISTANCE, text.top - DISTANCE - size.height];
  const [right, left] = [text.left + text.width + DISTANCE, text.left - DISTANCE - size.width];
  const places = [
    ...lefts.flatMap((start): CalloutPlace[] => [
      { left: start, top: under, side: "under", tip: middle.x - start },
      { left: start, top: above, side: "above", tip: middle.x - start },
    ]),
    ...tops.flatMap((start): CalloutPlace[] => [
      { left: right, top: start, side: "right", tip: middle.y - start },
      { left: left, top: start, side: "left", tip: middle.y - start },
    ]),
  ];
  return places.filter(
    (place) =>
      isInside(place.left, window.width - size.width) && isInside(place.top, window.height - size.height),
  );
}

/** From the first to the last number, but only with a margin on both sides. */
function steps(first: number, last: number, end: number): number[] {
  const start = Math.max(first, MARGIN);
  const count = Math.floor((Math.min(last, end - MARGIN) - start) / STEP) + 1;
  return Array.from({ length: Math.max(count, 0) }, (_, index) => start + index * STEP);
}

function isInside(position: number, end: number): boolean {
  return position >= 0 && position <= end;
}

function costOf(place: CalloutPlace, size: Size, { words, labels, phone }: Surroundings): number {
  const callout: Box = { ...place, ...size };
  const countHidden = (boxes: readonly Box[]): number => boxes.filter((box) => overlap(callout, box)).length;
  const isBeside = place.side === "right" || place.side === "left";
  return (
    countHidden(words) * COST_OF_WORD +
    countHidden(labels) * COST_OF_LABEL +
    (phone && overlap(callout, phone) ? COST_OF_PHONE : 0) +
    COST_OF_SIDE[place.side] +
    Math.abs(place.tip - (isBeside ? size.height / 2 : TIP))
  );
}

function overlap(first: Box, second: Box): boolean {
  return (
    first.left < second.left + second.width &&
    second.left < first.left + first.width &&
    first.top < second.top + second.height &&
    second.top < first.top + first.height
  );
}
