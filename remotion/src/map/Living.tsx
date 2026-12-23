import React from 'react';
import {body, clamp01, colors, display, easeOut} from '../theme';
import {H, W, pathOf, type Ring, type Xf} from './geometry';
import type {LivingEl} from './types';

// The living map (user, 2026-12-22): areas change colour while the years run - red = fewer than in the first year,
// teal = more - and a panel beside the map carries the year, the total and its curve. Data: pipeline/maps.py _living.
const SAME = [236, 229, 210];
const LESS = [198, 40, 34];
const MORE = [17, 148, 136];
const INK = 'rgba(12,18,28,0.95)';
// look "lights": people per square mile from 20 (dark) to 10,000 (bright), one step for every factor (logarithm).
const GLOW: [number, number[]][] = [
	[0, [15, 19, 34]],
	[0.3, [54, 35, 30]],
	[0.5, [118, 63, 27]],
	[0.65, [192, 106, 31]],
	[0.8, [248, 172, 54]],
	[1, [255, 240, 192]],
];
const lit = (density: number) => clamp01((Math.log10(Math.max(1, density)) - Math.log10(20)) / (4 - Math.log10(20)));
const glow = (t: number) => {
	let i = 1;
	while (i < GLOW.length - 1 && GLOW[i][0] < t) i++;
	const [[t0, a], [t1, b]] = [GLOW[i - 1], GLOW[i]];
	return `rgb(${a.map((c, k) => Math.round(c + (b[k] - c) * clamp01((t - t0) / (t1 - t0)))).join(',')})`;
};

// The year at a frame: straight from key to key ([frame, year] pairs).
export const livingYear = (el: LivingEl, frame: number) => {
	const k = el.keys;
	if (frame <= k[0][0]) return k[0][1];
	for (let i = 1; i < k.length; i++) {
		if (frame < k[i][0]) return k[i - 1][1] + ((frame - k[i - 1][0]) / (k[i][0] - k[i - 1][0])) * (k[i][1] - k[i - 1][1]);
	}
	return k[k.length - 1][1];
};
const at = (years: number[], v: number[], y: number) => {
	let i = 1;
	while (i < years.length - 1 && years[i] < y) i++;
	const t = clamp01((y - years[i - 1]) / (years[i] - years[i - 1]));
	return v[i - 1] + (v[i] - v[i - 1]) * t;
};
const colorOf = (ratio: number, full: number) => {
	const t = Math.min(1, Math.abs(ratio - 1) / full);
	const to = ratio < 1 ? LESS : MORE;
	return `rgb(${SAME.map((c, k) => Math.round(c + (to[k] - c) * t)).join(',')})`;
};

export const LivingAreas: React.FC<{el: LivingEl; items: {v: number[]; rings: Ring[]}[]; xf: Xf; offsets: number[]; frame: number; fade: number; s: number}> = ({el, items, xf, offsets, frame, fade, s}) => {
	const y = livingYear(el, frame);
	if (el.look === 'lights') {
		const areas = items.map((it) => ({d: pathOf(it.rings, xf, offsets, true), t: lit(at(el.years, it.v, y))}));
		return (
			<g opacity={fade * easeOut((frame - el.in) / 14)}>
				<rect x={0} y={0} width={W} height={H} fill="rgb(6,9,18)" fillOpacity={0.8} />
				{areas.map((a, k) => (
					<path key={k} d={a.d} fill={glow(a.t)} fillOpacity={0.96} stroke="rgba(4,7,14,0.7)" strokeWidth={0.9 * s} strokeLinejoin="round" />
				))}
				{/* The bright towns shine a little over their borders, as on a photograph taken at night. */}
				<g style={{filter: `blur(${(9 * s).toFixed(1)}px)`, mixBlendMode: 'screen'}} opacity={0.5}>
					{areas.map((a, k) => (a.t > 0.6 ? <path key={k} d={a.d} fill={glow(a.t)} /> : null))}
				</g>
			</g>
		);
	}
	return (
		<g opacity={fade * easeOut((frame - el.in) / 14)}>
			{items.map((it, k) => (
				<path key={k} d={pathOf(it.rings, xf, offsets, true)} fill={colorOf(at(el.years, it.v, y) / it.v[0], el.full)} fillOpacity={0.9} stroke={INK} strokeWidth={3.2 * s} strokeLinejoin="round" />
			))}
		</g>
	);
};

const PW = 660;
const PX = (side: LivingEl['side']) => (side === 'left' ? 70 : W - 70 - PW);
const PY = 215;
const PH = 700;
export const livingBox = (side: LivingEl['side']): [number, number, number, number] => [PX(side) - 16, PY - 16, PX(side) + PW + 16, PY + PH + 16];

// Between two counts the number is an estimate along the line, so it is shown rounded.
const rounded = (v: number) => {
	const step = v >= 1e6 ? 1e4 : v >= 1e4 ? 100 : v >= 1000 ? 10 : 1;
	return (Math.round(v / step) * step).toLocaleString('en-US');
};

export const LivingPanel: React.FC<{el: LivingEl; frame: number; fade: number}> = ({el, frame, fade}) => {
	const y = livingYear(el, frame);
	const [y0, y1] = [el.years[0], el.years[el.years.length - 1]];
	const [lo, hi] = [Math.min(...el.total), Math.max(...el.total)];
	const [cx0, cx1, cy0, cy1] = [70, PW - 70, 372, 236]; // the curve's box inside the panel
	const px = (yr: number) => cx0 + ((yr - y0) / (y1 - y0)) * (cx1 - cx0);
	const py = (v: number) => cy0 - ((v - lo) / Math.max(1e-9, hi - lo)) * (cy0 - cy1);
	const passed = el.years.filter((v) => v <= y);
	const total = at(el.years, el.total, y);
	const [dx, dy] = [px(y), py(total)];
	const line = [...passed.map((v) => [px(v), py(at(el.years, el.total, v))]), [dx, dy]].map((p) => p.map((n) => n.toFixed(1)).join(' ')).join('L');
	const inP = easeOut((frame - el.in) / 14);
	const chip = (x: number, c: number[], text: string) => (
		<g>
			<rect x={x} y={648} width={26} height={26} rx={5} fill={`rgb(${c.join(',')})`} />
			<text x={x + 38} y={670} fontFamily={body} fontWeight={700} fontSize={23} letterSpacing={1} fill={colors.text}>
				{text}
			</text>
		</g>
	);
	return (
		<svg width={PW} height={PH} viewBox={`0 0 ${PW} ${PH}`} style={{position: 'absolute', left: PX(el.side), top: PY, opacity: fade * inP, transform: `translateX(${(1 - inP) * (el.side === 'left' ? -30 : 30)}px)`}}>
			<rect x={0} y={0} width={PW} height={PH} rx={22} fill="rgba(8,12,22,0.9)" />
			<text x={PW / 2} y={68} textAnchor="middle" fontFamily={display} fontSize={50} letterSpacing={2} fill={colors.text}>
				{el.title.toUpperCase()}
			</text>
			<line x1={cx0} y1={cy0 + 30} x2={cx1} y2={cy0 + 30} stroke={colors.line} strokeWidth={3} />
			<path d={`M${line}`} fill="none" stroke={colors.accent} strokeWidth={8} strokeLinejoin="round" strokeLinecap="round" />
			{passed.map((v) => (
				<circle key={v} cx={px(v)} cy={py(at(el.years, el.total, v))} r={6} fill={colors.text} />
			))}
			<circle cx={dx} cy={dy} r={13} fill={colors.text} stroke={colors.accent} strokeWidth={5} />
			{/* The number keeps one place under the heading: beside the moving dot it covered the curve. */}
			<text x={PW / 2} y={186} textAnchor="middle" fontFamily={display} fontSize={112} letterSpacing={3} fill={colors.text} style={{fontVariantNumeric: 'tabular-nums'}}>
				{rounded(total)}
			</text>
			<text x={PW / 2} y={610} textAnchor="middle" fontFamily={display} fontSize={236} letterSpacing={6} fill={colors.accent} style={{fontVariantNumeric: 'tabular-nums'}}>
				{Math.floor(y + 1e-6)}
			</text>
			{el.look === 'lights' ? (
				<g fontFamily={body} fontWeight={700} fontSize={22} letterSpacing={1} fill={colors.text}>
					<defs>
						<linearGradient id="livingGlow" x1="0" x2="1" y1="0" y2="0">
							{GLOW.map(([t]) => (
								<stop key={t} offset={t} stopColor={glow(t)} />
							))}
						</linearGradient>
					</defs>
					<rect x={cx0} y={634} width={cx1 - cx0} height={20} rx={10} fill="url(#livingGlow)" stroke="rgba(255,255,255,0.35)" strokeWidth={1.5} />
					<text x={cx0} y={683}>
						20
					</text>
					<text x={PW / 2} y={683} textAnchor="middle">
						PEOPLE A SQUARE MILE
					</text>
					<text x={cx1} y={683} textAnchor="end">
						10,000
					</text>
				</g>
			) : (
				<>
					{chip(cx0, LESS, `FEWER THAN ${y0}`)}
					{chip(cx0 + 320, MORE, 'MORE')}
				</>
			)}
		</svg>
	);
};
