import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {Graticule} from '../components/Graticule';
import {body, clamp01, colors, easeOut} from '../theme';
import type {Terrain3DSpec} from '../types';

// 3D terrain (2026-12-13): a square of USGS 3DEP elevation (pipeline/run.py terrain3d_spec) as a cut block of ground,
// height-coloured like the terrain maps, lit from the north-west, the camera turning slowly round it. The plane is one
// unit wide; heights are true metres / sizeM x exaggerate (the corner note says the factor). Pins stand on the ground.
const FOV = 30;
const SKIRT = 0.035; // depth of the block's cut sides (units)
const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

type Heights = {n: number; dm: number[]};

const useHeights = (file: string): Heights | null => {
	const [data, setData] = useState<Heights | null>(null);
	const [handle] = useState(() => delayRender(`terrain heights ${file}`));
	useEffect(() => {
		fetch(staticFile(`media/${file}`))
			.then((r) => r.json())
			.then((j: Heights) => {
				setData(j);
				continueRender(handle);
			})
			.catch((e) => cancelRender(e));
	}, [file, handle]);
	return data;
};

const useTexture = (file: string): THREE.Texture | null => {
	const [tex, setTex] = useState<THREE.Texture | null>(null);
	const [handle] = useState(() => delayRender(`terrain texture ${file}`));
	useEffect(() => {
		new THREE.TextureLoader().load(
			staticFile(`media/${file}`),
			(t) => {
				t.colorSpace = THREE.SRGBColorSpace;
				t.anisotropy = 8;
				setTex(t);
				continueRender(handle);
			},
			undefined,
			(e) => cancelRender(e),
		);
	}, [file, handle]);
	return tex;
};

// Camera on a circle round the block: heading 0 = from the south (+z), 90 = from the east (+x); north is -z.
const cameraAt = (spec: Terrain3DSpec, frame: number, frames: number, midY: number) => {
	const t = easeInOut(clamp01(frame / Math.max(1, frames - 1)));
	const heading = ((spec.heading + spec.orbit * t) * Math.PI) / 180;
	const tilt = (spec.tilt * Math.PI) / 180;
	const r = 1.62 - 0.12 * t; // a slow push in while it turns
	const pos = new THREE.Vector3(r * Math.cos(tilt) * Math.sin(heading), midY + r * Math.sin(tilt), r * Math.cos(tilt) * Math.cos(heading));
	return {pos, target: new THREE.Vector3(0, midY * 0.6, 0)};
};

const Rig: React.FC<{pos: THREE.Vector3; target: THREE.Vector3}> = ({pos, target}) => {
	const camera = useThree((s) => s.camera);
	camera.position.copy(pos);
	camera.lookAt(target);
	camera.updateProjectionMatrix();
	return null;
};

const Block: React.FC<{h: Heights; tex: THREE.Texture; scale: number}> = ({h, tex, scale}) => {
	const {top, sides} = useMemo(() => {
		const n = h.n;
		const g = new THREE.PlaneGeometry(1, 1, n - 1, n - 1);
		g.rotateX(-Math.PI / 2); // rows run north (-z) to south (+z), like the image
		const pos = g.attributes.position as THREE.BufferAttribute;
		for (let i = 0; i < n * n; i++) pos.setY(i, (h.dm[i] / 10) * scale);
		g.computeVertexNormals();
		// Cut sides: a wall down from every border vertex, so the square reads as a block of ground.
		const wall: number[] = [];
		const at = (r: number, c: number) => [c / (n - 1) - 0.5, (h.dm[r * n + c] / 10) * scale, r / (n - 1) - 0.5];
		const edges: [number, number][][] = [
			Array.from({length: n}, (_, c) => [0, c]),
			Array.from({length: n}, (_, r) => [r, n - 1]),
			Array.from({length: n}, (_, c) => [n - 1, n - 1 - c]),
			Array.from({length: n}, (_, r) => [n - 1 - r, 0]),
		];
		for (const e of edges) {
			for (let k = 0; k + 1 < e.length; k++) {
				const [x0, y0, z0] = at(...e[k]);
				const [x1, y1, z1] = at(...e[k + 1]);
				wall.push(x0, y0, z0, x0, -SKIRT, z0, x1, y1, z1, x1, y1, z1, x0, -SKIRT, z0, x1, -SKIRT, z1);
			}
		}
		const w = new THREE.BufferGeometry();
		w.setAttribute('position', new THREE.Float32BufferAttribute(wall, 3));
		w.computeVertexNormals();
		return {top: g, sides: w};
	}, [h, scale]);
	return (
		<>
			<mesh geometry={top}>
				<meshStandardMaterial map={tex} roughness={0.95} metalness={0} />
			</mesh>
			<mesh geometry={sides}>
				<meshStandardMaterial color="#4a3a2a" roughness={1} metalness={0} side={THREE.DoubleSide} />
			</mesh>
		</>
	);
};

export const Terrain3DScene: React.FC<{spec: Terrain3DSpec}> = ({spec}) => {
	const frame = useCurrentFrame();
	const {durationInFrames, width, height} = useVideoConfig();
	const h = useHeights(spec.heights);
	const tex = useTexture(spec.texture);
	const scale = spec.exaggerate / spec.sizeM; // units per metre of height
	const midY = ((spec.max - spec.min) * scale) / 2;
	const cam = cameraAt(spec, frame, durationInFrames, midY);
	// The pins: the same camera outside the canvas projects their ground points to the screen.
	const proj = useMemo(() => new THREE.PerspectiveCamera(FOV, width / height, 0.01, 20), [width, height]);
	proj.position.copy(cam.pos);
	proj.lookAt(cam.target);
	proj.updateMatrixWorld();
	const ui = clamp01((frame - 4) / 12);
	return (
		<AbsoluteFill style={{backgroundColor: colors.bg}}>
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, rgba(80,120,170,0.18), transparent 70%)'}} />
			<Graticule />
			{h && tex ? (
				<ThreeCanvas width={width} height={height} flat camera={{fov: FOV, near: 0.01, far: 20}}>
					<Rig pos={cam.pos} target={cam.target} />
					<hemisphereLight args={['#e6eeff', '#3a3226', 0.95]} />
					<directionalLight position={[-1.2, 1.4, -1.0]} intensity={1.7} />
					<Block h={h} tex={tex} scale={scale} />
				</ThreeCanvas>
			) : null}
			<svg width={width} height={height} style={{position: 'absolute'}}>
				{spec.marks.map((m, k) => {
					const p = new THREE.Vector3(m.u - 0.5, (m.elev - spec.min) * scale, m.v - 0.5).project(proj);
					const x = ((p.x + 1) / 2) * width;
					const y = ((1 - p.y) / 2) * height;
					const age = frame - 14 - 8 * k;
					if (age < 0 || p.z > 1) return null;
					const up = 70 * easeOut(clamp01(age / 10));
					return (
						<g key={m.text} opacity={clamp01(age / 6)}>
							<line x1={x} y1={y - 5} x2={x} y2={y - up} stroke="rgba(0,0,0,0.6)" strokeWidth={5} />
							<line x1={x} y1={y - 5} x2={x} y2={y - up} stroke="#ffffff" strokeWidth={2.2} />
							<circle cx={x} cy={y} r={6} fill="#ffffff" stroke="rgba(0,0,0,0.65)" strokeWidth={2.5} />
							<text x={x} y={y - up - 12} textAnchor="middle" fontFamily={body} fontWeight={700} fontSize={26} letterSpacing={2.6} fill="#ffffff" stroke="rgba(8,10,18,0.85)" strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">
								{m.text.toUpperCase()}
							</text>
						</g>
					);
				})}
			</svg>
			<svg width={width} height={height} style={{position: 'absolute', opacity: ui}}>
				{spec.title ? (
					<>
						<rect x={140} y={98} width={10} height={46} fill={colors.accent} />
						<text x={168} y={136} fontFamily={body} fontWeight={700} fontSize={38} letterSpacing={4} fill="#ffffff">
							{spec.title.toUpperCase()}
						</text>
					</>
				) : null}
				<text x={width - 140} y={136} textAnchor="end" fontFamily={body} fontWeight={600} fontSize={22} letterSpacing={2} fill={colors.muted}>
					{`${Math.round(spec.sizeM / 1609.344)} MILES ACROSS · HEIGHTS ×${spec.exaggerate}`}
				</text>
			</svg>
		</AbsoluteFill>
	);
};
