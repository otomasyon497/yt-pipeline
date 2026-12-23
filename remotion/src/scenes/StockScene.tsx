import React, {useContext} from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Video} from '@remotion/media';
import {MovingMarks, YearCounter} from '../components/MovingOverlay';
import {PRINT_BORDER, printLayoutOf} from '../components/printLayout';
import {clamp01} from '../theme';
import type {ShotData} from '../types';
import {PrintFade} from './PhotoScene';

// The clip is pre-trimmed/looped to exactly this scene's length by the Python pipeline.
// A slow push-in keeps even static footage moving. A 4:3 film (photoFit contain) is shown whole, in a frame, over a dark
// blurred still of itself (user, 2026-12-22: old film used to be cropped to 16:9); its frame stands still, the film moves.
export const StockScene: React.FC<{scene: ShotData}> = ({scene}) => {
	const frame = useCurrentFrame();
	const {width, height} = useVideoConfig();
	const {tin, tout} = useContext(PrintFade);
	const t = interpolate(frame, [0, scene.durationFrames], [0, 1], {extrapolateRight: 'clamp'});
	const src = staticFile(`media/${scene.media}`);
	const L = printLayoutOf(scene, width, height);
	if (L) {
		const print =
			(tin > 0 ? clamp01((frame - tin / 2) / Math.max(1, tin / 2)) : 1) *
			(tout > 0 ? 1 - clamp01((frame - (scene.durationFrames - tout)) / Math.max(1, tout / 2)) : 1);
		return (
			<AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
				<Img src={src.replace(/\.mp4$/, '_bg.jpg')} style={{width: '100%', height: '100%', transform: `scale(${1.05 + 0.04 * t})`}} />
				<div
					style={{
						position: 'absolute',
						left: L.cx - L.w / 2 - PRINT_BORDER,
						top: L.cy - L.h / 2 - PRINT_BORDER,
						width: L.w,
						height: L.h,
						opacity: print,
						overflow: 'hidden',
						boxShadow: '0 18px 60px rgba(0,0,0,0.65)',
						border: `${PRINT_BORDER}px solid rgba(244,241,234,0.92)`,
					}}
				>
					<Video src={src} muted objectFit="fill" style={{width: '100%', height: '100%'}} />
				</div>
			</AbsoluteFill>
		);
	}
	return (
		<AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
			<AbsoluteFill style={{transform: `scale(${1 + (scene.moving ? 0.08 : 0.06) * t})`}}>
				<Video src={src} muted objectFit="cover" />
				{scene.moving ? <MovingMarks spec={scene.moving} /> : null}
			</AbsoluteFill>
			{scene.moving ? <YearCounter steps={scene.moving.counter} unit={scene.moving.unit} /> : null}
			{/* Flat dark wash under stock footage's captions (no gradient/blur: slow on CPU renderers); real film stays bright. */}
			{scene.visual === 'stock' ? <AbsoluteFill style={{backgroundColor: 'rgba(0,0,0,0.18)'}} /> : null}
		</AbsoluteFill>
	);
};
