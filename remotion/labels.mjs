// Names on every map of a prepared episode, without a render: which ones hop, vanish or never show while the view stands.
//   node labels.mjs <timeline.json>
// The user has asked for steady names since the Texas video; MapBlock logs its placements when inputProps.labelReport is set.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const HOP = 24; // px a name may shift inside a standing view (the drift moves it by a few)
const inputProps = {...JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), labelReport: true};
const maps = inputProps.shots.filter((s) => s.visual === 'map');
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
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
	for (let j = 1; j < report.length; j++) {
		const [a, b] = [report[j - 1], report[j]];
		if (b.f >= end) break;
		if (Math.abs(a.cam[2] / b.cam[2] - 1) > 0.1 || Math.hypot(a.cam[0] - b.cam[0], a.cam[1] - b.cam[1]) > 0.06 * b.cam[2]) continue;
		for (const n of b.names) {
			const o = a.names.find((q) => q[0] === n[0]);
			if (!o) continue;
			const far = Math.hypot(n[4] - o[4], n[5] - o[5]);
			const what = o[3] && n[3] && far > HOP ? `hops ${Math.round(far)} px${o[6] !== n[6] ? ` (${o[6]} -> ${n[6]})` : ''}` : o[3] && !n[3] ? 'vanishes' : '';
			if (!what) continue;
			console.log(`${shot.id} ${clock(shot.startFrame + b.f)}  ${n[1]} ${what}${n[2] === 'context' ? ' (quiet name)' : ''}`);
			bad++;
		}
	}
}
console.log(`${maps.length} maps, ${seen.size} read: ${bad ? `${bad} place(s) to look at` : 'every name stands still'}`);
process.exit(bad ? 1 : 0);
