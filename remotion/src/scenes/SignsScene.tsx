import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {CardDrift} from '../components/CardDrift';
import {Graticule} from '../components/Graticule';
import {ICONS} from '../map/icons';
import {clamp01, colors, display, easeOut} from '../theme';
import type {SignsSpec} from '../types';

// A row of round signs that fills up as the story goes on (New Jersey, 2026-12-23). Each sign comes on the word that names it, a stamp
// lands on the word that judges it; places nobody has filled yet wait with a question mark. A sign with a count is a group of figures,
// and beside such a group one person is one figure too, not a round sign.
const TINT = {accent: colors.accent, red: '#ff5a52', teal: '#38c6b4', blue: '#5aa9ff', white: '#f4f1ea'} as const;
const R = 122; // radius of a sign
const FIG = 104; // one figure of a group
const MID = 440; // height of the row's middle

type S = SignsSpec['signs'][number];
const colsOf = (n: number) => (n <= 4 ? n : Math.ceil(n / 2));
const widthOf = (s: S, figures: boolean) => (figures ? Math.max(2 * R, colsOf(s.count) * FIG) : 2 * R);

const Icon: React.FC<{name: string; size: number; color: string; width?: number}> = ({name, size, color, width = 1.6}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" dangerouslySetInnerHTML={{__html: ICONS[name] ?? ''}} />
);

const Stamp: React.FC<{text: string; from: number | null}> = ({text, from}) => {
	const frame = useCurrentFrame();
	const p = from === null ? 1 : clamp01((frame - from) / 6);
	if (p <= 0) return null;
	const size = Math.min(62, Math.floor(290 / (text.length * 0.42)));
	return (
		<div
			style={{
				position: 'absolute',
				left: '50%',
				top: 1.72 * R, // across the foot of the sign: its picture stays readable
				transform: `translate(-50%, -50%) rotate(-9deg) scale(${(2.1 - 1.1 * easeOut(p)).toFixed(4)})`,
				opacity: p,
				whiteSpace: 'nowrap',
				padding: '10px 20px 6px',
				border: '6px solid #ff5a52',
				borderRadius: 8,
				backgroundColor: 'rgba(24,8,12,0.88)',
				color: '#ff6f66',
				fontFamily: display,
				fontSize: size,
				lineHeight: 1,
				letterSpacing: 2,
			}}
		>
			{text.toUpperCase()}
		</div>
	);
};

export const SignsScene: React.FC<{spec: SignsSpec}> = ({spec}) => {
	const frame = useCurrentFrame();
	const n = spec.signs.length + spec.open;
	const figures = spec.signs.some((s) => s.count > 1);
	const used = spec.signs.reduce((a, s) => a + widthOf(s, figures), 0) + spec.open * 2 * R;
	const gap = Math.min(96, (1760 - used) / Math.max(1, n - 1));
	let x = (1920 - used - gap * (n - 1)) / 2;
	// The newest sign or stamp is the one the voice is on: the signs before it step back a little.
	const last = Math.max(-1, ...spec.signs.map((s, i) => (Math.max(s.from ?? -1, s.stampFrom ?? -1) >= 0 && frame >= Math.max(s.from ?? -1, s.stampFrom ?? -1) ? i : -1)));
	const newest = spec.signs.reduce((m, s) => Math.max(m, ...[s.from, s.stampFrom].filter((f): f is number => f !== null && f <= frame)), -1);
	return (
		<AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #151d33 0%, ${colors.bg} 75%)`}}>
			<Graticule />
			<CardDrift>
				{spec.title ? (
					<div style={{position: 'absolute', top: 150, width: 1920, textAlign: 'center', fontFamily: display, fontSize: 74, letterSpacing: 5, color: colors.text, opacity: 0.92 * clamp01((frame - 2) / 10)}}>
						{spec.title.toUpperCase()}
					</div>
				) : null}
				{spec.signs.map((s, i) => {
					const w = widthOf(s, figures);
					const left = x;
					x += w + gap;
					const color = TINT[s.tint];
					const p = s.from === null ? clamp01((frame - 2 - i * 2) / 8) : clamp01((frame - s.from) / 12);
					const pop = s.from === null ? 1 : 0.6 + 0.4 * easeOut(p) + 0.1 * Math.sin(Math.PI * p);
					const lit = i === last || last < 0 ? 1 : 0.62; // stepped back
					const glow = i === last && newest >= 0 ? Math.max(0, 1 - (frame - newest) / 40) : 0;
					const wait = s.from !== null && p <= 0;
					return (
						<div key={i} style={{position: 'absolute', left: left - 40, top: MID - R, width: w + 80, textAlign: 'center'}}>
							{figures ? (
								<div style={{width: w, margin: '0 auto', height: 2 * R, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignContent: 'center', opacity: lit}}>
									{Array.from({length: s.count}, (_, k) => {
										const q = s.from === null ? p : clamp01((frame - s.from - k * 2) / 9);
										return (
											<div key={k} style={{width: FIG, height: 108, opacity: 0.16 + 0.84 * q, transform: `scale(${(0.86 + 0.14 * easeOut(q)).toFixed(4)})`}}>
												<Icon name={s.icon} size={FIG - 8} color={q > 0 ? color : colors.muted} width={2} />
											</div>
										);
									})}
								</div>
							) : (
								<div
									style={{
										width: 2 * R,
										height: 2 * R,
										margin: '0 auto',
										boxSizing: 'border-box',
										borderRadius: '50%',
										border: wait ? `5px dashed ${colors.line}` : `6px solid ${color}`,
										backgroundColor: 'rgba(12,17,32,0.94)',
										boxShadow: glow > 0 ? `0 0 ${Math.round(70 * glow)}px ${color}` : '0 14px 44px rgba(0,0,0,0.5)',
										display: 'flex',
										alignItems: 'center',
										justifyContent: 'center',
										transform: `scale(${wait ? 1 : pop.toFixed(4)})`,
										opacity: wait ? 0.9 : lit * (s.from === null ? p : 1),
									}}
								>
									{wait ? <span style={{fontFamily: display, fontSize: 120, lineHeight: 1, paddingTop: 12, color: colors.muted}}>?</span> : <div style={{transform: `translateY(${s.stamp ? -26 : 0}px)`, height: 132}}><Icon name={s.icon} size={132} color={color} /></div>}
								</div>
							)}
							<div style={{marginTop: 58, fontFamily: display, fontSize: 54, lineHeight: 1.02, letterSpacing: 1.5, color: colors.text, opacity: (wait ? 0 : p) * (0.35 + 0.65 * lit)}}>{s.label.toUpperCase()}</div>
							{s.stamp ? <Stamp text={s.stamp} from={s.stampFrom} /> : null}
						</div>
					);
				})}
				{Array.from({length: spec.open}, (_, k) => {
					const left = x;
					x += 2 * R + gap;
					return (
						<div
							key={`open${k}`}
							style={{
								position: 'absolute',
								left,
								top: MID - R,
								width: 2 * R,
								height: 2 * R,
								boxSizing: 'border-box',
								borderRadius: '50%',
								border: `5px dashed ${colors.line}`,
								display: 'flex',
								alignItems: 'center',
								justifyContent: 'center',
								fontFamily: display,
								fontSize: 120,
								lineHeight: 1,
								paddingTop: 12,
								color: colors.muted,
								opacity: 0.55 * clamp01((frame - 6 - k * 2) / 10),
							}}
						>
							?
						</div>
					);
				})}
			</CardDrift>
		</AbsoluteFill>
	);
};
