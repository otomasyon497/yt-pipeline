import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

// A number card or a chart never stands still (Salton Sea 2:11-2:26, "frozen", user 2026-12-22): the whole card eases
// slowly back from 4.5 % larger. Shrinking a picture Chrome drew once at the larger size (will-change) keeps the letters
// sharp and free of the per-frame jitter that re-drawn text shows.
const FROM = 1.045;
const RATE = 0.0032; // per second
export const CardDrift: React.FC<{children: React.ReactNode}> = ({children}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = frame / fps;
	const T = (FROM - 1) / RATE; // ~14 s out, then eased back in and out again on longer holds
	const k = t <= T ? t / T : (1 + Math.cos((Math.PI * (t - T)) / T)) / 2;
	return <AbsoluteFill style={{transform: `scale(${(FROM - (FROM - 1) * k).toFixed(5)})`, willChange: 'transform'}}>{children}</AbsoluteFill>;
};
