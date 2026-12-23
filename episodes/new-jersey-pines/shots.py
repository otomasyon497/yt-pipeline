"""STAGE 1 of new-jersey-pines (2026-12-23): one plain map per paragraph, ONLY so that script.json exists for the claim log and the voice.
Every picture is placed by hand in stage 2, on the narrator's real word times. Never render this file."""
from helpers import P, TEXT, m, near, v

PINES = near(-74.55, 39.85, 2.4)
STAGE = 1
for k in list(TEXT):
    P(k, m(0, v(PINES)))
