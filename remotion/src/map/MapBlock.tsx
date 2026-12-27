import React, {useEffect, useId, useLayoutEffect, useMemo, useRef, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, getInputProps, staticFile, useCurrentFrame} from 'remotion';
import {body, bodyItalic, display, easeOut} from '../theme';
import {easeInOut, makeCamera, type View} from './camera';
import {
	H,
	S,
	W,
	cumulative,
	decode,
	decodeAll,
	linePath,
	merc,
	partialLine,
	pathOf,
	ringPaths,
	sphereMover,
	toScreen,
	unmerc,
	wrapOffsets,
	xfOf,
	type Ring,
	type Xf,
} from './geometry';
import {Globe} from './Globe';
import {BornNext, bornFrame, bornLayout} from '../components/bornCard';
import {ChapterWindow} from '../components/ChapterTag';
import {CornerWindow, TopRight, belowLocator} from '../components/CornerTag';
import {ICONS} from './icons';
import {LivingAreas, LivingPanel, livingBox} from './Living';
import {CARD_IN, PrintOnMap, cardFrame} from './PrintOnMap';
import {DetailOnMap} from './Detail';
import {apart, boxOf, lineHitsBox, lineHolds, linesCross, overlaps, placeLabels, textWidth, type Blocked, type Box, type LabelLine, type LabelReq, type Placement, type Span} from './labels';
import {STYLES, rampColor, type MapStyle} from './styles';
import type {ArrowEl, CalloutEl, CamKey, CardEl, ChoroplethEl, CompareEl, ContextEl, HighlightEl, MapBlockData, MapElement, MeasureEl, PlaceEl, Raster, RouteEl, StreetsEl, TrueSizeEl} from './types';

const clamp01 = (t: number) => Math.min(Math.max(t, 0), 1);
const smooth = (a: number, b: number, t: number) => {
	const u = clamp01((t - a) / (b - a));
	return u * u * (3 - 2 * u);
};
const FADE = 8;
// Drawing order of the raster layers (bottom to top), as in the layer loop of MapBlock.
const LAYER_ORDER: Record<string, number> = {day: 0, modis: 1, s2: 2, hypso: 3, rain: 3.5, relief: 4, night: 5};
// script.map_terrain (pipeline/terrain.py): the height-coloured relief is the picture up to HYPSO_FULL degrees wide and
// fades back to the satellite picture by HYPSO_MAX (maps.TERRAIN_FULL_SPAN / TERRAIN_MAX_SPAN).
const HYPSO_FULL = 22;
const HYPSO_MAX = 30;
const CALLOUT_TINT: Record<string, string> = {white: '#ffffff', red: '#ff5a52', blue: '#62b0ff', gold: '#ffc23d', teal: '#3fd6d0'};
const CALLOUT_SIZE = 92; // value font size (px at uiScale 1), Bebas Neue ~0.42 em per glyph
const CALLOUT_LABEL = 23;
const captionDrop = (value: string) => (/[,;]/.test(value) ? 1.8 : 1.45); // caption's baseline under the number's, in caption sizes: a comma hangs down and touched it ("18,747")
const PIN_UP = 64; // a pin's line from the dot up to its name
// Screen box of a callout (value + label), centred on its anchor, for keeping other names off it.
const calloutBox = (el: CalloutEl, sx: number, sy: number): [number, number, number, number] => {
	const vw = el.value.length * 0.43 * CALLOUT_SIZE * S;
	const lw = el.label ? textWidth(el.label, CALLOUT_LABEL * S, 2.4 * S, true) : 0;
	const w = Math.max(vw, lw);
	const h = (CALLOUT_SIZE * 0.84 + (el.label ? CALLOUT_LABEL * (captionDrop(el.value) + 0.05) : 0)) * S;
	return [sx - w / 2 - 10, sy - h / 2 - 8, sx + w / 2 + 10, sy + h / 2 + 8];
};
// Where a callout is drawn: at its place, moved inside the labels' box with CALLOUT_MARGIN to spare (user 2026-12-13:
// the US-view numbers on the right "sit too close to the edge", test clip 0:27-0:33).
const CALLOUT_MARGIN = 48;
const calloutXY = (el: CalloutEl, xf: Xf, box: [number, number, number, number]): [number, number] => {
	const [sx, sy] = toScreen(xf, el.x, el.y);
	const [x0, y0, x1, y1] = calloutBox(el, sx, sy);
	const [b0, b1, b2, b3] = [box[0] + CALLOUT_MARGIN, box[1] + CALLOUT_MARGIN, box[2] - CALLOUT_MARGIN, box[3] - CALLOUT_MARGIN];
	const dx = x0 < b0 ? b0 - x0 : x1 > b2 ? b2 - x1 : 0;
	const dy = y0 < b1 ? b1 - y0 : y1 > b3 ? b3 - y1 : 0;
	return [sx + dx, sy + dy];
};
// `up`: how far the name stands from its dot, in PIN_UPs; below 0 it hangs under the dot (pinUps).
const pinName = (el: PlaceEl, sx: number, sy: number, up = 1): [number, number, number, number] => {
	const w = textWidth(el.label, 24 * S, 2.4 * S, true);
	const end = sy - up * PIN_UP * S;
	return up > 0 ? [sx - w / 2 - 8, end - 34 * S, sx + w / 2 + 8, end - 6 * S] : [sx - w / 2 - 8, end + 6 * S, sx + w / 2 + 8, end + 34 * S];
};
const pinBox = (el: PlaceEl, sx: number, sy: number, up = 1): [number, number, number, number] => {
	const [x0, y0, x1, y1] = pinName(el, sx, sy, up);
	return [x0, Math.min(y0, sy - 8 * S), x1, Math.max(y1, sy + 8 * S)];
};
// Two pins close to each other: the later one's name hangs under its dot or stands higher, never on the first one's name or across its line
// (West Virginia 3:37, 27 December 2026: KEYSTONE lay on NORTHFORK for four seconds). One height for as long as the pin is up.
const PIN_UPS = [1, -1, 1.75, -1.75, 2.5];
const pinsClash = (a: PlaceEl, ua: number, b: PlaceEl, ub: number, xf: Xf): boolean => {
	const [ax, ay] = toScreen(xf, a.x, a.y);
	const [bx, by] = toScreen(xf, b.x, b.y);
	const [na, nb] = [pinName(a, ax, ay, ua), pinName(b, bx, by, ub)];
	return overlaps(na, nb) || lineHitsBox([ax, ay, ax, ay - ua * PIN_UP * S], nb) || lineHitsBox([bx, by, bx, by - ub * PIN_UP * S], na);
};
const pinUps = (elements: MapElement[], viewsOf: (from: number, to: number) => Xf[]): Map<PlaceEl, number> => {
	const pins = elements.filter((el): el is PlaceEl => el.kind === 'place' && el.marker === 'pin').sort((a, b) => a.in - b.in);
	const out = new Map<PlaceEl, number>();
	for (const el of pins) {
		const ok = (up: number) => {
			for (const [o, uo] of out) {
				const [from, to] = [Math.max(el.in, o.in), Math.min(el.out, o.out)];
				if (to - from > 6 && viewsOf(from, to).some((xf) => pinsClash(el, up, o, uo, xf))) return false;
			}
			if (up === 1) return true;
			return viewsOf(el.in, el.out).every((xf) => {
				const n = pinName(el, ...toScreen(xf, el.x, el.y), up);
				return n[1] > 24 && n[3] < H - 24 && !elements.some((c) => c.kind === 'callout' && c.in < el.out && el.in < c.out && overlaps(n, calloutBox(c, ...toScreen(xf, c.x, c.y))));
			});
		};
		out.set(el, PIN_UPS.find(ok) ?? 1);
	}
	return out;
};
const INSIDE_PAD = 26 * S; // clear water / land a name needs around it to go inside its region
const SPOT = 0.72; // spotlight strength around a subject region (share of style.dim)
// The darkening round the marked areas. As an SVG mask the browser painted pale copies of an area one drawing tile (about 288 px)
// further up or down: it keeps the shapes of a mask in a shared store (San Luis Valley 3:18, the valley three times over Colorado
// and Wyoming, 2026-12-23; a speck far outside cured that one, but Michigan's opening had the Upper Peninsula a second time over
// Wisconsin, 2026-12-25). A canvas drawn by the processor has no such store: the shape is cut out where it belongs.
// keep: the share of the dimming that stays inside a hole (a region with a smaller one lit inside it)
const DimAround: React.FC<{holes: {d: string; keep: number}[]; fill: string; opacity: number}> = ({holes, fill, opacity}) => {
	const ref = useRef<HTMLCanvasElement>(null);
	const shapes = holes.map((h) => `${h.keep.toFixed(3)}:${h.d}`).join('|');
	useLayoutEffect(() => {
		const g = ref.current?.getContext('2d', {willReadFrequently: true}); // = never on the graphics path
		if (!g) return;
		g.globalCompositeOperation = 'source-over';
		g.clearRect(0, 0, W, H);
		g.fillStyle = fill;
		g.fillRect(0, 0, W, H);
		g.globalCompositeOperation = 'destination-out';
		g.fillStyle = '#000000';
		for (const s of shapes.split('|')) {
			const at = s.indexOf(':');
			if (at < 0 || at === s.length - 1) continue;
			g.globalAlpha = 1 - Number(s.slice(0, at));
			g.fill(new Path2D(s.slice(at + 1)));
		}
		g.globalAlpha = 1;
	}, [shapes, fill]);
	return <canvas ref={ref} width={W} height={H} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, opacity}} />;
};
// Sentinel-2 images are 1.5 x the view they were fetched for, with feathered edges (gibs._feather, 7 %).
const S2_FEATHER = 0.07;
// An image narrower than the frame is a patch, whatever is under it: a close view's image must not sit on a wider view.
const s2ImageOpacity = (r: Raster, camW: number) => smooth(0.95, 1.25, (r.x1 - r.x0) / camW);
// Share of the frame inside the opaque part of a usable image, on a coarse grid (edges included). Below full cover the
// image's rectangle would show against the coarser imagery under it, during a flight or a pan.
const s2FrameCover = (images: Raster[], xf: Xf, camW: number) => {
	const boxes = images
		.filter((r) => s2ImageOpacity(r, camW) > 0)
		.map((r) => {
			const [x0, y0] = toScreen(xf, r.x0, r.y0);
			const [x1, y1] = toScreen(xf, r.x1, r.y1);
			const dx = (x1 - x0) * S2_FEATHER;
			const dy = (y1 - y0) * S2_FEATHER;
			return [x0 + dx, y0 + dy, x1 - dx, y1 - dy];
		});
	if (!boxes.length) return 0;
	const N = 12;
	let hit = 0;
	for (let i = 0; i < N; i++) {
		for (let j = 0; j < N; j++) {
			const x = (i * W) / (N - 1);
			const y = (j * H) / (N - 1);
			if (boxes.some((b) => x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3])) hit++;
		}
	}
	return hit / (N * N);
};
// Blue Marble (15 arc seconds a pixel) under a camera diving to a close view: its pixels would show as blocks until
// Sentinel-2 takes over. The radius follows the DATA's pixels on screen, not the file's: a close tile has many file
// pixels but the same data, and judged by the file it stayed sharp, a block-pixel rectangle on the blurred layer below.
// A filter runs before the element's transform, so the radius is converted to the image's own pixels.
const DATA_PIXEL = {day: 15 / 3600 / 360, modis: 7.5 / 3600 / 360}; // Mercator units; MODIS 250 m
const stretchBlur = (r: Raster, xf: Xf, camW: number, layer: 'day' | 'modis') => {
	const dataPx = (DATA_PIXEL[layer] / camW) * W; // on screen
	if (dataPx <= 2) return 0;
	const [x0] = toScreen(xf, r.x0, r.y0);
	const [x1] = toScreen(xf, r.x1, r.y1);
	return (0.6 * dataPx * clamp01((dataPx - 2) / 2)) / ((x1 - x0) / (r.px || 2048));
};
const rasterFilterOf = (base: string, blur: number) => [base, blur > 0 ? `blur(${blur.toFixed(2)}px)` : ''].filter(Boolean).join(' ') || undefined;
// Overlays fade in and out over FADE frames, except at the block's edges: what is there from frame 0 is there on the
// first frame (a before/after's 'before' image must hide the present-day imagery under it), and what lasts to the end
// stays to the last frame (a Short loops straight back to its first frame).
// An overlay fades out over the FADE frames after its end, so a switch (merged shot, clear step) crossfades into the
// next overlays instead of leaving the bare map for a moment (2026-12-07: "the map reloads").
const life = (e: {in: number; out: number}, f: number, frames: number) =>
	(e.in <= 0 ? 1 : clamp01((f - e.in) / FADE)) * (e.out >= frames ? 1 : clamp01((e.out + FADE - f) / FADE));
// Before/after wipe: the line sweeps right to left, so the old image stays on the left (reading order).
// Satellite images are placed with a transform at their own pixel size, not with left/top/width/height: layout boxes
// snap to whole pixels, so a slow camera drift made every image jump a pixel now and then (visible jitter).
const placeStyle = (r: Raster, xf: Xf): React.CSSProperties => {
	const [x0, y0] = toScreen(xf, r.x0, r.y0);
	const [x1, y1] = toScreen(xf, r.x1, r.y1);
	const w0 = r.px || 2048;
	const h0 = (w0 * (r.y1 - r.y0)) / (r.x1 - r.x0);
	return {
		position: 'absolute',
		left: 0,
		top: 0,
		width: w0,
		height: h0,
		transformOrigin: '0 0',
		transform: `translate(${x0.toFixed(3)}px, ${y0.toFixed(3)}px) scale(${((x1 - x0) / w0).toFixed(6)}, ${((y1 - y0) / h0).toFixed(6)})`,
	} as React.CSSProperties;
};
const onScreenOf = (r: Raster, xf: Xf) => {
	const [x0, y0] = toScreen(xf, r.x0, r.y0);
	const [x1, y1] = toScreen(xf, r.x1, r.y1);
	return x1 > 0 && x0 < W && y1 > 0 && y0 < H;
};
// A map with ten camera stops carries over twenty pictures, and every one of them was painted in every frame, also those lying whole under
// a nearer one: 2.6 frames a second, and the drawing took so much memory that the computer stopped it (Michigan's opening, 2026-12-26). Now a
// layer paints its narrowest picture that covers the view with its solid part, and what lies above that one: 4 times faster, and the pictures
// are the same (at most a 0.01 % of the points differs by more than 12 of 255). Sentinel-2 and MODIS keep all theirs: they fade one by one and have gaps.
const EDGE_SOFT = 0.08; // the pictures' soft edges (gibs._feather, 7 %)
const paintedOf = (imgs: Raster[], xf: Xf) => {
	let from = 0;
	imgs.forEach((r, i) => {
		const [x0, y0] = toScreen(xf, r.x0, r.y0);
		const [x1, y1] = toScreen(xf, r.x1, r.y1);
		const [fx, fy] = r.x1 - r.x0 >= 0.999 ? [0, 0] : [(x1 - x0) * EDGE_SOFT, (y1 - y0) * EDGE_SOFT]; // the world picture has none
		if (x0 + fx <= 0 && y0 + fy <= 0 && x1 - fx >= W && y1 - fy >= H) from = i;
	});
	return imgs.slice(from);
};
const PlacedImg: React.FC<{r: Raster; xf: Xf; filter?: string}> = ({r, xf, filter}) => (
	<Img src={staticFile(`media/${r.src}`)} style={{...placeStyle(r, xf), filter}} />
);
const DATE_TOP = 196; // below the on-screen text (a Short's hook line sits higher and runs to two lines: 410)
// big: an old map against today (pipeline/topo.py): the two years are the story, so they read at a glance.
const DateTag: React.FC<{text: string; side: 'left' | 'right'; opacity: number; top?: number; big?: boolean}> = ({text, side, opacity, top = DATE_TOP, big = false}) =>
	text && opacity > 0 ? (
		<div
			style={{
				position: 'absolute',
				top: H > W ? 410 : top,
				[side]: 64,
				padding: big ? '14px 26px 2px 32px' : '10px 22px',
				borderRadius: big ? 10 : 6,
				background: big ? 'rgba(8, 12, 18, 0.86)' : 'rgba(8, 12, 18, 0.62)',
				color: big && side === 'left' ? '#f5a623' : '#f4f1ea',
				fontFamily: big ? display : body,
				fontWeight: big ? 400 : 700,
				fontSize: big ? 124 : 34,
				lineHeight: big ? 0.92 : undefined,
				letterSpacing: big ? 6 : 5,
				opacity,
			}}
		>
			{text}
		</div>
	) : null;
const Compare: React.FC<{el: CompareEl; xf: Xf; frame: number; fade: number; filter?: string}> = ({el, xf, frame, fade, filter}) => {
	const t = clamp01((frame - el.in - el.hold) / Math.max(el.wipe, 1));
	const lineX = W * (1 - easeInOut(t));
	// The date on the right shares the top-right corner with the locator inset: below it while it is up.
	const rightTop = belowLocator(React.useContext(TopRight), el.in, el.out + 8, DATE_TOP);
	return (
		<AbsoluteFill style={{opacity: fade}}>
			<PlacedImg r={el.before} xf={xf} filter={filter} />
			<AbsoluteFill style={{clipPath: `inset(0 0 0 ${lineX.toFixed(1)}px)`}}>
				<PlacedImg r={el.after} xf={xf} filter={filter} />
			</AbsoluteFill>
			{t > 0 && t < 1 ? (
				<div style={{position: 'absolute', left: lineX - 2, top: 0, width: 4, height: H, background: 'rgba(255,255,255,0.92)', boxShadow: '0 0 16px rgba(0,0,0,0.6)'}} />
			) : null}
			<DateTag text={el.labelBefore} side="left" opacity={clamp01((lineX - W * 0.32) / (W * 0.08))} big={el.big} />
			<DateTag text={el.labelAfter} side="right" opacity={clamp01((W * (el.big ? 0.8 : 0.86) - lineX) / (W * 0.08))} top={rightTop} big={el.big} />
		</AbsoluteFill>
	);
};

const popIn = (age: number) => (age <= 0 ? 0 : age < 5 ? (age / 5) * 1.25 : age < 10 ? 1.25 - ((age - 5) / 5) * 0.25 : 1);
const compact = (v: number) => {
	const a = Math.abs(v);
	const [d, s] = a >= 1e12 ? [1e12, 'T'] : a >= 1e9 ? [1e9, 'B'] : a >= 1e6 ? [1e6, 'M'] : a >= 1e3 ? [1e3, 'K'] : [1, ''];
	const n = v / d;
	return `${n >= 100 || d === 1 ? Math.round(n) : n.toFixed(1)}${s}`;
};

// ------------------------------------------------------------------ data loading

const cache = new Map<string, MapBlockData>();

export const useBlockData = (file: string): MapBlockData | null => {
	const [data, setData] = useState<MapBlockData | null>(cache.get(file) ?? null);
	const [handle] = useState(() => (cache.has(file) ? null : delayRender(`map block ${file}`)));
	useEffect(() => {
		if (data || handle === null) return;
		fetch(staticFile(`media/${file}`))
			.then((r) => r.json())
			.then((d: MapBlockData) => {
				cache.set(file, d);
				setData(d);
				continueRender(handle);
			})
			.catch((err) => cancelRender(err));
	}, [data, file, handle]);
	return data;
};

// The map shots dissolving into / out of this one (Episode): block files and transition frames.
export const MapNeighbours = React.createContext<{prev: string | null; next: string | null; tin: number; tout: number; dur: number} | null>(null);
// Two maps whose views differ dissolve imagery into imagery, but their lines and names one after the other: the old
// ones fade out over the first half of the transition, the new ones in over the second (Texas render 5b, 9:32: two
// sets of dashed borders, offset, at once). Same view on both sides (a continued camera): nothing changes.
const sameView = (a: View, b: View) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)) / Math.min(a.w, b.w) < 0.03 && Math.abs(Math.log(a.w / b.w)) < 0.03;
const viewAt = (d: MapBlockData, f: number) => makeCamera(d.cams, d.rho, d.drift, d.fps).at(Math.max(0, Math.min(d.frames, f)));
export type OverlayFade = {tin: number; tout: number; dur: number; nameIn: number; nameOut: number}; // nameIn/nameOut: a `drawn` change, where only the names hand over one after the other

export const MapBlock: React.FC<{file: string}> = ({file}) => {
	const own = useBlockData(file);
	const nb = React.useContext(MapNeighbours);
	const prev = useBlockData(nb?.prev ?? file);
	// A map that goes on from the one before it (`drawn`) starts exactly where that one's slow camera has arrived: the outline neither hops nor
	// blinks while the ground changes (West Virginia 0:30, night to satellite, 27 December 2026).
	const data = useMemo(
		() => (own && prev && nb?.prev && own.detail?.drawn ? {...own, cams: [{...own.cams[0], ...viewAt(prev, prev.frames - nb.tin / 2)}, ...own.cams.slice(1)]} : own),
		[own, prev, nb],
	);
	const next = useBlockData(nb?.next ?? file);
	const fade = useMemo<OverlayFade | null>(() => {
		if (!nb || !data || !prev || !next) return null;
		const tin = nb.prev && !sameView(viewAt(prev, prev.frames - nb.tin / 2), viewAt(data, nb.tin / 2)) ? nb.tin : 0;
		// a next map that goes on from this one (`drawn`) takes this camera over: the marks stay, they do not dip in the change
		const tout = nb.next && !next.detail?.drawn && !sameView(viewAt(data, nb.dur - nb.tout / 2), viewAt(next, nb.tout / 2)) ? nb.tout : 0;
		return {tin, tout, dur: nb.dur, nameIn: nb.prev && data.detail?.drawn ? nb.tin : 0, nameOut: nb.next && next.detail?.drawn ? nb.tout : 0};
	}, [nb, data, prev, next]);
	return data ? <MapView data={data} overlayFade={fade} file={file} /> : null;
};

// ------------------------------------------------------------------ block data, tidied once (2026-12-10)

const CLOSE_SPAN = 1.5; // degrees: a close-up (see tidy)
const MERGE_GAP = 48; // frames: the same quiet name at two camera stops this close together is one label
const CLOSE_TOWNS = 2; // towns marked on a close-up, at most
const ARROW_AFTER = 10; // frames: an arrow starts once the places at its ends have popped in with their names
// The level of detail the camera uses for a view (the finest that covers it at this zoom).
const lodIndex = (lods: {maxSpan: number; box: [number, number, number, number]}[], cam: View) => {
	const span = cam.w * 360;
	const halfH = (cam.w * H) / W / 2;
	const i = lods.findIndex(
		(l) =>
			span <= l.maxSpan * 1.3 &&
			l.box[0] <= cam.x - cam.w / 2 + 1e-9 &&
			l.box[2] >= cam.x + cam.w / 2 - 1e-9 &&
			l.box[1] <= Math.max(0, cam.y - halfH) + 1e-9 &&
			l.box[3] >= Math.min(1, cam.y + halfH) - 1e-9,
	);
	return i < 0 ? lods.length - 1 : i;
};
// Whether a state / province line crosses a stop's view (null: the view's level of detail has no state lines).
const stateLineInView = (d: MapBlockData, c: CamKey): boolean | null => {
	const lod = d.lods[lodIndex(d.lods, c)];
	if (!lod?.states?.length) return null;
	const xf = xfOf(c);
	for (const r of decodeAll(lod.states, d.q)) {
		const [x0, y0] = toScreen(xf, r.x0, r.y0);
		const [x1, y1] = toScreen(xf, r.x1, r.y1);
		if (x1 < 0 || x0 > W || y1 < 0 || y0 > H) continue;
		const pts: number[] = [];
		for (let j = 0; j < r.pts.length; j += 2) pts.push(...toScreen(xf, r.pts[j], r.pts[j + 1]));
		if (lineHitsBox(pts, [0, 0, W, H])) return true;
	}
	return false;
};
// The pipeline (maps._context_labels) writes the quiet names per camera stop: each one ended as the camera set off
// and came back near its arrival, so every name blinked out and in on each move, and a state's name jumped to the
// middle of its new visible part (Texas 1:07 and 2:57, user: "the names go and come back"). Here:
// - the same name at consecutive stops is one label, at one fixed point (a state's first point, kept while it is in
//   view): names that stay in view stay on screen, only those leaving or arriving fade;
// - a close-up (narrower than CLOSE_SPAN) names no state or country (a word over fields that slid with the camera,
//   8:15 TEXAS on Deaf Smith County), nor does a view with no state line in it; its towns (the pipeline's populated
//   places in the frame, two at most) are marked like the story's places, a ring and a name;
// - an arrow starts once the places at its ends are on screen with their names (the step's pop-ins are reordered so
//   those come first): the name used to come after the arrow had arrived (11:52, Black Sunday).
const tidy = (d: MapBlockData): MapBlockData => {
	const cams = [...d.cams].sort((a, b) => a.start - b.start);
	if (!cams.length) return d;
	const stopOf = (f: number) => cams.reduce((k, c) => (c.start <= f ? c : k), cams[0]);
	const els: MapElement[] = d.elements.map((e) => ({...e}));
	// Arrows after the places at their ends.
	const marked = (p: MapElement): p is PlaceEl => p.kind === 'place' && p.marker !== 'sea' && p.marker !== 'label';
	for (const a of els) {
		if (a.kind !== 'arrow') continue;
		const tol = stopOf(a.in).w * 0.005;
		const at = (p: PlaceEl, q: [number, number]) => Math.hypot(p.x - q[0], p.y - q[1]) < tol;
		const ends = els.filter((p): p is PlaceEl => marked(p) && p.in < a.out && (at(p, a.from) || at(p, a.to)));
		if (!ends.length) continue;
		// The arrow's own step: its places pop in one after another, 4 + 6 k frames after it (maps._step).
		const step: PlaceEl[] = [];
		for (let k = 0; ; k++) {
			const slot = els.filter((p): p is PlaceEl => marked(p) && p.in === a.in + 4 + 6 * k);
			if (!slot.length) break;
			step.push(...slot);
		}
		const slots = step.map((p) => p.in);
		[...step.filter((p) => ends.includes(p)), ...step.filter((p) => !ends.includes(p))].forEach((p, k) => (p.in = slots[k]));
		a.in = Math.min(a.out - 1, Math.max(a.in, ...ends.map((p) => p.in + ARROW_AFTER)));
	}
	// Quiet names.
	const lines = new Map<CamKey, boolean | null>();
	const towns = new Map<CamKey, number>();
	const groups: {key: string; el: ContextEl; ring: boolean}[] = [];
	const ctx = els.filter((e): e is ContextEl => e.kind === 'context').sort((a, b) => a.in - b.in);
	for (const e of ctx) {
		const c = stopOf(e.in);
		const close = c.w * 360 < CLOSE_SPAN;
		if (close && e.level !== 'city') continue;
		if (e.level === 'state') {
			if (!lines.has(c)) lines.set(c, stateLineInView(d, c));
			if (lines.get(c) === false) continue;
		}
		if (close) {
			const n = towns.get(c) ?? 0;
			if (n >= CLOSE_TOWNS) continue;
			towns.set(c, n + 1);
		}
		const key = `${e.level}|${e.text}|${close}`;
		const xf = xfOf(c);
		const fits = (g: ContextEl) => {
			if (e.level !== 'state') return Math.abs(g.x - e.x) < 1e-6 && Math.abs(g.y - e.y) < 1e-6;
			const [sx, sy] = toScreen(xf, g.x, g.y);
			return sx > W * 0.08 && sx < W * 0.92 && sy > H * 0.08 && sy < H * 0.8;
		};
		const g = groups.find((o) => o.key === key && o.el.in <= e.in && o.el.out >= e.in - MERGE_GAP && fits(o.el));
		if (g) g.el.out = Math.max(g.el.out, e.out);
		else groups.push({key, el: {...e}, ring: close});
	}
	const merged: MapElement[] = groups.map(({el, ring}) =>
		ring ? ({kind: 'place', in: el.in, out: el.out, label: el.text, marker: 'city', x: el.x, y: el.y, icon: null, tint: null, quiet: true} as PlaceEl) : el,
	);
	return {...d, elements: [...els.filter((e) => e.kind !== 'context'), ...merged]};
};

// ------------------------------------------------------------------ labels

type LabelEl = {id: string; el: MapElement; text: string; size: number; spacing: number; upper: boolean; italic: boolean; x: number; y: number; r: number; priority: number; lead?: number};

const labelsOf = (elements: MapElement[]): LabelEl[] => {
	const out: LabelEl[] = [];
	elements.forEach((el, i) => {
		const id = `${el.kind}${i}`;
		if (el.kind === 'highlight') {
			// An unnamed area ("...@red:quiet" in a script) is shown without a name: many areas at once (Mojave 9:43).
			if (el.name) out.push({id, el, text: el.name, size: 29, spacing: 5, upper: true, italic: false, x: el.lx, y: el.ly, r: 0, priority: 0});
		} else if (el.kind === 'place' && el.label && el.marker === 'label') {
			// text-only callout (e.g. a ship name above it): uppercase, centred, placed first
			out.push({id, el, text: el.label, size: 34, spacing: 6, upper: true, italic: false, x: el.x, y: el.y, r: 0, priority: 0});
		} else if (el.kind === 'place' && el.label && el.marker === 'sea') {
			out.push({id, el, text: el.label, size: 27, spacing: 3, upper: false, italic: true, x: el.x, y: el.y, r: 0, priority: 3});
		} else if (el.kind === 'place' && el.marker === 'pin') {
			// a pin draws its own name at the top of its line (Pin below); other names keep off it (blocked boxes)
		} else if (el.kind === 'place' && el.label) {
			// A marked place (2026-12-10, user: the then-and-now ring at 6:28 "looks professional"): a ring on the spot and
			// a crisp name in spaced capitals at the end of a short leader. Icon badges are 27 px across the halo.
			out.push({id, el, text: el.label, size: 26, spacing: 2.6, upper: true, italic: false, x: el.x, y: el.y, r: el.icon && ICONS[el.icon] ? 29 : RING_R + 3, priority: 1, lead: LEAD});
		} else if (el.kind === 'route' && el.label) {
			// Anchor at the middle of the line (by length); the label sits beside it (own candidates per view).
			const pts = el.pts;
			let total = 0;
			for (let j = 2; j < pts.length; j += 2) total += Math.hypot(pts[j] - pts[j - 2], pts[j + 1] - pts[j - 1]);
			let acc = 0;
			let mx = pts[0];
			let my = pts[1];
			for (let j = 2; j < pts.length; j += 2) {
				const seg = Math.hypot(pts[j] - pts[j - 2], pts[j + 1] - pts[j - 1]);
				if (acc + seg >= total / 2 && seg > 0) {
					const u = (total / 2 - acc) / seg;
					mx = pts[j - 2] + (pts[j] - pts[j - 2]) * u;
					my = pts[j - 1] + (pts[j + 1] - pts[j - 1]) * u;
					break;
				}
				acc += seg;
			}
			out.push({id, el, text: el.label, size: 27, spacing: 0.5, upper: false, italic: false, x: mx, y: my, r: 0, priority: 2});
		} else if (el.kind === 'arrow' && el.label) {
			// On the outside of the arc's middle, clear of the line and of the place labels at its ends (2026-12-07).
			const [ax, ay] = el.from;
			const [bx, by] = el.to;
			const len = Math.hypot(bx - ax, by - ay) || 1e-9;
			const nx = -(by - ay) / len;
			const ny = (bx - ax) / len;
			const sgn = el.bend === 0 ? (ny < 0 ? 1 : -1) : Math.sign(el.bend);
			const k = 0.5 * Math.abs(el.bend) * len + 0.07 * len;
			out.push({id, el, text: el.label, size: 27, spacing: 0.5, upper: false, italic: false, x: (ax + bx) / 2 + nx * sgn * k, y: (ay + by) / 2 + ny * sgn * k, r: 0, priority: 2});
		} else if (el.kind === 'context') {
			const country = el.level !== 'city'; // states are named like countries, a little smaller
			const state = el.level === 'state';
			const small = state && el.small; // a whole country's states (maps.STATE_SPAN_WIDE): smaller, quieter
			out.push({id, el, text: el.text, size: small ? 18 : state ? 21 : country ? 23 : 22, spacing: small ? 2.6 : state ? 3.5 : country ? 4 : 0.3, upper: country, italic: false, x: el.x, y: el.y, r: country ? 0 : 5, priority: country ? 6 : 5});
		}
	});
	return out.map((l) => ({...l, size: l.size * S, spacing: l.spacing * S, r: l.r * S, lead: l.lead === undefined ? undefined : l.lead * S}));
};

// ------------------------------------------------------------------ region labels (2026-12-07 look)

const isComparison = (el: HighlightEl) => el.tint === 'neutral';
const isSubject = (el: HighlightEl) => !!el.tint && el.tint !== 'neutral';
type Bounds = [number, number, number, number];
const isInside = (a: Bounds, b: Bounds) => a[0] >= b[0] && a[1] >= b[1] && a[2] <= b[2] && a[3] <= b[3] && (a[2] - a[0]) * (a[3] - a[1]) < 0.5 * (b[2] - b[0]) * (b[3] - b[1]);
// "Texas Panhandle (26 counties)" -> a main line in spaced capitals and a smaller line under it.
const splitName = (name: string): [string, string | null] => {
	const m = name.match(/^(.*?)\s*\((.*)\)\s*$/);
	return m ? [m[1], m[2]] : [name, null];
};
const SUB = 0.6; // sub line size, share of the main line
const labelSize = (l: LabelEl, el: HighlightEl) => {
	const [main, sub] = splitName(el.name);
	const w = Math.max(textWidth(main, l.size, l.spacing, true), sub ? textWidth(sub, l.size * SUB, 0.5 * S, false) : 0);
	return {main, sub, w, h: sub ? l.size * (1 + SUB + 0.25) : l.size};
};
// Where a region's name goes, in unit coordinates (so it moves with the camera): inside the shape when it fits with room
// around it, otherwise outside on a leader line from the shape's edge (narrow strips, comparison shapes, small regions).
type HlLayout = {mode: 'in' | 'out'; side: 1 | -1; level?: number; rise?: 1 | -1; ax: number; ay: number; cx: number; cy: number; w: number; h: number; k?: number}; // k: the scale its place was found for
const hlLayout = (l: LabelEl, el: HighlightEl, rings: Ring[], xf: Xf, box: [number, number, number, number], forceSide: 1 | -1 | 0 = 0, level = 0, rise: 1 | -1 = 1): HlLayout => {
	const {w, h} = labelSize(l, el);
	let bx0 = Infinity;
	let by0 = Infinity;
	let bx1 = -Infinity;
	let by1 = -Infinity;
	for (const r of rings) {
		const [x0, y0] = toScreen(xf, r.x0, r.y0);
		const [x1, y1] = toScreen(xf, r.x1, r.y1);
		if (x1 < 0 || x0 > W || y1 < 0 || y0 > H) continue;
		bx0 = Math.min(bx0, x0);
		by0 = Math.min(by0, y0);
		bx1 = Math.max(bx1, x1);
		by1 = Math.max(by1, y1);
	}
	const unit = (sx: number, sy: number): [number, number] => [(sx - xf.ox) / xf.k, (sy - xf.oy) / xf.k];
	const [px, py] = toScreen(xf, l.x, l.y);
	if (!Number.isFinite(bx0)) {
		const [ux, uy] = unit(px, py);
		return {mode: 'in', side: 1, ax: ux, ay: uy, cx: ux, cy: uy, w, h};
	}
	const bw = Math.min(bx1, W) - Math.max(bx0, 0);
	const bh = Math.min(by1, H) - Math.max(by0, 0);
	if (!forceSide && !isComparison(el) && bw >= w + 110 * S && bh >= h + 90 * S) {
		const [ux, uy] = unit(Math.min(Math.max(px, bx0 + w / 2 + 40 * S), bx1 - w / 2 - 40 * S), py);
		return {mode: 'in', side: 1, ax: ux, ay: uy, cx: ux, cy: uy, w, h};
	}
	const gap = 96 * S;
	const roomR = box[2] - (bx1 + gap + w);
	const roomL = bx0 - gap - w - box[0];
	const side: 1 | -1 = forceSide || (roomR >= 0 || roomR >= roomL ? 1 : -1);
	// Anchor: the shape's outermost point on that side within the middle band of its height (a real edge, not the box).
	// `level` moves that band up or down the shape, `rise` lets the leader go up (1) or down (-1): more spots to choose from.
	const cy = (Math.max(by0, box[1]) + Math.min(by1, box[3])) / 2 + level * Math.max(0, Math.min(by1, box[3]) - Math.max(by0, box[1]));
	const band = Math.max(12 * S, 0.22 * (by1 - by0));
	let ax = side > 0 ? -Infinity : Infinity;
	let ay = cy;
	// Vertices in the band and the edges' crossings of its middle line: a long straight edge has no vertex there
	// (17:01: the leader went to a corner of the hole inside the region instead of to its outer edge).
	const consider = (x: number, y: number) => {
		if (Math.abs(y - cy) > band || x < 0 || x > W) return;
		if ((side > 0 && x > ax) || (side < 0 && x < ax)) {
			ax = x;
			ay = y;
		}
	};
	for (const r of rings) {
		const n = r.pts.length / 2;
		for (let i = 0; i < n; i++) {
			const [x0, y0] = toScreen(xf, r.pts[2 * i], r.pts[2 * i + 1]);
			const j = (i + 1) % n;
			const [x1, y1] = toScreen(xf, r.pts[2 * j], r.pts[2 * j + 1]);
			consider(x0, y0);
			if ((y0 - cy) * (y1 - cy) < 0) consider(x0 + ((cy - y0) / (y1 - y0)) * (x1 - x0), cy);
		}
	}
	if (!Number.isFinite(ax)) ax = side > 0 ? bx1 : bx0;
	ax = Math.min(Math.max(ax, 8 * S), W - 8 * S);
	const ly = Math.min(Math.max(ay - rise * 38 * S, box[1] + h), box[3] - h);
	const lx = side > 0 ? Math.min(ax + gap + w / 2, box[2] - w / 2) : Math.max(ax - gap - w / 2, box[0] + w / 2);
	// A leader must reach from the edge to the name: pushed against the frame's edge, the name came back over the
	// region and its leader shrank to a stub pointing nowhere. Then the other side, else the name goes inside.
	const reach = side > 0 ? lx - w / 2 - ax : ax - (lx + w / 2);
	if (reach < MIN_LEADER * S) {
		if (!forceSide) {
			const alt = hlLayout(l, el, rings, xf, box, side > 0 ? -1 : 1, level, rise);
			if (alt.mode === 'out' && leaderReach(alt, xf) >= MIN_LEADER * S) return alt;
		}
		const [ux, uy] = unit(Math.min(Math.max(px, Math.max(bx0, 0) + w / 2 + 20 * S), Math.min(bx1, W) - w / 2 - 20 * S), Math.min(Math.max(py, box[1] + h), box[3] - h));
		return {mode: 'in', side: 1, ax: ux, ay: uy, cx: ux, cy: uy, w, h};
	}
	const [uax, uay] = unit(ax, ay);
	const [ucx, ucy] = unit(lx, ly);
	return {mode: 'out', side, level, rise, ax: uax, ay: uay, cx: ucx, cy: ucy, w, h, k: xf.k};
};
const MIN_LEADER = 44; // px between a region's edge and its outside name
// An outside name's leader as it is drawn: slanting off the shape, then level to the name.
const leaderPts = (y: HlLayout, xf: Xf): number[] => {
	const [ax, ay] = toScreen(xf, y.ax, y.ay);
	const [cx, cy] = toScreen(xf, y.cx, y.cy);
	const ex = cx - y.side * (y.w / 2 + 14 * S);
	return [ax, ay, ax + y.side * Math.min(Math.abs(cy - ay), Math.abs(ex - ax) * 0.6), cy, ex, cy];
};
const leaderReach = (y: HlLayout, xf: Xf) => {
	const [cx] = toScreen(xf, y.cx, y.cy);
	const [ax] = toScreen(xf, y.ax, y.ay);
	return y.side > 0 ? cx - y.w / 2 - ax : ax - (cx + y.w / 2);
};

// Label spots beside a line (screen px), from its middle outwards, above/left first: offsets from the anchor (sx, sy).
const besideLine = (pts: number[], sx: number, sy: number, w: number, h: number): Placement[] => {
	const cum = [0];
	for (let j = 2; j < pts.length; j += 2) cum.push(cum[cum.length - 1] + Math.hypot(pts[j] - pts[j - 2], pts[j + 1] - pts[j - 1]));
	const total = cum[cum.length - 1];
	const at = (d: number): [number, number] => {
		const t = Math.min(Math.max(d, 0), total);
		let k = 1;
		while (k < cum.length - 1 && cum[k] < t) k++;
		const seg = cum[k] - cum[k - 1] || 1e-9;
		const u = (t - cum[k - 1]) / seg;
		return [pts[2 * k - 2] + (pts[2 * k] - pts[2 * k - 2]) * u, pts[2 * k - 1] + (pts[2 * k + 1] - pts[2 * k - 1]) * u];
	};
	const out: Placement[] = [];
	for (const t of [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8]) {
		const [px, py] = at(t * total);
		const [x0, y0] = at(t * total - 60);
		const [x1, y1] = at(t * total + 60);
		const len = Math.hypot(x1 - x0, y1 - y0) || 1e-9;
		const nx = -(y1 - y0) / len;
		const ny = (x1 - x0) / len;
		const d = (w / 2 + 6) * Math.abs(nx) + (0.575 * h + 4) * Math.abs(ny) + 12;
		for (const sd of ny <= 0 ? [1, -1] : [-1, 1]) {
			out.push({dx: px + nx * sd * d - sx, dy: py + ny * sd * d + 0.33 * h - sy, anchor: 'middle', visible: true, key: `m${t}${sd}`});
		}
	}
	// Beyond the ends (outside a region the line crosses), then further from the middle.
	for (const [t0, t1] of [[total, total - 60], [0, 60]]) {
		const [ex, ey] = at(t0);
		const [bx, by] = at(t1);
		const len = Math.hypot(ex - bx, ey - by) || 1e-9;
		const ux = (ex - bx) / len;
		const uy = (ey - by) / len;
		const d = (w / 2 + 6) * Math.abs(ux) + (0.575 * h + 4) * Math.abs(uy) + 16;
		out.push({dx: ex + ux * d - sx, dy: ey + uy * d + 0.33 * h - sy, anchor: 'middle', visible: true, key: `e${t0 === 0 ? 0 : 1}`});
	}
	for (const t of [0.5, 0.35, 0.65]) {
		const [px, py] = at(t * total);
		const [x0, y0] = at(t * total - 60);
		const [x1, y1] = at(t * total + 60);
		const len = Math.hypot(x1 - x0, y1 - y0) || 1e-9;
		const nx = -(y1 - y0) / len;
		const ny = (x1 - x0) / len;
		const d = (w / 2 + 6) * Math.abs(nx) + (0.575 * h + 4) * Math.abs(ny) + 12 + 90;
		for (const sd of [1, -1]) out.push({dx: px + nx * sd * d - sx, dy: py + ny * sd * d + 0.33 * h - sy, anchor: 'middle', visible: true, key: `f${t}${sd}`});
	}
	return out;
};

// An arrow's curve on screen (the same curve Arrow draws).
const arcPts = (el: ArrowEl, xf: Xf, n = 24): number[] | null => {
	const [ax, ay] = toScreen(xf, el.from[0], el.from[1]);
	const [bx, by] = toScreen(xf, el.to[0], el.to[1]);
	const len = Math.hypot(bx - ax, by - ay);
	if (len < 4) return null;
	const cx = (ax + bx) / 2 - ((by - ay) / len) * el.bend * len;
	const cy = (ay + by) / 2 + ((bx - ax) / len) * el.bend * len;
	const out: number[] = [];
	for (let k = 0; k <= n; k++) {
		const t = k / n;
		out.push((1 - t) * (1 - t) * ax + 2 * (1 - t) * t * cx + t * t * bx, (1 - t) * (1 - t) * ay + 2 * (1 - t) * t * cy + t * t * by);
	}
	return out;
};

// ------------------------------------------------------------------ the map

const MapView: React.FC<{data: MapBlockData; overlayFade?: OverlayFade | null; file?: string}> = ({data: raw, overlayFade, file = ''}) => {
	const frame = useCurrentFrame();
	const data = useMemo(() => tidy(raw), [raw]);
	const style: MapStyle = useMemo(() => {
		const base = STYLES[data.style] ?? STYLES.satellite;
		return data.light === 'bright' ? {...base, dim: 'rgba(2,8,20,0.4)', vignette: 0.12} : base; // script.map_light
	}, [data]);
	const q = data.q;
	const camera = useMemo(() => makeCamera(data.cams, data.rho, data.drift, data.fps), [data]);

	// Decode everything once.
	const lods = useMemo(
		() =>
			data.lods.map((l) => ({
				...l,
				landR: decodeAll(l.land, q),
				lakesR: decodeAll(l.lakes, q),
				riversR: decodeAll(l.rivers, q),
				coastR: decodeAll(l.coast, q),
				bordersR: decodeAll(l.borders, q),
				statesR: decodeAll(l.states, q),
			})),
		[data, q],
	);
	const decoded = useMemo(
		() =>
			data.elements.map((el) => {
				if (el.kind === 'highlight') return {rings: decodeAll(el.rings, q), inner: decodeAll(el.inner, q)};
				if (el.kind === 'choropleth') return {items: el.items.map((it) => ({t: it.t, rings: decodeAll(it.rings, q)}))};
				if (el.kind === 'living') return {items: el.items.map((it) => ({v: it.v, rings: decodeAll(it.rings, q)}))};
				if (el.kind === 'route') {
					const r = decode(el.pts, q);
					return {line: r.pts, cum: cumulative(r.pts)};
				}
				if (el.kind === 'streets') {
					return {
						net: el.lines.map((l) => {
							const pts = decode(l, el.q).pts;
							return {line: pts, cum: cumulative(pts)};
						}),
					};
				}
				if (el.kind === 'truesize') return {mover: sphereMover(el.from, el.to)};
				return {};
			}),
		[data, q],
	);
	// Label anchors in unit coordinates (routes are stored as ints).
	const labelEls = useMemo(
		() =>
			labelsOf(data.elements).map((l) => (l.el.kind === 'route' ? {...l, x: l.x / q, y: l.y / q} : l)),
		[data, q],
	);

	// Whether a stop has a scale bar is decided by the stop's own width (the camera's keyframe), not by the slowly
	// drifting view: a 35-degree stop crossed the old 26-34 degree fade during its push-in and showed a ghost "200 mi"
	// (Texas render 5b, 2:36) next to stops with none (2:33). mi 0 below = no bar on that stop.
	// One distance per stop, from the stop's own keyframe (the push-in drift used to flip it mid-hold: 100 mi -> 50 mi at
	// 2:58), kept from the stop before while it still fits: the bar then grows and shrinks with the zoom and stays up
	// through the move. Only a move to another distance hides it while the camera travels.
	const scaleMi = useMemo(() => {
		let prev = 0;
		return [...data.cams]
			.sort((a, b) => a.start - b.start)
			.map((k) => {
				if (k.w * 360 >= SCALE_MAX_SPAN) return {k, mi: (prev = 0)}; // no bar on this stop
				const per = miPerPx(k);
				let mi = NICE_MI[0];
				for (const v of NICE_MI) if (v / per <= 220 * S) mi = v;
				if (prev && prev / per >= 90 * S && prev / per <= 280 * S) mi = prev;
				prev = mi;
				return {k, mi};
			});
	}, [data]);

	// The overlays on top of the map (title box, locator inset, corner tags; Episode): labels are placed clear of those
	// up during an epoch (2026-12-10), not only hidden under them.
	const cornerCtx = React.useContext(CornerWindow);
	const cornerKey = JSON.stringify(cornerCtx);
	// A living map's panel is a corner overlay of the map itself: names keep clear of it the same way.
	const cornerWins = useMemo(
		() => [
			...cornerCtx,
			...data.elements.flatMap((el) => (el.kind === 'living' ? [{from: el.in, to: el.out, box: livingBox(el.side)}] : [])),
			// The rain map's legend too, as long as that layer is on (the first test hid half of "WYOMING" under it, 2026-12-22).
			...[...data.layers]
				.sort((a, b) => a.f - b.f)
				.flatMap((l, i, all) => (l.layer === 'rain' ? [{from: l.f, to: (all[i + 1]?.f ?? 1e9) + 18, box: rainBox(data.safeBottom)}] : [])),
			// And the scale bar: "IDAHO" and "Boise" stood in the middle of its numbers (Eastern Montana 9:55, 2026-12-22).
			...(H < W
				? scaleMi.flatMap(({k, mi}, i, all) => (mi && k.w * 360 > 0.1 ? [{from: k.start + k.frames * 0.5, to: all[i + 1]?.k.start ?? 1e9, box: scaleBox(mi / miPerPx(k))}] : []))
				: []),
		],
		[cornerKey, data, scaleMi],
	);
	// Label placement per "epoch" (camera arrivals and label appearances), kept stable between epochs.
	const ups = useMemo(() => pinUps(data.elements, (from, to) => [from, ...camera.arrivals.filter((a) => a > from && a < to)].map((f) => xfOf(camera.at(f)))), [data, camera]);
	const epochs = useMemo(() => {
		const arrivalOf = (f: number) => {
			for (const k of data.cams) if (f > k.start && f < k.start + k.frames) return k.start + k.frames;
			return f;
		};
		const frames = Array.from(new Set([0, ...camera.arrivals, ...labelEls.map((l) => l.el.in), ...data.elements.filter((el) => el.kind === 'card').map((el) => el.in)])).sort((a, b) => a - b);
		const labelReport = !!(getInputProps() as {labelReport?: boolean}).labelReport;
		let prev = new Map<string, Placement>();
		let prevHl = new Map<string, HlLayout>();
		let prevCam: View | null = null;
		const box: [number, number, number, number] = data.labelBox ?? [24, 24, W - 24, H - data.safeBottom + 40];
		const list = frames.map((f, j) => {
			const cam = camera.at(arrivalOf(f));
			// Everything that arrives while this view stands (names, lines, numbers, pins) is planned for from the start: a
			// name takes a spot that stays free, instead of hopping or vanishing when the rest comes (Salton Sea 0:21, 1:50 and
			// 15:33, 2026-12-22). A real camera move ends the view; the drift of a standing view does not.
			const moves = (k: {x: number; y: number; w: number}) => Math.abs(k.w / cam.w - 1) > 0.1 || Math.hypot(k.x - cam.x, k.y - cam.y) > 0.06 * cam.w;
			const nextMove = Math.min(Infinity, ...data.cams.filter((k) => k.start >= f && moves(k)).map((k) => k.start));
			const here = (el: {in: number; out: number}) => (el.in <= f || el.in < nextMove) && el.out > f + 4;
			const until = Math.max(frames[j + 1] ?? Infinity, nextMove);
			const blocked: Blocked[] = cornerWins.filter((c) => c.from - 8 < until && c.to + 8 > f).map((c) => ({box: c.box, t: [c.from - 8, c.to + 8]}));
			const when = (el: {in: number; out: number}): Span => [Math.max(el.in, f), el.out];
			const xf = xfOf(cam);
			// Numbers written on the map and pins' names are placed by hand: the other names keep off them.
			data.elements.forEach((el) => {
				if (el.in >= until || el.out <= f + 4) return;
				if (el.kind === 'callout') blocked.push({box: calloutBox(el, ...calloutXY(el, xf, box)), t: when(el)});
				else if (el.kind === 'card') {
					const c = cardFrame(el, xf, Math.min(el.in + CARD_IN + 4, el.out - 10), xfOf(camera.at(Math.min(el.in + CARD_IN + 3, data.frames))));
					blocked.push({box: c.box, t: when(el)}, {box: [c.pin[0] - 18 * S, c.pin[1] - 18 * S, c.pin[0] + 18 * S, c.pin[1] + 18 * S], t: when(el)});
				}
				else if (el.kind === 'place' && el.marker === 'pin') blocked.push({box: pinBox(el, ...toScreen(xf, el.x, el.y), ups.get(el)), t: when(el)});
			});
			const hl = new Map<string, HlLayout>();
			// Route lines on screen: labels keep off them (and region names move outside when one crosses them).
			const lines: LabelLine[] = [];
			const routePts = new Map<number, number[]>();
			data.elements.forEach((el, i) => {
				if (el.kind !== 'route' || !here(el)) return;
				const line = (decoded[i] as {line: Float64Array}).line;
				const pts: number[] = [];
				for (let j = 0; j < line.length; j += 2) {
					const [sx, sy] = toScreen(xf, line[j], line[j + 1]);
					pts.push(sx, sy);
				}
				routePts.set(i, pts);
				lines.push({id: `line${i}`, pts, t: when(el)});
			});
			// The thin line from a photograph on the map to its place.
			data.elements.forEach((el, i) => {
				if (el.kind !== 'card' || !here(el)) return;
				const c = cardFrame(el, xf, Math.min(el.in + CARD_IN + 4, el.out - 10), xfOf(camera.at(Math.min(el.in + CARD_IN + 3, data.frames))));
				lines.push({id: `leader${i}`, pts: [c.pin[0], c.pin[1], c.end[0], c.end[1]], t: when(el)});
			});
			// Region outlines too: a name or a line label should not sit across a shape's edge.
			data.elements.forEach((el, i) => {
				if (el.kind !== 'highlight' || !here(el)) return;
				for (const r of (decoded[i] as {rings: Ring[]}).rings) {
					const [x0, y0] = toScreen(xf, r.x0, r.y0);
					const [x1, y1] = toScreen(xf, r.x1, r.y1);
					if (x1 < 0 || x0 > W || y1 < 0 || y0 > H) continue;
					const pts: number[] = [];
					for (let j = 0; j < r.pts.length; j += 2) {
						const [sx, sy] = toScreen(xf, r.pts[j], r.pts[j + 1]);
						pts.push(sx, sy);
					}
					pts.push(pts[0], pts[1]);
					lines.push({id: `outline${i}`, pts, t: when(el)});
				}
			});
			// Measuring lines too.
			data.elements.forEach((el, i) => {
				if (el.kind !== 'measure' || !here(el)) return;
				lines.push({id: `measure${i}`, pts: [...toScreen(xf, el.from[0], el.from[1]), ...toScreen(xf, el.to[0], el.to[1])], t: when(el)});
			});
			// Arrows too (7:26: a label sat on its own arrow, and a country name under two of them).
			const arrowPts = new Map<number, number[]>();
			data.elements.forEach((el, i) => {
				if (el.kind !== 'arrow' || !here(el)) return;
				const pts = arcPts(el, xf);
				if (!pts) return;
				arrowPts.set(i, pts);
				lines.push({id: `arrowline${i}`, pts, t: when(el)});
			});
			// The camera has only drifted since the last placement: names stay where they are.
			const held = prevCam !== null && !moves(prevCam);
			prevCam = cam;
			// Area names placed so far, and the towns' markers: an area's name keeps off them.
			const named: Blocked[] = labelEls.filter((l) => l.el.kind === 'place' && l.r > 0 && here(l.el)).map((l) => {
				const [sx, sy] = toScreen(xf, l.x, l.y);
				return {box: [sx - l.r, sy - l.r, sx + l.r, sy + l.r], t: when(l.el)};
			});
			const crossed = (t: Span, cx: number, cy: number, w: number, h: number, pad = 8) => {
				const b: Box = [cx - w / 2 - pad, cy - h / 2 - pad, cx + w / 2 + pad, cy + h / 2 + pad];
				// Numbers, pins and overlays too: the side they stand on is taken (9:10: the lake's name chose the pin's side and was lost).
				return lines.some((ln) => !apart(ln.t, t) && lineHitsBox(ln.pts, b)) || [...blocked, ...named].some((o) => !apart(o.t, t) && overlaps(o.box, b));
			};
			// Which drawn areas hold a point (over all rings of an area: a hole does not count).
			const areasAt = (t: Span, x: number, y: number) => {
				const odd = new Map<string, boolean>();
				for (const ln of lines) if (ln.id.startsWith('outline') && !apart(ln.t, t) && lineHolds(ln.pts, x, y)) odd.set(ln.id, !odd.get(ln.id));
				return [...odd].filter(([, v]) => v).map(([k]) => k);
			};
			// A name inside an area its place is not in reads as that area's name (Salton Sea 11:29: NILAND in the middle of the lake).
			const strayOf = (t: Span, hx: number, hy: number) => {
				const home = areasAt(t, hx, hy);
				return (x: number, y: number) => areasAt(t, x, y).some((k) => !home.includes(k));
			};
			// The largest area last (a town's name has few places to go, a lake's can go round it), the others from north to
			// south, so names stacked on one side keep the order of their places.
			const sizeOf = (l: LabelEl) => (l.el.kind === 'highlight' && here(l.el) ? (l.el.bb[2] - l.el.bb[0]) * (l.el.bb[3] - l.el.bb[1]) : 0);
			const largest = Math.max(0, ...labelEls.map(sizeOf));
			const turn = (l: LabelEl) => (l.el.kind !== 'highlight' ? 2 : sizeOf(l) >= largest * 0.999 ? 1 : 0);
			const costs = new Map<string, number>(); // for the name report only
			const reqs: LabelReq[] = labelEls
				.filter((l) => here(l.el) && (l.el.kind !== 'context' || l.el.in <= f))
				.sort((a, b) => turn(a) - turn(b) || (turn(a) === 0 ? a.y - b.y : 0))
				.map((l) => {
					const t = when(l.el);
					if (l.el.kind === 'highlight') {
						const i = data.elements.indexOf(l.el);
						// A subject sharing the view with a comparison shape: both names outside, on opposite sides.
						const withCmp = !isComparison(l.el) && labelEls.some((o) => o.el.kind === 'highlight' && isComparison(o.el) && here(o.el));
						const rings = (decoded[i] as {rings: Ring[]}).rings;
						let lay = hlLayout(l, l.el, rings, xf, box, withCmp ? -1 : isComparison(l.el) ? 1 : 0);
						const at = (y: HlLayout) => toScreen(xf, y.cx, y.cy);
						// While the view stands, a name stays exactly where it is, on its own anchor point (the drift alone could move
						// the anchor to the next corner of the outline, or squeeze a name out of a lake it just fitted into: Salton
						// Sea 1:42 and 1:52, 2026-12-22). After a move an outside name keeps its side while that side is clear.
						// The same area drawn again in another colour is one name: one place, planned for the whole time (0:20: the
						// lake turned red and its name jumped, because the towns that came with the red had taken the spot).
						const twins = labelEls.filter((o) => o.el.kind === 'highlight' && o.el.name === (l.el as HighlightEl).name);
						const spans = twins.filter((o) => here(o.el)).map((o) => when(o.el));
						const all: Span = [Math.min(...spans.map((v) => v[0])), Math.max(...spans.map((v) => v[1]))];
						const done = twins.map((o) => hl.get(o.id)).find((y) => y);
						const before = prevHl.get(l.id) ?? twins.map((o) => prevHl.get(o.id)).find((y) => y);
						const stray = strayOf(all, ...toScreen(xf, l.x, l.y));
						// What is wrong with a spot, worst first: the name on a line, an edge, a number or another name; the name in an
						// area it does not belong to; its leader through a name or another leader; its leader across a line or an area.
						const own = new Set(twins.flatMap((o) => [o.id, `outline${data.elements.indexOf(o.el)}`]));
						const cost = (y: HlLayout) => {
							let c = crossed(all, ...at(y), y.w, y.h, y.mode === 'in' ? INSIDE_PAD : 8) ? 100 : 0;
							if (y.mode === 'in') return c;
							if (stray(...at(y))) c += 150;
							const lead = leaderPts(y, xf);
							for (const o of [...blocked, ...named]) if (!apart(o.t, all) && lineHitsBox(lead, o.box)) c += 30;
							for (const ln of lines) if (!apart(ln.t, all) && !own.has(ln.id) && linesCross(ln.pts, lead)) c += ln.id.startsWith('highlight') ? 30 : 10;
							return c;
						};
						if (done) {
							lay = done;
						} else if (held && before && !crossed(all, ...at(before), before.w, before.h, 0)) {
							lay = before;
						} else {
							const go = (sd: 1 | -1, level: number, rise: 1 | -1) => hlLayout(l, l.el as HighlightEl, rings, xf, box, sd, level, rise);
							const same = before && before.mode === 'out' && lay.mode === 'out' && !withCmp ? go(before.side, before.level ?? 0, before.rise ?? 1) : null;
							if (same && cost(same) === 0) lay = same;
							else {
								// Something is in the way: outside, on the best spot (the two sides, then lower, then along the shape).
								const one = lay.side;
								let best = cost(lay);
								for (const [level, rise] of [[0, 1], [0, -1], [-0.28, 1], [0.28, -1]] as const) {
									for (const sd of [one, -one] as (1 | -1)[]) {
										if (best === 0) break;
										const y = go(sd, level, rise);
										const c = cost(y);
										if (c < best) {
											best = c;
											lay = y;
										}
									}
								}
							}
						}
						hl.set(l.id, lay);
						if (labelReport) costs.set(l.id, done ? 0 : cost(lay));
						const [nx, ny] = at(lay);
						const [hw, hh] = [lay.w / 2 + 22, lay.h / 2 + 8]; // with crossed()'s own 8 px: the gap placeLabels keeps between two names
						named.push({box: [nx - hw, ny - hh, nx + hw, ny + hh], t: all});
						const [sx, sy] = toScreen(xf, lay.cx, lay.cy);
						if (lay.mode === 'out') {
							lines.push({id: l.id, pts: leaderPts(lay, xf), t});
						}
						return {id: l.id, x: sx, y: sy, w: lay.w, h: lay.h, r: 0, priority: 0, t, stray: lay.mode === 'out' ? stray : undefined};
					}
					const [sx, sy] = toScreen(xf, l.x, l.y);
					const w = textWidth(l.text, l.size, l.spacing, l.upper);
					const h = l.size;
					const k = data.elements.indexOf(l.el);
					const rp = l.el.kind === 'route' ? routePts.get(k) : l.el.kind === 'arrow' ? arrowPts.get(k) : undefined;
					if (rp && rp.length >= 4) return {id: l.id, x: sx, y: sy, w, h, r: 0, priority: l.priority, t, cands: besideLine(rp, sx, sy, w, h)};
					return {id: l.id, x: sx, y: sy, w, h, r: l.r, priority: l.priority, strict: l.el.kind === 'context', lead: l.lead, t, stray: strayOf(t, sx, sy)};
				});
			prev = placeLabels(reqs, box, prev, lines, blocked, held);
			prevHl = hl;
			const astray = new Set<string>(); // for the name report only
			if (labelReport) {
				for (const r of reqs) {
					const p = prev.get(r.id);
					if (!p?.visible || !r.stray) continue;
					const b = boxOf(r, p);
					if (r.stray((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) astray.add(r.id);
				}
			}
			// For the name report only: numbers written on the map that lie on something. Three of them reached a render of San Luis
			// Valley ("NO. 1" on the name San Luis, "DELAWARE" on the shape's edge, "HIGHEST" on the state line; 2026-12-23).
			const over = new Set<string>(); // a name, a marker or another number: an error
			const edge = new Set<string>(); // the outline of a marked area or a state line: a note
			if (labelReport) {
				const both = (a: {in: number; out: number}, b: {in: number; out: number}) => a.in < b.out - 6 && b.in < a.out - 6;
				const calls = data.elements.flatMap((el) => {
					if (el.kind !== 'callout' || el.in >= until || el.out <= f + 10) return []; // a number that leaves as the camera sets off is not judged in the next view
					const [x0, y0, x1, y1] = calloutBox(el, ...calloutXY(el, xf, box));
					// Both ends of the small line: a border that touches the two of them runs through the words like a strike-through; one that
					// only crosses it (a state line from north to south) does not hurt.
					const lw = el.label ? textWidth(el.label, CALLOUT_LABEL * S, 2.4 * S, true) : 0;
					const [mid, top, low] = [(x0 + x1) / 2, y1 - 8 - CALLOUT_LABEL * 1.5 * S, y1 - 8];
					return [{el, b: [x0 + 10, y0 + 8, x1 - 10, y1 - 8] as Box, ends: [[mid - lw / 2, top, mid - lw / 6, low], [mid + lw / 6, top, mid + lw / 2, low]] as Box[]}];
				});
				const onScreen = (pts: ArrayLike<number>) => Array.from(pts, (v, k) => v * xf.k + (k % 2 ? xf.oy : xf.ox));
				const lodHere = lods[lodIndex(lods, cam)];
				const pins = data.elements.filter((q): q is PlaceEl => q.kind === 'place' && q.marker === 'pin' && q.in < until && q.out > f + 10);
				pins.forEach((q, k) => {
					for (const o of pins.slice(k + 1)) if (both(q, o) && pinsClash(q, ups.get(q) ?? 1, o, ups.get(o) ?? 1, xf)) over.add(`"${q.label}" on the name ${o.label}`);
				});
				calls.forEach(({el, b, ends}, k) => {
					const who = `"${el.value}"`;
					for (const q of calls.slice(k + 1)) if (both(el, q.el) && overlaps(b, q.b)) over.add(`${who} on "${q.el.value}"`);
					for (const r of reqs) {
						const p = prev.get(r.id);
						const l = labelEls.find((n) => n.id === r.id);
						if (p?.visible && l && both(el, l.el) && overlaps(b, boxOf(r, p))) over.add(`${who} on the name ${l.text}`);
					}
					for (const q of data.elements) {
						if (q.kind !== 'place' || q.marker === 'label' || !both(el, q)) continue;
						const [px, py] = toScreen(xf, q.x, q.y);
						if (px > b[0] && px < b[2] && py > b[1] && py < b[3]) over.add(`${who} on the marker of ${q.label}`);
					}
					data.elements.forEach((q, i) => {
						if (q.kind !== 'highlight' || !both(el, q)) return;
						if ((decoded[i] as {rings: Ring[]}).rings.some((r) => lineHitsBox(onScreen(r.pts), b))) edge.add(`${who} on the edge of ${q.name || q.id}`);
					});
					if (el.label && cam.w * 360 < STATE_LINES_MAX && lodHere.statesR.some((r) => ends.every((e) => lineHitsBox(onScreen(r.pts), e)))) edge.add(`${who}: a state line runs through its small line`);
				});
			}
			return {f, placements: prev, hl, astray, costs, over: [...over], edge: [...edge]};
		});
		// Hysteresis for the quiet context names (states, countries, cities): a name shows for at least 1.5 s or not at
		// all, and once gone it stays away for at least 1.25 s (of two showings closer than that, the longer stays). A
		// name that lost its spot to an arriving label and got it back a moment later blinked in and out (Texas render
		// 5b, 15:47-15:49: TEXAS).
		const at = (k: number) => (k < list.length ? list[k].f : Infinity);
		for (const l of labelEls) {
			if (l.el.kind !== 'context') continue;
			let runs: [number, number][] = [];
			for (let k = 0; k < list.length; k++) {
				if (!list[k].placements.get(l.id)?.visible) continue;
				let j = k;
				while (j + 1 < list.length && list[j + 1].placements.get(l.id)?.visible) j++;
				runs.push([k, j]);
				k = j;
			}
			const len = ([k, j]: [number, number]) => Math.min(at(j + 1), l.el.out) - Math.max(at(k), l.el.in);
			const keep = runs.filter((r) => len(r) >= 36);
			for (let changed = true; changed; ) {
				changed = false;
				for (let k = 0; k + 1 < keep.length; k++) {
					if (at(keep[k + 1][0]) - at(keep[k][1] + 1) >= 30) continue;
					keep.splice(len(keep[k]) >= len(keep[k + 1]) ? k + 1 : k, 1);
					changed = true;
					break;
				}
			}
			runs = runs.filter((r) => !keep.includes(r));
			for (const r of runs) {
				for (let m = r[0]; m <= r[1]; m++) list[m].placements.set(l.id, {...list[m].placements.get(l.id)!, visible: false});
			}
		}
		// Any other name that would hop to a new spot only to leave it within 1.25 s leaves from the old one (Michigan's one-map opening,
		// 0:03 and 0:35: UPPER PENINSULA flew to the other side for a quarter of a second as the camera set off; 2026-12-26).
		for (const l of labelEls) {
			if (l.el.kind === 'context') continue;
			for (let k = 1; k < list.length; k++) {
				const [a, b] = [list[k - 1].placements.get(l.id), list[k].placements.get(l.id)];
				if (!a?.visible || !b?.visible) continue;
				const [la, lb] = [list[k - 1].hl.get(l.id), list[k].hl.get(l.id)];
				let hop = Math.hypot(a.dx - b.dx, a.dy - b.dy) > 6 || a.anchor !== b.anchor;
				if (la && lb) {
					const x = xfOf(camera.at(arrivalOf(list[k].f)));
					const [p, q] = [toScreen(x, la.cx, la.cy), toScreen(x, lb.cx, lb.cy)];
					hop = hop || la.mode !== lb.mode || la.side !== lb.side || Math.hypot(p[0] - q[0], p[1] - q[1]) > 6;
				}
				let j = k;
				while (j + 1 < list.length && list[j + 1].placements.get(l.id)?.visible) j++;
				if (!hop || Math.min(at(j + 1), l.el.out) - list[k].f >= 30) continue;
				for (let m = k; m <= j; m++) {
					list[m].placements.set(l.id, {...a, visible: false});
					if (la) list[m].hl.set(l.id, la);
				}
			}
		}
		if (labelReport) {
			// remotion/labels.mjs: where every name stands at every placement (names that hop, vanish or never show).
			const report = list.map((e) => {
				const c = camera.at(arrivalOf(e.f));
				const x = xfOf(c);
				const names = labelEls
					.filter((l) => l.el.in <= e.f && l.el.out > e.f + 4)
					.map((l) => {
						const [ax, ay] = toScreen(x, l.x, l.y);
						const h = e.hl.get(l.id);
						const [cx, cy] = h ? toScreen(x, h.cx, h.cy) : [ax, ay];
						const at = e.placements.get(l.id);
						return [l.id, l.text, l.el.kind, at?.visible ? 1 : 0, Math.round(cx - ax + (at?.dx ?? 0)), Math.round(cy - ay + (at?.dy ?? 0)), h ? h.mode : '', e.astray.has(l.id) ? 1 : 0, e.costs.get(l.id) ?? 0];
					});
				return {f: e.f, cam: [c.x, c.y, c.w], names, over: e.over, edge: e.edge};
			});
			console.log(`LABELS ${JSON.stringify({file, report})}`);
		}
		return list;
	}, [camera, labelEls, data, decoded, cornerKey]); // cornerKey: the overlays' boxes (a new array every frame)

	const cam: View = camera.at(frame);
	const xf = xfOf(cam);
	const offsets = wrapOffsets(cam);
	const span = cam.w * 360;

	const wideStates = clamp01((span - 30) / 40); // 0 at a region, 1 at a whole country
	// Level of detail: the finest one that covers the view at this zoom.
	const lod = lods[lodIndex(lods, cam)];

	// Night lights and the rain map fade in and out.
	const level = (name: 'night' | 'rain') => {
		let v = 0;
		for (const ch of [...data.layers].sort((a, b) => a.f - b.f)) {
			if (frame < ch.f) break;
			v += ((ch.layer === name ? 1 : 0) - v) * clamp01((frame - ch.f) / 18);
		}
		return v;
	};
	const night = level('night');
	const rain = level('rain');

	// Globe intro hides the flat map until it hands over.
	const globe = data.globe;
	const globeFade = globe ? 1 - clamp01((frame - (globe.frames - 10)) / 10) : 0;
	const flatHidden = globe !== null && globeFade >= 0.999;

	const epochIdx = (() => {
		let k = 0;
		for (let i = 0; i < epochs.length; i++) if (epochs[i].f <= frame) k = i;
		return k;
	})();
	const hlAt = (k: number, id: string): HlLayout | undefined => {
		for (let j = k; j >= 0; j--) {
			const lay = epochs[j]?.hl.get(id);
			if (lay) return lay;
		}
		return undefined;
	};
	// Where a label is drawn now. When the camera arrives and a label takes another spot, the old spot fades out
	// and then the new one fades in (8 frames together): before, the label jumped across in one frame ("the labels slide").
	// One after the other, not both at once: two spots close together showed the name twice, one over the other (2026-12-26).
	const placementsOf = (id: string, isHl: boolean): {p: Placement; lay?: HlLayout; a: number}[] => {
		const e = epochs[epochIdx];
		const cur = e?.placements.get(id);
		const prev = epochIdx > 0 ? epochs[epochIdx - 1].placements.get(id) : undefined;
		const now = cur?.visible ? 1 : 0;
		const before = prev?.visible ? 1 : now;
		const blend = clamp01((frame - (e?.f ?? 0)) / 8);
		const curLay = isHl ? hlAt(epochIdx, id) : undefined;
		const prevLay = isHl && epochIdx > 0 ? hlAt(epochIdx - 1, id) : undefined;
		if (cur && prev && cur.visible && prev.visible && blend < 1) {
			let moved = Math.hypot(cur.dx - prev.dx, cur.dy - prev.dy) > 6 || cur.anchor !== prev.anchor;
			if (isHl && curLay && prevLay) {
				const [ax, ay] = toScreen(xf, curLay.cx, curLay.cy);
				const [bx, by] = toScreen(xf, prevLay.cx, prevLay.cy);
				moved = moved || curLay.mode !== prevLay.mode || curLay.side !== prevLay.side || Math.hypot(ax - bx, ay - by) > 6;
			}
			if (moved) return [{p: prev, lay: prevLay, a: clamp01(1 - 2 * blend)}, {p: cur, lay: curLay, a: clamp01(2 * blend - 1)}];
		}
		const leaving = !now && !!prev?.visible; // it fades where it stood
		const p = leaving ? prev : cur ?? prev;
		return p ? [{p, lay: leaving ? prevLay ?? curLay : curLay ?? prevLay, a: before + (now - before) * blend}] : [];
	};
	// Is a name up now? A town of the background whose name found no room shows no ring either (West Virginia 12:34: an empty ring).
	const nameUp = (id: string): number => {
		const now = epochs[epochIdx]?.placements.get(id)?.visible ? 1 : 0;
		const before = epochIdx > 0 ? (epochs[epochIdx - 1].placements.get(id)?.visible ? 1 : 0) : now;
		return before + (now - before) * clamp01((frame - (epochs[epochIdx]?.f ?? 0)) / 8);
	};
	const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
	const stopMi = (scaleMi.filter((m) => m.k.start <= frame).pop() ?? scaleMi[0])?.mi ?? 0;
	const still = scaleMi.reduce(
		(a, {k, mi}, j) =>
			k.frames <= 0 || (j > 0 && scaleMi[j - 1].mi === mi)
				? a
				: a * (1 - smooth(k.start - 6, k.start, frame) * (1 - smooth(k.start + k.frames, k.start + k.frames + 10, frame))),
		1,
	);
	const chapterWin = React.useContext(ChapterWindow);
	const chapterOn = chapterWin ? smooth(chapterWin.from - 8, chapterWin.from, frame) * (1 - smooth(chapterWin.to, chapterWin.to + 8, frame)) : 0;
	// The chapter opener (ChapterTag): only what really sits under its words hides while it shows (chapterBox). A whole
	// corner used to empty out (3:02: a name above the band vanished for 4 s and came back; 13:10 in render 5b: TEXAS
	// under the band's empty, faded right half), and a marker could stay without its name (5:23).
	const BAND: [number, number, number, number] = chapterWin?.box ?? [0, 0, 0, 0];
	// The top-right corner's overlays (locator inset, question card, year / THEN-NOW tags; components/CornerTag): what
	// sits under one steps aside the same way while it shows. Returns how far a box is hidden (0-1).
	const corner = cornerWins;
	// A photo born from this map (the next shot) sits on it as a small card first: the labels it covers fade out
	// instead of being cut by its edge (BornFromMap; the card's geometry from components/bornCard).
	const bornNext = React.useContext(BornNext);
	const bornLay = useMemo(() => (bornNext ? bornLayout(bornNext.born, data, camera, bornNext.fill) : null), [bornNext, data, camera]);
	const card = bornNext && bornLay && frame >= bornNext.from - 1 ? bornFrame(bornNext.born, bornLay, camera, Math.max(0, frame - bornNext.from), bornNext.tin) : null;
	// Photographs lying on the map (PrintOnMap): names under one step aside while it is there.
	const prints = data.elements.filter((el): el is CardEl => el.kind === 'card');
	const homeOf = (el: CardEl) => xfOf(camera.at(Math.min(el.in + CARD_IN + 3, data.frames)));
	const inBand = (x0: number, y0: number, x1: number, y1: number) => {
		let hide = chapterOn > 0 && x0 < BAND[2] && x1 > BAND[0] && y0 < BAND[3] && y1 > BAND[1] ? chapterOn : 0;
		for (const c of corner) {
			const on = smooth(c.from - 8, c.from, frame) * (1 - smooth(c.to, c.to + 8, frame));
			if (on > hide && x0 < c.box[2] && x1 > c.box[0] && y0 < c.box[3] && y1 > c.box[1]) hide = on;
		}
		if (card) {
			const [c0, c1, c2, c3] = card.card;
			const on = clamp01((frame - bornNext!.from + 2) / 6);
			if (on > hide && x0 < c2 + 10 && x1 > c0 - 10 && y0 < c3 + 10 && y1 > c1 - 10) hide = on;
		}
		for (const el of prints) {
			if (frame < el.in || frame >= el.out) continue;
			const c = cardFrame(el, xf, frame, homeOf(el));
			if (c.g > hide && x0 < c.box[2] + 8 && x1 > c.box[0] - 8 && y0 < c.box[3] + 8 && y1 > c.box[1] - 8) hide = c.g;
		}
		return hide;
	};
	const underBand = (l: LabelEl, p: Placement, lay?: HlLayout) => {
		if (lay) {
			const [cx, cy] = toScreen(xf, lay.cx, lay.cy);
			const mx = cx + p.dx;
			const my = cy + p.dy - lay.h * 0.35;
			return inBand(mx - lay.w / 2, my - lay.h / 2, mx + lay.w / 2, my + lay.h / 2);
		}
		const [sx, sy] = toScreen(xf, l.x, l.y);
		const w = textWidth(l.text, l.size, l.spacing, l.upper);
		const x0 = p.anchor === 'start' ? sx + p.dx : p.anchor === 'end' ? sx + p.dx - w : sx + p.dx - w / 2;
		const yb = sy + p.dy;
		return inBand(x0, yb - l.size * 0.9, x0 + w, yb + l.size * 0.25);
	};
	const markerUnderBand = (el: PlaceEl) => {
		const [x, y] = toScreen(xf, el.x, el.y);
		const r = (RING_R + 4) * S;
		return inBand(x - r, y - r, x + r, y + r);
	};

	// Chained before/after wipes (one ends as the next begins, e.g. 2021 -> 2022, then 2022 -> 2023) cut straight from one
	// to the next: fading them would let the present-day imagery underneath show through for a few frames.
	const chainedAt = (f: number, self: number, edge: 'in' | 'out') =>
		data.elements.some((o, j) => j !== self && o.kind === 'compare' && Math.abs((edge === 'in' ? o.out : o.in) - f) <= 2);
	// A pin's name that the frame's edge would cut fades away with its pin (Salton Sea 1:59, 2026-12-22: "BOMBAY BEACH"
	// stood half out of the frame after the camera had moved on to the rivers).
	const offFrame = (x0: number, y0: number, x1: number, y1: number) => clamp01((Math.max(-x0, -y0, x1 - W, y1 - H) + 16) / 24);
	const visible = data.elements.map((el, i) => {
		if (el.kind !== 'compare') return life(el, frame, data.frames);
		const fromChain = el.in > 0 && chainedAt(el.in, i, 'in');
		const toChain = el.out < data.frames && chainedAt(el.out, i, 'out');
		const fadeIn = fromChain ? (frame >= el.in ? 1 : 0) : el.in <= 0 ? 1 : clamp01((frame - el.in) / FADE);
		const fadeOut = toChain ? (frame < el.out ? 1 : 0) : el.out >= data.frames ? 1 : clamp01((el.out - frame) / FADE);
		return fadeIn * fadeOut;
	});
	// An arrow pointing at a marked place ends at the marker's edge: its head used to hide under the badge (4:36).
	const arrowGap = (a: ArrowEl) => {
		const [bx, by] = toScreen(xf, a.to[0], a.to[1]);
		let g = 0;
		data.elements.forEach((o, j) => {
			if (o.kind !== 'place' || o.marker === 'sea' || o.marker === 'label' || visible[j] <= 0) return;
			const [x, y] = toScreen(xf, o.x, o.y);
			const r = (o.icon && ICONS[o.icon] ? 27 : RING_R + 2) * S + 7 * S;
			const dist = Math.hypot(x - bx, y - by);
			if (dist < r) g = Math.max(g, r - dist);
		});
		return g;
	};
	const highlights = data.elements
		.map((el, i) => ({el, i}))
		.filter((x): x is {el: HighlightEl; i: number} => x.el.kind === 'highlight' && visible[x.i] > 0);
	// Spotlight: the land around a subject region dims, so the region reads without a heavy fill (2026-12-07 look).
	// A comparison shape (white dashes) dims its surroundings too: alone on light relief its dashes vanished (Mojave
	// render 4, 1:20 / 2:48 / 7:20 / 8:06 / 11:40 / 16:50: "the marked area does not show on the light map").
	// On the rain map the colours outside the region carry the message and must match the legend: hardly any dimming there.
	// Over a living map of lights (New Jersey) a region is only its outline: dimming or hatching would change the colours that carry the message.
	const lights = Math.max(0, ...data.elements.map((el, i) => (el.kind === 'living' && el.look === 'lights' ? visible[i] : 0)));
	const dimLevel = Math.max(0, ...highlights.map((h) => visible[h.i] * (h.el.dim ? 1 : isSubject(h.el) || isComparison(h.el) ? SPOT : 0))) * (1 - 0.8 * rain) * (1 - 0.75 * night) * (1 - lights); // at night the lights are the picture: hardly dimmed

	// A smaller region that comes later inside one already shown (a county in its state) is lit alone: the larger one keeps its outline and dims with
	// the rest (bright look; West Virginia's opening, 26 December 2026: the county was only a thin line on the light hills).
	const litInside = (big: HighlightEl) =>
		data.light !== 'bright' || !isSubject(big)
			? 0
			: Math.max(0, ...highlights.map(({el, i}) => (isSubject(el) && el.in > big.in + data.fps && isInside(el.bb, big.bb) ? visible[i] : 0)));

	// Layer first (the fixed drawing order below), then wider images under narrower ones. The old comparator returned
	// -1 for ANY two different layers, which is not a consistent order: the sort then put the WorldCover composite
	// (wide, ~60 m detail) on top of the NAIP photographs (1 m) of the same view, and close-ups showed blocks
	// (New Mexico 5:07 Abiquiú, Texas 10:52 Downtown Amarillo; found 2026-12-11).
	const rasters = useMemo(
		() =>
			[...data.rasters].sort((a, b) =>
				a.layer === b.layer ? b.x1 - b.x0 - (a.x1 - a.x0) : (LAYER_ORDER[a.layer] ?? 0) - (LAYER_ORDER[b.layer] ?? 0),
			),
		[data],
	);

	if (flatHidden && globe) {
		return <Globe spec={globe} style={style} frame={frame} endW={camera.at(globe.frames).w} fade={1} />;
	}

	// Sentinel-2 belongs to close views: fade it out as the camera pulls back (span 2.6-4.5 degrees), or its
	// patches show as pale rectangles over Blue Marble. A dated MODIS image is the picture of a wide view (it is
	// only fetched for views wider than 2 degrees), so where one covers the frame the patches of the close views
	// around it (another day, another tone) go sooner, at 2.0-2.6 degrees: at 3.1 degrees Lake Powell showed
	// a sharp rectangle around Glen Canyon Dam. Blended by the share of the frame MODIS covers, so nothing jumps
	// when its edge comes into view during a move.
	const s2Imgs = rasters.filter((r) => r.layer === 's2');
	const s2FadeOf = (c: View) => {
		const x = xfOf(c);
		const sp = c.w * 360;
		const modisCover = Math.max(
			0,
			...rasters
				.filter((r) => r.layer === 'modis')
				.map((r) => {
					const [x0, y0] = toScreen(x, r.x0, r.y0);
					const [x1, y1] = toScreen(x, r.x1, r.y1);
					return (Math.max(0, Math.min(x1, W) - Math.max(x0, 0)) * Math.max(0, Math.min(y1, H) - Math.max(y0, 0))) / (W * H);
				}),
		);
		const s2FadeWide = clamp01((5.0 - sp) / (5.0 - 3.6)); // pipeline S2_MAX_SPAN 3.5
		const s2Span = s2FadeWide + (clamp01((2.6 - sp) / (2.6 - 2.0)) - s2FadeWide) * modisCover;
		// ...and it only shows once it fills the frame (Kashmir Short: a 0.09-degree image sat on the 2.2-degree view).
		return s2Span * smooth(0.8, 1, s2FrameCover(s2Imgs, x, c.w));
	};
	// A fast zoom crosses those thresholds within a frame or two: the sharp image then popped in at once, brighter
	// than the one under it (8:40). It now fades in over the last 10 frames; going away stays immediate (no edges).
	const pastCams = Array.from({length: 10}, (_, k) => (k === 0 ? cam : camera.at(Math.max(0, frame - k))));
	const s2Now = s2FadeOf(cam);
	const s2Fade = s2Imgs.length ? Math.min(s2Now, pastCams.reduce((a, c, k) => a + (k === 0 ? s2Now : s2FadeOf(c)), 0) / 10) : 0;
	const s2Op = (r: Raster) => {
		const now = s2ImageOpacity(r, cam.w);
		return now <= 0 ? 0 : Math.min(now, pastCams.reduce((a, c) => a + s2ImageOpacity(r, c.w), 0) / 10);
	};

	const hasHypso = rasters.some((r) => r.layer === 'hypso');
	const [hypsoFull, hypsoMax] = data.light === 'bright' ? [400, 500] : [HYPSO_FULL, HYPSO_MAX]; // maps.terrain_spans()
	const hypsoFade = hasHypso ? clamp01((hypsoMax - span) / (hypsoMax - hypsoFull)) : 0;
	// The terrain picture has no water: the big rivers are drawn over it on regional views (Natural Earth lines are too
	// coarse for close-ups, where the valleys show the rivers anyway).
	const riverOn = hypsoFade * clamp01((span - 1.2) / 1.0);

	// Lines and names hand over one after the other to a map with another view (MapNeighbours above).
	const overlay = overlayFade
		? (overlayFade.tin > 0 ? clamp01((frame - overlayFade.tin / 2) / (overlayFade.tin / 2)) : 1) *
			(overlayFade.tout > 0 ? 1 - clamp01((frame - (overlayFade.dur - overlayFade.tout)) / (overlayFade.tout / 2)) : 1)
		: 1;
	// In a `drawn` change the outline stays, but a name can stand a few pixels beside its twin (West Virginia 0:30: "WEST VIRGINIA" twice).
	const names = overlayFade
		? (overlayFade.nameIn > 0 ? clamp01((frame - overlayFade.nameIn / 2) / (overlayFade.nameIn / 2)) : 1) *
			(overlayFade.nameOut > 0 ? 1 - clamp01((frame - (overlayFade.dur - overlayFade.nameOut)) / (overlayFade.nameOut / 2)) : 1)
		: 1;
	return (
		<AbsoluteFill style={{backgroundColor: style.ocean, overflow: 'hidden'}}>
			{style.vector ? (
				<svg width={W} height={H} style={{position: 'absolute'}}>
					<path d={pathOf(lod.landR, xf, offsets, true)} fill={style.land} />
				</svg>
			) : null}
			{(['day', 'modis', 's2', 'hypso', 'rain', 'relief', 'night'] as const).map((layer) => {
				// One opacity per layer (not per image): overlapping images must not add up while fading.
				// modis = one dated MODIS day over Blue Marble on wide views (a present-day coast instead of 2004's).
				// s2 = Sentinel-2 10 m imagery over the Blue Marble 'day' layer on close views (s2Fade above).
				const layerOpacity =
					layer === 'night' ? night : layer === 'rain' ? rain : layer === 's2' ? s2Fade : layer === 'hypso' ? hypsoFade : layer === 'day' || layer === 'modis' ? 1 : data.reliefOpacity ?? style.reliefOpacity;
				const ofLayer = rasters.filter((r) => r.layer === layer);
				const imgs = layer === 's2' || layer === 'modis' ? ofLayer : paintedOf(ofLayer, xf);
				if (!imgs.length) return null;
				return (
					<AbsoluteFill key={layer} style={{opacity: layerOpacity, mixBlendMode: layer === 'relief' ? 'soft-light' : 'normal'}}>
						{imgs.map((r, i) => {
							const onScreen = onScreenOf(r, xf);
							return (
								<Img
									key={`${r.src}-${i}`}
									src={staticFile(`media/${r.src}`)}
									style={{
										...placeStyle(r, xf),
										opacity: !onScreen ? 0 : layer === 's2' ? s2Op(r) : 1,
										filter: rasterFilterOf(layer === 'relief' || layer === 'hypso' || layer === 'rain' || style.rasterFilter === 'none' ? '' : style.rasterFilter, (layer === 'day' || layer === 'modis') && s2Fade < 1 ? stretchBlur(r, xf, cam.w, layer) : 0),
									}}
								/>
							);
						})}
					</AbsoluteFill>
				);
			})}
			{riverOn > 0 && lod.riversR.length ? (
				<svg width={W} height={H} style={{position: 'absolute', opacity: riverOn}}>
					<path d={pathOf(lod.riversR, xf, offsets, false)} fill="none" stroke="rgba(10,30,50,0.45)" strokeWidth={4.2 * S} strokeLinejoin="round" strokeLinecap="round" />
					<path d={pathOf(lod.riversR, xf, offsets, false)} fill="none" stroke="#6fb8f0" strokeWidth={2.2 * S} strokeLinejoin="round" strokeLinecap="round" />
				</svg>
			) : null}
			{data.detail ? <DetailOnMap d={data.detail} q={data.q} xf={xf} span={span} offsets={offsets} frame={frame} place={placeStyle} bottom={data.safeBottom + 34} quiet={0} /> : null}
			{data.elements.map((el, i) =>
				el.kind === 'compare' && visible[i] > 0 ? (
					<Compare key={`cmp${i}`} el={el} xf={xf} frame={frame} fade={visible[i]} filter={style.rasterFilter === 'none' ? undefined : style.rasterFilter} />
				) : null,
			)}
			<svg width={W} height={H} style={{position: 'absolute', opacity: overlay}}>
				{style.vector ? (
					<>
						<path d={pathOf(lod.lakesR, xf, offsets, true)} fill={style.lake} />
						<path d={pathOf(lod.riversR, xf, offsets, false)} fill="none" stroke={style.river} strokeWidth={style.riverWidth} strokeLinejoin="round" />
					</>
				) : null}
				{data.elements.map((el, i) =>
					el.kind === 'choropleth' && visible[i] > 0 ? (
						<Choropleth key={i} el={el} items={(decoded[i] as {items: {t: number | null; rings: Ring[]}[]}).items} xf={xf} offsets={offsets} style={style} frame={frame} fade={visible[i]} />
					) : null,
				)}
				{data.elements.map((el, i) =>
					el.kind === 'living' && visible[i] > 0 ? (
						<LivingAreas key={i} el={el} items={(decoded[i] as {items: {v: number[]; rings: Ring[]}[]}).items} xf={xf} offsets={offsets} frame={frame} fade={visible[i]} s={S} />
					) : null,
				)}
			</svg>
			{dimLevel > 0 ? (
				<DimAround
					holes={highlights.filter((h) => h.el.dim || h.el.tint).map((h) => ({d: pathOf((decoded[h.i] as {rings: Ring[]}).rings, xf, offsets, true), keep: 0.8 * litInside(h.el)}))}
					fill={style.dim}
					opacity={dimLevel * overlay}
				/>
			) : null}
			<svg width={W} height={H} style={{position: 'absolute', opacity: overlay}}>
				{highlights.map(({el, i}) => {
					// A region that fills the whole frame (close-ups) gets a lighter wash so the imagery shows.
					const big = clamp01(((el.bb[2] - el.bb[0]) * xf.k) / W / 0.8 - 0.9 / 0.8);
					const dec = decoded[i] as {rings: Ring[]; inner: Ring[]};
					const d = pathOf(dec.rings, xf, offsets, true);
					if (!d) return null;
					if (!el.tint) {
						return (
							<path
								key={`hf${i}`}
								d={d}
								fill={style.tints.accent}
								fillOpacity={style.highlightFill * (1 - 0.75 * big) * visible[i] * (0.8 + 0.2 * Math.sin((frame - el.in) / 9))}
							/>
						);
					}
					const color = isComparison(el) ? '#ffffff' : style.tints[el.tint];
					const age = frame - el.in;
					const fill = smooth(8, 26, age) * visible[i] * (1 - 0.6 * big) * (1 - 0.7 * rain) * (1 - lights);
					const inner = dec.inner.length ? pathOf(dec.inner, xf, offsets, false) : '';
					const step = 13 * S;
					return (
						<g key={`hf${i}`}>
							<defs>
								<clipPath id={`${uid}clip${i}`}>
									<path d={d} />
								</clipPath>
								<pattern
									id={`${uid}hatch${i}`}
									patternUnits="userSpaceOnUse"
									width={step}
									height={step}
									patternTransform={`translate(${(xf.ox % step).toFixed(2)} ${(xf.oy % step).toFixed(2)}) rotate(45)`}
								>
									<line x1={0} y1={0} x2={0} y2={step} stroke={color} strokeWidth={2.1 * S} />
								</pattern>
							</defs>
							{isComparison(el) ? (
								<path d={d} fill="#ffffff" fillOpacity={0.1 * fill * (1 - night)} />
							) : (
								<>
									<path d={d} fill={color} fillOpacity={0.06 * fill} />
									<path d={d} fill={`url(#${uid}hatch${i})`} opacity={0.5 * fill} />
								</>
							)}
							<g clipPath={`url(#${uid}clip${i})`}>
								{/* Inner glow along the edge (the outer half of the strokes is clipped away). */}
								<path d={d} fill="none" stroke={color} strokeOpacity={0.16 * fill * (isComparison(el) ? 1 - night : 1)} strokeWidth={26 * S} strokeLinejoin="round" />
								<path d={d} fill="none" stroke={color} strokeOpacity={0.26 * fill * (isComparison(el) ? 1 - night : 1)} strokeWidth={10 * S} strokeLinejoin="round" />
								{inner ? <path d={inner} fill="none" stroke="#ffffff" strokeOpacity={0.5 * fill} strokeWidth={1.3 * S} strokeLinejoin="round" /> : null}
							</g>
						</g>
					);
				})}
				{style.vector ? <path d={pathOf(lod.coastR, xf, offsets, false)} fill="none" stroke={style.coast} strokeWidth={style.coastWidth} strokeLinejoin="round" /> : null}
				<path
					d={pathOf(lod.bordersR, xf, offsets, false)}
					fill="none"
					stroke={style.border}
					strokeOpacity={1 - 0.45 * clamp01((span - 20) / 80)}
					strokeWidth={style.borderWidth}
					strokeLinejoin="round"
				/>
				{/* State lines: a dark halo under a bright dashed line, so they read on any imagery (2026-12-07: the user saw
				    the state names but not their borders; the old 42 % thin white dash vanished on satellite land). */}
				{lod.statesR.length && span < STATE_LINES_MAX ? (
					// State lines up to a whole country (US or Texas scale, with the state names: maps.STATE_SPAN_WIDE),
					// thinner and quieter the wider the view so they do not net the map over.
					<g opacity={clamp01((STATE_LINES_MAX - span) / 8)}>
						<path d={pathOf(lod.statesR, xf, offsets, false)} fill="none" stroke="#000000" strokeOpacity={0.5 - 0.15 * wideStates} strokeWidth={(4.5 - 1.5 * wideStates) * S} strokeLinejoin="round" />
						<path
							d={pathOf(lod.statesR, xf, offsets, false)}
							fill="none"
							stroke="#ffffff"
							strokeOpacity={0.88 - 0.28 * wideStates}
							strokeWidth={(2.2 - 0.8 * wideStates) * S}
							strokeDasharray={`${(12 - 4 * wideStates) * S} ${(6 - 2 * wideStates) * S}`}
							strokeLinejoin="round"
						/>
					</g>
				) : null}
				{highlights.map(({el, i}) =>
					isComparison(el) ? (
						// A dark halo under the white dashes, so the edge reads on bright desert relief as well as on dark land.
						<g key={`ho${i}`} opacity={smooth(0, 14, frame - el.in) * visible[i]}>
							<path d={pathOf((decoded[i] as {rings: Ring[]}).rings, xf, offsets, true)} fill="none" stroke="#000000" strokeOpacity={0.5} strokeWidth={6.5 * S} strokeLinejoin="round" />
							<path
								d={pathOf((decoded[i] as {rings: Ring[]}).rings, xf, offsets, true)}
								fill="none"
								stroke="#ffffff"
								strokeWidth={3 * S}
								strokeDasharray={`${14 * S} ${9 * S}`}
								strokeLinejoin="round"
							/>
						</g>
					) : (
						<Outline
							key={`ho${i}`}
							rings={(decoded[i] as {rings: Ring[]}).rings}
							xf={xf}
							offsets={offsets}
							color={el.tint ? style.tints[el.tint] : style.tints.accent}
							age={frame - el.in}
							fade={visible[i]}
							halo={el.tint ? style.labelHalo : undefined}
						/>
					),
				)}
				{data.elements.map((el, i) =>
					el.kind === 'streets' && visible[i] > 0 ? (
						<StreetNet key={i} el={el} net={(decoded[i] as {net: Net}).net} xf={xf} style={style} frame={frame} fade={visible[i]} />
					) : null,
				)}
				{data.elements.map((el, i) =>
					el.kind === 'truesize' && visible[i] > 0 ? (
						<TrueSize key={i} el={el} mover={(decoded[i] as {mover: ReturnType<typeof sphereMover>}).mover} xf={xf} style={style} frame={frame} fade={visible[i]} />
					) : null,
				)}
				{data.elements.map((el, i) =>
					el.kind === 'route' && visible[i] > 0 ? (
						<Route key={i} el={el} line={(decoded[i] as {line: Float64Array; cum: Float64Array})} xf={xf} style={style} frame={frame} fade={visible[i]} />
					) : null,
				)}
				{data.elements.map((el, i) =>
					el.kind === 'arrow' && visible[i] > 0 ? <Arrow key={i} el={el} xf={xf} style={style} frame={frame} fade={visible[i]} gap={arrowGap(el)} /> : null,
				)}
				{data.elements.map((el, i) => (el.kind === 'measure' && visible[i] > 0 ? <Measure key={i} el={el} xf={xf} frame={frame} fade={visible[i]} /> : null))}
				{data.elements.map((el, i) =>
					el.kind === 'place' && el.marker === 'pin' && visible[i] > 0 ? (
						<Pin key={i} el={el} xf={xf} frame={frame} up={ups.get(el) ?? 1} fade={visible[i] * (1 - inBand(...pinBox(el, ...toScreen(xf, el.x, el.y), ups.get(el)))) * (1 - offFrame(...pinBox(el, ...toScreen(xf, el.x, el.y), ups.get(el))))} />
					) : el.kind === 'place' && el.marker !== 'sea' && el.marker !== 'label' && visible[i] > 0 ? (
						<Marker key={i} el={el} xf={xf} style={style} frame={frame} fade={visible[i] * (1 - markerUnderBand(el)) * (el.quiet ? nameUp(`place${i}`) : 1)} />
					) : null,
				)}
				<g opacity={names}>
				{labelEls.map((l) => {
					const i = data.elements.indexOf(l.el);
					const fade = visible[i];
					if (fade <= 0) return null;
					if (l.el.kind === 'route') {
						const el = l.el as RouteEl;
						if (frame - el.in < el.draw * 0.85) return null; // label once the line has arrived
					}
					if (l.el.kind === 'arrow' && frame - l.el.in < 12) return null;
					return placementsOf(l.id, l.el.kind === 'highlight').map(({p, lay: lay0, a: vis0}, k) => {
					const key = `${l.id}-${k}`;
					if (vis0 <= 0) return null;
					const vis = vis0 * (1 - underBand(l, p, lay0));
					if (vis <= 0) return null;
					if (l.el.kind === 'highlight') {
						const el = l.el as HighlightEl;
						const lay = lay0;
						if (!lay) return null;
						const age = frame - el.in;
						const show = smooth(14, 26, age) * fade * vis;
						if (show <= 0) return null;
						const {main, sub} = labelSize(l, el);
						const [cx0, cy0] = toScreen(xf, lay.cx, lay.cy);
						const cx = cx0 + p.dx;
						const cy = cy0 + p.dy - lay.h * 0.35; // the label's vertical middle (first candidate: dy = 0.35 h)
						const mainBase = cy - lay.h / 2 + l.size * 0.8;
						const subBase = mainBase + l.size * (SUB + 0.32);
						const out = lay.mode === 'out';
						const anchor = !out ? 'middle' : lay.side > 0 ? 'start' : 'end';
						const tx = !out ? cx : lay.side > 0 ? cx - lay.w / 2 : cx + lay.w / 2;
						const color = isComparison(el) ? '#ffffff' : style.tints[el.tint ?? 'accent'];
						let leader: React.ReactNode = null;
						// The camera dives towards the shape: a name outside it is carried away and its leader grew into a line across the whole frame
						// (West Virginia 0:24, from the fifty states to 15 degrees). It goes before that; the next view places it anew.
						const grown = out && lay.k ? leaderReach(lay, xf) - (Math.abs(lay.cx - lay.ax) * lay.k - lay.w / 2) : 0;
						const near = 1 - clamp01((grown - 90 * S) / (130 * S));
						if (near <= 0) return null;
						if (out) {
							const [ax, ay] = toScreen(xf, lay.ax, lay.ay);
							const ex = tx - lay.side * 14 * S;
							const kx = ax + lay.side * Math.min(Math.abs(cy - ay), Math.abs(ex - ax) * 0.6);
							const len = Math.hypot(kx - ax, cy - ay) + Math.abs(ex - kx);
							const lp = smooth(8, 22, age);
							const ld = `M${ax.toFixed(1)} ${ay.toFixed(1)}L${kx.toFixed(1)} ${cy.toFixed(1)}L${ex.toFixed(1)} ${cy.toFixed(1)}`;
							leader = (
								<g opacity={fade * vis}>
									<path d={ld} fill="none" stroke={style.labelHalo} strokeOpacity={0.55} strokeWidth={5 * S} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={`${len} ${len}`} strokeDashoffset={len * (1 - lp)} />
									<path d={ld} fill="none" stroke="#ffffff" strokeWidth={2 * S} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={`${len} ${len}`} strokeDashoffset={len * (1 - lp)} />
									<circle cx={ax} cy={ay} r={6 * S} fill={color} stroke="#ffffff" strokeWidth={2 * S} opacity={smooth(6, 12, age)} />
								</g>
							);
						}
						return (
							<g key={key} opacity={near}>
								{leader}
								<g opacity={show}>
									<text x={tx} y={mainBase} textAnchor={anchor} fontFamily={body} fontWeight={700} fontSize={l.size} letterSpacing={l.spacing} fill={style.label} stroke={style.labelHalo} strokeOpacity={0.75} strokeWidth={6 * S} strokeLinejoin="round" paintOrder="stroke">
										{main.toUpperCase()}
									</text>
									{sub ? (
										<text x={tx} y={subBase} textAnchor={anchor} fontFamily={body} fontWeight={700} fontSize={l.size * SUB} letterSpacing={0.6 * S} fill="#e8edf4" stroke={style.labelHalo} strokeOpacity={0.8} strokeWidth={5 * S} strokeLinejoin="round" paintOrder="stroke">
											{sub}
										</text>
									) : null}
									{/* No accent bar under an inside name any more: it read as a stub leader pointing nowhere (render 5b). */}
								</g>
							</g>
						);
					}
					const [sx, sy] = toScreen(xf, l.x, l.y);
					const color = l.el.kind === 'place' && (l.el as PlaceEl).marker === 'sea' ? style.seaLabel : style.label;
					if (l.el.kind === 'context') {
						const city = (l.el as ContextEl).level === 'city';
						return (
							<g key={key} opacity={fade * vis * 0.82}>
								{city ? <circle cx={sx} cy={sy} r={4.5 * S} fill={style.label} stroke={style.labelHalo} strokeWidth={2} /> : null}
								<text
									x={sx + p.dx}
									y={sy + p.dy}
									textAnchor={p.anchor}
									fontFamily={body}
									fontWeight={city ? 600 : 700}
									fontSize={l.size}
									letterSpacing={l.spacing}
									fill={color}
									stroke={style.labelHalo}
									strokeWidth={5 * S}
									strokeLinejoin="round"
									paintOrder="stroke"
								>
									{l.upper ? l.text.toUpperCase() : l.text}
								</text>
							</g>
						);
					}
					if (l.el.kind === 'place' && !l.italic && l.upper) {
						const el = l.el as PlaceEl;
						const rr = (el.icon && ICONS[el.icon] ? 27 : RING_R + 2) * S; // the marker's edge
						const dir = p.anchor === 'end' ? -1 : 1;
						const lx1 = sx + p.dx - dir * 10 * S;
						return (
							<g key={key} opacity={fade * vis}>
								{p.lead ? (
									<>
										<line x1={sx + dir * rr} y1={sy} x2={lx1} y2={sy} stroke="rgba(0,0,0,0.55)" strokeWidth={6 * S} strokeLinecap="round" />
										<line x1={sx + dir * rr} y1={sy} x2={lx1} y2={sy} stroke={style.label} strokeWidth={2.4 * S} strokeLinecap="round" />
									</>
								) : null}
								<text x={sx + p.dx} y={sy + p.dy} textAnchor={p.anchor} fontFamily={body} fontWeight={700} fontSize={l.size} letterSpacing={l.spacing} fill={style.label} stroke="rgba(8,10,18,0.8)" strokeWidth={6 * S} strokeLinejoin="round" paintOrder="stroke">
									{l.text.toUpperCase()}
								</text>
							</g>
						);
					}
					return (
						<text
							key={key}
							x={sx + p.dx}
							y={sy + p.dy}
							textAnchor={p.anchor}
							fontFamily={l.italic ? bodyItalic : body}
							fontStyle={l.italic ? 'italic' : 'normal'}
							fontWeight={l.italic ? 500 : 700}
							fontSize={l.size}
							letterSpacing={l.spacing}
							fill={color}
							stroke={style.labelHalo}
							strokeWidth={7 * S}
							strokeLinejoin="round"
							paintOrder="stroke"
							opacity={fade * vis}
						>
							{l.upper ? l.text.toUpperCase() : l.text}
						</text>
					);
					});
				})}
				</g>
			</svg>
			<svg width={W} height={H} style={{position: 'absolute', opacity: overlay}}>
				{data.elements.map((el, i) => {
					if (el.kind !== 'callout' || visible[i] <= 0) return null;
					const [cx, cy] = calloutXY(el, xf, data.labelBox ?? [24, 24, W - 24, H - data.safeBottom + 40]);
					// Pushed far from its place by the frame's edge (a zoom took the place out of view), a number fades out
					// instead of sitting still while the map moves under it (Mojave render 4, 1:36 "14.3 IN").
					const [ax, ay] = toScreen(xf, el.x, el.y);
					const away = 1 - clamp01((Math.hypot(cx - ax, cy - ay) - 90 * S) / (110 * S));
					return <Callout key={i} el={el} x={cx} y={cy} frame={frame} fade={visible[i] * away * (1 - inBand(...calloutBox(el, cx, cy)))} />;
				})}
			</svg>
			{prints.map((el, i) => (frame >= el.in && frame < el.out ? <PrintOnMap key={`print${i}`} el={el} xf={xf} frame={frame} home={homeOf(el)} fade={overlay} /> : null))}
			{H < W && span > 0.1 && stopMi > 0 ? (
				<svg width={W} height={H} style={{position: 'absolute'}}>
					<ScaleBar
						cam={cam}
						mi={stopMi}
						style={style}
						opacity={(0.9 * clamp01((frame - 10) / 12) * still * (1 - smooth(data.frames - 16, data.frames - 6, frame)) * (1 - globeFade) * (1 - chapterOn) * overlay * (1 - Math.max(0, ...data.elements.map((el, i) => (el.kind === 'living' ? visible[i] : 0))))) * (data.detail?.until === undefined ? 1 : Math.min(1, Math.max(0, (data.detail.until + 4 - frame) / 8)))}
					/>
				</svg>
			) : null}
			{data.elements.map((el, i) => (el.kind === 'living' && visible[i] > 0 ? <LivingPanel key={i} el={el} frame={frame} fade={visible[i]} /> : null))}
			{/* A map's key waits until the chapter card in the same corner is gone (Montana 0:47: the chapter's name stood on the key's words). */}
			{data.rain && rain > 0 ? <RainLegend spec={data.rain} style={style} fade={rain * (1 - inBand(...rainBox(data.safeBottom)))} bottom={data.safeBottom} /> : null}
			{data.elements.map((el, i) => (el.kind === 'choropleth' && visible[i] > 0 ? <Legend key={i} el={el} style={style} fade={visible[i] * (1 - chapterOn)} bottom={data.safeBottom} /> : null))}
			<AbsoluteFill
				style={{background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(0,0,0,${style.vignette}) 100%)`, pointerEvents: 'none'}}
			/>
			{globe && globeFade > 0 ? <Globe spec={globe} style={style} frame={frame} endW={camera.at(globe.frames).w} fade={globeFade} /> : null}
		</AbsoluteFill>
	);
};

// ------------------------------------------------------------------ overlay pieces

// Scale bar bottom left (2026-12-07 look): a round distance in miles at the view's centre latitude, on stops narrower
// than SCALE_MAX_SPAN degrees (all or nothing per stop).
const SCALE_MAX_SPAN = 40;
const STATE_LINES_MAX = 75; // widest view (degrees) with state / province lines
const NICE_MI = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500];
const miPerPx = (c: View) => (40075.017 * Math.cos((unmerc(c.x, c.y)[1] * Math.PI) / 180) * c.w) / W / 1.609344;
const scaleBox = (len: number): Box => [48 * S, H - 176 * S, 76 * S + Math.min(len, 320 * S) + 52 * S, H - 112 * S];
const ScaleBar: React.FC<{cam: View; mi: number; style: MapStyle; opacity: number}> = ({cam, mi, style, opacity: base}) => {
	const len = mi / miPerPx(cam);
	const opacity = base * smooth(60 * S, 80 * S, len) * (1 - smooth(320 * S, 360 * S, len));
	if (opacity <= 0) return null;
	const x = 76 * S;
	const y = H - 132 * S;
	const h = 7 * S;
	const txt = {fontFamily: body, fontWeight: 700, fontSize: 21 * S, fill: '#ffffff', stroke: style.labelHalo, strokeWidth: 5 * S, paintOrder: 'stroke' as const, strokeLinejoin: 'round' as const};
	return (
		<g opacity={opacity}>
			<rect x={x - 2} y={y - 2} width={len + 4} height={h + 4} fill={style.labelHalo} opacity={0.65} />
			{[0, 1, 2, 3].map((k) => (
				<rect key={k} x={x + (len * k) / 4} y={y} width={len / 4} height={h} fill={k % 2 ? 'rgba(255,255,255,0.12)' : '#ffffff'} />
			))}
			<rect x={x} y={y} width={len} height={h} fill="none" stroke="#ffffff" strokeWidth={1.5} />
			<text x={x} y={y - 11 * S} textAnchor="middle" {...txt}>
				0
			</text>
			<text x={x + len} y={y - 11 * S} textAnchor="middle" {...txt}>
				{`${mi} mi`}
			</text>
		</g>
	);
};

// Country outline that draws itself in, then breathes slightly.
const Outline: React.FC<{rings: Ring[]; xf: Xf; offsets: number[]; color: string; age: number; fade: number; halo?: string}> = ({rings, xf, offsets, color, age, fade, halo}) => {
	const p = easeInOut(clamp01(age / 22));
	return (
		<g opacity={fade}>
			{ringPaths(rings, xf, offsets).map((r, k) => (
				<g key={k}>
					{halo ? (
						<path d={r.d} fill="none" stroke={halo} strokeOpacity={0.55} strokeWidth={7 * S} strokeLinejoin="round" strokeDasharray={`${r.len} ${r.len}`} strokeDashoffset={r.len * (1 - p)} />
					) : null}
					<path d={r.d} fill="none" stroke={color} strokeOpacity={0.28} strokeWidth={9 * S} strokeLinejoin="round" strokeDasharray={`${r.len} ${r.len}`} strokeDashoffset={r.len * (1 - p)} />
					<path d={r.d} fill="none" stroke={color} strokeWidth={3 * S} strokeLinejoin="round" strokeDasharray={`${r.len} ${r.len}`} strokeDashoffset={r.len * (1 - p)} />
				</g>
			))}
		</g>
	);
};

const RING_R = 15; // marker ring radius (px at uiScale 1)
const LEAD = 24; // leader from a ring to its name
// Marker colours by kind (2026-12-07, user: "the places we mark in different colours look better"):
// battles red, forts blue, nature green, industry gold, money and power purple, people teal.
const MARK: Record<string, string> = {red: '#e5484d', blue: '#4a9df8', green: '#3fbf74', gold: '#e9b23c', purple: '#a57cf2', teal: '#27bdc6', white: '#f4f1ea'};
const ICON_TINT: Record<string, string> = {
	conflict: 'red', fire: 'red', warning: 'red', military: 'blue', ship: 'blue', plane: 'blue', port: 'blue', train: 'blue',
	mountain: 'green', water: 'teal', crops: 'green', farm: 'green', oil: 'gold', mine: 'gold', factory: 'gold', power: 'gold',
	money: 'purple', government: 'purple', people: 'teal', refugees: 'teal', city: 'teal', sea: 'blue',
};
const Marker: React.FC<{el: PlaceEl; xf: Xf; style: MapStyle; frame: number; fade: number}> = ({el, xf, style, frame, fade}) => {
	const [x, y] = toScreen(xf, el.x, el.y);
	const s = popIn(frame - el.in) * S;
	const tint = el.tint ?? (el.icon ? ICON_TINT[el.icon] : undefined);
	const accent = tint ? MARK[tint] : style.tints.accent;
	if (el.icon && ICONS[el.icon]) {
		// Badge: accent disc with a white Lucide icon (24 x 24 viewBox, stroke-drawn), dark ring for contrast.
		return (
			<g opacity={fade} transform={`translate(${x} ${y}) scale(${s})`}>
				<circle r={27} fill={style.labelHalo} opacity={0.55} />
				<circle r={23} fill={accent} stroke="#ffffff" strokeWidth={3} />
				<g
					transform="translate(-14 -14) scale(1.1667)"
					fill="none"
					stroke="#ffffff"
					strokeWidth={2.2}
					strokeLinecap="round"
					strokeLinejoin="round"
					dangerouslySetInnerHTML={{__html: ICONS[el.icon]}}
				/>
			</g>
		);
	}
	// The ring (2026-12-10, the then-and-now look the user liked at 6:28): a ring on the exact spot with a dark halo and
	// a small centre dot, one pulse as it appears (an event keeps pulsing). Plain towns white, the rest in their colour.
	const color = (el.marker === 'city' || el.marker === 'capital') && !el.tint ? style.label : accent;
	const age = frame - el.in;
	const pulse = el.marker === 'event' ? (age % 40) / 40 : clamp01(age / 30);
	return (
		<g opacity={fade} transform={`translate(${x} ${y}) scale(${s})`}>
			{el.marker === 'event' || pulse < 1 ? <circle r={RING_R + 2 + 30 * pulse} fill="none" stroke={color} strokeWidth={3} opacity={0.9 * (1 - pulse)} /> : null}
			<circle r={RING_R} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={7} />
			<circle r={RING_R} fill="none" stroke={color} strokeWidth={3.5} />
			<circle r={el.marker === 'capital' ? 6.5 : 4} fill={color} stroke="rgba(0,0,0,0.6)" strokeWidth={2} />
		</g>
	);
};

// A number written on the map (2026-12-13 style study): big Bebas value with a small spaced label under it, popping in;
// a value with `from` counts from that number to its own (the digits keep their width: tabular figures).
const fmtLike = (value: string, v: number) => {
	const m = value.match(/^([^0-9-]*)(-?[0-9][0-9,]*(?:\.[0-9]+)?)(.*)$/);
	if (!m) return value;
	const dec = (m[2].split('.')[1] ?? '').length;
	const commas = m[2].includes(',');
	const s = commas ? v.toLocaleString('en-US', {minimumFractionDigits: dec, maximumFractionDigits: dec}) : v.toFixed(dec);
	return m[1] + s + m[3];
};
const numberOf = (value: string) => {
	const m = value.match(/-?[0-9][0-9,]*(?:\.[0-9]+)?/);
	return m ? parseFloat(m[0].replace(/,/g, '')) : null;
};
const Callout: React.FC<{el: CalloutEl; x: number; y: number; frame: number; fade: number}> = ({el, x, y, frame, fade}) => {
	const age = frame - el.in;
	if (age < 0) return null;
	const s = popIn(age);
	const target = numberOf(el.value);
	const t = clamp01((age - 4) / 26);
	const shown = el.from !== null && target !== null ? fmtLike(el.value, el.from + (target - el.from) * (1 - Math.pow(1 - t, 3))) : el.value;
	const color = CALLOUT_TINT[el.tint] ?? '#ffffff';
	const vy = el.label ? -CALLOUT_LABEL * 0.55 : 0;
	return (
		<g opacity={fade} transform={`translate(${x} ${y}) scale(${s * S})`}>
			<text
				x={0}
				y={vy + CALLOUT_SIZE * 0.32}
				textAnchor="middle"
				fontFamily={display}
				fontSize={CALLOUT_SIZE}
				letterSpacing={2}
				fill={color}
				stroke="rgba(6,10,20,0.88)"
				strokeWidth={10}
				strokeLinejoin="round"
				paintOrder="stroke"
				style={{fontVariantNumeric: 'tabular-nums'}}
			>
				{shown}
			</text>
			{el.label ? (
				<text
					x={0}
					y={vy + CALLOUT_SIZE * 0.32 + CALLOUT_LABEL * captionDrop(el.value)}
					textAnchor="middle"
					fontFamily={body}
					fontWeight={700}
					fontSize={CALLOUT_LABEL}
					letterSpacing={2.4}
					fill="#ffffff"
					opacity={clamp01((age - 6) / 8)}
					stroke="rgba(6,10,20,0.85)"
					strokeWidth={6}
					strokeLinejoin="round"
					paintOrder="stroke"
				>
					{el.label.toUpperCase()}
				</text>
			) : null}
		</g>
	);
};

// A measuring line: drawn from one end to the other, end ticks, its length in a dark pill at the middle.
const Measure: React.FC<{el: MeasureEl; xf: Xf; frame: number; fade: number}> = ({el, xf, frame, fade}) => {
	const [ax, ay] = toScreen(xf, el.from[0], el.from[1]);
	const [bx, by] = toScreen(xf, el.to[0], el.to[1]);
	const p = easeInOut(clamp01((frame - el.in) / Math.max(1, el.draw)));
	const ex = ax + (bx - ax) * p;
	const ey = ay + (by - ay) * p;
	const len = Math.hypot(bx - ax, by - ay) || 1;
	const nx = (-(by - ay) / len) * 13 * S;
	const ny = ((bx - ax) / len) * 13 * S;
	const la = clamp01((frame - el.in - el.draw * 0.7) / 8);
	const w = textWidth(el.label, 24 * S, 1.8 * S, true) + 26 * S;
	const mx = (ax + bx) / 2;
	const my = (ay + by) / 2 - (Math.abs(by - ay) < len * 0.5 ? 34 * S : 0);
	return (
		<g opacity={fade}>
			<line x1={ax} y1={ay} x2={ex} y2={ey} stroke="rgba(0,0,0,0.6)" strokeWidth={7 * S} strokeLinecap="round" />
			<line x1={ax} y1={ay} x2={ex} y2={ey} stroke="#ffffff" strokeWidth={3 * S} strokeLinecap="round" />
			<line x1={ax - nx} y1={ay - ny} x2={ax + nx} y2={ay + ny} stroke="#ffffff" strokeWidth={3 * S} strokeLinecap="round" />
			{p >= 1 ? <line x1={bx - nx} y1={by - ny} x2={bx + nx} y2={by + ny} stroke="#ffffff" strokeWidth={3 * S} strokeLinecap="round" /> : null}
			<g opacity={la}>
				<rect x={mx - w / 2} y={my - 20 * S} width={w} height={40 * S} rx={20 * S} fill="rgba(6,10,20,0.82)" stroke="#ffffff" strokeOpacity={0.5} strokeWidth={1.5} />
				<text x={mx} y={my + 8.5 * S} textAnchor="middle" fontFamily={body} fontWeight={700} fontSize={24 * S} letterSpacing={1.8 * S} fill="#ffffff">
					{el.label.toUpperCase()}
				</text>
			</g>
		</g>
	);
};

// A pin (2026-12-13 look): a small dot on the spot and a thin line straight up to the name.
const Pin: React.FC<{el: PlaceEl; xf: Xf; frame: number; fade: number; up: number}> = ({el, xf, frame, fade, up: far}) => {
	const [x, y] = toScreen(xf, el.x, el.y);
	const age = frame - el.in;
	if (age < 0) return null;
	const up = far * PIN_UP * S * easeOut(clamp01(age / 10));
	const off = far > 0 ? -1 : 1;
	const color = el.tint ? MARK[el.tint] : '#ffffff';
	return (
		<g opacity={fade}>
			<line x1={x} y1={y + off * 5 * S} x2={x} y2={y - up} stroke="rgba(0,0,0,0.6)" strokeWidth={5 * S} />
			<line x1={x} y1={y + off * 5 * S} x2={x} y2={y - up} stroke={color} strokeWidth={2.2 * S} />
			<circle cx={x} cy={y} r={6 * S * popIn(age)} fill={color} stroke="rgba(0,0,0,0.65)" strokeWidth={2.5} />
			<text
				x={x}
				y={y - up + (far > 0 ? -12 : 30) * S}
				textAnchor="middle"
				fontFamily={body}
				fontWeight={700}
				fontSize={24 * S}
				letterSpacing={2.4 * S}
				fill="#ffffff"
				opacity={clamp01((age - 6) / 8)}
				stroke="rgba(8,10,18,0.85)"
				strokeWidth={6 * S}
				strokeLinejoin="round"
				paintOrder="stroke"
			>
				{el.label.toUpperCase()}
			</text>
		</g>
	);
};

const Route: React.FC<{el: RouteEl; line: {line: Float64Array; cum: Float64Array}; xf: Xf; style: MapStyle; frame: number; fade: number}> = ({el, line, xf, style, frame, fade}) => {
	const p = easeInOut(clamp01((frame - el.in) / el.draw));
	const part = partialLine(line.line, line.cum, p);
	const d = linePath(part.pts, xf);
	const color = style.tints[el.tint];
	const [hx, hy] = toScreen(xf, part.head[0], part.head[1]);
	const dash = el.mode === 'air' ? `${16 * S} ${11 * S}` : undefined;
	return (
		<g opacity={fade}>
			<path d={d} fill="none" stroke={style.labelHalo} strokeOpacity={0.55} strokeWidth={10 * S} strokeLinecap="round" strokeLinejoin="round" />
			{/* Glow without an SVG blur filter (cheap on CPU renderers): two wide translucent strokes, then a bright core. */}
			<path d={d} fill="none" stroke={color} strokeOpacity={0.12} strokeWidth={30 * S} strokeLinecap="round" strokeLinejoin="round" />
			<path d={d} fill="none" stroke={color} strokeOpacity={0.24} strokeWidth={17 * S} strokeLinecap="round" strokeLinejoin="round" />
			<path d={d} fill="none" stroke={color} strokeWidth={5 * S} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={dash} />
			<path d={d} fill="none" stroke="#ffffff" strokeOpacity={0.55} strokeWidth={1.6 * S} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={dash} />
			{el.mode === 'river' ? null : <circle cx={hx} cy={hy} r={(p < 1 ? 9 : 8) * S} fill={color} stroke="#ffffff" strokeWidth={3} />}
		</g>
	);
};

type Net = {line: Float64Array; cum: Float64Array}[];

// Streets as a net of light over a photograph that is a little darker under it; it grows out of the middle of the view.
const StreetNet: React.FC<{el: StreetsEl; net: Net; xf: Xf; style: MapStyle; frame: number; fade: number}> = ({el, net, xf, style, frame, fade}) => {
	// On a video's first frame the net has begun already: that frame has to say what the picture is.
	const head = el.in <= 0 ? 0.24 : 0;
	const t = clamp01(head + ((1 - head) * (frame - el.in)) / el.draw);
	let d = '';
	net.forEach((l, k) => {
		const p = clamp01((t - el.late[k]) / (1 - el.span));
		if (p > 0) d += linePath(partialLine(l.line, l.cum, 1 - (1 - p) * (1 - p)).pts, xf);
	});
	const color = style.tints[el.tint];
	const line = {d, fill: 'none', strokeLinecap: 'round', strokeLinejoin: 'round'} as const;
	return (
		<g opacity={fade}>
			<rect x={0} y={0} width={W} height={H} fill={style.dim} opacity={el.veil * clamp01(t * 3)} />
			{d ? (
				<>
					<path {...line} stroke={style.labelHalo} strokeOpacity={0.5} strokeWidth={9 * S} />
					<path {...line} stroke={color} strokeOpacity={0.12} strokeWidth={26 * S} />
					<path {...line} stroke={color} strokeOpacity={0.26} strokeWidth={14 * S} />
					<path {...line} stroke={color} strokeWidth={4.6 * S} />
					<path {...line} stroke="#ffffff" strokeOpacity={0.6} strokeWidth={1.7 * S} />
				</>
			) : null}
		</g>
	);
};

const Arrow: React.FC<{el: ArrowEl; xf: Xf; style: MapStyle; frame: number; fade: number; gap?: number}> = ({el, xf, style, frame, fade, gap = 0}) => {
	const [gx, gy] = toScreen(xf, el.from[0], el.from[1]);
	const [hx, hy] = toScreen(xf, el.to[0], el.to[1]);
	const full = Math.hypot(hx - gx, hy - gy);
	const p = (1 - Math.pow(1 - clamp01((frame - el.in) / el.draw), 3)) * (full > 0 ? Math.max(0.2, 1 - gap / full) : 1);
	const [ax, ay] = toScreen(xf, el.from[0], el.from[1]);
	const [bx, by] = toScreen(xf, el.to[0], el.to[1]);
	const len = Math.hypot(bx - ax, by - ay);
	if (len < 4) return null;
	const cx = (ax + bx) / 2 - ((by - ay) / len) * el.bend * len;
	const cy = (ay + by) / 2 + ((bx - ax) / len) * el.bend * len;
	const pt = (t: number): [number, number] => [
		(1 - t) * (1 - t) * ax + 2 * (1 - t) * t * cx + t * t * bx,
		(1 - t) * (1 - t) * ay + 2 * (1 - t) * t * cy + t * t * by,
	];
	const head = Math.min(28 * S, len * 0.3);
	const tEnd = Math.max(0.001, p * (1 - head / len / 1.2));
	let d = '';
	for (let k = 0; k <= 32; k++) {
		const [x, y] = pt((tEnd * k) / 32);
		d += `${k ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
	}
	const [tx, ty] = pt(p);
	const [px, py] = pt(Math.max(0, p - 0.02));
	const ang = Math.atan2(ty - py, tx - px);
	const color = style.tints[el.tint];
	const tri = [
		[tx, ty],
		[tx - head * Math.cos(ang) + head * 0.55 * Math.sin(ang), ty - head * Math.sin(ang) - head * 0.55 * Math.cos(ang)],
		[tx - head * Math.cos(ang) - head * 0.55 * Math.sin(ang), ty - head * Math.sin(ang) + head * 0.55 * Math.cos(ang)],
	]
		.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`)
		.join(' ');
	return (
		<g opacity={fade}>
			{/* 2026-12-07 look: a slimmer line with a soft glow instead of a thick bar. */}
			<path d={d} fill="none" stroke={color} strokeOpacity={0.16} strokeWidth={26 * S} strokeLinecap="round" />
			<path d={d} fill="none" stroke={style.labelHalo} strokeOpacity={0.7} strokeWidth={11 * S} strokeLinecap="round" />
			<path d={d} fill="none" stroke={color} strokeWidth={6 * S} strokeLinecap="round" />
			<path d={d} fill="none" stroke="#ffffff" strokeOpacity={0.5} strokeWidth={1.6 * S} strokeLinecap="round" />
			<polygon points={tri} fill={color} stroke={style.labelHalo} strokeOpacity={0.7} strokeWidth={3} strokeLinejoin="round" />
		</g>
	);
};

const TrueSize: React.FC<{el: TrueSizeEl; mover: ReturnType<typeof sphereMover>; xf: Xf; style: MapStyle; frame: number; fade: number}> = ({el, mover, xf, style, frame, fade}) => {
	const t = easeInOut(clamp01((frame - el.in) / el.move));
	let d = '';
	for (const flat of el.rings) {
		for (let i = 0; i < flat.length; i += 2) {
			const [lon, lat] = mover(flat[i], flat[i + 1], t);
			const [ux, uy] = merc(lon, lat);
			const [x, y] = toScreen(xf, ux, uy);
			d += `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
		}
		d += 'Z';
	}
	const [clon, clat] = mover(el.from[0], el.from[1], t);
	const [cx, cy] = toScreen(xf, ...merc(clon, clat));
	const accent = style.tints.accent;
	const labelIn = clamp01((t - 0.3) / 0.2); // the origin keeps its own label; this one follows the outline
	return (
		<g opacity={fade}>
			<path d={d} fill={accent} fillOpacity={0.55} stroke="#ffffff" strokeWidth={2.5} strokeLinejoin="round" />
			<text x={cx} y={cy + 10 * S} textAnchor="middle" fontFamily={body} fontWeight={700} fontSize={30 * S} letterSpacing={4 * S} fill={style.label} stroke={style.labelHalo} strokeWidth={7 * S} paintOrder="stroke" opacity={labelIn}>
				{el.label.toUpperCase()}
			</text>
		</g>
	);
};

const Choropleth: React.FC<{el: ChoroplethEl; items: {t: number | null; rings: Ring[]}[]; xf: Xf; offsets: number[]; style: MapStyle; frame: number; fade: number}> = ({
	el,
	items,
	xf,
	offsets,
	style,
	frame,
	fade,
}) => (
	<g>
		{items.map((it, k) => {
			const left = it.rings.length ? Math.min(...it.rings.map((r) => r.x0)) * xf.k + xf.ox : 0;
			const wave = clamp01((frame - el.in - (Math.max(0, Math.min(W, left)) / W) * 22) / 10); // sweeps west to east
			const d = pathOf(it.rings, xf, offsets, true);
			if (!d) return null;
			return (
				<path
					key={k}
					d={d}
					fill={it.t === null ? style.nodata : rampColor(style, it.t)}
					fillOpacity={(it.t === null ? 1 : style.choroplethOpacity) * wave * fade}
					stroke={style.labelHalo}
					strokeOpacity={0.35 * wave * fade}
					strokeWidth={0.8}
				/>
			);
		})}
	</g>
);

// The classes of the rain map: one swatch each, the inches written on the edges between them.
const RAIN_W = 74;
const rainBox = (bottom: number): Box => [54, H - bottom - 176, 70 + 52 + 7 * (RAIN_W + 2) + 16, H - bottom + 6];
const RainLegend: React.FC<{spec: NonNullable<MapBlockData['rain']>; style: MapStyle; fade: number; bottom: number}> = ({spec, style, fade, bottom}) => {
	const w = RAIN_W;
	return (
		<div style={{position: 'absolute', left: 70, bottom: bottom + 10, opacity: fade, backgroundColor: style.panel, padding: '18px 26px 16px', borderRadius: 10, fontFamily: body, color: style.label}}>
			<div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', whiteSpace: 'nowrap'}}>
				<span style={{fontWeight: 700, fontSize: 28}}>{spec.title}</span>
				<span style={{fontWeight: 600, fontSize: 24, opacity: 0.8}}>{spec.unit}</span>
			</div>
			<div style={{display: 'flex', gap: 2, margin: '14px 0 6px'}}>
				{spec.colors.map((c, i) => (
					<div key={c} style={{width: w, height: 24, backgroundColor: c, borderRadius: i === 0 ? '4px 0 0 4px' : i === spec.colors.length - 1 ? '0 4px 4px 0' : 0}} />
				))}
			</div>
			<div style={{position: 'relative', height: 30, fontWeight: 600, fontSize: 24}}>
				{spec.edges.map((e, i) => (
					<span key={e} style={{position: 'absolute', left: (i + 1) * (w + 2) - 1, transform: 'translateX(-50%)'}}>
						{e}
					</span>
				))}
			</div>
		</div>
	);
};

const Legend: React.FC<{el: ChoroplethEl; style: MapStyle; fade: number; bottom: number}> = ({el, style, fade, bottom}) => {
	const [a, b, c] = style.choropleth;
	return (
		<div
			style={{
				position: 'absolute',
				left: 70,
				bottom: bottom + 10,
				opacity: fade,
				backgroundColor: style.panel,
				padding: '18px 24px 16px',
				borderRadius: 10,
				fontFamily: body,
				color: style.label,
				minWidth: 380,
			}}
		>
			<div style={{fontWeight: 700, fontSize: 30}}>{el.title}</div>
			<div style={{height: 16, margin: '14px 0 8px', borderRadius: 3, background: `linear-gradient(90deg, ${a}, ${b}, ${c})`}} />
			<div style={{display: 'flex', justifyContent: 'space-between', fontWeight: 500, fontSize: 22}}>
				<span>
					{compact(el.min)}
					{el.unit}
				</span>
				<span>{el.scale === 'log' ? 'log scale' : ''}</span>
				<span>
					{compact(el.max)}
					{el.unit}
				</span>
			</div>
		</div>
	);
};
