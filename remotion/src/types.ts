export type Visual = 'stock' | 'film' | 'ai_image' | 'photo' | 'chart' | 'map' | 'title_card' | 'quote' | 'chapter_card' | 'stat' | 'document' | 'profile' | 'terrain3d' | 'board' | 'signs' | 'clock';
// Two or three pictures side by side, each from its own shot frame; from `leave` on they go out and their frames stay empty.
export type BoardSpec = {panels: {src: string; label: string; from: number; size?: [number, number]}[]; size: [number, number]; leave: number | null};
// A row of signs (pipeline/timeline.py signs_spec): from / stampFrom = shot frames, null = there from the start.
export type SignsSpec = {
	title: string | null;
	open: number;
	signs: {icon: string; label: string; count: number; tint: 'accent' | 'red' | 'teal' | 'blue' | 'white'; stamp: string | null; from: number | null; stampFrom: number | null}[];
};
// A clock whose hands run from `start` to `end` (minutes, end may pass midnight) and arrive at shot frame `arrive`.
export type ClockSpec = {start: number; end: number; arrive: number; label: string | null};
// 3D terrain (pipeline/run.py terrain3d_spec): 16-bit height PNG + texture in public/media, metres and camera.
export type Terrain3DSpec = {
	heights: string;
	texture: string;
	sizeM: number;
	min: number;
	max: number;
	exaggerate: number;
	orbit: number;
	heading: number;
	tilt: number;
	title: string | null;
	marks: {text: string; u: number; v: number; elev: number}[];
};
// Cross-section (pipeline/run.py profile_spec): ground heights along a line, km from its start.
export type ProfileSpec = {
	km: number[];
	elev: number[];
	lengthKm: number;
	min: number;
	max: number;
	exaggerate: number;
	title: string | null;
	labelFrom: string | null;
	labelTo: string | null;
	marks: {text: string; km: number; elev: number}[];
	draw: number;
	flood?: {index: number; metres: number} | null; // illustration: rain on the slopes, water rising in this valley
};

// A public-domain page with its key lines marked (rects: page fractions, top-left origin), or a clipping card.
export type DocSpec = {
	src?: string | null;
	aspect?: number | null; // page height / width
	rects?: [number, number, number, number][] | null;
	text?: string | null;
	highlight?: string | null;
	title?: string | null;
	source: string;
};

// Full-screen number card: `value` counts up when the pipeline found a number in it (never a bare year).
export type StatSpec = {value: string; label: string; note?: string | null; source?: string | null; countUp: CountUp | null};

// Absolute frames; `p` = paragraph index (caption phrases never cross paragraphs).
export type Word = {text: string; start: number; end: number; p: number};

export type ChartSpec = {
	type: 'bar' | 'line' | 'columns';
	title: string | null;
	unit: string;
	data: [string, number][];
	source?: string | null;
	ref?: [number, string] | null;
	highlight?: number | null;
	// Shot frames at which the last reveal.length items appear (spoken in the narration); the rest are there at once.
	reveal?: number[];
	// A second line over the same years, on its own scale; reveal[0] is the frame it starts to draw.
	second?: {unit: string; data: [string, number][]; highlight?: number | null} | null;
	// Columns: what above / below the reference means, and the run of years that keeps its colours.
	sides?: [string, string] | null;
	focus?: [string, string] | null;
	// Columns named later in the sentence: from shot frame `at` they keep their colour, the others step back.
	stress?: {labels: string[]; at: number} | null;
};

// Number inside an on-screen label that counts up ("About $9.6 billion"), decided by pipeline/timeline.py.
export type CountUp = {prefix: string; value: number; decimals: number; commas: boolean; suffix: string};
// instant: a Short's hook line, fully on screen from the first frame (no slide-in).
export type ScreenText = {text: string; from: number; countUp: CountUp | null; kind?: 'label' | 'question' | 'chapter' | 'year' | 'film'; hold?: number; instant?: boolean; n?: number};

// Documentary devices (2026-12-07, pipeline/devices.py). A photo born from the map: `block` = the map block JSON drawn
// under it, `offset` = this shot's start in that block's frames, x/y = the place (unit Mercator), aspect = photo w/h, px = its width,
// fit = how PhotoScene shows it (the card is the photo's own rect: the whole frame or the framed print).
export type BornSpec = {block: string; offset: number; x: number; y: number; aspect: number; px: number; fit: 'cover' | 'contain'; rect?: [number, number, number, number]};
// Then and now: today's satellite view (`src`) wipes in over the photo from shot frame `at` for `wipe` frames;
// corner tags THEN <then> and NOW <year>.
// label: a short name for the spot, shown beside a ring at the exact place on today's view (default "HERE IN <then>").
export type NowSpec = {src: string; year: string; at: number; wipe: number; then: string | null; label?: string | null};

// A clip made from satellite pictures (pipeline/moving.py): the running year ([shot frame, year] steps; none for a storm),
// outline paths and marked places in the clip's own 1920x1080 pixels.
export type MovingSpec = {counter: [number, string][]; paths: string[]; marks: {text: string; x: number; y: number}[]; unit?: string};

export type KenBurns = {z0: number; z1: number; x0: number; x1: number; y0: number; y1: number};

export type BackdropSpec = {src: string; side: boolean}; // side: a portrait at the right, the text keeps to the left

export type ShotData = {
	id: string;
	visual: Visual;
	startFrame: number;
	durationFrames: number; // includes the overlap the next shot dissolves over
	transitionIn: number; // frames this shot takes to appear over the previous one
	media: string | null; // stock clip, AI image, or the map block JSON
	texts: ScreenText[]; // lower-third labels, frames relative to the shot
	onScreenText: string | null; // title of title / chapter cards
	subtitle: string | null;
	chart: ChartSpec | null;
	stat?: StatSpec | null;
	document?: DocSpec | null;
	profile?: ProfileSpec | null;
	terrain3d?: Terrain3DSpec | null;
	board?: BoardSpec | null;
	signs?: SignsSpec | null;
	backdrop?: BackdropSpec | null; // the photograph behind a stat, quote or document card
	clock?: ClockSpec | null;
	quote: string | null;
	author: string | null;
	kenBurns: KenBurns;
	chapterNumber: number | null;
	photoFit: 'cover' | 'contain' | null; // archive photos (and 4:3 films): full frame, or framed over a blurred copy
	photoSize?: [number, number] | null; // a framed print's pixels (components/printLayout: the print and its words)
	moving?: MovingSpec | null; // film shots made from satellite pictures
	depth?: string | null; // depth map of a full-frame photo (photo_motion = parallax): a 2.5D move in PhotoScene
	// locator inset (stock / photo / AI shots; map close-ups). windows: a map shot's stretches narrower than
	// run.LOCATOR_CLOSE (shot frames, each with the inset of its place); without them it shows the whole shot.
	where?: {src: string; label: string; windows?: {src: string; from: number; to: number}[] | null} | null;
	cardBg?: CardBg | null; // chapter cards: blurred image of what comes next
	born?: BornSpec | null; // photo: grows out of a card pinned at its place on the map before it
	now?: NowSpec | null; // photo: turns into today's satellite view of the same spot
};

// Screen placement of the chapter card backdrop (a map block's image around its first view, or a photo).
export type CardBg = {src: string; left: number; top: number; width: number; height: number; cover?: boolean};

export type ChapterMark = {title: string; startFrame: number; mood: string};

export type Timeline = {
	fps: number;
	width: number;
	height: number;
	uiScale?: number; // map labels / markers / lines (1.4 in Shorts)
	totalFrames: number;
	showCaptions: boolean;
	mapStyle: string;
	look?: 'none' | 'warm' | 'cool';
	shots: ShotData[];
	words: Word[];
	chapters: ChapterMark[];
	endCard?: EndCardData | null; // long videos: neon frames around YouTube's end screen boxes (pipeline/endcard.py)
};

export type EndCardData = {
	from: number; // frame the tubes light up (the Studio end screen starts a few frames later)
	video1: [number, number, number, number]; // x, y, w, h in px: YouTube's first video box (the related video)
	video2: [number, number, number, number]; // the second video box (YouTube's pick for the viewer)
	subscribe: [number, number, number]; // centre x, centre y, diameter of the subscribe circle
	clear?: boolean; // the map under it is a night of lights without names: it stays sharp
};
