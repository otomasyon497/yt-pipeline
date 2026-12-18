import {createContext} from 'react';
import {H, S, W, toScreen, xfOf} from '../map/geometry';
import {easeInOut, type View} from '../map/camera';
import {textWidth} from '../map/labels';
import type {MapBlockData} from '../map/types';
import type {BornSpec} from '../types';
import {clamp01, easeOut} from '../theme';

// Geometry of the photo born from the map (BornFromMap), shared with the map underneath: MapBlock fades the labels
// and markers the card covers while it sits pinned on the map (they were cut in half by its edge).
export const POP = 8; // frames the card takes to appear
export const GROW = 20; // frame the card starts to grow; it fills the screen at the shot's transitionIn
export const LEAD = 60; // leader length (px)
export const RING = 11; // ring around the place (px)
const MARGIN = 44;
const CAPTIONS = 170; // keep the card above the captions band

export type Rect = [number, number, number, number];
export type Side = 'up' | 'down' | 'right' | 'left';
export type Camera = {at: (f: number) => View};

// The photo's rect in the full frame: the whole frame, or the framed print of PhotoScene's contain mode (at most
// 84 % x 80 %, with its 6 px border; a small print stays at its own size unless the parallax canvas fills the box).
export const photoRect = (b: BornSpec, fill: boolean): Rect => {
	if (b.fit !== 'contain') return [0, 0, W, H];
	if (b.rect) return b.rect; // the print's place in its own layout (printLayout, set in Episode)
	const w = Math.min(W * 0.84, H * 0.8 * b.aspect, fill ? Infinity : b.px);
	const h = w / b.aspect;
	return [(W - w) / 2 - 6, (H - h) / 2 - 6, (W + w) / 2 + 6, (H + h) / 2 + 6];
};

// Card centre on one side of the pin (slid along that side to stay inside the frame and above the captions).
export const centreOn = (side: Side, px: number, py: number, cw: number, ch: number): [number, number] => {
	const x = Math.min(Math.max(px, MARGIN + cw / 2), W - MARGIN - cw / 2);
	const y = Math.min(Math.max(py, MARGIN + ch / 2), H - CAPTIONS - ch / 2);
	if (side === 'up') return [x, py - RING - LEAD - ch / 2];
	if (side === 'down') return [x, py + RING + LEAD + ch / 2];
	if (side === 'right') return [px + RING + LEAD + cw / 2, y];
	return [px - RING - LEAD - cw / 2, y];
};
// The side where the card fits the frame (clear of the captions) and covers the least of the map's marked places and
// their names (`marks`: screen boxes); above the pin first, then right, below, left.
const sideFor = (px: number, py: number, cw: number, ch: number, marks: Rect[]): Side => {
	let best: Side = 'up';
	let bestCost = Infinity;
	for (const sd of ['up', 'right', 'down', 'left'] as Side[]) {
		const [x, y] = centreOn(sd, px, py, cw, ch);
		if (!(x - cw / 2 >= MARGIN && x + cw / 2 <= W - MARGIN && y - ch / 2 >= MARGIN && y + ch / 2 <= H - CAPTIONS)) continue;
		const c: Rect = [x - cw / 2 - 10, y - ch / 2 - 10, x + cw / 2 + 10, y + ch / 2 + 10];
		const cost = marks.reduce((a, m) => a + Math.max(0, Math.min(c[2], m[2]) - Math.max(c[0], m[0])) * Math.max(0, Math.min(c[3], m[3]) - Math.max(c[1], m[1])), 0);
		if (cost < bestCost - 1) {
			best = sd;
			bestCost = cost;
		}
	}
	return best;
};

export type BornLayout = {side: Side; rect: Rect; s0: number};
// Decided once, from where the pin starts, off the places the map has marked then.
export const bornLayout = (born: BornSpec, data: MapBlockData | null, camera: Camera | null, fill: boolean): BornLayout => {
	const rect = photoRect(born, fill);
	const rw = rect[2] - rect[0];
	const rh = rect[3] - rect[1];
	// card size: a full-frame photo 300 px wide, a print within 250 x 210
	const s0 = born.fit === 'contain' ? Math.min(250 / rw, 210 / rh) : 300 / rw;
	if (!camera || !data) return {side: 'up', rect, s0};
	const f0 = born.offset;
	const xf = xfOf(camera.at(f0));
	const marks: Rect[] = [];
	for (const el of data.elements) {
		if (el.kind !== 'place' || el.in > f0 || el.out <= f0) continue;
		const [x, y] = toScreen(xf, el.x, el.y);
		const w = el.label ? textWidth(el.label, 30 * S, 0.5 * S) : 0;
		marks.push([x - 16 * S, y - 22 * S, x + 18 * S + w, y + 22 * S]); // marker and its name (usually right of it)
	}
	const [x0, y0] = toScreen(xf, born.x, born.y);
	return {side: sideFor(x0, y0, rw * s0, rh * s0, marks), rect, s0};
};

export type BornFrame = {pin: [number, number]; pop: number; g: number; s: number; tx: number; ty: number; v: Rect; card: Rect};
// Where everything is at frame `frame` of the photo shot (0 = the card pops in; it fills the screen at `tin`).
export const bornFrame = (born: BornSpec, lay: BornLayout, camera: Camera | null, frame: number, tin: number): BornFrame => {
	const done = !camera || frame >= tin;
	const pin = camera ? toScreen(xfOf(camera.at(born.offset + frame)), born.x, born.y) : [W / 2, H / 2];
	const {rect, s0, side} = lay;
	const rw = rect[2] - rect[0];
	const rh = rect[3] - rect[1];
	const [cx0, cy0] = centreOn(side, pin[0], pin[1], rw * s0, rh * s0);
	const pop = done ? 1 : easeOut(frame / POP);
	const g = done ? 1 : easeInOut(clamp01((frame - GROW) / Math.max(1, tin - GROW)));
	// scale grows log-linearly (an even zoom), the centre glides to the frame's centre, the clip opens to the full frame
	const s = Math.exp(Math.log(s0 * (0.9 + 0.1 * pop)) * (1 - g));
	const cx = cx0 + (W / 2 - cx0) * g;
	const cy = cy0 + (H / 2 - cy0) * g;
	const tx = cx - (W / 2) * s;
	const ty = cy - (H / 2) * s;
	const v: Rect = [rect[0] * (1 - g), rect[1] * (1 - g), W - (W - rect[2]) * (1 - g), H - (H - rect[3]) * (1 - g)];
	const card: Rect = [v[0] * s + tx, v[1] * s + ty, v[2] * s + tx, v[3] * s + ty]; // the visible card on screen
	return {pin: [pin[0], pin[1]], pop, g, s, tx, ty, v, card};
};

// On the map shot right before a photo born from it: the card's spec and the map shot's frame where the card pops in.
export const BornNext = createContext<{born: BornSpec; from: number; tin: number; fill: boolean} | null>(null);
