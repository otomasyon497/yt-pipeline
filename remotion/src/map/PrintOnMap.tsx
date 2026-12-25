import React from 'react';
import {Img, staticFile} from 'remotion';
import {body, clamp01, colors} from '../theme';
import {H, S, W, toScreen, type Xf} from './geometry';
import type {CardEl} from './types';

// A photograph in our frame lying on the map beside its place (2026-12-25, the opening on one map): a ring marks the place, the
// print grows out of it on a thin line, moves with the map and goes back into it. Frame, shadow and caption are those of the framed
// photographs of the rest of the video (PhotoScene, OnScreenText), so an opening made of them looks like the video it opens.
export const CARD_IN = 14; // frames the print takes to grow out of its place
export const CARD_OUT = 9; // ... and to go back
const BORDER = 5;
const FONT = 27;
const CAPTION_H = Math.round(FONT * 1.2) + 2 * 9;
const GAP = 12; // print edge to its caption
const MARGIN = 44; // to the frame's edge
const RING = 11;

const soft = (t: number) => {
	const u = clamp01(t);
	return 1 - Math.pow(1 - u, 3) * (1 + 0.6 * u); // arrives quickly, settles without a bounce
};

// end: where the line from the ring meets the print
export type CardFrame = {g: number; box: [number, number, number, number]; pin: [number, number]; end: [number, number]; w: number; h: number; cx: number; cy: number};

// Where the print is now. `zoom`: how much closer the camera is than when the print arrived: it lies on the map and grows with it.
export const cardFrame = (el: CardEl, xf: Xf, frame: number, zoom: number): CardFrame => {
	const g = soft((frame - el.in - 3) / CARD_IN) * soft((el.out - frame) / CARD_OUT);
	const w = el.share * W * Math.min(1.2, Math.max(0.85, zoom));
	const h = w / el.aspect;
	const pin = toScreen(xf, el.x, el.y);
	const at = toScreen(xf, el.cx, el.cy);
	const low = GAP + CAPTION_H * S;
	const cx = Math.min(Math.max(at[0], MARGIN + w / 2), W - MARGIN - w / 2);
	const cy = Math.min(Math.max(at[1], MARGIN + h / 2), H - MARGIN - low - h / 2);
	const s = 0.05 + 0.95 * g;
	const x = pin[0] + (cx - pin[0]) * g;
	const y = pin[1] + (cy - pin[1]) * g;
	const b = BORDER * S;
	const [x0, y0, x1, y1] = [x - (w / 2) * s - b, y - (h / 2) * s - b, x + (w / 2) * s + b, y + (h / 2) * s + b];
	const end: [number, number] = [Math.min(Math.max(pin[0], x0 + 14), x1 - 14), Math.min(Math.max(pin[1], y0 + 14), y1 - 14)];
	return {g, box: [x0, y0, x1, y1 + (g > 0.9 ? low : 0)], pin, end, w: w * s, h: h * s, cx: x, cy: y};
};

export const PrintOnMap: React.FC<{el: CardEl; xf: Xf; frame: number; zoom: number; fade: number}> = ({el, xf, frame, zoom, fade}) => {
	if (frame < el.in || frame >= el.out) return null;
	const {g, pin, end, w, h, cx, cy} = cardFrame(el, xf, frame, zoom);
	const [px, py] = pin;
	const b = BORDER * S;
	const ring = clamp01((frame - el.in) / 5) * clamp01((el.out - frame) / 4);
	// the line runs from the ring to the nearest point of the print's edge
	const [x0, y0, x1, y1] = [cx - w / 2 - b, cy - h / 2 - b, cx + w / 2 + b, cy + h / 2 + b];
	const inside = px > x0 && px < x1 && py > y0 && py < y1;
	const [ex, ey] = end;
	const d = Math.hypot(ex - px, ey - py) || 1;
	const r = RING * S;
	const words = clamp01((frame - el.in - 3 - CARD_IN * 0.75) / 8) * clamp01((el.out - frame - CARD_OUT * 0.55) / 4);
	const life = clamp01((frame - el.in) / Math.max(1, el.out - el.in));
	const show = fade * clamp01(g * 4);
	return (
		<div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
			{inside ? null : (
				<svg width={W} height={H} style={{position: 'absolute', opacity: fade * ring}}>
					{d > r + 4 ? (
						<>
							<line x1={px + ((ex - px) / d) * r} y1={py + ((ey - py) / d) * r} x2={ex} y2={ey} stroke="rgba(0,0,0,0.5)" strokeWidth={5.5 * S} strokeLinecap="round" />
							<line x1={px + ((ex - px) / d) * r} y1={py + ((ey - py) / d) * r} x2={ex} y2={ey} stroke={colors.text} strokeWidth={2.6 * S} strokeLinecap="round" />
						</>
					) : null}
					<circle cx={px} cy={py} r={r * (0.6 + 0.4 * ring)} fill="none" stroke="rgba(0,0,0,0.5)" strokeWidth={6 * S} />
					<circle cx={px} cy={py} r={r * (0.6 + 0.4 * ring)} fill="none" stroke={colors.text} strokeWidth={3 * S} />
				</svg>
			)}
			<div
				style={{
					position: 'absolute',
					left: cx - w / 2 - b,
					top: cy - h / 2 - b,
					width: w,
					height: h,
					border: `${b}px solid rgba(244,241,234,0.94)`,
					boxShadow: '0 16px 46px rgba(0,0,0,0.6)',
					overflow: 'hidden',
					backgroundColor: colors.bg,
					opacity: show,
				}}
			>
				<Img src={staticFile(`media/${el.src}`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${(1.01 + 0.05 * life).toFixed(4)})`}} />
			</div>
			{words > 0 ? (
				<div
					style={{
						position: 'absolute',
						left: cx - w / 2 - b,
						top: cy + h / 2 + b + GAP,
						opacity: fade * words,
						transform: `translateX(${((1 - words) * -18).toFixed(1)}px)`,
						display: 'flex',
						alignItems: 'stretch',
						backgroundColor: 'rgba(8,10,18,0.78)',
						boxShadow: '0 6px 20px rgba(0,0,0,0.3)',
					}}
				>
					<div style={{width: 8 * S, backgroundColor: colors.accent}} />
					<div style={{padding: `${9 * S}px ${18 * S}px`, fontFamily: body, fontWeight: 700, fontSize: FONT * S, lineHeight: 1.2, color: colors.text, whiteSpace: 'nowrap'}}>{el.caption}</div>
				</div>
			) : null}
		</div>
	);
};
