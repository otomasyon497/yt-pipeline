import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {colors} from '../theme';
import type {BackdropSpec} from '../types';
import {Graticule} from './Graticule';

// The ground of a number, quotation or clipping card: a photograph (pipeline/backdrop.py made it dark and soft, or put a portrait at the
// right) that moves slowly in, or, without one, the plain dark ground with its glow and faint grid.
export const CardGround: React.FC<{backdrop?: BackdropSpec | null; glow?: string}> = ({backdrop, glow = 'radial-gradient(ellipse at 25% 30%, rgba(245,166,35,0.10), transparent 60%)'}) => {
	const frame = useCurrentFrame();
	if (!backdrop) {
		return (
			<>
				<AbsoluteFill style={{background: glow}} />
				<Graticule />
			</>
		);
	}
	const z = 1.03 + 0.00022 * frame; // about half a percent a second, against the card's own slow step back
	return (
		<AbsoluteFill style={{backgroundColor: colors.bg}}>
			<Img src={staticFile(`media/${backdrop.src}`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z.toFixed(5)})`, transformOrigin: backdrop.side ? '78% 40%' : '60% 50%', willChange: 'transform'}} />
		</AbsoluteFill>
	);
};
