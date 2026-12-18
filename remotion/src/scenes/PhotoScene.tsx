import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {PRINT_BORDER, printLayoutOf} from '../components/printLayout';
import {easeInOut} from '../map/camera';
import {body, clamp01, colors, easeOut} from '../theme';
import type {NowSpec, ShotData} from '../types';
import {ParallaxPhoto} from './ParallaxPhoto';

// Two framed prints in a row (Episode): the outgoing print fades out over the first half of the transition and the
// incoming one fades in over the second, over the blurred backgrounds dissolving underneath, so two frames never show
// at once (Texas render 5b, 12:36 and 16:02). tin / tout: the transition frames in / out (0 = a normal dissolve).
export const PrintFade = createContext<{tin: number; tout: number}>({tin: 0, tout: 0});

// Then and now (documentary device, 2026-12-07): today's satellite view of the same spot comes in over the archive
// photo as a soft, wide-feathered wipe from the right (the old picture stays on the left, in reading order, like the
// map's before/after wipe), then keeps a slow push-in.
const FEATHER = 520; // px of the soft edge
const NowLayer: React.FC<{now: NowSpec; durationFrames: number}> = ({now, durationFrames}) => {
	const frame = useCurrentFrame();
	const p = easeInOut(clamp01((frame - now.at) / Math.max(1, now.wipe)));
	if (p <= 0) return null;
	const edge = 1920 + FEATHER - (1920 + 2 * FEATHER) * p; // the soft edge sweeps right to left
	const mask = `linear-gradient(to right, transparent ${(edge - FEATHER / 2).toFixed(1)}px, #000 ${(edge + FEATHER / 2).toFixed(1)}px)`;
	const z = 1 + 0.06 * clamp01((frame - now.at) / Math.max(1, durationFrames - now.at));
	// The exact spot (the view is centred on it, and the push-in keeps the centre): a ring and a short name, once the
	// wipe has passed the middle, so viewers see what in today's picture matches the old photo.
	const ring = easeOut((frame - now.at - now.wipe * 0.6) / 12);
	const pulse = clamp01((frame - now.at - now.wipe * 0.6) / 30);
	const label = (now.label ?? (now.then ? `HERE IN ${now.then}` : 'HERE')).toUpperCase();
	return (
		<AbsoluteFill style={{overflow: 'hidden', WebkitMaskImage: mask, maskImage: mask}}>
			<Img src={staticFile(`media/${now.src}`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z.toFixed(5)})`}} />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(0,0,0,0.42) 100%)'}} />
			{ring > 0 ? (
				<svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, opacity: ring}}>
					<circle cx={960} cy={540} r={26 + 30 * pulse} fill="none" stroke={colors.accent} strokeWidth={3} opacity={1 - pulse} />
					<circle cx={960} cy={540} r={24} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={7} />
					<circle cx={960} cy={540} r={24} fill="none" stroke={colors.accent} strokeWidth={3.5} />
					<circle cx={960} cy={540} r={4} fill={colors.accent} stroke="rgba(0,0,0,0.6)" strokeWidth={2} />
					<line x1={984} y1={540} x2={1030} y2={540} stroke="rgba(0,0,0,0.55)" strokeWidth={6} strokeLinecap="round" />
					<line x1={984} y1={540} x2={1030} y2={540} stroke={colors.text} strokeWidth={2.4} strokeLinecap="round" />
					<text x={1042} y={549} fontFamily={body} fontWeight={700} fontSize={26} letterSpacing={3} fill={colors.text} stroke="rgba(8,10,18,0.8)" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">
						{label}
					</text>
				</svg>
			) : null}
		</AbsoluteFill>
	);
};

// Archive photo. Near-16:9 pictures fill the frame with a slow push-in; others (portraits, engravings)
// sit framed over a blurred, darkened copy of themselves, the way documentaries show archive material.
export const PhotoScene: React.FC<{scene: ShotData}> = ({scene}) => {
	const photo = <Photo scene={scene} />;
	return scene.now ? (
		<AbsoluteFill>
			{photo}
			<NowLayer now={scene.now} durationFrames={scene.durationFrames} />
		</AbsoluteFill>
	) : (
		photo
	);
};

const Photo: React.FC<{scene: ShotData}> = ({scene}) => {
	const frame = useCurrentFrame();
	const k = scene.kenBurns;
	const {tin, tout} = useContext(PrintFade);
	const t = interpolate(frame, [0, scene.durationFrames], [0, 1], {easing: Easing.inOut(Easing.quad), extrapolateRight: 'clamp'});
	const main = staticFile(`media/${scene.media}`);
	if (scene.photoFit === 'cover' && scene.depth && scene.media) {
		return <ParallaxPhoto media={scene.media} depth={scene.depth} durationFrames={scene.durationFrames} seed={scene.media.length + scene.durationFrames} />;
	}
	if (scene.photoFit === 'cover') {
		const z = k.z0 + (k.z1 - k.z0) * t;
		return (
			<AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
				<Img src={main} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `translate(${k.x0 + (k.x1 - k.x0) * t}%, ${k.y0 + (k.y1 - k.y0) * t}%) scale(${z})`}} />
				<AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 100%)'}} />
			</AbsoluteFill>
		);
	}
	const zoom = 1 + 0.07 * t;
	const {width: VW, height: VH} = useVideoConfig();
	const L = printLayoutOf(scene, VW, VH); // placed with its words beside it, none over it (printLayout)
	const print =
		(tin > 0 ? clamp01((frame - tin / 2) / Math.max(1, tin / 2)) : 1) *
		(tout > 0 ? 1 - clamp01((frame - (scene.durationFrames - tout)) / Math.max(1, tout / 2)) : 1);
	return (
		<AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
			<Img src={staticFile(`media/${(scene.media ?? '').replace(/\.jpg$/, '_bg.jpg')}`)} style={{width: '100%', height: '100%', transform: `scale(${1.05 + 0.04 * t})`}} />
			<AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: print}}>
				{scene.depth && scene.media ? (
					<ParallaxPhoto media={scene.media} depth={scene.depth} durationFrames={scene.durationFrames} seed={scene.media.length + scene.durationFrames} framed />
				) : (
				L ? (
				<Img
					src={main}
					style={{
						position: 'absolute',
						left: L.cx - L.w / 2 - PRINT_BORDER,
						top: L.cy - L.h / 2 - PRINT_BORDER,
						width: L.w,
						height: L.h,
						objectFit: 'fill',
						transform: `scale(${zoom})`,
						boxShadow: '0 18px 60px rgba(0,0,0,0.65)',
						border: `${PRINT_BORDER}px solid rgba(244,241,234,0.92)`,
					}}
				/>
				) : (
				<Img
					src={main}
					style={{
						maxWidth: '84%',
						maxHeight: '80%',
						objectFit: 'contain',
						transform: `scale(${zoom})`,
						boxShadow: '0 18px 60px rgba(0,0,0,0.65)',
						border: '6px solid rgba(244,241,234,0.92)',
					}}
				/>
				)
				)}
			</AbsoluteFill>
		</AbsoluteFill>
	);
};
