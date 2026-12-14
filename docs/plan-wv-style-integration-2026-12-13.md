# West Virginia (3 Jan 2027): new styles, adapted to Ink & Orbit (user, 2026-12-13)

The user: the 3 Jan video integrates what we learned from Coordinate X, Ground Truth Atlas and Aiden Maps
(docs/style-study-coordinate-x-2026-12-13.md, docs/style-study-aiden-maps-2026-12-13.md), adapted to our own look,
never copied. Skills and code are updated where needed.

## What we take, and how it looks in our videos
| # | Device | From | Ours |
|---|---|---|---|
| 1 | One-map hook: ~40 s on one map, one new layer per sentence (region, distance line, number on the map, flight out to the country and back) | CX, AM | our palette, ring markers, drawn outline, county lines |
| 2 | Cross-section: the ground cut from the side (ridges, hollows, town + railroad at the bottom, coal seam, flood water rising) | AM | own drawing from USGS 3DEP elevation (public domain), our colours, our labels |
| 3 | Relief coloured by height as a map base | AM | own DEM rendering, our colour ramp, blends with satellite like map_relief |
| 4 | 3D terrain with a slow camera turn for the hook and 2-4 key views | AM | APPROVED 2026-12-14 (test clip seen), SPARINGLY: 2-3 short shots per video, only where the land's shape is the point, never two close together |
| 5 | Numbers and words on the map, thin leader-line labels, distance lines with a label | CX, AM | callout element in our font; stable labels (2026-12-10 rule) |
| 6 | Population spikes rising/shrinking on the map (1950 vs 2020) | AM | Census data, our colours |
| 7 | Photo board: "place, year" caption on every photo; 2x2 grid for lists | CX | user's pick 2026-12-13 |
| 8 | Script rules (3-4 numbers in minute 1, flowing sentences, map lines, fresh teaser) | GTA, CX | done 2026-12-13 (hook_check, episode_check) |
| 9 | Granular chapters in the description (each place its own chapter) | AM | from script chapter marks |
| 10 | A relief/3D map cover as one of the three A/B covers | AM | APPROVED 2026-12-13 (the other two stay template C) |
Not taken: stock or AI footage, other people's interview clips, Google Earth Studio, GTA's dark dashboard look,
lower-third strip + reasons list (not chosen by the user), their chapter cards, layouts and colours.

## Code and skills
- remotion/src/map: callout, measure line, leader labels, layer entrance animations (fill fade, outline draw, name
  wipe, marker pop), gentle turn on holds, population spikes; new ProfileBlock (cross-section); relief base raster.
- pipeline: DEM fetch (3DEP exportImage) -> profiles, hypsometric relief, flat-ground measurement.
- 3D: TerrainBlock (@remotion/three), Actions render with software GL; test clip before any use.
- Skills: episode-plan (new hook + device rules), cover-map (relief/3D variant), new terrain skill (DEM, profiles,
  relief, 3D), description chapters.

## Calendar to 3 Jan 23:00 UTC
14-15 Dec research + gate 1 | 14-20 Dec devices 1, 2, 3, 5, 7 + UP hook test clip | 16-19 Dec script + fact check,
user's text OK, voice | 19-23 Dec 3D test clip, spikes, covers | 24-29 Dec full render, user review, one fix round |
30 Dec upload, scheduled 3 Jan 23:00 UTC.
