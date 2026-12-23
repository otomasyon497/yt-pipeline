"""STAGE 1 of san-luis-valley (2026-12-23): one plain map per paragraph, ONLY so that script.json exists for the claim log and the voice
cost. Every picture is placed by hand in stage 2, on the narrator's real word times. Never render this file."""
from helpers import P, TEXT, m, near, v

VALLEY = near(-106.0, 37.65, 4.6)
STAGE = 1
for k in list(TEXT):
    P(k, m(0, v(VALLEY, highlight=["file:region.geojson@red"])))
