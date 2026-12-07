import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {makeCamera} from '../map/camera';
import {H, W} from '../map/geometry';
import {useBlockData} from '../map/MapBlock';
import {clamp01, colors, easeOut} from '../theme';
import type {BornSpec} from '../types';
import {GROW, RING, bornFrame, bornLayout} from './bornCard';

// Photo born from the map (documentary device, 2026-12-07): the photo first sits as a small framed card pinned at its
// place on the map underneath (a ring around the place and a thin leader), then grows smoothly until it fills the
// screen and carries on as the normal photo. The card IS the photo's scene, scaled down and clipped to the photo's own
// rect, so nothing jumps when it arrives. The pin follows the map's camera (the map block's own keyframes).
// Its geometry lives in bornCard.ts (the map underneath fades the labels the card covers).

export const BornFromMap: React.FC<{born: BornSpec; tin: number; fill: boolean; children: React.ReactNode}> = ({born, tin, fill, children}) => {
	const frame = useCurrentFrame();
	const data = useBlockData(born.block);
	const camera = useMemo(() => (data ? makeCamera(data.cams, data.rho, data.drift, data.fps) : null), [data]);
	// After the growth the same tree stays (identity transform): swapping it out would remount the photo.
	const done = !camera || frame >= tin;
	const lay = useMemo(() => bornLayout(born, data, camera, fill), [born, data, camera, fill]);
	const {side} = lay;
	const {pin, pop, g, s, tx, ty, v, card: sr} = bornFrame(born, lay, camera, frame, tin);
	const [px, py] = pin;
	// leader: from the ring to the card's nearest edge, drawn in after the card appears; pin and leader go as it grows
	const lead = clamp01((frame - 2) / 8) * (1 - clamp01((frame - GROW) / 6));
	const ex = side === 'up' || side === 'down' ? Math.min(Math.max(px, sr[0] + 12), sr[2] - 12) : side === 'right' ? sr[0] : sr[2];
	const ey = side === 'up' ? sr[3] : side === 'down' ? sr[1] : Math.min(Math.max(py, sr[1] + 12), sr[3] - 12);
	const d = Math.hypot(ex - px, ey - py) || 1;
	const sx = px + ((ex - px) / d) * RING;
	const sy = py + ((ey - py) / d) * RING;
	const lx = sx + (ex - sx) * lead;
	const ly = sy + (ey - sy) * lead;
	const ring = done ? 0 : easeOut(frame / 6) * (1 - clamp01((frame - GROW) / 6));
	const border = (1 - g) * pop;
	return (
		<AbsoluteFill>
			<AbsoluteFill style={{backgroundColor: `rgba(4,7,13,${(done ? 0 : 0.45 * g).toFixed(3)})`}} />
			{ring > 0 ? (
				<svg width={W} height={H} style={{position: 'absolute'}}>
					<g opacity={ring}>
						<line x1={sx} y1={sy} x2={lx} y2={ly} stroke="rgba(0,0,0,0.55)" strokeWidth={5} strokeLinecap="round" />
						<line x1={sx} y1={sy} x2={lx} y2={ly} stroke={colors.text} strokeWidth={2.4} strokeLinecap="round" />
						<circle cx={px} cy={py} r={RING * (0.6 + 0.4 * ring)} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={5} />
						<circle cx={px} cy={py} r={RING * (0.6 + 0.4 * ring)} fill="none" stroke={colors.text} strokeWidth={2.4} />
					</g>
				</svg>
			) : null}
			{border > 0 ? (
				<div
					style={{
						position: 'absolute',
						left: sr[0] - 4,
						top: sr[1] - 4,
						width: sr[2] - sr[0] + 8,
						height: sr[3] - sr[1] + 8,
						backgroundColor: colors.text,
						boxShadow: '0 12px 34px rgba(0,0,0,0.55)',
						opacity: border,
					}}
				/>
			) : null}
			<AbsoluteFill style={{transformOrigin: '0 0', transform: `translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px) scale(${s.toFixed(5)})`, opacity: pop}}>
				<AbsoluteFill style={{clipPath: `inset(${v[1].toFixed(1)}px ${(W - v[2]).toFixed(1)}px ${(H - v[3]).toFixed(1)}px ${v[0].toFixed(1)}px)`}}>
					{children}
				</AbsoluteFill>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};
