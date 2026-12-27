// Data written by pipeline/maps.py (one JSON per map block). Coordinates are unit Mercator
// (x, y in [0, 1] for the whole Web Mercator square), ints scaled by `q` unless noted.

export type Tint = 'accent' | 'alt' | 'red' | 'blue' | 'green' | 'neutral';
export type CamKey = {start: number; frames: number; x: number; y: number; w: number};

type Base = {in: number; out: number};

// bb: the country's main body (no far overseas territories), unit Mercator floats
// tint 'neutral' = a comparison shape (dashed white outline, label outside); other tints = the subject (spotlight,
// hatched fill, drawn outline). inner: lines inside the region (e.g. county borders), drawn thin.
export type HighlightEl = Base & {
	kind: 'highlight';
	id: string;
	name: string;
	tint?: Tint | null;
	lx: number;
	ly: number;
	dim: boolean;
	bb: [number, number, number, number];
	rings: number[][];
	inner?: number[][];
};
export type PlaceEl = Base & {
	kind: 'place';
	label: string;
	marker: 'city' | 'capital' | 'port' | 'site' | 'event' | 'sea' | 'label' | 'pin'; // pin: dot + thin line up to its name
	x: number;
	y: number;
	icon?: string | null; // key of map/icons.ts: a round badge with the icon instead of the dot
	tint?: 'red' | 'blue' | 'green' | 'gold' | 'purple' | 'teal' | 'white' | null; // marker colour (default from the icon)
	quiet?: boolean; // a town of the background, not of the story: no ring without its name
};
export type RouteEl = Base & {kind: 'route'; pts: number[]; mode: 'sea' | 'air' | 'line' | 'river'; tint: Tint; label: string | null; draw: number};
export type ArrowEl = Base & {
	kind: 'arrow';
	from: [number, number];
	to: [number, number];
	tint: Tint;
	label: string | null;
	bend: number;
	draw: number;
};
export type ChoroplethEl = Base & {
	kind: 'choropleth';
	title: string;
	unit: string;
	source: string | null;
	min: number;
	max: number;
	scale: 'linear' | 'log';
	items: {t: number | null; rings: number[][]}[];
};
// A living map (Living.tsx): v = one value per year; keys = [frame, year]: when the running year reaches which year.
export type LivingEl = Base & {
	kind: 'living';
	title: string;
	years: number[];
	total: number[];
	keys: [number, number][];
	full: number;
	side: 'right' | 'left';
	look?: 'change' | 'lights'; // lights: v = people per square mile, dark to bright (New Jersey, 2026-12-23)
	items: {name: string; v: number[]; rings: number[][]}[];
};
// rings here are lon/lat floats (re-projected every frame while the outline travels)
export type TrueSizeEl = Base & {kind: 'truesize'; from: [number, number]; to: [number, number]; label: string; move: number; rings: number[][]};
// Sentinel-2 before/after: `after` wipes in over `before` (frames relative to `in`).
export type CompareEl = Base & {kind: 'compare'; before: Raster; after: Raster; labelBefore: string; labelAfter: string; hold: number; wipe: number; big?: boolean};
// Quiet orientation labels (neighbouring countries, big cities) placed after every story label.
// small: a state name on a country-wide view (maps.STATE_SPAN_WIDE), drawn smaller.
// pipeline/detail.py: roads and towns on a finished map, and golden lights at night (one light = so many people).
export type NightSpec = {from: number; to: number | null; note: string; noteAt: number; top?: boolean; sets: {src: string[]; box: [number, number, number, number]; px: number; from: number; step: number}[]};
export type DetailData = {
	roads?: {wide: {c: 'I' | 'U' | 'S'; p: number[]}[]; close: {c: 'I' | 'U' | 'S'; p: number[]}[]};
	dots?: [number, number, number, number][]; // x, y, radius, 1 = only on a close view
	nights?: NightSpec[];
	until?: number; // the neon end card comes over the map: names and the scale bar go
	drawn?: boolean; // this map goes on from the one before it: same marks, another ground
};
export type ContextEl = Base & {kind: 'context'; text: string; x: number; y: number; level: 'country' | 'state' | 'city'; small?: boolean};
// A number / word written on the map (2026-12-13): big value, small label under it; `from` = count from this number.
export type CalloutEl = Base & {kind: 'callout'; x: number; y: number; value: string; label: string | null; from: number | null; tint: 'white' | 'red' | 'blue' | 'gold' | 'teal'};
// A measuring line a -> b (unit Mercator floats) with end ticks and its length, drawn over `draw` frames.
export type MeasureEl = Base & {kind: 'measure'; from: [number, number]; to: [number, number]; label: string; draw: number};
// A photograph in our frame lying on the map beside its place (PrintOnMap.tsx): x, y = the place, cx, cy = the middle of the print, share = its part of the frame's width.
export type CardEl = Base & {kind: 'card'; x: number; y: number; cx: number; cy: number; share: number; aspect: number; src: string; caption: string};
// Streets of a close view as a net of light over its photograph: whole numbers at the net's own (finer) scale q; late = the part of
// the drawing time after which each line starts, span = the largest of them.
export type StreetsEl = Base & {kind: 'streets'; q: number; lines: number[][]; late: number[]; span: number; tint: Tint; draw: number; veil: number};
export type MapElement = StreetsEl | HighlightEl | PlaceEl | RouteEl | ArrowEl | ChoroplethEl | LivingEl | TrueSizeEl | CompareEl | ContextEl | CalloutEl | MeasureEl | CardEl;

// hypso: height-coloured shaded relief (pipeline/terrain.py, script.map_terrain), the picture of views up to ~16 degrees
export type Raster = {src: string; x0: number; y0: number; x1: number; y1: number; layer: 'day' | 'modis' | 's2' | 'hypso' | 'rain' | 'night' | 'relief'; px: number};

export type Lod = {
	lod: string;
	maxSpan: number;
	box: [number, number, number, number];
	land?: number[][];
	lakes?: number[][];
	rivers?: number[][];
	coast?: number[][];
	borders: number[][];
	states?: number[][]; // state / province lines (regional views)
};

export type GlobeSpec = {
	frames: number; // the globe dives until this frame, then hands over to the flat map
	fromLon: number;
	fromLat: number;
	toLon: number;
	toLat: number;
	texture: string | null; // equirectangular image (satellite style)
	land: number[][]; // lon/lat floats, 110m
};

export type MapBlockData = {
	detail?: DetailData;
	light?: string; // script.map_light: 'bright' = less darkness round a highlighted region
	style: 'satellite' | 'atlas' | 'midnight';
	frames: number;
	fps: number;
	drift: number;
	rho: number;
	q: number;
	safeBottom: number;
	labelBox?: [number, number, number, number]; // screen px map labels stay inside
	cams: CamKey[];
	globe: GlobeSpec | null;
	layers: {f: number; layer: 'day' | 'night' | 'rain'}[];
	rain?: {title: string; unit: string; colors: string[]; edges: number[]} | null; // legend of the rain layer
	rasters: Raster[];
	reliefOpacity?: number | null; // script.map_relief: relief over satellite imagery (overrides the style's)
	lods: Lod[];
	elements: MapElement[];
};
