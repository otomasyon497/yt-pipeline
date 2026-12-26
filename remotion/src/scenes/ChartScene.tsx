import {CardDrift} from '../components/CardDrift';
import {CardGround} from '../components/Backdrop';
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolateColors} from 'remotion';
import {body, clamp01, colors, display, easeOut} from '../theme';
import type {BackdropSpec, ChartSpec} from '../types';

const W = 1920;
const H = 1080;
const REF = '#e5484d'; // reference lines (thresholds) read as a warning
const OTHER = '#5b6787'; // bars that are not highlighted
const BLUE = '#4da3ff'; // a second line: the maps' blue

const Title: React.FC<{text: string | null | undefined; p: number}> = ({text, p}) =>
	text ? (
		<text x={150} y={160} fontFamily={display} fontSize={86} fill={colors.text} opacity={p} letterSpacing={3}>
			{text.toUpperCase()}
		</text>
	) : null;

// Everything stays above y ~ 880: captions sit at the bottom of the frame.
// 2,063 / 55.5 / 0.7: whole numbers from 100 up, one decimal below.
// Decimals follow the data: 150.6 stays 150.6, whole-number series stay whole while they count up.
// Shares under 1 (0.65 %, 0.16 %) keep two decimals: one decimal showed 0.22 and 0.16 both as 0.2 (Far West Texas).
const decimalsOf = (chart: ChartSpec) => {
	const vals = chart.data.map(([, v]) => v);
	if (vals.every((v) => Number.isInteger(v))) return 0;
	const small = Math.max(...vals.map(Math.abs)) < 1 && vals.some((v) => Math.abs(v * 10 - Math.round(v * 10)) > 1e-9);
	return small ? 2 : 1;
};
// Large values usually lose their decimals (2,063 not 2,063.0), but a narrow series of large values (lake levels such
// as 4,189.4 and 4,211.6 ft) keeps them: rounding would hide the change the chart is about.
const keepsDecimals = (chart: ChartSpec) => {
	const vals = chart.data.map(([, v]) => v);
	const lo = Math.min(...vals);
	const hi = Math.max(...vals);
	return lo > 0 && hi - lo < 0.05 * hi;
};
const num = (v: number, dec = 0, keep = false) => {
	const d = Math.abs(v) >= 1000 && !keep ? 0 : dec;
	return (Math.round(v * 10 ** d) / 10 ** d).toLocaleString('en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
};
// A unit that is a word or a measure stands apart from its number ("88,098 people", "12 km²"); % and the like do not.
const fmt = (v: number, unit: string, dec = 0, keep = false) => `${num(v, dec, keep)}${/^[\p{L}\d]/u.test(unit) ? ' ' : ''}${unit}`;

// ---- Label layout. Close years on a true time axis (2020 and 2025 out of 1900-2025) used to print over each other,
// and values over each other and under the line (user, Far West Texas 2026-12-19). tools/chart_check.py shows every chart.
// Widths: Inter 500 digits ~0.6 em; Bebas Neue digits ~0.42 em, comma and point ~0.2 em; Bebas caps 0.7 em high.
const bodyWidth = (s: string, size: number) => s.length * size * 0.6;
const displayWidth = (s: string, size: number) => [...s].reduce((a, ch) => a + (ch === ',' || ch === '.' ? 0.2 : 0.42), 0) * size;
const CAP = 0.7;

// Centres for labels near their (ascending) anchors, at least `gap` apart and inside [lo, hi]: labels that would touch
// form a group placed as close to its anchors as it can be (least squares); a group that then touches the one before merges.
const spreadLabels = (anchors: number[], widths: number[], gap: number, lo: number, hi: number): number[] => {
	type G = {i: number; j: number; x: number}; // labels i..j, left edge x
	const span = (g: G) => widths.slice(g.i, g.j + 1).reduce((a, w) => a + w, 0) + gap * (g.j - g.i);
	const place = (g: G) => {
		let off = 0;
		let sum = 0;
		for (let k = g.i; k <= g.j; k++) {
			sum += anchors[k] - (off + widths[k] / 2);
			off += widths[k] + gap;
		}
		g.x = Math.max(Math.min(sum / (g.j - g.i + 1), hi - span(g)), lo);
	};
	const groups: G[] = [];
	anchors.forEach((_, k) => {
		const g: G = {i: k, j: k, x: 0};
		place(g);
		groups.push(g);
		while (groups.length > 1) {
			const b = groups[groups.length - 1];
			const a = groups[groups.length - 2];
			if (a.x + span(a) + gap <= b.x) break;
			const m: G = {i: a.i, j: b.j, x: 0};
			place(m);
			groups.splice(-2, 2, m);
		}
	});
	const out: number[] = [];
	groups.forEach((g) => {
		let x = g.x;
		for (let k = g.i; k <= g.j; k++) {
			out.push(x + widths[k] / 2);
			x += widths[k] + gap;
		}
	});
	return out;
};

type Box = {x0: number; y0: number; x1: number; y1: number};
const overlaps = (a: Box, b: Box, pad: number) => a.x0 - pad < b.x1 && b.x0 - pad < a.x1 && a.y0 - pad < b.y1 && b.y0 - pad < a.y1;

// Value labels of a line: the highlighted point first, then left to right, each takes the first free spot around its
// point (above, then beside, below, higher) that touches no other label, no dot, not the line and stays above the axis.
const placeValues = (
	xs: number[],
	ys: number[],
	texts: string[],
	sizes: number[],
	first: number,
	keepOut: Box[],
	floor: number,
): {x: number; y: number}[] => {
	const n = xs.length;
	const samples: [number, number][] = [];
	for (let i = 1; i < n; i++) {
		const steps = Math.max(1, Math.ceil(Math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1]) / 6));
		for (let k = 0; k <= steps; k++) samples.push([xs[i - 1] + ((xs[i] - xs[i - 1]) * k) / steps, ys[i - 1] + ((ys[i] - ys[i - 1]) * k) / steps]);
	}
	const dots: Box[] = xs.map((x, i) => ({x0: x - 17, y0: ys[i] - 17, x1: x + 17, y1: ys[i] + 17}));
	const placed: Box[] = [];
	const out: {x: number; y: number}[] = new Array(n);
	const order = [first, ...xs.map((_, i) => i).filter((i) => i !== first)];
	order.forEach((i) => {
		const w = displayWidth(texts[i], sizes[i]);
		const h = sizes[i] * CAP;
		const x = xs[i];
		const y = ys[i];
		// Centre x and baseline y of each candidate spot.
		const spots: [number, number][] = [
			[x, y - 34],
			[x + w / 2 + 26, y + h / 2],
			[x - w / 2 - 26, y + h / 2],
			[x + w / 2 + 16, y - 22],
			[x - w / 2 - 16, y - 22],
			[x, y + 34 + h],
			[x, y - 44 - h],
		];
		let best = spots[0];
		let bestCost = Infinity;
		for (const [cx, by] of spots) {
			const b: Box = {x0: cx - w / 2, y0: by - h, x1: cx + w / 2, y1: by};
			if (b.x0 < 30 || b.x1 > 1890 || b.y0 < 200 || b.y1 > floor) continue;
			const labels = placed.filter((o) => overlaps(b, o, 16)).length + keepOut.filter((o) => overlaps(b, o, 10)).length;
			// A value must read as its own point's: nearer to its dot than to any other.
			const d = (k: number) => Math.hypot(Math.max(b.x0 - xs[k], 0, xs[k] - b.x1), Math.max(b.y0 - ys[k], 0, ys[k] - b.y1));
			const own = d(i);
			const stray = xs.some((_, k) => k !== i && d(k) < own) ? 1 : 0;
			const dotHits = dots.filter((d, k) => k !== i && overlaps(b, d, 4)).length + (overlaps(b, dots[i], 2) ? 1 : 0);
			const lineHits = samples.filter(([sx, sy]) => sx > b.x0 - 6 && sx < b.x1 + 6 && sy > b.y0 - 6 && sy < b.y1 + 6).length;
			const cost = labels * 1000 + dotHits * 100 + stray * 50 + lineHits;
			if (cost < bestCost) {
				bestCost = cost;
				best = [cx, by];
			}
			if (cost === 0) break;
		}
		out[i] = {x: best[0], y: best[1]};
		placed.push({x0: best[0] - w / 2, y0: best[1] - h, x1: best[0] + w / 2, y1: best[1]});
	});
	return out;
};

// Two or three bars whose labels are half a sentence: the label stands above its bar and the bar takes the whole width. Beside the bars
// such labels left them a third of the screen, thin, over an empty lower half (West Virginia, 2026-12-26).
const StackedBars: React.FC<{chart: ChartSpec; frame: number}> = ({chart, frame}) => {
	const max = Math.max(...chart.data.map((d) => d[1]), 1e-9);
	const n = chart.data.length;
	const rowH = Math.min(270, 620 / n);
	const barH = rowH * 0.4;
	const valueSize = Math.min(112, rowH * 0.42);
	const dec = decimalsOf(chart);
	const keep = keepsDecimals(chart);
	const longest = Math.max(...chart.data.map(([, v]) => fmt(v, chart.unit, dec, keep).length));
	const barMax = W - 150 - 120 - 30 - longest * valueSize * 0.5;
	const top = 285 + (590 - rowH * n) / 2;
	const hi = chart.highlight ?? 0;
	const reveal = chart.reveal ?? [];
	const n0 = n - reveal.length;
	const t0 = (i: number) => (i < n0 ? 22 + i * 10 : reveal[i - n0]);
	return (
		<>
			{chart.data.map(([label, value], i) => {
				const p = easeOut((frame - t0(i)) / (i < n0 ? 36 : 28));
				const w = (value / max) * barMax * p;
				const y = top + i * rowH;
				return (
					<g key={`${label}${i}`} opacity={clamp01((frame - t0(i) + 6) / 10)}>
						<text x={150} y={y + 44} fontFamily={body} fontWeight={700} fontSize={46} fill={colors.text}>
							{label}
						</text>
						<rect x={150} y={y + 70} width={w} height={barH} fill={i === hi ? colors.accent : '#8fa0c8'} />
						<text x={150 + w + 30} y={y + 70 + barH * 0.5 + valueSize * 0.36} fontFamily={display} fontSize={valueSize} fill={colors.text} opacity={clamp01((p - 0.6) / 0.3)}>
							{fmt(value, chart.unit, dec, keep)}
						</text>
					</g>
				);
			})}
		</>
	);
};

const Bars: React.FC<{chart: ChartSpec; frame: number}> = ({chart, frame}) => {
	if (!chart.ref && (chart.data.length <= 2 || (chart.data.length === 3 && Math.max(...chart.data.map(([label]) => label.length)) > 24))) {
		return <StackedBars chart={chart} frame={frame} />;
	}
	const refV = chart.ref ? chart.ref[0] : 0;
	const max = Math.max(...chart.data.map((d) => d[1]), refV, 1e-9);
	const n = chart.data.length;
	const rowH = Math.min(120, 500 / n);
	const labelSize = Math.min(44, rowH * 0.36);
	// Labels sit right-aligned before the bars: make room for the longest one (Inter bold, ~0.56 em per glyph),
	// so "Caspian, lost since 1996" does not run off the left edge.
	const longestLabel = Math.max(...chart.data.map(([label]) => label.length));
	const left = Math.min(860, Math.max(470, 180 + longestLabel * labelSize * 0.56));
	const dec = decimalsOf(chart);
	const keep = keepsDecimals(chart);
	// Leave room for the longest value label after the longest bar (display font ~0.5 em per glyph).
	const longest = Math.max(...chart.data.map(([, v]) => fmt(v, chart.unit, dec, keep).length));
	const barMax = Math.min(1180, W - 120 - left - 24 - longest * Math.min(74, rowH * 0.6) * 0.5);
	const barH = rowH * 0.66;
	const top = 320 + (500 - rowH * n) / 2;
	const hi = chart.highlight ?? 0;
	const reveal = chart.reveal ?? [];
	const n0 = n - reveal.length; // items on screen from the start
	const t0 = (i: number) => (i < n0 ? 22 + i * 10 : reveal[i - n0]);
	return (
		<>
			{chart.data.map(([label, value], i) => {
				const p = easeOut((frame - t0(i)) / (i < n0 ? 36 : 28));
				const w = (value / max) * barMax * p;
				const y = top + i * rowH;
				return (
					<g key={`${label}${i}`} opacity={clamp01((frame - t0(i) + 6) / 10)}>
						<text x={left - 30} y={y + barH * 0.72} fontFamily={body} fontWeight={700} fontSize={labelSize} fill={colors.text} textAnchor="end">
							{label}
						</text>
						<rect x={left} y={y} width={barMax} height={barH} fill={colors.panel} />
						<rect x={left} y={y} width={w} height={barH} fill={i === hi ? colors.accent : OTHER} />
						{/* The value appears whole as the bar lands: a label counting with the bar showed false figures
						    mid-count ("102 MIN BEFORE" passing through "62 MIN BEFORE"). */}
						<text x={left + w + 24} y={y + barH * 0.74} fontFamily={display} fontSize={Math.min(74, rowH * 0.6)} fill={colors.text} opacity={clamp01((p - 0.6) / 0.3)}>
							{fmt(value, chart.unit, dec, keep)}
						</text>
					</g>
				);
			})}
			{chart.ref ? (() => {
				const rx = left + (refV / max) * barMax;
				// A reference line near the longest bar sits close to the right edge: put its label on the left side of
				// the line when it would run out of the frame (Inter bold, ~0.56 em per glyph).
				const flip = rx + 14 + chart.ref[1].length * 32 * 0.56 > W - 60;
				return (
					<g opacity={clamp01((frame - 40 - n0 * 10) / 14)}>
						<line x1={rx} y1={top - 30} x2={rx} y2={top + rowH * n} stroke={REF} strokeWidth={4} strokeDasharray="14 10" />
						<text x={flip ? rx - 14 : rx + 14} y={top - 40} fontFamily={body} fontWeight={700} fontSize={32} fill={REF} textAnchor={flip ? 'end' : 'start'}>
							{chart.ref[1]}
						</text>
					</g>
				);
			})() : null}
		</>
	);
};

// A record of years as standing columns against its normal value: blue above it, warm below it (the rain map's two
// colours). Few years: every column has its number and its year. A long record: only round years, and the run that the
// story is about (focus) keeps its colours while the rest goes grey.
const WARM = '#d98846';
const Columns: React.FC<{chart: ChartSpec; frame: number}> = ({chart, frame}) => {
	const n = chart.data.length;
	const [normal, normalLabel] = chart.ref ?? [0, ''];
	const [x0, x1, base] = [200, 1720, 800];
	const max = Math.max(...chart.data.map(([, v]) => v), normal, 1e-9);
	const yOf = (v: number) => base - (v / max) * (n > 12 ? 390 : 430);
	const pitch = (x1 - x0) / n;
	const w = n > 12 ? Math.max(pitch - 3, 2) : pitch * 0.62;
	const few = n <= 12;
	const reveal = chart.reveal ?? [];
	const n0 = n - reveal.length;
	const t0 = (i: number) => (i < n0 ? 26 + i * (few ? 6 : 60 / n) : reveal[i - n0]);
	const labels = chart.data.map(([k]) => k);
	const [f0, f1] = chart.focus ? [labels.indexOf(chart.focus[0]), labels.indexOf(chart.focus[1])] : [0, n - 1];
	const grey = chart.focus ? clamp01((frame - t0(n - 1) - 14) / 18) : 0; // the rest steps back once the record is drawn
	const named = chart.stress ? easeOut((frame - chart.stress.at) / 16) : 0; // the columns the voice names now; the others step back
	const dec = decimalsOf(chart);
	const cx = (i: number) => x0 + (i + 0.5) * pitch;
	const line = easeOut((frame - 8) / 26);
	return (
		<>
			{chart.sides ? (
				<g opacity={clamp01((frame - 14) / 12)}>
					{chart.sides.map((s, k) => {
						const x = 150 + (k ? 60 + bodyWidth(chart.sides![0], 32) + 40 : 0);
						return (
							<g key={s}>
								<rect x={x} y={222} width={28} height={28} rx={5} fill={k ? WARM : BLUE} />
								<text x={x + 42} y={247} fontFamily={body} fontWeight={600} fontSize={32} fill={colors.text}>
									{s}
								</text>
							</g>
						);
					})}
				</g>
			) : null}
			{chart.unit.trim() ? (
				<text x={x1} y={247} fontFamily={body} fontWeight={600} fontSize={30} fill={colors.muted} textAnchor="end" opacity={clamp01((frame - 12) / 12)}>
					{chart.unit.trim()}
				</text>
			) : null}
			{chart.data.map(([label, v], i) => {
				const p = easeOut((frame - t0(i)) / 22);
				const y = yOf(v * p);
				const inRun = i >= f0 && i <= f1;
				const isNamed = !!chart.stress?.labels.includes(label);
				return (
					<g key={`${label}${i}`}>
						<rect x={cx(i) - w / 2} y={y} width={w} height={Math.max(base - y, 0)} rx={few ? 5 : 1.5} fill={v >= normal ? BLUE : WARM} opacity={(inRun ? 1 : 1 - 0.68 * grey) * (isNamed ? 1 : 1 - 0.66 * named)} />
						{/* The numbers stand in one row at the foot of the columns: above them they would cross the normal line. */}
						{few ? (
							<text
								x={cx(i)}
								y={base - yOf(v) > 90 ? base - 24 : yOf(v) - 18}
								fontFamily={display}
								fontSize={Math.min(68, pitch * 0.42) * (isNamed ? 1 + 0.16 * named : 1)}
								// Dark on the full colour, light once the column has stepped back: dark on a dimmed column could not be read.
								fill={base - yOf(v) > 90 ? interpolateColors(isNamed ? 0 : named, [0, 1], [colors.bg, colors.text]) : colors.text}
								textAnchor="middle"
								opacity={clamp01((p - 0.7) / 0.3) * (isNamed ? 1 : 1 - 0.4 * named)}
							>
								{num(v, dec)}
							</text>
						) : null}
						{few || Number(label) % 20 === 0 ? (
							<text x={cx(i)} y={base + 48} fontFamily={body} fontWeight={600} fontSize={few ? 36 : 30} fill={few ? colors.text : colors.muted} textAnchor="middle" opacity={clamp01((frame - (few ? t0(i) : 14)) / 10) * (isNamed ? 1 : 1 - 0.5 * named)}>
								{label}
							</text>
						) : null}
					</g>
				);
			})}
			<line x1={x0 - 20} y1={base} x2={x1 + 20} y2={base} stroke={colors.line} strokeWidth={3} />
			<line x1={x0 - 20} y1={yOf(normal)} x2={x0 - 20 + (x1 - x0 + 40) * line} y2={yOf(normal)} stroke={colors.text} strokeWidth={3} strokeDasharray="12 9" />
			<text x={x1 + 26} y={yOf(normal) - 14} fontFamily={body} fontWeight={700} fontSize={30} fill={colors.text} opacity={clamp01((frame - 24) / 12)}>
				{normalLabel.split(' ').map((t, k) => (
					<tspan key={k} x={x1 + 30} dy={k ? 34 : 0}>
						{t}
					</tspan>
				))}
			</text>
			{chart.focus && !few ? (
				<g opacity={grey}>
					<path d={`M${cx(f0) - w / 2},${yOf(max) - 24} v-14 H${cx(f1) + w / 2} v14`} fill="none" stroke={colors.text} strokeWidth={3} />
					<text x={(cx(f0) + cx(f1)) / 2} y={yOf(max) - 56} fontFamily={display} fontSize={60} fill={colors.text} textAnchor="middle">
						{`${chart.focus[0]}-${chart.focus[1]}`}
					</text>
				</g>
			) : null}
		</>
	);
};

const Line: React.FC<{chart: ChartSpec; frame: number}> = ({chart, frame}) => {
	const n = chart.data.length;
	// Year labels (1929, 1977, 1995 ...) sit on a true time axis, so 48 years do not look as short as 5.
	const years = chart.data.map(([label]) => (/^\d{4}$/.test(label) ? Number(label) : NaN));
	const timeAxis = n > 2 && years.every((y, i) => !Number.isNaN(y) && (i === 0 || y > years[i - 1]));
	const xs = chart.data.map((_, i) =>
		260 + (timeAxis ? (years[i] - years[0]) / Math.max(years[n - 1] - years[0], 1) : i / Math.max(n - 1, 1)) * 1400,
	);
	const vals = chart.data.map((d) => d[1]);
	const minV = Math.min(...vals, chart.ref ? chart.ref[0] : vals[0]);
	const hi = Math.max(...vals, chart.ref ? chart.ref[0] : vals[0]);
	// Lines show change: values far from zero (e.g. lake levels 540-640 m, or -26 to -29 m below the ocean) get a
	// baseline just under the minimum; positive series that come close to zero start at zero.
	const lo = minV >= 0 && minV < 0.4 * hi ? 0 : minV - 0.15 * (hi - minV);
	const yOf = (v: number) => 780 - ((v - lo) / Math.max(hi - lo, 1e-9)) * 430;
	const ys = vals.map(yOf);
	const pts = xs.map((x, i) => `${x},${ys[i]}`).join(' ');
	const seg = xs.slice(1).map((x, i) => Math.hypot(x - xs[i], ys[i + 1] - ys[i]));
	const len = seg.reduce((a, b) => a + b, 0);
	const reveal = chart.reveal ?? [];
	const n0 = n - reveal.length; // points drawn by the opening animation
	let q = easeOut((frame - 20) / (40 + 10 * n0)) * (n0 - 1);
	reveal.forEach((f) => {
		q += easeOut((frame - f) / 24);
	});
	const whole = Math.min(Math.floor(q), n - 1);
	const drawn = seg.slice(0, whole).reduce((a, b) => a + b, 0) + (whole < n - 1 ? (q - whole) * seg[whole] : 0);
	const hiIdx = chart.highlight ?? n - 1;
	const valueSize = n > 6 ? 44 : 56;
	const dec = decimalsOf(chart);
	const keep = keepsDecimals(chart);
	const labelX = spreadLabels(xs, chart.data.map(([label]) => bodyWidth(label, 34)), 22, 170, 1750);
	const texts = vals.map((v) => num(v, dec, keep));
	const sizes = vals.map((_, i) => (i === hiIdx ? valueSize + 14 : valueSize));
	const unitBox: Box[] = chart.unit.trim() ? [{x0: 1720 - bodyWidth(chart.unit.trim(), 30), y0: 222, x1: 1720, y1: 256}] : [];
	const refBox: Box[] = chart.ref ? [{x0: 210, y0: yOf(chart.ref[0]) + 10, x1: 210 + bodyWidth(chart.ref[1], 32), y1: yOf(chart.ref[0]) + 46}] : [];
	const at = placeValues(xs, ys, texts, sizes, Math.min(Math.max(hiIdx, 0), n - 1), [...unitBox, ...refBox], 788);
	return (
		<>
			{chart.unit.trim() ? (
				<text x={1720} y={250} fontFamily={body} fontWeight={600} fontSize={30} fill={colors.muted} textAnchor="end" opacity={clamp01((frame - 12) / 12)}>
					{chart.unit.trim()}
				</text>
			) : null}
			<line x1={200} y1={800} x2={1720} y2={800} stroke={colors.line} strokeWidth={3} />
			{chart.ref ? (
				<g opacity={clamp01((frame - 10) / 14)}>
					<line x1={200} y1={yOf(chart.ref[0])} x2={1720} y2={yOf(chart.ref[0])} stroke={REF} strokeWidth={4} strokeDasharray="14 10" />
					<text x={210} y={yOf(chart.ref[0]) + 44} fontFamily={body} fontWeight={700} fontSize={32} fill={REF}>
						{chart.ref[1]}
					</text>
				</g>
			) : null}
			<polyline points={pts} fill="none" stroke={colors.accent} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len - drawn} />
			{chart.data.map(([label, value], i) => {
				// A point fades in as the line reaches it and stays fully drawn (the last one used to stop at half opacity).
				const shown = clamp01((q - (i - 0.2)) / 0.2) * clamp01((frame - 16) / 10);
				const big = i === hiIdx;
				return (
					<g key={`${label}${i}`} opacity={shown}>
						<circle cx={xs[i]} cy={ys[i]} r={big ? 17 : 12} fill={big ? colors.accent : colors.text} />
						<text x={at[i].x} y={at[i].y} fontFamily={display} fontSize={sizes[i]} fill={colors.text} textAnchor="middle">
							{texts[i]}
						</text>
						{/* A tick marks the year's true place; its label may sit a little aside when years are close. */}
						<line x1={xs[i]} y1={800} x2={xs[i]} y2={812} stroke={colors.muted} strokeWidth={3} />
						<text x={labelX[i]} y={850} fontFamily={body} fontWeight={500} fontSize={34} fill={colors.muted} textAnchor="middle">
							{label}
						</text>
					</g>
				);
			})}
		</>
	);
};

// Two measures over the same years, each on its own scale from zero (no axis numbers: every point carries its value).
// The name and the years of each line stand in the line's own colour; a value sits on the side away from the other line.
const TwoLines: React.FC<{chart: ChartSpec; frame: number}> = ({chart, frame}) => {
	const second = chart.second!;
	const start2 = chart.reveal?.[0] ?? 60;
	const all = [...chart.data, ...second.data].map(([y]) => Number(y));
	const y0 = Math.min(...all);
	const y1 = Math.max(...all);
	const lineOf = (unit: string, data: [string, number][], hi: number, color: string, from: number, height: number) => {
		const max = Math.max(...data.map((d) => d[1]));
		const pts = data.map(([y, v]) => [260 + ((Number(y) - y0) / Math.max(y1 - y0, 1)) * 1400, 770 - (v / max) * height] as const);
		return {unit, data, hi, color, from, pts};
	};
	const series = [
		lineOf(chart.unit, chart.data, chart.highlight ?? 0, colors.accent, 20, 400),
		lineOf(second.unit, second.data, second.highlight ?? second.data.length - 1, BLUE, start2, 300),
	];
	// Height of a line at x, or null outside its years.
	const heightAt = (pts: (readonly [number, number])[], x: number) => {
		const i = pts.findIndex((p, k) => k > 0 && pts[k - 1][0] <= x && x <= p[0]);
		return i < 0 ? null : pts[i - 1][1] + ((x - pts[i - 1][0]) / Math.max(pts[i][0] - pts[i - 1][0], 1e-9)) * (pts[i][1] - pts[i - 1][1]);
	};
	return (
		<>
			<line x1={200} y1={790} x2={1720} y2={790} stroke={colors.line} strokeWidth={3} />
			{series.map((s, si) => {
				const seg = s.pts.slice(1).map((p, i) => Math.hypot(p[0] - s.pts[i][0], p[1] - s.pts[i][1]));
				const len = seg.reduce((a, b) => a + b, 0);
				// The first line draws slowly while its years are spoken, up to the second line's entrance.
				const took = si === 0 ? Math.min(240, Math.max(70, start2 - 50)) : 90;
				const drawn = len * easeOut((frame - s.from) / took);
				const dec = s.data.some(([, v]) => !Number.isInteger(v)) ? 1 : 0;
				const intro = clamp01((frame - s.from + 6) / 12);
				const yearX = spreadLabels(s.pts.map((p) => p[0]), s.data.map(([y]) => bodyWidth(y, 32)), 20, 170, 1750);
				return (
					<g key={s.unit}>
						<g opacity={intro}>
							<rect x={150 + si * 620} y={238} width={64} height={9} fill={s.color} />
							<text x={232 + si * 620} y={256} fontFamily={body} fontWeight={700} fontSize={40} fill={s.color}>
								{s.unit}
							</text>
						</g>
						<polyline points={s.pts.map((p) => p.join(',')).join(' ')} fill="none" stroke={s.color} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len - drawn} opacity={frame >= s.from ? 1 : 0} />
						{s.data.map(([y, v], i) => {
							const along = seg.slice(0, i).reduce((a, b) => a + b, 0);
							const shown = clamp01((drawn - along + 40) / 40) * clamp01((frame - s.from + 2) / 8);
							const big = i === s.hi;
							const [px, py] = s.pts[i];
							const other = heightAt(series[1 - si].pts, px);
							const below = other !== null && other < py && py + 56 < 770;
							return (
								<g key={y} opacity={shown}>
									<circle cx={px} cy={py} r={big ? 17 : 11} fill={s.color} />
									<text x={px} y={below ? py + (big ? 76 : 56) : py - 32} fontFamily={display} fontSize={big ? 72 : 46} fill={colors.text} textAnchor="middle">
										{num(v, dec)}
									</text>
									<text x={yearX[i]} y={838 + si * 42} fontFamily={body} fontWeight={600} fontSize={32} fill={s.color} textAnchor="middle">
										{y}
									</text>
								</g>
							);
						})}
					</g>
				);
			})}
		</>
	);
};

export const ChartScene: React.FC<{chart: ChartSpec; backdrop?: BackdropSpec | null}> = ({chart, backdrop}) => {
	const frame = useCurrentFrame();
	return (
		<AbsoluteFill style={{backgroundColor: colors.bg}}>
			<CardGround backdrop={backdrop} glow="radial-gradient(ellipse at 30% 20%, rgba(245,166,35,0.07), transparent 60%)" />
			<CardDrift>
			<svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
				<Title text={chart.title} p={easeOut((frame - 4) / 18)} />
				<rect x={150} y={190} width={220 * easeOut((frame - 8) / 24)} height={6} fill={colors.accent} />
				{chart.second ? <TwoLines chart={chart} frame={frame} /> : chart.type === 'columns' ? <Columns chart={chart} frame={frame} /> : chart.type === 'line' ? <Line chart={chart} frame={frame} /> : <Bars chart={chart} frame={frame} />}
			</svg>
			</CardDrift>
		</AbsoluteFill>
	);
};
