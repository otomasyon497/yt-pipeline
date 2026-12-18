import React, {createContext} from 'react';
import {useCurrentFrame} from 'remotion';
import {body, clamp01, colors, display, easeOut} from '../theme';

// The documentary devices' quiet corner tag (2026-12-07): a year stamp when the story jumps in time, and the THEN /
// NOW tag of a then-and-now photo. Top right: the title box (top left), scale bar and chapter opener (bottom left),
// logo (bottom right) and captions (bottom centre) leave that corner free; it sits under the locator inset when one
// is up there. The question card shares the corner, so pipeline/devices.py never puts both up at once.
export const TAG_RIGHT = 46;
export const tagTop = (where?: {label: string} | null) => (where ? 46 + 220 + (where.label ? 56 : 0) + 20 : 46);
const TAG_W = 240; // room the widest tag takes, for the map's labels to keep clear of
const TAG_H = 100;
export const tagBox = (top: number, W: number): [number, number, number, number] => [W - TAG_RIGHT - TAG_W, top - 10, W, top + TAG_H];
// Frames (shot-relative) and screen box of each corner tag on a map: map labels and markers under it step aside.
export const CornerWindow = createContext<{from: number; to: number; box: [number, number, number, number]}[]>([]);

// One stacking rule for the top-right corner (Texas render 5b: the comment card covered the locator, the locator
// covered a compare's "AUGUST 2024"): the locator inset owns the top; everything else that shows there while it is
// up (question card, year / THEN-NOW tags, a before/after's date on the right) moves down below it, for its whole
// time on screen (nothing jumps mid-way). `loc`: frames the locator is up (fades included).
export const LOC_TOP = 46;
export const LOC_W = 330;
export const locBottom = (label?: string) => LOC_TOP + 220 + (label ? 56 : 0);
export type TopRightStack = {loc: {from: number; to: number}[]; bottom: number};
export const TopRight = createContext<TopRightStack>({loc: [], bottom: 0});
export const belowLocator = (stack: TopRightStack, from: number, to: number, base: number) =>
	stack.loc.some((w) => w.from < to && from < w.to) ? Math.max(base, stack.bottom + 20) : base;

export const CornerTag: React.FC<{text: string; kicker?: string; hold: number; top: number; left?: number}> = ({text, kicker, hold, top, left}) => {
	const frame = useCurrentFrame();
	const inP = easeOut(frame / 14);
	const out = clamp01((frame - hold) / 16);
	const opacity = inP * (1 - out);
	if (opacity <= 0) return null;
	return (
		<div
			style={{
				position: 'absolute',
				top,
				...(left !== undefined ? {left} : {right: TAG_RIGHT}),
				opacity,
				transform: `translateX(${(1 - inP) * 18}px)`,
				display: 'flex',
				alignItems: 'stretch',
				backgroundColor: 'rgba(8,10,18,0.6)',
				boxShadow: '0 6px 20px rgba(0,0,0,0.28)',
			}}
		>
			<div style={{padding: kicker ? '9px 20px 3px 22px' : '7px 20px 1px 22px', textAlign: 'right'}}>
				{kicker ? (
					<div style={{fontFamily: body, fontWeight: 700, fontSize: 16, letterSpacing: 5, color: colors.accent, lineHeight: 1.1}}>{kicker}</div>
				) : null}
				<div style={{fontFamily: display, fontSize: 52, lineHeight: 1.0, letterSpacing: 3, color: colors.text, fontVariantNumeric: 'tabular-nums'}}>
					{text}
				</div>
			</div>
			<div style={{width: 6, backgroundColor: colors.accent, transformOrigin: 'top', transform: `scaleY(${easeOut((frame - 2) / 10)})`}} />
		</div>
	);
};
