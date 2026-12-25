import React, {createContext, useContext} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp01} from '../theme';

// A number card or a chart never stands still (Salton Sea 2:11-2:26, "frozen", user 2026-12-22): the whole card eases
// slowly back from 4.5 % larger. Shrinking a picture Chrome drew once at the larger size (will-change) keeps the letters
// sharp and free of the per-frame jitter that re-drawn text shows.
const FROM = 1.045;
const RATE = 0.0032; // per second
// The words of a card never stand over another picture (Michigan 0:50, user 2026-12-25): they come once the card covers the
// shot before it and are gone when the next shot starts to dissolve in. `tin`, `tout`: the lengths of the two dissolves.
export const CardWords = createContext<{tin: number; tout: number; dur: number}>({tin: 0, tout: 0, dur: Infinity});
const LEAVE = 7; // frames
export const CardDrift: React.FC<{children: React.ReactNode}> = ({children}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const {tin, tout, dur} = useContext(CardWords);
	const words = (tin > 1 ? clamp01((frame - tin * 0.6) / (tin * 0.4)) : 1) * (tout > 1 ? clamp01((dur - tout - frame) / LEAVE) : 1);
	const t = frame / fps;
	const T = (FROM - 1) / RATE; // ~14 s out, then eased back in and out again on longer holds
	const k = t <= T ? t / T : (1 + Math.cos((Math.PI * (t - T)) / T)) / 2;
	return <AbsoluteFill style={{transform: `scale(${(FROM - (FROM - 1) * k).toFixed(5)})`, willChange: 'transform', opacity: words}}>{children}</AbsoluteFill>;
};
