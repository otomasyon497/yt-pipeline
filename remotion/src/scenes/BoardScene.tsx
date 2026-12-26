import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {PRINT_BORDER} from '../components/printLayout';
import {clamp01, colors, display, easeOut} from '../theme';
import type {BoardSpec} from '../types';

// A sentence that lists two or three things, as one picture instead of quick cuts (Eastern Montana 16:49, 2026-12-22: "the
// homesteaders, the dam builders and the bomber crews"): the frames wait empty, every print fills its own on its word, with its
// name under it, and keeps a slow push-in. On `leave` the pictures go out one after the other and the frames are empty again.
const GAP = 46;
const TOP = 150;

export const BoardScene: React.FC<{board: BoardSpec; durationFrames: number}> = ({board, durationFrames}) => {
	const frame = useCurrentFrame();
	// one size for all, or every picture its own width at one height (`aspect`: seen whole, and then it stands still)
	const sizes = board.panels.map((p) => p.size ?? board.size);
	const n = board.panels.length;
	const whole = sizes.reduce((a, s) => a + s[0], (n - 1) * GAP);
	const lefts = sizes.map((_, i) => (1920 - whole) / 2 + sizes.slice(0, i).reduce((a, s) => a + s[0] + GAP, 0));
	return (
		<AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #151d33 0%, ${colors.bg} 75%)`}}>
			{board.panels.map((p, i) => {
				const [w, h] = sizes[i];
				const top = TOP + (680 - h) / 2;
				const come = easeOut((frame - p.from) / 14);
				const waits = 0.3 * clamp01((frame - 4 - i * 4) / 12) * (1 - come);
				const gone = board.leave === null ? 0 : clamp01((frame - board.leave - i * 7) / 16);
				const z = p.size ? 1 : 1 + 0.08 * clamp01((frame - p.from) / Math.max(1, durationFrames - p.from));
				return (
					<React.Fragment key={p.src}>
					{waits > 0 ? <div style={{position: 'absolute', left: lefts[i], top: top, width: w, height: h, boxSizing: 'border-box', border: `${PRINT_BORDER}px solid rgba(244,241,234,${waits.toFixed(3)})`}} /> : null}
					<div style={{position: 'absolute', left: lefts[i], top: top + 46 * (1 - come), width: w, opacity: clamp01((frame - p.from) / 9)}}>
						<div
							style={{
								width: w,
								height: h,
								boxSizing: 'border-box',
								overflow: 'hidden',
								backgroundColor: '#0c1120',
								border: `${PRINT_BORDER}px solid rgba(244,241,234,${(0.92 - 0.55 * gone).toFixed(3)})`,
								boxShadow: '0 18px 60px rgba(0,0,0,0.55)',
							}}
						>
							<Img src={staticFile(`media/${p.src}`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z.toFixed(5)})`, opacity: 1 - gone, filter: gone > 0 ? `grayscale(${gone.toFixed(3)})` : undefined}} />
						</div>
						<div style={{marginTop: 26, textAlign: 'center', fontFamily: display, fontSize: 62, lineHeight: 1, letterSpacing: 1.5, color: colors.text, opacity: 1 - 0.5 * gone}}>
							{p.label.toUpperCase()}
						</div>
						<div style={{width: 84 * come, height: 5, margin: '16px auto 0', backgroundColor: colors.accent, opacity: 1 - 0.7 * gone}} />
					</div>
					</React.Fragment>
				);
			})}
		</AbsoluteFill>
	);
};
