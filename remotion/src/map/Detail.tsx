import React, {useMemo} from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {body, clamp01, colors} from '../theme';
import {decode, pathOf, S, W, H, type Ring, type Xf} from './geometry';
import type {DetailData, NightSpec, Raster} from './types';

// What a finished map gets on top (pipeline/detail.py): roads and towns, so that a wide map shows where people live, and golden lights at
// night, one for every hundred people (the user, 27 Dec 2026: a map that is one green field says nothing; the golden light of the San Luis
// road net was "çok güzel" and has to come back).
const ease = (a: number, b: number, t: number) => {
	const u = clamp01((t - a) / Math.max(1e-6, b - a));
	return u * u * (3 - 2 * u);
};
const FALL = 26; // frames until it is night
const DAWN = 34; // ... and until it is day again
const FAR: [number, number] = [19, 25]; // degrees: on a map of the whole country the towns of one region would be a square of dots (West Virginia 0:20)
const CLOSE: [number, number] = [4.6, 3.4]; // degrees: between them the roads of the wide map hand over to those of the close one

export const nightAt = (d: DetailData | undefined, frame: number) =>
	Math.max(0, ...(d?.nights ?? []).map((n) => ease(n.from - FALL / 2, n.from + FALL / 2, frame) * (n.to === null ? 1 : 1 - ease(n.to - 4, n.to + DAWN, frame))));

const Night: React.FC<{n: NightSpec; xf: Xf; frame: number; place: (r: Raster, xf: Xf) => React.CSSProperties; bottom: number}> = ({n, xf, frame, place, bottom}) => {
	const dark = ease(n.from - FALL / 2, n.from + FALL / 2, frame) * (n.to === null ? 1 : 1 - ease(n.to - 4, n.to + DAWN, frame));
	if (dark <= 0) return null;
	const words = n.note ? ease(n.noteAt, n.noteAt + 10, frame) * (n.to === null ? 1 : 1 - ease(n.to - 6, n.to + 6, frame)) : 0;
	return (
		<>
			<AbsoluteFill style={{backgroundColor: '#050915', opacity: 0.94 * dark}} />
			<AbsoluteFill style={{mixBlendMode: 'screen'}}>
				{n.sets.flatMap((set, k) =>
					set.src.map((src, i) => {
						const on = clamp01((frame - set.from - i * set.step) / 9) * dark;
						if (on <= 0) return null;
						const breath = 0.95 + 0.05 * Math.sin(frame / 13 + i * 1.9 + k);
						return <Img key={src} src={staticFile(`media/${src}`)} style={{...place({src, x0: set.box[0], y0: set.box[1], x1: set.box[2], y1: set.box[3], px: set.px, layer: 'night'} as Raster, xf), opacity: on * breath}} />;
					}),
				)}
			</AbsoluteFill>
			{words > 0 ? (
				<div style={{position: 'absolute', left: 74, ...(n.top ? {top: 66} : {bottom}), display: 'flex', alignItems: 'center', gap: 16, opacity: words}}>
					<div style={{width: 13, height: 13, borderRadius: 7, backgroundColor: '#ffe9b4', boxShadow: `0 0 16px 6px ${colors.accent}`}} />
					<div style={{fontFamily: body, fontWeight: 700, fontSize: 30, letterSpacing: 1.2, color: colors.text, textShadow: '0 2px 10px rgba(0,0,0,0.9)'}}>{n.note}</div>
				</div>
			) : null}
		</>
	);
};

const LOOK = {I: [3.1, 0.8], U: [2.0, 0.62], S: [1.3, 0.5]} as const;

export const DetailOnMap: React.FC<{d: DetailData; q: number; xf: Xf; span: number; offsets: number[]; frame: number; place: (r: Raster, xf: Xf) => React.CSSProperties; bottom: number; quiet: number}> = ({d, q, xf, span, offsets, frame, place, bottom, quiet}) => {
	const roads = useMemo(() => (['wide', 'close'] as const).map((lv) => (['S', 'U', 'I'] as const).map((c) => ({c, r: (d.roads?.[lv] ?? []).filter((x) => x.c === c).map((x): Ring => decode(x.p, q))}))), [d, q]);
	const near = clamp01((CLOSE[0] - span) / (CLOSE[0] - CLOSE[1]));
	const night = nightAt(d, frame);
	const show = (1 - quiet) * clamp01((FAR[1] - span) / (FAR[1] - FAR[0]));
	return (
		<>
			{(d.nights ?? []).map((n, i) => (
				<Night key={i} n={n} xf={xf} frame={frame} place={place} bottom={bottom} />
			))}
			<svg width={W} height={H} style={{position: 'absolute', opacity: show}}>
				{roads.map((classes, lv) => {
					const on = lv ? near : 1 - near;
					if (on <= 0) return null;
					return (
						<g key={lv} opacity={on} fill="none" strokeLinejoin="round" strokeLinecap="round">
							{classes.map(({c, r}) => {
								if (!r.length) return null;
								const p = pathOf(r, xf, offsets, false);
								const [w, o] = LOOK[c];
								return (
									<g key={c}>
										{night < 1 ? <path d={p} stroke="rgba(28,20,8,0.55)" strokeWidth={(w + 2) * S} opacity={1 - night} /> : null}
										<path d={p} stroke={night > 0.5 ? '#ffb545' : '#fff0c4'} strokeWidth={w * S} opacity={o * (1 - 0.62 * night)} />
									</g>
								);
							})}
						</g>
					);
				})}
				{night < 1
					? (d.dots ?? []).map(([x, y, r, lv], i) => {
							const on = (lv ? near : 1 - near) * (1 - night);
							const [sx, sy] = [x * xf.k + xf.ox, y * xf.k + xf.oy];
							if (on <= 0 || sx < -9 || sx > W + 9 || sy < -9 || sy > H + 9) return null;
							return <circle key={i} cx={sx.toFixed(1)} cy={sy.toFixed(1)} r={r * S} fill="#fff3d2" stroke="rgba(28,20,8,0.75)" strokeWidth={1.5 * S} opacity={on} />;
						})
					: null}
			</svg>
		</>
	);
};
