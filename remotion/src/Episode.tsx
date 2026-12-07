import React, {useMemo} from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {BornFromMap} from './components/BornFromMap';
import {BornNext} from './components/bornCard';
import {Captions} from './components/Captions';
import {ChapterTag, ChapterWindow, chapterBox} from './components/ChapterTag';
import {CornerTag, CornerWindow, LOC_TOP, LOC_W, TopRight, belowLocator, locBottom, tagBox, type TopRightStack} from './components/CornerTag';
import {Locator} from './components/Locator';
import {OnScreenText} from './components/OnScreenText';
import {QUESTION_TOP, QuestionCard, questionBox} from './components/QuestionCard';
import {H, W, setFrame} from './map/geometry';
import {MapBlock, MapNeighbours} from './map/MapBlock';
import {ChapterCard} from './scenes/ChapterCard';
import {ChartScene} from './scenes/ChartScene';
import {DocumentScene} from './scenes/DocumentScene';
import {ImageScene} from './scenes/ImageScene';
import {PhotoScene, PrintFade} from './scenes/PhotoScene';
import {QuoteScene} from './scenes/QuoteScene';
import {StatScene} from './scenes/StatScene';
import {StockScene} from './scenes/StockScene';
import {TitleCard} from './scenes/TitleCard';
import {colors, easeOut} from './theme';
import type {ShotData, Timeline} from './types';

const ShotBody: React.FC<{shot: ShotData}> = ({shot}) => {
	switch (shot.visual) {
		case 'stock':
		case 'film': // archival film: a pre-trimmed clip like stock
			return <StockScene scene={shot} />;
		case 'ai_image':
			return <ImageScene scene={shot} />;
		case 'photo':
			return <PhotoScene scene={shot} />;
		case 'chart':
			return <ChartScene chart={shot.chart!} />;
		case 'map':
			return <MapBlock file={shot.media!} />;
		case 'title_card':
			return <TitleCard scene={shot} />;
		case 'quote':
			return <QuoteScene scene={shot} />;
		case 'chapter_card':
			return <ChapterCard shot={shot} />;
		case 'stat':
			return <StatScene stat={shot.stat!} />;
		case 'document':
			return <DocumentScene doc={shot.document!} />;
	}
};

// One grade for all footage of an episode (stock, archive, AI) so mixed sources read as one film.
const LOOKS: Record<string, string> = {
	warm: 'contrast(1.07) saturate(0.86) sepia(0.14) brightness(0.96)',
	cool: 'contrast(1.06) saturate(0.84) hue-rotate(-8deg) brightness(0.96)',
};
const FOOTAGE = new Set(['stock', 'film', 'photo', 'ai_image']);

// Every shot after the first appears over the previous one, which stays drawn for exactly that long
// (see timeline.py). Chapter cards punch in (scale down into place); everything else dissolves.
const framedPhoto = (s?: ShotData) => !!s && s.visual === 'photo' && s.photoFit === 'contain' && !s.born;

const ShotFrame: React.FC<{shot: ShotData; index: number; look: string; prev?: ShotData; next?: ShotData}> = ({shot, index, look, prev, next}) => {
	const frame = useCurrentFrame();
	const tin = Math.max(1, shot.transitionIn);
	// A photo born from the map grows out of its card over the map (BornFromMap) instead of dissolving in.
	const born = index > 0 && shot.born ? shot.born : null;
	const p = index === 0 || born ? 1 : Math.min(frame / tin, 1);
	const scale = shot.visual === 'chapter_card' && index > 0 ? 1.14 - 0.14 * easeOut(p) : 1;
	const ch = shot.texts.find((t) => t.kind === 'chapter');
	// The locator inset: the whole shot, or (map shots) only while the camera is close (where.windows, run.py).
	const where = shot.where;
	const locs = (where ? (where.windows?.length ? where.windows : [{src: where.src, from: 0, to: shot.durationFrames}]) : [])
		.map((w) => ({src: w.src, delay: Math.max(w.from, tin + 8), until: Math.min(w.to, shot.durationFrames - 6)}))
		.filter((w) => w.until - w.delay > 24);
	const stack: TopRightStack = {loc: locs.map((w) => ({from: w.delay - 2, to: w.until + 14})), bottom: locBottom(where?.label)};
	const now = shot.now;
	const tags: {from: number; hold: number; text: string; kicker?: string}[] = shot.texts
		.filter((t) => t.kind === 'year')
		.map((t) => ({from: t.from, hold: t.hold ?? 90, text: t.text}));
	if (now) {
		const thenFrom = tin + 6;
		const swap = now.at + Math.round(now.wipe / 2); // THEN goes as the wipe passes the middle, NOW follows it
		if (now.then) tags.push({from: thenFrom, hold: Math.max(24, swap - thenFrom), text: now.then, kicker: 'THEN'});
		tags.push({from: swap + (now.then ? 14 : 0), hold: Math.max(24, shot.durationFrames - swap - 40), text: now.year, kicker: 'NOW'});
	}
	const body = FOOTAGE.has(shot.visual) && LOOKS[look] ? (
		<AbsoluteFill style={{filter: LOOKS[look]}}>
			<ShotBody shot={shot} />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(0,0,0,0.42) 100%)'}} />
		</AbsoluteFill>
	) : (
		<ShotBody shot={shot} />
	);
	// The top-right corner, one stacking rule (CornerTag): below the locator while it is up.
	const tagTops = tags.map((t) => belowLocator(stack, t.from, t.from + t.hold + 16, LOC_TOP));
	const questions = shot.texts
		.filter((t) => t.kind === 'question')
		.map((t) => ({t, top: belowLocator(stack, t.from, t.from + (t.hold ?? 120) + 10, QUESTION_TOP)}));
	// What map labels and markers under the corner's overlays step aside for (MapBlock).
	const corner = [
		...tags.map((t, k) => ({from: t.from, to: t.from + t.hold + 16, box: tagBox(tagTops[k], W)})),
		...stack.loc.map((w) => ({...w, box: [W - LOC_TOP - LOC_W - 12, LOC_TOP - 12, W, stack.bottom + 12] as [number, number, number, number]})),
		...questions.map(({t, top}) => ({from: t.from, to: t.from + (t.hold ?? 120) + 10, box: questionBox(t.text, top, W)})),
	];
	// Two framed prints in a row: the prints fade out and in one after the other (PhotoScene), not both at once.
	const printFade = {tin: index > 0 && framedPhoto(shot) && framedPhoto(prev) ? tin : 0, tout: framedPhoto(shot) && framedPhoto(next) ? next!.transitionIn : 0};
	// The map shot under a photo born from it: the card's place, so the labels it covers fade (MapBlock).
	const bornNext = useMemo(
		() => (shot.visual === 'map' && next?.born ? {born: next.born, from: shot.durationFrames - next.transitionIn, tin: next.transitionIn, fill: !!next.depth} : null),
		[shot, next],
	);
	// Map dissolving into map: lines and names hand over one after the other when the views differ (MapBlock).
	const mapOf = (s?: ShotData) => (s && s.visual === 'map' && s.media && !s.born ? s.media : null);
	const neighbours = useMemo(
		() => (shot.visual === 'map' ? {prev: index > 0 ? mapOf(prev) : null, next: mapOf(next), tin, tout: next?.transitionIn ?? 0, dur: shot.durationFrames} : null),
		[shot, prev, next, index, tin],
	);
	return (
		<ChapterWindow.Provider value={ch ? {from: ch.from, to: ch.from + (ch.hold ?? 84) + 12, box: chapterBox(ch.text, ch.n, H)} : null}>
		<CornerWindow.Provider value={corner}>
		<TopRight.Provider value={stack}>
		<BornNext.Provider value={bornNext}>
		<PrintFade.Provider value={printFade}>
		<MapNeighbours.Provider value={neighbours}>
		<AbsoluteFill style={{opacity: p, transform: scale !== 1 ? `scale(${scale})` : undefined, backgroundColor: born && frame < tin ? undefined : colors.bg}}>
			{born ? (
				<BornFromMap born={born} tin={tin} fill={!!shot.depth}>
					{body}
				</BornFromMap>
			) : (
				body
			)}
			{tags.map((t, k) => (
				<Sequence key={`tag${k}`} from={t.from} layout="none">
					<CornerTag text={t.text} kicker={t.kicker} hold={t.hold} top={tagTops[k]} />
				</Sequence>
			))}
			{locs.map((w, k) => (
				<Locator key={`loc${k}`} src={w.src} label={where?.label ?? ''} delay={w.delay} until={w.until} />
			))}
			{shot.texts.map((t, k) => {
				if (t.kind === 'question') {
					return (
						<Sequence key={k} from={t.from} layout="none">
							<QuestionCard text={t.text} hold={t.hold ?? 120} top={questions.find((q) => q.t === t)?.top} />
						</Sequence>
					);
				}
				if (t.kind === 'year') return null; // drawn with the corner tags above
				if (t.kind === 'chapter') {
					return (
						<Sequence key={k} from={t.from} layout="none">
							<ChapterTag text={t.text} n={t.n} hold={t.hold ?? 84} />
						</Sequence>
					);
				}
				const next = shot.texts.slice(k + 1).find((x) => x.kind !== 'question' && x.kind !== 'chapter' && x.kind !== 'year');
				// on a then-and-now photo the photo's label goes as today's view comes in (it names the old picture)
				const hold = Math.min(96, (next ? next.from : shot.durationFrames) - t.from - 14, now ? now.at - t.from + 4 : Infinity);
				return hold > 20 ? (
					<Sequence key={k} from={t.from} layout="none">
						<OnScreenText text={t.text} countUp={t.countUp} delay={0} hold={hold} instant={t.instant} />
					</Sequence>
				) : null;
			})}
		</AbsoluteFill>
		</MapNeighbours.Provider>
		</PrintFade.Provider>
		</BornNext.Provider>
		</TopRight.Provider>
		</CornerWindow.Provider>
		</ChapterWindow.Provider>
	);
};

export const Episode: React.FC<Timeline> = ({shots, words, showCaptions, look, width, height, uiScale}) => {
	setFrame(width, height, uiScale ?? 1); // before any map draws (see map/geometry.ts)
	return (
		<AbsoluteFill style={{backgroundColor: colors.bg}}>
			{shots.map((shot, i) => (
				<Sequence key={shot.id} from={shot.startFrame} durationInFrames={shot.durationFrames} layout="none">
					<ShotFrame shot={shot} index={i} look={look ?? 'none'} prev={shots[i - 1]} next={shots[i + 1]} />
				</Sequence>
			))}
			{showCaptions ? <Captions words={words} /> : null}
		</AbsoluteFill>
	);
};
