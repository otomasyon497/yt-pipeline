import React from 'react';
import {Composition} from 'remotion';
import {Episode} from './Episode';
import {ChartScene} from './scenes/ChartScene';
import {Thumbnail} from './Thumbnail';
import type {Timeline} from './types';

// Placeholder shown in Studio; real renders pass --props=<build>/timeline.json.
const emptyTimeline: Timeline = {fps: 24, width: 1920, height: 1080, totalFrames: 24, showCaptions: true, mapStyle: 'satellite', shots: [], words: [], chapters: []};

export const RemotionRoot: React.FC = () => (
	<>
	<Composition
		id="Thumbnail"
		component={Thumbnail}
		durationInFrames={1}
		fps={30}
		width={1280}
		height={720}
		defaultProps={{text: 'Sample Title', background: 'thumb_A.jpg', layout: 'left' as const}}
	/>
	<Composition
		id="ThumbnailVertical"
		component={Thumbnail}
		durationInFrames={1}
		fps={30}
		width={1080}
		height={1920}
		defaultProps={{text: 'Sample Title', background: 'thumb_V.jpg', layout: 'vsplit' as const}}
	/>
	{/* One chart alone, for tools/chart_check.py: the drawn chart as a still, checked before every render. */}
	<Composition
		id="ChartStill"
		component={ChartScene}
		durationInFrames={400}
		fps={24}
		width={1920}
		height={1080}
		defaultProps={{chart: {type: 'line' as const, title: 'Sample', unit: 'people', data: [['2000', 1], ['2025', 2]] as [string, number][]}}}
	/>
	<Composition
		id="Episode"
		component={Episode}
		durationInFrames={emptyTimeline.totalFrames}
		fps={emptyTimeline.fps}
		width={emptyTimeline.width}
		height={emptyTimeline.height}
		defaultProps={emptyTimeline}
		calculateMetadata={({props}) => ({
			durationInFrames: props.totalFrames,
			fps: props.fps,
			width: props.width,
			height: props.height,
		})}
	/>
	</>
);
