import React, {createContext} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {body, clamp01, colors, display, easeOut} from '../theme';

// Chapter opener over the chapter's first picture (2026-12-07 look): bottom left above the captions, clear of map
// labels in the middle. A kicker ("CHAPTER 2") and the title slide in behind an accent bar that grows, on a dark
// gradient; then it slides out. YouTube's chapters come from the description's timestamps.
// Frames (shot-relative) while a chapter opener is up: the map's scale bar, in the same corner, steps aside.
export const ChapterWindow = createContext<[number, number] | null>(null);

export const ChapterTag: React.FC<{text: string; n?: number; hold?: number}> = ({text, n, hold = 84}) => {
	const frame = useCurrentFrame();
	const inP = easeOut(frame / 14);
	const out = clamp01((frame - hold) / 12);
	const opacity = inP * (1 - out);
	if (opacity <= 0) return null;
	const bar = easeOut((frame - 2) / 12);
	return (
		<AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'flex-start'}}>
			<div
				style={{
					position: 'absolute',
					left: 0,
					bottom: 190,
					width: 1400,
					height: 230,
					opacity: opacity * 0.9,
					background: 'linear-gradient(90deg, rgba(5,9,18,0.82) 0%, rgba(5,9,18,0.55) 45%, rgba(5,9,18,0) 100%)',
				}}
			/>
			<div style={{position: 'absolute', left: 96, bottom: 245, display: 'flex', alignItems: 'stretch', opacity}}>
				<div style={{width: 8, backgroundColor: colors.accent, transformOrigin: 'bottom', transform: `scaleY(${bar})`}} />
				<div style={{paddingLeft: 26, transform: `translateX(${(1 - inP) * -40 + out * -30}px)`}}>
					{n ? (
						<div style={{fontFamily: body, fontWeight: 700, fontSize: 26, letterSpacing: 7, color: colors.accent, marginBottom: 4}}>
							{`CHAPTER ${n}`}
						</div>
					) : null}
					<div style={{fontFamily: display, fontSize: 70, lineHeight: 0.95, letterSpacing: 2, color: colors.text, textShadow: '0 3px 14px rgba(0,0,0,0.55)', maxWidth: 1500, whiteSpace: 'nowrap'}}>
						{text}
					</div>
				</div>
			</div>
		</AbsoluteFill>
	);
};
