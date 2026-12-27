import {rmSync} from 'node:fs';
// Names on every map of a prepared episode, without a render: which ones hop, vanish or never show while the view stands.
//   node labels.mjs <timeline.json> [--public <folder with media/>] [--out <every placement>.json]
// Before a render: python pipeline/run.py names <slug> (prepares the maps without their pictures and runs this).
// The user has asked for steady names since the Texas video; MapBlock logs its placements when inputProps.labelReport is set.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const option = (name) => (process.argv.includes(name) ? process.argv[process.argv.indexOf(name) + 1] : null);
const HOP = 24; // px a name may shift inside a standing view (the drift moves it by a few)
const inputProps = {...JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), labelReport: true};
const maps = inputProps.shots.filter((s) => s.visual === 'map');
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve(option('--public') ?? 'public')});
process.on('exit', () => {
	try {
		rmSync(serveUrl, {recursive: true, force: true}); // the bundle holds a copy of every picture: 240 of them had filled 40 GB of the temporary folder (27 December 2026)
	} catch {}
});
const browser = await openBrowser('chrome', {chromiumOptions: {gl: 'swangle'}});
const composition = await selectComposition({serveUrl, id: 'Episode', inputProps, puppeteerInstance: browser});
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'labels-'));
const seen = new Map();
const queue = [...maps];
const clock = (f) => `${Math.floor(f / inputProps.fps / 60)}:${((f / inputProps.fps) % 60).toFixed(1).padStart(4, '0')}`;
await Promise.all(
	[0, 1, 2].map(async (k) => {
		for (let shot = queue.shift(); shot; shot = queue.shift()) {
			await renderStill({
				composition, serveUrl, inputProps, puppeteerInstance: browser, output: path.join(tmp, `${k}.jpg`), overwrite: true, imageFormat: 'jpeg', scale: 0.2,
				frame: shot.startFrame + Math.floor(shot.durationFrames / 2), chromiumOptions: {gl: 'swangle'},
				onBrowserLog: (log) => {
					if (log.text.startsWith('LABELS ')) {
						const r = JSON.parse(log.text.slice(7));
						seen.set(r.file, r.report);
					}
				},
			});
		}
	}),
);
await browser.close({silent: true});
fs.rmSync(tmp, {recursive: true, force: true});
if (option('--out')) fs.writeFileSync(option('--out'), JSON.stringify([...seen])); // every placement, for a closer look
let bad = 0;
for (const shot of maps) {
	const report = seen.get(shot.media);
	if (!report) {
		console.log(`${shot.id}: no report`);
		bad++;
		continue;
	}
	const end = shot.durationFrames;
	const shown = new Set(report.flatMap((e) => e.names.filter((n) => n[3]).map((n) => n[0])));
	const never = new Map(report.flatMap((e) => e.names.filter((n) => !shown.has(n[0]) && n[2] !== 'context').map((n) => [n[0], n[1]])));
	if (never.size) console.log(`${shot.id} ${clock(shot.startFrame)}  never shown: ${[...never.values()].join(', ')}`);
	const strays = new Set(report.filter((e) => e.f < end).flatMap((e) => e.names.filter((n) => n[7] && n[2] !== 'context').map((n) => n[1])));
	// A background town beside its own dot there (Washington at the edge of Maryland) is a note, not an error.
	const quiet = new Set(report.filter((e) => e.f < end).flatMap((e) => e.names.filter((n) => n[7] && n[2] === 'context').map((n) => n[1])));
	if (quiet.size) console.log(`${shot.id} ${clock(shot.startFrame)}  background name over another area: ${[...quiet].join(', ')}`);
	if (strays.size) console.log(`${shot.id} ${clock(shot.startFrame)}  stands inside another area: ${[...strays].join(', ')}`);
	bad += strays.size;
	// Numbers written on the map (callouts) that lie on a name, a marker or each other: an error. On an outline or a state line: a note.
	const over = new Set(report.filter((e) => e.f < end).flatMap((e) => e.over ?? []));
	const edge = new Set(report.filter((e) => e.f < end).flatMap((e) => e.edge ?? []));
	if (over.size) console.log(`${shot.id} ${clock(shot.startFrame)}  OVERLAP: ${[...over].join('; ')}`);
	if (edge.size) console.log(`${shot.id} ${clock(shot.startFrame)}  number on a line: ${[...edge].join('; ')}`);
	bad += over.size;
	// Crowded: no clean spot was left for the name or its leader (a hint to show fewer names there, not an error).
	const tight = new Map();
	for (const e of report) if (e.f < end) for (const n of e.names) if (n[8] >= 30 && n[3]) tight.set(n[1], Math.max(n[8], tight.get(n[1]) ?? 0));
	// Views are written under 25 degrees (docs/script-rules.md); their content may open them a little. A camera that opens far beyond that usually ran after a name in
	// another part of the world: "Maryland" in Liberia, "Montana" in Bulgaria (Eastern Montana, 2026-12-22).
	const wide = report.filter((e) => e.f < end).reduce((a, e) => (e.cam[2] > a.cam[2] ? e : a), report[0]);
	if (wide.cam[2] * 360 > 33) {
		console.log(`${shot.id} ${clock(shot.startFrame + wide.f)}  opens to ${Math.round(wide.cam[2] * 360)} degrees: is every place on it the right one?`);
		bad++;
	}
	if (tight.size) console.log(`${shot.id} ${clock(shot.startFrame)}  crowded: ${[...tight].map(([k, v]) => `${k} (${v})`).join(', ')}`);
	for (let j = 1; j < report.length; j++) {
		const [a, b] = [report[j - 1], report[j]];
		if (b.f >= end) break;
		if (Math.abs(a.cam[2] / b.cam[2] - 1) > 0.1 || Math.hypot(a.cam[0] - b.cam[0], a.cam[1] - b.cam[1]) > 0.06 * b.cam[2]) continue;
		for (const n of b.names) {
			const o = a.names.find((q) => q[0] === n[0]) ?? a.names.find((q) => q[1] === n[1] && q[2] === n[2]); // or the same name on a new element
			if (!o) continue;
			const z = n[2] === 'highlight' ? a.cam[2] / b.cam[2] : 1; // a region's name is tied to the map: it grows apart with the zoom
			const far = Math.hypot(n[4] - o[4] * z, n[5] - o[5] * z);
			const what = o[3] && n[3] && far > HOP ? `hops ${Math.round(far)} px${o[6] !== n[6] ? ` (${o[6]} -> ${n[6]})` : ''}` : o[3] && !n[3] ? 'vanishes' : '';
			if (!what) continue;
			console.log(`${shot.id} ${clock(shot.startFrame + b.f)}  ${n[1]} ${what}${n[2] === 'context' ? ' (quiet name)' : ''}`);
			bad++;
		}
	}
}
console.log(`${maps.length} maps, ${seen.size} read: ${bad ? `${bad} place(s) to look at` : 'every name stands still'}`);
process.exit(bad ? 1 : 0);
