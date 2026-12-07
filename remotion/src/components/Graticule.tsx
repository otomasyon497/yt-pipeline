import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

// Faint map grid behind cards (2026-12-07 look): ties the number and chart screens to the maps, drifting slowly.
export const Graticule: React.FC<{opacity?: number}> = ({opacity = 1}) => {
	const frame = useCurrentFrame();
	const step = 120;
	const off = (frame * 0.25) % step;
	return (
		<AbsoluteFill
			style={{
				opacity,
				backgroundImage:
					'linear-gradient(rgba(255,255,255,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.045) 1px, transparent 1px)',
				backgroundSize: `${step}px ${step}px`,
				backgroundPosition: `${off}px ${off * 0.5}px`,
				maskImage: 'radial-gradient(ellipse at 30% 40%, black 30%, transparent 85%)',
				WebkitMaskImage: 'radial-gradient(ellipse at 30% 40%, black 30%, transparent 85%)',
			}}
		/>
	);
};
