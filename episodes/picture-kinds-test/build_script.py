"""Silent test clip of the six picture kinds chosen on 2026-12-22 (docs/ig-pages-study.md), all on Eastern Montana.
    python episodes/picture-kinds-test/build_script.py     writes script.json"""
import json
from pathlib import Path
HERE = Path(__file__).parent
POP = json.loads((HERE / "geo/county_population.json").read_text(encoding="utf-8"))
PLOW = "archive:plow_that_broke_the_plains"
Y = [1984, 1986, 1988, 1990, 1992, 1994, 1996, 1998, 2000, 2002, 2004, 2006, 2008, 2010, 2013, 2015, 2017, 2019, 2021, 2022, 2024, 2026]


def p(text, *shots):
    return {"text": text, "shots": list(shots)}


def film(ref, start, at=0, **k):
    return {"type": "film", "at": at, "film": ref, "film_start": start, **k}


paragraphs = [
    p("The grass was cheap and the cattle came first. Then came the posters, and the posters promised a farm to anyone who could pay a few dollars. "
      "The wheat did well, and then the rain stopped.",
      film(PLOW, 324.0, film_year=1936, on_screen_text="Cattle on the open plains"),
      film(PLOW, 912.0, at="Then came the posters", film_year=1936),
      film(PLOW, 1273.0, at="The wheat did well", film_year=1936)),
    p("This is the Missouri River in 1914, drawn by the government's own surveyors, bend by bend. And this is the same place today, "
      "with one of the biggest earth dams in the world across it, and a lake behind it.",
      {"type": "map", "at": 0, "map": {"satellite": True, "cut": True, "steps": [
          {"at": 0, "view": {"lon": -106.405, "lat": 48.0325, "span": 0.17},
           "compare": {"before": "topo:MT_Nashua_472866_1914_62500", "after": "2021-01-01/2021-12-31", "source": "naip", "label_after": "2021",
                       "until": "And this is", "seconds": 3.2}},
          {"at": "And this is", "view": {"lon": -106.405, "lat": 48.0325, "span": 0.17}}]}}),
    p("From space you can watch one coal mine eat its way across the hills around Colstrip, one summer after another, for more than forty years. "
      "Every pale stripe is ground that was opened, and a few years later much of it is covered again.",
      {"type": "film", "at": 0, "made": {"kind": "years", "view": {"lon": -106.66, "lat": 45.875, "span": 0.40}, "years": Y,
                                         "marks": [{"text": "Colstrip", "lon": -106.624, "lat": 45.884}]}}),
    p("And this is what the weather looks like out here. Seven hours of one November day, seen from a satellite, with nothing to slow the clouds down.",
      {"type": "film", "at": 0, "made": {"kind": "storm", "view": {"lon": -106.5, "lat": 46.6, "span": 25}, "start": "2026-11-17T15:00", "hours": 7,
                                         "outline": "file:region.geojson"}}),
    p("Color every county by what has happened since 1930, red for fewer people and green for more, and let the years run. By 1960, an air base makes one county "
      "in the north turn green. Then the base closes, and the red comes back. Today only four of the eighteen are green.",
      {"type": "map", "at": 0, "map": {"cut": True, "steps": [
          {"at": 0, "view": {"lon": -103.45, "lat": 47.25, "span": 15},
           "living": {"file": "file:counties18.geojson", "key": "area", "years": POP["years"], "values": POP["values"], "title": "People in 18 counties"}},
          {"at": "By 1960", "year": 1960}]}}),
    p("And in the middle of all of it, the animal that was here before any of us is still here, in the snow.",
      film("nps:25C528B1-0A72-453B-B608-4C8423A3E3DE", 3.0)),
]
script = {"title": "Six new picture kinds (silent test, 2026-12-22)", "test_clip": True, "voice": "am_michael", "voice_speed": 1.22,
          "map_style": "satellite", "map_terrain": True, "look": "warm",
          "chapters": [{"title": "Picture kinds", "paragraphs": paragraphs}]}
(HERE / "script.json").write_text(json.dumps(script, indent=1), encoding="utf-8")
print("script.json written")
