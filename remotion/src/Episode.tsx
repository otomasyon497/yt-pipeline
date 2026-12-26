import React, {useMemo} from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import {BornFromMap} from './components/BornFromMap';
import {BornNext} from './components/bornCard';
import {Captions} from './components/Captions';
import {ChapterTag, ChapterWindow, chapterBox} from './components/ChapterTag';
import {CornerTag, CornerWindow, LOC_TOP, LOC_W, TopRight, belowLocator, locBottom, tagBox, type TopRightStack} from './components/CornerTag';
import {EndCard} from './components/EndCard';
import {Locator} from './components/Locator';
import {OnScreenText} from './components/OnScreenText';
import {QUESTION_TOP, QuestionCard, questionBox} from './components/QuestionCard';
import {CAPTION_FONT, FILM_TAG_H, printLayoutOf, printRect} from './components/printLayout';
import {H, W, setFrame} from './map/geometry';
import {textWidth} from './map/labels';
import {MapBlock, MapNeighbours} from './map/MapBlock';
import {ChapterCard} from './scenes/ChapterCard';
import {ChartScene} from './scenes/ChartScene';
import {DocumentScene} from './scenes/DocumentScene';
import {ImageScene} from './scenes/ImageScene';
import {BoardScene} from './scenes/BoardScene';
import {ClockScene} from './scenes/ClockScene';
import {SignsScene} from './scenes/SignsScene';
import {CardWords} from './components/CardDrift';
import {PhotoScene, PrintFade} from './scenes/PhotoScene';
import {ProfileScene} from './scenes/ProfileScene';
import {Terrain3DScene} from './scenes/Terrain3DScene';
import {QuoteScene} from './scenes/QuoteScene';
import {StatScene} from './scenes/StatScene';
import {StockScene} from './scenes/StockScene';
import {TitleCard} from './scenes/TitleCard';
import {colors, easeOut} from './theme';
import type {ScreenText, ShotData, Timeline} from './types';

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
			return <ChartScene chart={shot.chart!} backdrop={shot.backdrop} />;
		case 'map':
			return <MapBlock file={shot.media!} />;
		case 'title_card':
			return <TitleCard scene={shot} />;
		case 'quote':
			return <QuoteScene scene={shot} />;
		case 'chapter_card':
			return <ChapterCard shot={shot} />;
		case 'stat':
			return <StatScene stat={shot.stat!} backdrop={shot.backdrop} />;
		case 'document':
			return <DocumentScene doc={shot.document!} backdrop={shot.backdrop} />;
		case 'profile':
			return <ProfileScene spec={shot.profile!} />;
		case 'terrain3d':
			return <Terrain3DScene spec={shot.terrain3d!} />;
		case 'board':
			return <BoardScene board={shot.board!} durationFrames={shot.durationFrames} />;
		case 'signs':
			return <SignsScene spec={shot.signs!} />;
		case 'clock':
			return <ClockScene spec={shot.clock!} />;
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
const framedPhoto = (s?: ShotData) => !!s && (s.visual === 'photo' || s.visual === 'film') && s.photoFit === 'contain' && !s.born;

// How long a title (OnScreenText) holds: until the next one, at most 4 s. On a then-and-now photo the photo's label
// goes as today's view comes in (it names the old picture).
const UNDER_TITLE = 200; // the title box ends at 173 px
const titleHold = (shot: ShotData, k: number, now: ShotData['now']) => {
	const t = shot.texts[k];
	const next = shot.texts.slice(k + 1).find((x) => !x.kind);
	return Math.min(96, (next ? next.from : shot.durationFrames) - t.from - 14, now ? now.at - t.from + 4 : Infinity);
};

// A chapter opener never covers a card (2026-12-10, Texas 5:23: the chapter 3 title lay over the 1876 constitution's
// text). On a card (document, stat, quote, chart, title) it moves to the chapter's first picture shot (map, photo,
// footage) long enough to show it; with none before the next chapter it is left out (YouTube's chapters remain).
const CARDS = new Set(['document', 'stat', 'quote', 'chart', 'title_card', 'signs', 'clock']);
const PICTURES = new Set(['map', 'photo', 'stock', 'film', 'ai_image']);
const CHAPTER_MIN = 8 + 48 + 14; // frames: in, readable hold, out
const moveChapters = (shots: ShotData[]): ShotData[] => {
	const out = shots.map((s) => ({...s, texts: [...s.texts]}));
	out.forEach((shot, i) => {
		const ch = shot.texts.find((t) => t.kind === 'chapter');
		if (!ch || !CARDS.has(shot.visual)) return;
		shot.texts = shot.texts.filter((t) => t !== ch);
		for (let j = i + 1; j < out.length; j++) {
			const s = out[j];
			if (s.visual === 'chapter_card' || s.texts.some((t) => t.kind === 'chapter')) return;
			if (!PICTURES.has(s.visual) || s.born || s.now || s.durationFrames < CHAPTER_MIN) continue;
			const from = Math.max(ch.from, s.transitionIn);
			const moved: ScreenText = {...ch, from, hold: Math.min(ch.hold ?? 84, s.durationFrames - from - 14)};
			s.texts = [...s.texts, moved].sort((a, b) => a.from - b.from);
			return;
		}
	});
	return out;
};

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
		.map((w) => ({src: w.src, delay: Math.max(w.from, tin + 8), until: Math.min(w.to, shot.durationFrames - (next?.transitionIn ?? 0) - 6)}))
		.filter((w) => w.until - w.delay > 24);
	const stack: TopRightStack = {loc: locs.map((w) => ({from: w.delay - 2, to: w.until + 14})), bottom: locBottom(where?.label)};
	const now = shot.now;
	// Words never stand over the next picture (user 2026-12-25): a card, tag or title that began at `from` ends in time.
	const leave = shot.durationFrames - (next?.transitionIn ?? 0);
	const until = (from: number, hold: number, fade = 10) => Math.max(1, Math.min(hold, leave - from - fade));
	// A framed print's words stand beside or under it, never over it (components/printLayout, user 2026-12-18).
	const L = printLayoutOf(shot, W, H);
	const tags: {from: number; hold: number; text: string; kicker?: string; foot?: boolean}[] = shot.texts
		.filter((t) => t.kind === 'year')
		.map((t) => ({from: t.from, hold: until(t.from, t.hold ?? 90, 16), text: t.text}));
	// An old film's own year, as long as it runs: at the foot of the column beside a framed film (the question card has the
	// top); on a full-screen film in the corner, unless the question card needs that corner.
	const film = shot.texts.find((t) => t.kind === 'film');
	if (film && (L?.column || !shot.texts.some((t) => t.kind === 'question'))) {
		tags.push({from: film.from, hold: until(film.from, shot.durationFrames, 16), text: film.text, kicker: 'FILM', foot: !!L?.column});
	}
	if (now) {
		const thenFrom = tin + 6;
		const swap = now.at + Math.round(now.wipe / 2); // THEN goes as the wipe passes the middle, NOW follows it
		if (now.then) tags.push({from: thenFrom, hold: Math.max(24, swap - thenFrom), text: now.then, kicker: 'THEN'});
		tags.push({from: swap + (now.then ? 14 : 0), hold: until(swap + (now.then ? 14 : 0), Math.max(24, shot.durationFrames - swap - 40), 16), text: now.year, kicker: 'NOW'});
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
	const tagTops = tags.map((t) => (L?.column ? (t.foot ? L.column.bottom - FILM_TAG_H : L.column.top) : belowLocator(stack, t.from, t.from + t.hold + 16, LOC_TOP)));
	// The title box (OnScreenText, top left): map labels keep clear of it too (2026-12-10: ring names on close-ups).
	const titles = (H < W ? shot.texts.flatMap((t, k) => (t.kind ? [] : [{t, hold: until(t.from, titleHold(shot, k, now))}])).filter((x) => x.hold > 20) : [])
		.map((x) => ({...x, box: [80, 70, 104 + 40 + textWidth(x.t.text, 48, 1) + 40, 190] as [number, number, number, number]}));
	// A long title reaches across to the question card (New Jersey 14:28, 2026-12-23): the card then stands below it.
	const questions = shot.texts
		.filter((t) => t.kind === 'question')
		.map((t) => {
			const until = t.from + (t.hold ?? 120) + 10;
			const met = !L && titles.some((x) => x.t.from < until && t.from < x.t.from + x.hold + 10 && x.box[2] > questionBox(t.text, 0, W)[0]);
			return {t, top: Math.max(belowLocator(stack, t.from, until, QUESTION_TOP), met ? UNDER_TITLE : 0)};
		});
	// What map labels and markers under the corner's overlays step aside for (MapBlock).
	const corner = [
		...titles.map(({t, hold, box}) => ({from: t.from, to: t.from + hold + 10, box})),
		...tags.map((t, k) => ({from: t.from, to: t.from + t.hold + 16, box: tagBox(tagTops[k], W)})),
		...stack.loc.map((w) => ({...w, box: [W - LOC_TOP - LOC_W - 12, LOC_TOP - 12, W, stack.bottom + 12] as [number, number, number, number]})),
		...questions.map(({t, top}) => ({from: t.from, to: t.from + (t.hold ?? 120) + 10, box: questionBox(t.text, top, W)})),
	];
	// Two framed prints in a row: the prints fade out and in one after the other (PhotoScene), not both at once.
	const printFade = {tin: index > 0 && framedPhoto(shot) && framedPhoto(prev) ? tin : 0, tout: framedPhoto(shot) && framedPhoto(next) ? next!.transitionIn : 0};
	const cardWords = useMemo(() => ({tin: index > 0 ? tin : 0, tout: next?.transitionIn ?? 0, dur: shot.durationFrames}), [shot, next, index, tin]);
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
		<CardWords.Provider value={cardWords}>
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
					<CornerTag text={t.text} kicker={t.kicker} hold={t.hold} top={tagTops[k]} left={L?.column ? L.column.left : undefined} />
				</Sequence>
			))}
			{locs.map((w, k) => (
				<Locator key={`loc${k}`} src={w.src} label={where?.label ?? ''} delay={w.delay} until={w.until} />
			))}
			{shot.texts.map((t, k) => {
				if (t.kind === 'question') {
					return (
						<Sequence key={k} from={t.from} layout="none">
							<QuestionCard text={t.text} hold={until(t.from, t.hold ?? 120)} top={questions.find((q) => q.t === t)?.top} at={L?.column ?? null} />
						</Sequence>
					);
				}
				if (t.kind === 'year' || t.kind === 'film') return null; // drawn with the corner tags above
				if (t.kind === 'chapter') {
					return (
						<Sequence key={k} from={t.from} layout="none">
							<ChapterTag text={t.text} n={t.n} hold={until(t.from, t.hold ?? 84, 12)} at={L?.chapter ?? null} />
						</Sequence>
					);
				}
				const hold = until(t.from, titleHold(shot, k, now));
				return hold > 20 ? (
					<Sequence key={k} from={t.from} layout="none">
						<OnScreenText text={t.text} countUp={t.countUp} delay={0} hold={hold} instant={t.instant} at={L?.caption ? {...L.caption, font: CAPTION_FONT} : null} />
					</Sequence>
				) : null;
			})}
		</AbsoluteFill>
		</MapNeighbours.Provider>
		</CardWords.Provider>
		</PrintFade.Provider>
		</BornNext.Provider>
		</TopRight.Provider>
		</CornerWindow.Provider>
		</ChapterWindow.Provider>
	);
};

export const Episode: React.FC<Timeline> = ({shots, words, showCaptions, look, width, height, uiScale, endCard}) => {
	setFrame(width, height, uiScale ?? 1); // before any map draws (see map/geometry.ts)
	// A print born from the map ends its growth where its own layout puts it (printLayout), not at the old centre.
	const placed = useMemo(
		() =>
			moveChapters(shots).map((s) => {
				const L = s.born ? printLayoutOf(s, width, height) : null;
				return L && s.born ? {...s, born: {...s.born, rect: printRect(L)}} : s;
			}),
		[shots, width, height],
	);
	return (
		<AbsoluteFill style={{backgroundColor: colors.bg}}>
			{placed.map((shot, i) => (
				<Sequence key={shot.id} from={shot.startFrame} durationInFrames={shot.durationFrames} layout="none">
					<ShotFrame shot={shot} index={i} look={look ?? 'none'} prev={placed[i - 1]} next={placed[i + 1]} />
				</Sequence>
			))}
			{endCard ? (
				<Sequence from={endCard.from} layout="none">
					<EndCard card={endCard} />
				</Sequence>
			) : null}
			{showCaptions ? <Captions words={words} /> : null}
		</AbsoluteFill>
	);
};
