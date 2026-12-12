import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {display} from '../theme';
import type {EndCardData} from '../types';

// The end screen of every long video (user, 2026-12-12): the recap map dims and turquoise neon tubes light up exactly
// around the boxes YouTube draws there (Studio end screen: two videos + subscribe, the same places in every video,
// pipeline/endcard.py). The related video's cover and the channel picture are drawn inside as well, so a frame is
// never empty where YouTube hides end screens (mobile web, viewers who hide them).
const NEON = '40, 240, 228'; // turquoise glow
const CORE = '232, 255, 253'; // the tube's bright core
const M = 10; // px between YouTube's box and the tube

// A neon sign switching on: two short stutters, then steady with a slow breath.
const FLICKER = [0, 0.85, 0.1, 0, 0.95, 1, 0.3, 1];
const neon = (f: number) => (f < 0 ? 0 : f < FLICKER.length ? FLICKER[f] : 0.93 + 0.07 * Math.sin(f * 0.1));
const glow = (o: number) =>
	`0 0 4px rgba(${NEON},${o}), 0 0 14px rgba(${NEON},${0.85 * o}), 0 0 34px rgba(${NEON},${0.55 * o}), ` +
	`0 0 70px rgba(${NEON},${0.3 * o}), inset 0 0 12px rgba(${NEON},${0.45 * o})`;
const textGlow = (o: number) => `0 0 6px rgba(${NEON},${o}), 0 0 18px rgba(${NEON},${0.7 * o}), 0 0 36px rgba(${NEON},${0.4 * o})`;

const Label: React.FC<{text: string; x: number; y: number; w: number; o: number; above: boolean}> = ({text, x, y, w, o, above}) => (
	<div
		style={{
			position: 'absolute', left: x, width: w, top: above ? y - 64 : y + 14, textAlign: 'center',
			fontFamily: display, fontSize: 46, letterSpacing: 5, color: `rgba(${CORE},${o})`, textShadow: textGlow(o),
		}}
	>
		{text}
	</div>
);

// One tube around a YouTube box (x, y, w, h) with its label above (or below when there is no room above).
const Frame: React.FC<{box: [number, number, number, number]; f: number; label: string; children?: React.ReactNode}> = ({box, f, label, children}) => {
	const [x, y, w, h] = box;
	const o = neon(f);
	const inner = Math.min(1, Math.max(0, (f - 4) / 8)); // the picture inside comes up with the light
	return (
		<>
			<div style={{position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 8, overflow: 'hidden', opacity: inner, background: '#0b1324'}}>
				{children}
			</div>
			<div
				style={{
					position: 'absolute', left: x - M, top: y - M, width: w + 2 * M, height: h + 2 * M, borderRadius: 16,
					border: `3px solid rgba(${CORE},${o})`, boxShadow: glow(o), boxSizing: 'border-box',
				}}
			/>
			<Label text={label} x={x - M} y={y - M} w={w + 2 * M} o={o} above={y - M > 90} />
		</>
	);
};

export const EndCard: React.FC<{card: EndCardData}> = ({card}) => {
	const f = useCurrentFrame();
	const dim = Math.min(1, f / 14);
	const [cx, cy, d] = card.subscribe;
	const ring = neon(f - 10);
	return (
		<AbsoluteFill>
			{/* blurred as well as darker: map names half hidden behind the frames read as clutter (test clip, 2026-12-12) */}
			<AbsoluteFill style={{backdropFilter: `blur(${9 * dim}px)`}} />
			<AbsoluteFill style={{background: `rgba(3, 8, 20, ${0.56 * dim})`}} />
			<AbsoluteFill style={{background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,${0.45 * dim}) 100%)`}} />
			<Frame box={card.video1} f={f} label="WATCH NEXT">
				{card.related ? (
					<Img src={staticFile(`media/${card.related}`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
				) : null}
			</Frame>
			<Frame box={card.video2} f={f - 5} label="FOR YOU">
				<div style={{width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center',
					background: 'linear-gradient(160deg, #13203d 0%, #0b1324 100%)'}}>
					<div style={{width: 0, height: 0, borderTop: '34px solid transparent', borderBottom: '34px solid transparent',
						borderLeft: `56px solid rgba(${CORE},0.85)`, filter: `drop-shadow(0 0 10px rgba(${NEON},0.8))`, marginLeft: 12}} />
				</div>
			</Frame>
			{card.profile ? (
				<Img src={staticFile(card.profile)} style={{position: 'absolute', left: cx - d / 2, top: cy - d / 2, width: d, height: d,
					borderRadius: '50%', opacity: Math.min(1, Math.max(0, (f - 14) / 8))}} />
			) : null}
			<div
				style={{
					position: 'absolute', left: cx - d / 2 - M, top: cy - d / 2 - M, width: d + 2 * M, height: d + 2 * M, borderRadius: '50%',
					border: `3px solid rgba(${CORE},${ring})`, boxShadow: glow(ring), boxSizing: 'border-box',
				}}
			/>
			<Label text="SUBSCRIBE" x={cx - d / 2 - 80} y={cy + d / 2 + M} w={d + 160} o={ring} above={false} />
		</AbsoluteFill>
	);
};
