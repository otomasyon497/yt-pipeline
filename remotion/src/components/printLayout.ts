import type {ShotData} from '../types';

// Layout of a framed print (PhotoScene's contain mode) and of the words that go with it (user, 2026-12-18, Northern
// California render: the caption box in the top-left corner and the comment question in the top-right corner sat half
// on the print's edge). Nothing is laid over a framed print any more: the caption hangs under the print like a gallery
// label, left-aligned with it; the question card (and a year / THEN-NOW tag) stands in a column beside it; a chapter
// opener goes under the print. Print and words are placed together, as one group, in the middle of the frame.
// Full-frame photos keep the corner layout: there the words sit on the picture by design.
export const PRINT_ZOOM = 1.07; // the print's slow push-in reaches this scale at the shot's end
export const PRINT_BORDER = 6;
const MARGIN = 64;
const GAP = 30; // print edge (at full zoom) to its words
export const CAPTION_FONT = 40;
const CAPTION_H = Math.round(CAPTION_FONT * 1.2) + 2 * 12;
const CHAPTER_H = 26 * 1.2 + 4 + 70 * 0.95;
export const QUESTION_COL = 520;
const TAG_COL = 250;
export const FILM_TAG_H = 88; // the film's year tag (CornerTag with its kicker) at the foot of the column

export type PrintLayout = {
	// the print at zoom 1, without its border: centre and size
	cx: number;
	cy: number;
	w: number;
	h: number;
	caption: {left: number; top: number; maxWidth: number} | null;
	chapter: {left: number; top: number} | null;
	column: {left: number; top: number; width: number; bottom: number} | null;
};

export const printLayout = (
	size: [number, number],
	want: {title: boolean; chapter: boolean; column: number},
	W: number,
	H: number,
	film = false, // a film moves by itself: no push-in, so its frame may be larger
): PrintLayout => {
	const [pw, ph] = size;
	const a = pw / ph;
	const zoom = film ? 1 : PRINT_ZOOM;
	const share = film ? 1 : 0.84;
	const shareH = film ? 1 : 0.8;
	// The chapter opener takes the band under the print; a caption then goes above it.
	const capBelow = want.title && !want.chapter;
	const top = want.title && !capBelow ? CAPTION_H + GAP : 0;
	const bottom = (capBelow ? CAPTION_H + GAP : 0) + (want.chapter ? CHAPTER_H + GAP : 0);
	const side = want.column ? want.column + GAP + 10 : 0;
	// Largest print whose pushed-in frame fits what is left, never past the old 84 % x 80 % or the file's own pixels.
	const availW = (W - 2 * MARGIN - side) / zoom - 2 * PRINT_BORDER;
	const availH = (H - 2 * MARGIN - top - bottom) / zoom - 2 * PRINT_BORDER;
	const w = Math.max(200, Math.min(availW, availH * a, W * share, H * shareH * a, pw));
	const h = w / a;
	const gw = ((w + 2 * PRINT_BORDER) * zoom) / 2; // half size of the print at full zoom
	const gh = ((h + 2 * PRINT_BORDER) * zoom) / 2;
	const groupW = 2 * gw + side;
	const groupH = top + 2 * gh + bottom;
	// A film with nothing but its year tag beside it stays in the middle; the tag stands in the free space on its right.
	const centred = film && side > 0 && (W - 2 * gw) / 2 >= side;
	const left = centred ? (W - 2 * gw) / 2 : Math.max(MARGIN, (W - groupW) / 2);
	const cx = left + gw;
	const cy = Math.max(MARGIN, (H - groupH) / 2) + top + gh;
	const capTop = capBelow ? cy + gh + GAP * 0.7 : cy - gh - GAP * 0.7 - CAPTION_H;
	return {
		cx,
		cy,
		w,
		h,
		caption: want.title ? {left: cx - gw, top: capTop, maxWidth: W - MARGIN - (cx - gw)} : null,
		chapter: want.chapter ? {left: cx - gw, top: cy + gh + GAP} : null,
		column: want.column ? {left: cx + gw + GAP + 10, top: cy - gh, width: want.column, bottom: cy + gh} : null,
	};
};

// The layout of a shot's print, or null when the shot is not a framed print with a known size.
export const printLayoutOf = (shot: ShotData | undefined, W: number, H: number): PrintLayout | null => {
	if (!shot || (shot.visual !== 'photo' && shot.visual !== 'film') || shot.photoFit !== 'contain' || !shot.photoSize || shot.depth || H > W) return null;
	const ks = shot.texts.map((t) => t.kind ?? 'title');
	const column = ks.includes('question') ? QUESTION_COL : shot.where ? 360 : ks.includes('year') || ks.includes('film') || shot.now ? TAG_COL : 0;
	return printLayout(shot.photoSize, {title: ks.includes('title'), chapter: ks.includes('chapter'), column}, W, H, shot.visual === 'film');
};

// The print's screen rect with its border, at zoom 1 (BornFromMap's card ends there).
export const printRect = (L: PrintLayout): [number, number, number, number] => [
	L.cx - L.w / 2 - PRINT_BORDER,
	L.cy - L.h / 2 - PRINT_BORDER,
	L.cx + L.w / 2 + PRINT_BORDER,
	L.cy + L.h / 2 + PRINT_BORDER,
];
