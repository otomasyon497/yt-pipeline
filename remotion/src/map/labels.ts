// Deterministic text widths (Inter, em units) so label placement is identical in every render tab.
const NARROW = new Set('ijl.,:;\'|!');
const SEMI = new Set('frtI1 ()-');
const WIDE = new Set('mwMW@');
export const textWidth = (text: string, size: number, spacing = 0, upper = false): number => {
	let em = 0;
	for (const ch of upper ? text.toUpperCase() : text) {
		if (NARROW.has(ch)) em += 0.28;
		else if (SEMI.has(ch)) em += 0.38;
		else if (WIDE.has(ch)) em += 0.86;
		else if (ch >= 'A' && ch <= 'Z') em += 0.68;
		else if (ch >= '0' && ch <= '9') em += 0.6;
		else em += 0.56;
	}
	return em * size + spacing * Math.max(0, text.length - 1);
};

export type LabelReq = {
	id: string;
	x: number; // anchor in screen px
	y: number;
	w: number; // text box
	h: number;
	r: number; // marker radius (0 = centred label, no marker)
	priority: number; // lower is placed first
	cands?: Placement[]; // own candidate offsets (route labels: beside the line), tried in order
	strict?: boolean; // shown only on a spot no line crosses (quiet context names): else hidden
	lead?: number; // ring markers: a short leader from the ring to a name beside it (left / right spots)
};
// A drawn line (screen px, flat x0,y0,x1,y1,...) labels keep off when they can; `id` = the label it belongs to (its own leader).
export type LabelLine = {id: string; pts: number[]};
// key: a view-independent name for an own candidate (e.g. "the middle of the line, above it"), so a label keeps
// its spot when the camera moves and the offsets change (2026-12-07: labels slid about while the map zoomed).
export type Placement = {dx: number; dy: number; anchor: 'start' | 'middle' | 'end'; visible: boolean; key?: string; lead?: boolean};

type Box = [number, number, number, number];
const overlaps = (a: Box, b: Box) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];

// Liang-Barsky: does the segment touch the box?
const segHits = (x0: number, y0: number, x1: number, y1: number, b: Box): boolean => {
	let t0 = 0;
	let t1 = 1;
	const dx = x1 - x0;
	const dy = y1 - y0;
	const ps = [-dx, dx, -dy, dy];
	const qs = [x0 - b[0], b[2] - x0, y0 - b[1], b[3] - y0];
	for (let i = 0; i < 4; i++) {
		if (ps[i] === 0) {
			if (qs[i] < 0) return false;
			continue;
		}
		const t = qs[i] / ps[i];
		if (ps[i] < 0) {
			if (t > t1) return false;
			if (t > t0) t0 = t;
		} else {
			if (t < t0) return false;
			if (t < t1) t1 = t;
		}
	}
	return true;
};
export const lineHitsBox = (pts: number[], b: Box): boolean => {
	for (let i = 0; i + 3 < pts.length; i += 2) if (segHits(pts[i], pts[i + 1], pts[i + 2], pts[i + 3], b)) return true;
	return false;
};

// Candidate offsets around a marker (text baseline at dy): right, left, above, below, then diagonals.
const candidates = (req: LabelReq): Placement[] => {
	if (req.r === 0) {
		return [
			{dx: 0, dy: req.h * 0.35, anchor: 'middle', visible: true},
			{dx: 0, dy: -req.h * 0.75, anchor: 'middle', visible: true},
			{dx: 0, dy: req.h * 1.35, anchor: 'middle', visible: true},
		];
	}
	const g = req.r + 10;
	const base = req.h * 0.35;
	// Beside a ring marker the name sits at the end of a short leader (the then-and-now look, 6:28 in Texas).
	const side = req.lead ? req.r + req.lead + 10 : g;
	return [
		{dx: side, dy: base, anchor: 'start', visible: true, lead: !!req.lead},
		{dx: -side, dy: base, anchor: 'end', visible: true, lead: !!req.lead},
		{dx: 0, dy: -g - req.h * 0.25, anchor: 'middle', visible: true},
		{dx: 0, dy: g + req.h * 0.8, anchor: 'middle', visible: true},
		{dx: g * 0.8, dy: -g * 0.6, anchor: 'start', visible: true},
		{dx: g * 0.8, dy: g + req.h * 0.5, anchor: 'start', visible: true},
		{dx: -g * 0.8, dy: -g * 0.6, anchor: 'end', visible: true},
		{dx: -g * 0.8, dy: g + req.h * 0.5, anchor: 'end', visible: true},
	];
};

export const boxOf = (req: LabelReq, p: Placement): Box => {
	const x0 = p.anchor === 'start' ? req.x + p.dx : p.anchor === 'end' ? req.x + p.dx - req.w : req.x + p.dx - req.w / 2;
	const yb = req.y + p.dy; // baseline
	return [x0 - 6, yb - req.h * 0.9 - 4, x0 + req.w + 6, yb + req.h * 0.25 + 4];
};

const GAP_X = 18;
const GAP_Y = 3;

// Greedy placement inside `bounds` (screen px). `previous` keeps a label where it was if that spot is still free (no jumping).
// Lines (routes, leaders) are avoided when a free spot off them exists; otherwise the label still shows (2026-12-07).
// `blocked`: screen boxes of overlays up during this placement (title box, locator inset, corner tags): no label there.
export const placeLabels = (reqs: LabelReq[], bounds: Box, previous: Map<string, Placement>, lines: LabelLine[] = [], blocked: Box[] = []): Map<string, Placement> => {
	const out = new Map<string, Placement>();
	const taken: Box[] = [];
	const inside = (b: Box) => b[0] >= bounds[0] && b[1] >= bounds[1] && b[2] <= bounds[2] && b[3] <= bounds[3];
	// Markers are obstacles for every label but their own.
	const markers = reqs.filter((r) => r.r > 0).map((r) => ({id: r.id, box: [r.x - r.r - 2, r.y - r.r - 2, r.x + r.r + 2, r.y + r.r + 2] as Box}));
	// Two names keep a clear gap (GAP_X / GAP_Y on top of boxOf's padding): side by side on one line at 12 px they read
	// as one label (Texas render 5b, 11:04: "TEXAS PANHANDLE Santa Fe").
	const near = (t: Box, b: Box) => overlaps([t[0] - GAP_X, t[1] - GAP_Y, t[2] + GAP_X, t[3] + GAP_Y], b);
	const free = (b: Box, id: string) =>
		inside(b) && !taken.some((t) => near(t, b)) && !markers.some((m) => m.id !== id && overlaps(m.box, b)) && !blocked.some((o) => overlaps(o, b));
	const hits = (b: Box, id: string) => {
		const pad: Box = [b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6];
		let n = 0;
		for (const l of lines) if (l.id !== id && lineHitsBox(l.pts, pad)) n++;
		return n;
	};
	for (const req of [...reqs].sort((a, b) => a.priority - b.priority)) {
		const prev = previous.get(req.id);
		const own = req.cands ?? candidates(req);
		// Own candidates depend on the view: keep the same named spot (recomputed for this view) when there is one.
		const same = req.cands && prev?.visible ? req.cands.find((c) => (prev.key !== undefined ? c.key === prev.key : Math.abs(c.dx - prev.dx) < 2 && Math.abs(c.dy - prev.dy) < 2)) : undefined;
		const options = req.cands ? (same ? [same, ...own] : own) : prev && prev.visible ? [prev, ...own] : own;
		// The first free spot touching no line; failing that, the free spot touching the fewest.
		let hit: Placement | undefined;
		let best = Infinity;
		for (const p of options) {
			const b = boxOf(req, p);
			if (!free(b, req.id)) continue;
			const n = hits(b, req.id);
			if (n < best) {
				best = n;
				hit = p;
				if (n === 0) break;
			}
		}
		if (hit && req.strict && best > 0) hit = undefined; // a quiet name crossed by a line is left out
		if (hit) {
			taken.push(boxOf(req, hit));
			out.set(req.id, {...hit, visible: true});
		} else {
			out.set(req.id, {...(prev ?? own[0]), visible: false});
		}
	}
	return out;
};
