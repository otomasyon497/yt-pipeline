import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {body, colors, display, easeOut} from '../theme';
import type {MovingSpec} from '../types';

// Drawn over a satellite clip the pipeline made (user, 2026-12-22; pipeline/moving.py), in the clip's own pixels, so it
// moves with the picture's slow push-in: the region's outline and a ring with a short name.
export const MovingMarks: React.FC<{spec: MovingSpec}> = ({spec}) => {
	const frame = useCurrentFrame();
	const p = easeOut((frame - 6) / 26);
	const m = easeOut((frame - 14) / 12);
	return (
		<svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
			{spec.paths.map((d, k) => (
				<g key={k} fill="none" strokeLinejoin="round">
					<path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} stroke="rgba(10,14,24,0.85)" strokeWidth={12} />
					<path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} stroke={colors.accent} strokeWidth={5.5} />
				</g>
			))}
			{spec.marks.map((k) => {
				const left = k.x > 1500;
				return (
					<g key={k.text} opacity={m}>
						<circle cx={k.x} cy={k.y} r={24} fill="none" stroke="rgba(0,0,0,0.6)" strokeWidth={8} />
						<circle cx={k.x} cy={k.y} r={24} fill="none" stroke={colors.accent} strokeWidth={4} />
						<text x={k.x + (left ? -38 : 38)} y={k.y + 12} textAnchor={left ? 'end' : 'start'} fontFamily={body} fontWeight={700} fontSize={34} letterSpacing={3} fill={colors.text} stroke="rgba(8,10,18,0.9)" strokeWidth={8} strokeLinejoin="round" paintOrder="stroke">
							{k.text.toUpperCase()}
						</text>
					</g>
				);
			})}
		</svg>
	);
};

// The running year of "40 years from space": big, bottom right (clear of the channel mark in the very corner, the chapter
// opener bottom left and the title top left), with a thin line that fills up.
// With `unit` it counts something else, e.g. the miles of a growing road net: the unit stands small above the number.
const num = (s: string) => Number(s.replace(/[^\d.]/g, ''));
export const YearCounter: React.FC<{steps: [number, string][]; unit?: string}> = ({steps, unit}) => {
	const frame = useCurrentFrame();
	const {width, height} = useVideoConfig();
	if (!steps.length) return null;
	let k = 0;
	while (k + 1 < steps.length && frame >= steps[k + 1][0]) k++;
	const [a, b] = [num(steps[0][1]), num(steps[steps.length - 1][1])];
	const next = steps[k + 1];
	const y = num(steps[k][1]) + (next ? ((frame - steps[k][0]) / (next[0] - steps[k][0])) * (num(next[1]) - num(steps[k][1])) : 0);
	const right = width - 150;
	return (
		<svg width={width} height={height} style={{position: 'absolute', left: 0, top: 0, opacity: easeOut(frame / 10)}}>
			<text x={right + 6} y={height - 118} textAnchor="end" fontFamily={display} fontSize={220} letterSpacing={6} fill={colors.accent} stroke="rgba(8,10,18,0.92)" strokeWidth={20} strokeLinejoin="round" paintOrder="stroke" style={{fontVariantNumeric: 'tabular-nums'}}>
				{steps[k][1]}
			</text>
			{unit ? (
				<text x={right} y={height - 300} textAnchor="end" fontFamily={body} fontWeight={700} fontSize={42} letterSpacing={5} fill={colors.text} stroke="rgba(8,10,18,0.92)" strokeWidth={9} strokeLinejoin="round" paintOrder="stroke">
					{unit}
				</text>
			) : null}
			<rect x={right - 400} y={height - 90} width={400} height={12} rx={6} fill="rgba(8,10,18,0.85)" />
			<rect x={right - 400} y={height - 90} width={Math.max(12, 400 * ((y - a) / Math.max(1, b - a)))} height={12} rx={6} fill={colors.accent} />
		</svg>
	);
};
