"""STAGE 1 of eastern-montana (2026-12-22): one plain map per paragraph, ONLY so that script.json exists for the claim log and the voice
cost. Every picture is placed by hand in stage 2, on the narrator's real word times. Never render this file."""
from helpers import P, TEXT, m, near, v

EAST = near(-106.4, 47.0, 9.0)
STAGE = 1
for k in list(TEXT):
    P(k, m(0, v(EAST, highlight=["file:region.geojson@red"])))
