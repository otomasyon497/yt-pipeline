import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {CardDrift} from '../components/CardDrift';
import {body, clamp01, colors, display, easeOut} from '../theme';
import type {ClockSpec} from '../types';

// The hands run through the night, slow down and stop on the word that says the time; only then is it written out (how long before the
// clock set off is not claimed). The sky behind goes from the last evening light to the dark of the small hours.
const CX = 640;
const CY = 470;
const RAD = 310;

const mix = (a: number[], b: number[], t: number) => `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(',')})`;

export const ClockScene: React.FC<{spec: ClockSpec}> = ({spec}) => {
	const frame = useCurrentFrame();
	const t = clamp01(frame / Math.max(1, spec.arrive));
	const run = t < 1 ? 1 - Math.pow(1 - t, 1.7) : 1; // quick at first, then slower and slower
	const min = spec.start + (spec.end - spec.start) * run;
	const hourDeg = ((min / 60) % 12) * 30;
	const minDeg = (min % 60) * 6;
	const come = easeOut((frame - spec.arrive) / 10);
	const h24 = Math.floor(spec.end / 60) % 24;
	const text = `${h24 % 12 === 0 ? 12 : h24 % 12}:${String(spec.end % 60).padStart(2, '0')}`;
	const hand = (deg: number, len: number, w: number, color: string) => (
		<line x1={CX} y1={CY} x2={CX + len * Math.sin((deg * Math.PI) / 180)} y2={CY - len * Math.cos((deg * Math.PI) / 180)} stroke={color} strokeWidth={w} strokeLinecap="round" />
	);
	// A soft trail behind the minute hand while it runs.
	const trail = Math.min(70, Math.max(0, (1 - t) * 90));
	const arc = (a0: number, a1: number, r: number) => {
		const p = (a: number) => `${(CX + r * Math.sin((a * Math.PI) / 180)).toFixed(1)} ${(CY - r * Math.cos((a * Math.PI) / 180)).toFixed(1)}`;
		return `M ${CX} ${CY} L ${p(a0)} A ${r} ${r} 0 0 1 ${p(a1)} Z`;
	};
	return (
		<AbsoluteFill style={{background: `linear-gradient(180deg, ${mix([26, 34, 66], [7, 10, 20], run)} 0%, ${mix([86, 58, 62], [13, 18, 34], run)} 100%)`}}>
			<CardDrift>
				<svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
					<circle cx={CX} cy={CY} r={RAD + 26} fill="rgba(8,12,24,0.75)" stroke={colors.accent} strokeWidth={8} />
					<circle cx={CX} cy={CY} r={RAD} fill="#101831" />
					{Array.from({length: 60}, (_, k) => {
						const big = k % 5 === 0;
						const a = (k * 6 * Math.PI) / 180;
						const r0 = RAD - (big ? 44 : 22);
						return <line key={k} x1={CX + r0 * Math.sin(a)} y1={CY - r0 * Math.cos(a)} x2={CX + (RAD - 8) * Math.sin(a)} y2={CY - (RAD - 8) * Math.cos(a)} stroke={big ? colors.text : colors.muted} strokeOpacity={big ? 0.95 : 0.45} strokeWidth={big ? 9 : 4} strokeLinecap="round" />;
					})}
					{trail > 1 ? <path d={arc(minDeg - trail, minDeg, RAD - 58)} fill={colors.accent} fillOpacity={0.14} /> : null}
					{hand(hourDeg, 168, 18, colors.text)}
					{hand(minDeg, 246, 11, colors.accent)}
					<circle cx={CX} cy={CY} r={17} fill={colors.accent} />
				</svg>
				<div style={{position: 'absolute', left: 1080, top: 300, width: 760, opacity: come, transform: `scale(${(1.25 - 0.25 * come).toFixed(4)})`, transformOrigin: 'left center'}}>
					<div style={{fontFamily: display, fontSize: 300, lineHeight: 0.92, letterSpacing: 4, color: colors.text, whiteSpace: 'nowrap'}}>
						{text}
						<span style={{fontSize: 110, letterSpacing: 3, color: colors.accent, marginLeft: 22}}>{h24 < 12 ? 'A.M.' : 'P.M.'}</span>
					</div>
					{spec.label ? <div style={{marginTop: 20, fontFamily: body, fontWeight: 700, fontSize: 44, letterSpacing: 2, color: colors.muted}}>{spec.label}</div> : null}
				</div>
			</CardDrift>
		</AbsoluteFill>
	);
};
