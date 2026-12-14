import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Graticule} from '../components/Graticule';
import {body, clamp01, colors, easeOut} from '../theme';
import type {ProfileSpec} from '../types';

// Cross-section (2026-12-13 style study): the ground along a straight line, seen from the side, drawn from left to right
// like a pen cutting through the hills. Heights come from USGS 3DEP (pipeline/run.py profile_spec) and are exaggerated
// by spec.exaggerate, which the corner note says. Names stand on thin lines over their spot, like the map's pins.
const X0 = 140;
const X1 = 1780;
const BASE = 900; // bottom of the earth band
const UNDER = 130; // px of earth under the lowest ground
const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const START = 8; // frames before the pen starts

const niceStep = (range: number, want: number) => {
	const raw = range / want;
	const p = Math.pow(10, Math.floor(Math.log10(raw)));
	return [1, 2, 2.5, 5, 10].map((k) => k * p).find((s) => s >= raw) ?? 10 * p;
};

export const ProfileScene: React.FC<{spec: ProfileSpec}> = ({spec}) => {
	const frame = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	const hpx = (X1 - X0) / spec.lengthKm; // px per km
	const vpx = (hpx / 1000) * spec.exaggerate; // px per metre of height
	const yOf = (e: number) => BASE - UNDER - (e - spec.min) * vpx;
	const xOf = (km: number) => X0 + km * hpx;
	const pts = useMemo(() => spec.km.map((k, i) => [X0 + k * hpx, BASE - UNDER - (spec.elev[i] - spec.min) * vpx] as const), [spec, hpx, vpx]);
	const ground = pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`).join('');
	const fill = `${ground}L${X1},${BASE}L${X0},${BASE}Z`;

	const p = easeInOut(clamp01((frame - START) / Math.max(1, spec.draw)));
	const head = X0 + (X1 - X0) * p;
	// Height of the ground at the pen (for its dot).
	const k = Math.min(pts.length - 1, Math.max(0, Math.round(p * (pts.length - 1))));
	const headY = pts[k][1];
	const flood = useMemo(() => floodOf(spec), [spec]);
	const rainAge = frame - (START + spec.draw + 6);
	const level = flood ? flood.metres * easeInOut(clamp01((rainAge - 24) / Math.max(30, durationInFrames - START - spec.draw - 70))) : 0;
	const push = 1 + 0.035 * easeOut(frame / Math.max(1, durationInFrames));
	const ui = clamp01((frame - 2) / 12);

	const eStep = niceStep(spec.max - spec.min, 4);
	const eTicks: number[] = [];
	for (let e = Math.ceil(spec.min / eStep) * eStep; e <= spec.max + 1e-6; e += eStep) eTicks.push(e);
	const kStep = niceStep(spec.lengthKm, 6);
	const kTicks: number[] = [];
	for (let d = 0; d <= spec.lengthKm + 1e-6; d += kStep) kTicks.push(d);

	return (
		<AbsoluteFill style={{backgroundColor: colors.bg}}>
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, rgba(80,120,170,0.16), transparent 65%)'}} />
			<Graticule />
			<AbsoluteFill style={{transform: `scale(${push})`, transformOrigin: '50% 60%'}}>
				<svg width={1920} height={1080} style={{position: 'absolute'}}>
					<defs>
						<linearGradient id="pfEarth" x1="0" y1="0" x2="0" y2="1">
							<stop offset="0" stopColor="#8f8a55" />
							<stop offset="0.22" stopColor="#6d5b3a" />
							<stop offset="1" stopColor="#2a2119" />
						</linearGradient>
						<clipPath id="pfPen">
							<rect x={0} y={0} width={head} height={1080} />
						</clipPath>
					</defs>
					{/* height lines with their values (left) */}
					{eTicks.map((e) => (
						<g key={`e${e}`} opacity={0.55 * ui}>
							<line x1={X0} x2={X1} y1={yOf(e)} y2={yOf(e)} stroke="#9aa4bd" strokeOpacity={0.28} strokeWidth={1.5} strokeDasharray="6 10" />
							<text x={X0 - 18} y={yOf(e) + 8} textAnchor="end" fontFamily={body} fontWeight={600} fontSize={22} fill={colors.muted}>
								{`${Math.round(e).toLocaleString('en-US')} M`}
							</text>
						</g>
					))}
					<g clipPath="url(#pfPen)">
						<path d={fill} fill="url(#pfEarth)" />
						{/* the surface: dark halo, then a bright line */}
						<path d={ground} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={9} strokeLinejoin="round" />
						<path d={ground} fill="none" stroke="#f4f1ea" strokeWidth={3.5} strokeLinejoin="round" />
					</g>
					{/* illustration: rain runs down both slopes, then the water rises over the valley floor */}
					{flood && rainAge > 0 ? (
						<g opacity={clamp01(rainAge / 10)}>
							<clipPath id="pfWater">
								<path d={`${ground}L${X1},0L${X0},0Z`} />
							</clipPath>
							{flood.slopes.map((s, i) => (
								<path key={i} d={s.map((j, n) => `${n ? 'L' : 'M'}${pts[j][0].toFixed(1)},${(pts[j][1] - 5).toFixed(1)}`).join('')} fill="none" stroke="#7cc4f2" strokeWidth={6} strokeLinecap="round" strokeDasharray="26 34" strokeDashoffset={-rainAge * 7} opacity={0.9} />
							))}
							<rect x={pts[flood.left][0]} width={pts[flood.right][0] - pts[flood.left][0]} y={yOf(spec.elev[flood.index] + level)} height={Math.max(0, level * vpx) + 4} fill="#3d9ff0" opacity={0.95} clipPath="url(#pfWater)" />
							{/* the water's surface, so a few metres of depth read at a glance */}
							{level > 0.3 ? (
								<rect x={pts[flood.left][0]} width={pts[flood.right][0] - pts[flood.left][0]} y={yOf(spec.elev[flood.index] + level) - 3} height={6} fill="#d8f1ff" clipPath="url(#pfWater)" />
							) : null}
							{/* rain over the whole slice (fixed pattern, looping) */}
							<g clipPath="url(#pfWater)" stroke="#a9d8ff" strokeLinecap="round">
								{RAIN.map(([rx, ry, rl], i) => {
									const y = ((ry + (frame * (15 + rl * 8)) / 1000) % 1) * 1000 - 60;
									const x = X0 + rx * (X1 - X0) - y * 0.12;
									return <line key={i} x1={x} y1={y} x2={x - 5 - 5 * rl} y2={y + 40 + 40 * rl} strokeWidth={2.5} opacity={0.2 + 0.28 * rl} />;
								})}
							</g>
						</g>
					) : null}
					{p > 0 && p < 1 ? <circle cx={head} cy={headY} r={9} fill={colors.accent} stroke="#ffffff" strokeWidth={3} /> : null}
					{/* distance ticks under the earth band */}
					<g opacity={0.8 * ui}>
						<line x1={X0} x2={X1} y1={BASE} y2={BASE} stroke="#9aa4bd" strokeOpacity={0.5} strokeWidth={2} />
						{kTicks.map((d) => (
							<g key={`k${d}`}>
								<line x1={xOf(d)} x2={xOf(d)} y1={BASE} y2={BASE + 12} stroke="#9aa4bd" strokeOpacity={0.6} strokeWidth={2} />
								<text x={xOf(d)} y={BASE + 42} textAnchor="middle" fontFamily={body} fontWeight={600} fontSize={22} fill={colors.muted}>
									{`${Number(d.toFixed(2))} KM`}
								</text>
							</g>
						))}
					</g>
					{/* names on their spots, once the pen has passed them */}
					{spec.marks.map((m) => {
						const x = xOf(m.km);
						const age = frame - (START + spec.draw * invEase((x - X0) / (X1 - X0)));
						if (age < 0) return null;
						const a = clamp01(age / 8);
						const y = yOf(m.elev);
						const top = y - 96 * easeOut(age / 10);
						return (
							<g key={m.text} opacity={a}>
								<line x1={x} x2={x} y1={y - 6} y2={top} stroke="rgba(0,0,0,0.6)" strokeWidth={5} />
								<line x1={x} x2={x} y1={y - 6} y2={top} stroke="#ffffff" strokeWidth={2.2} />
								<circle cx={x} cy={y} r={6} fill="#ffffff" stroke="rgba(0,0,0,0.6)" strokeWidth={2} />
								<text x={x} y={top - 14} textAnchor="middle" fontFamily={body} fontWeight={700} fontSize={27} letterSpacing={2.6} fill="#ffffff" stroke="rgba(8,10,18,0.85)" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">
									{m.text.toUpperCase()}
								</text>
							</g>
						);
					})}
				</svg>
			</AbsoluteFill>
			{/* fixed UI: title, end labels, the exaggeration note */}
			<svg width={1920} height={1080} style={{position: 'absolute', opacity: ui}}>
				{spec.title ? (
					<>
						<rect x={X0} y={98} width={10} height={46} fill={colors.accent} />
						<text x={X0 + 28} y={136} fontFamily={body} fontWeight={700} fontSize={38} letterSpacing={4} fill="#ffffff">
							{spec.title.toUpperCase()}
						</text>
					</>
				) : null}
				{spec.labelFrom ? (
					<text x={X0} y={BASE + 84} fontFamily={body} fontWeight={700} fontSize={24} letterSpacing={3} fill="#ffffff" opacity={0.85}>
						{`◀ ${spec.labelFrom.toUpperCase()}`}
					</text>
				) : null}
				{spec.labelTo ? (
					<text x={X1} y={BASE + 84} textAnchor="end" fontFamily={body} fontWeight={700} fontSize={24} letterSpacing={3} fill="#ffffff" opacity={0.85}>
						{`${spec.labelTo.toUpperCase()} ▶`}
					</text>
				) : null}
				{spec.exaggerate > 1 ? (
					<text x={X1} y={136} textAnchor="end" fontFamily={body} fontWeight={600} fontSize={22} letterSpacing={2} fill={colors.muted}>
						{`HEIGHTS ×${spec.exaggerate}`}
					</text>
				) : null}
				{flood ? (
					<text x={X1} y={spec.exaggerate > 1 ? 168 : 136} textAnchor="end" fontFamily={body} fontWeight={600} fontSize={22} letterSpacing={2} fill={colors.muted}>
						RAIN AND WATER: ILLUSTRATION
					</text>
				) : null}
			</svg>
		</AbsoluteFill>
	);
};

// Rain drops: place across, start height and length (0-1), from a fixed sequence so every frame and render agree.
const RAIN = Array.from({length: 130}, (_, i) => [(i * 0.618034 + 0.05) % 1.12, (i * 0.414214) % 1, (i * 0.732051) % 1] as const);

// The flooded valley: the ridge tops on both sides of its lowest sample (the highest ground within 900 m, where the rain
// starts) and the span the risen water can cover.
const floodOf = (spec: ProfileSpec) => {
	if (!spec.flood) return null;
	const {index, metres} = spec.flood;
	const top = (dir: 1 | -1) => {
		let best = index;
		for (let i = index; i >= 0 && i < spec.elev.length && Math.abs(spec.km[i] - spec.km[index]) <= 0.9; i += dir) if (spec.elev[i] > spec.elev[best]) best = i;
		return best;
	};
	const edge = (dir: 1 | -1) => {
		let i = index;
		while (i + dir >= 0 && i + dir < spec.elev.length && spec.elev[i + dir] < spec.elev[index] + metres) i += dir;
		return Math.min(spec.elev.length - 1, Math.max(0, i + dir));
	};
	const run = (from: number) => {
		const s: number[] = [];
		for (let i = from; i !== index; i += from < index ? 1 : -1) s.push(i);
		return s.concat(index);
	};
	return {index, metres, left: edge(-1), right: edge(1), slopes: [run(top(-1)), run(top(1))].filter((s) => s.length > 1)};
};

// The pen's progress follows easeInOut: the frame share at which it reaches a given share of the line.
const invEase = (target: number) => {
	let lo = 0;
	let hi = 1;
	for (let i = 0; i < 30; i++) {
		const mid = (lo + hi) / 2;
		if (easeInOut(mid) < target) lo = mid;
		else hi = mid;
	}
	return (lo + hi) / 2;
};
