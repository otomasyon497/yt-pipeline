// Draw some pieces of a film (pipeline/pieces.py): one browser, one bundle, one H.264 file per piece, named by its key.
//   node pieces.mjs <timeline.json> <pieces.json> <job number, or "all"> <out folder>
// GL=angle draws with the graphics card (local tests); a piece that fails is reported and the others are still drawn.
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, selectComposition} from '@remotion/renderer';

const [propsPath, planPath, job, outDir] = process.argv.slice(2);
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8'));
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
fs.mkdirSync(outDir, {recursive: true});
// A finished piece carries its final name, so one that is already there (an earlier attempt of the same job) is left alone.
const todo = (job === 'all' ? plan.jobs.flat() : (plan.jobs[Number(job)] ?? [])).filter((p) => !fs.existsSync(path.join(outDir, `${p.key}.mp4`)));
if (todo.length === 0) {
	console.log('nothing left to draw');
	process.exit(0);
}
const chromiumOptions = {gl: process.env.GL ?? 'swangle'};
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: path.resolve('public')});
const browser = await openBrowser('chrome', {chromiumOptions});
const composition = await selectComposition({serveUrl, id: 'Episode', inputProps, chromiumOptions, puppeteerInstance: browser});
console.log(`ready after ${((Date.now() - t0) / 1000).toFixed(0)} s, ${todo.length} piece(s)`);
let failed = 0;
for (const p of [...todo].sort((a, b) => a.from - b.from)) {
	const t = Date.now();
	const out = path.join(outDir, `${p.key}.mp4`);
	const tmp = path.join(outDir, `${p.key}.part.mp4`);
	try {
		await renderMedia({
			composition, serveUrl, inputProps, puppeteerInstance: browser, chromiumOptions,
			codec: 'h264', crf: 20, x264Preset: 'veryfast', imageFormat: 'jpeg', jpegQuality: 88, muted: true,
			frameRange: [p.from, p.to], concurrency: Number(process.env.CONCURRENCY ?? 2), outputLocation: tmp, logLevel: 'error',
		});
		fs.renameSync(tmp, out);
		const n = p.to - p.from + 1;
		const s = (Date.now() - t) / 1000;
		console.log(`piece ${p.key} ${p.shots}: frames ${p.from}-${p.to}, ${s.toFixed(0)} s (${(n / s).toFixed(1)} frames a second)`);
	} catch (e) {
		failed++;
		fs.rmSync(tmp, {force: true});
		console.log(`::error::piece ${p.key} ${p.shots} (frames ${p.from}-${p.to}): ${String(e?.stack ?? e).slice(0, 900)}`);
	}
}
await browser.close({silent: true});
console.log(`drawn ${todo.length - failed} of ${todo.length} after ${((Date.now() - t0) / 1000).toFixed(0)} s`);
process.exit(failed ? 1 : 0);
