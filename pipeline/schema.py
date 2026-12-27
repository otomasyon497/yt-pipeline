"""script.json (v2) validation: chapters -> paragraphs (continuous narration) -> shots (visuals anchored to words)."""
import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Literal, Optional, Union

from pydantic import BaseModel as PydanticModel, ConfigDict, Field, model_validator

ShotType = Literal["stock", "ai_image", "photo", "chart", "map", "title_card", "quote", "stat", "document", "film",
                   "profile", "terrain3d", "board", "signs", "clock"]
Mood = Literal["calm", "curious", "tension"]


class BaseModel(PydanticModel):
    """An unknown field name is an error: New Jersey's "text" (for on_screen_text) was dropped without a word (2026-12-23)."""
    model_config = ConfigDict(extra="forbid")


def words_of(text: str) -> list[str]:
    """Tokenisation shared by anchors, captions and alignment: whitespace-separated words."""
    return text.split()


def norm(word: str) -> str:
    return re.sub(r"[^\w]", "", word.lower())


class ChartSecond(BaseModel):
    """A second line on a line chart of years, on its own scale and in its own colour (fewer miners, more coal)."""
    unit: str = Field(max_length=40)  # what the line shows, written in its colour above the chart
    data: list[tuple[str, float]] = Field(min_length=2, max_length=10)  # (year, value)
    highlight: Optional[int] = None


class ChartStress(BaseModel):
    """Columns named later in the sentence ("in the best of them, more than seventeen inches"): from that word on they keep their
    colour and their number grows, the others step back. The picture moves with the voice instead of standing drawn."""
    labels: list[str] = Field(min_length=1, max_length=4)
    at: Union[int, str]


class Chart(BaseModel):
    # columns (2026-12-22): a record of years against its normal value `ref`: blue above it, warm below it. Up to 140 years.
    type: Literal["bar", "line", "columns"] = "bar"
    title: Optional[str] = None
    unit: str = ""
    data: list[tuple[str, float]] = Field(min_length=1, max_length=140)
    source: Optional[str] = None  # shown at the bottom, e.g. "World Bank; our calculation"
    ref: Optional[tuple[float, str]] = None  # reference line: (value, label), e.g. (500, "absolute scarcity")
    highlight: Optional[int] = None  # bar / point index drawn in the accent colour (bars: default the first)
    # Build the chart with the narration: one anchor (word index / phrase in the paragraph) for each of the LAST
    # len(reveal) items, which appear when it is spoken; the items before them are there from the start.
    # With `second`: one anchor, where the second line starts to draw.
    reveal: list[Union[int, str]] = Field(default_factory=list)
    second: Optional[ChartSecond] = None
    sides: Optional[tuple[str, str]] = None  # columns: what above / below the normal means, e.g. ("wetter", "drier")
    focus: Optional[tuple[str, str]] = None  # columns: first and last year of the run that keeps its colours, the rest greys
    stress: Optional[ChartStress] = None  # columns (up to 12): spoken after the last reveal

    @model_validator(mode="after")
    def _columns(self):
        labels = [k for k, _ in self.data]
        if self.type != "columns":
            if len(self.data) > 10:
                raise ValueError(f"chart: {len(self.data)} items; a bar or line chart takes 10, a record of years is 'columns'")
            if self.sides or self.focus or self.stress:
                raise ValueError("chart: 'sides', 'focus' and 'stress' are only for columns")
        elif self.ref is None or min(v for _, v in self.data) < 0:
            raise ValueError("chart columns: need 'ref' (the normal value) and values from zero up")
        elif self.focus and not (set(self.focus) <= set(labels) and labels.index(self.focus[0]) < labels.index(self.focus[1])):
            raise ValueError(f"chart columns: focus {self.focus} must be two labels of the data, in order")
        elif self.stress and (len(labels) > 12 or not set(self.stress.labels) <= set(labels)):
            raise ValueError(f"chart columns: stress {self.stress.labels} must be labels of a record of up to 12 years")
        return self

    @model_validator(mode="after")
    def _reveal(self):
        if self.second is not None:
            years = [k for k, _ in [*self.data, *self.second.data]]
            if self.type != "line" or not all(k.isdigit() and len(k) == 4 for k in years):
                raise ValueError("chart.second: only for a line chart whose labels are years")
            if len(self.reveal) > 1 or self.ref:
                raise ValueError("chart.second: at most one reveal anchor (the second line's start), and no ref")
            return self
        if len(self.reveal) >= len(self.data):
            raise ValueError("chart.reveal: at most len(data) - 1 anchors (the first item is there from the start)")
        return self


class Stat(BaseModel):
    """One big number on its own screen (a full-screen card): the figure counts up, then label, note and source."""
    value: str = Field(max_length=24)  # as shown: "1.25 million", "74%", "$3.6 billion", "3,490 ft"
    label: str = Field(max_length=80)  # what it measures, one line
    note: Optional[str] = Field(None, max_length=110)  # context or comparison, muted
    source: Optional[str] = None


class Document(BaseModel):
    """A page of a public-domain document with its key line marked, or our own clipping card (pipeline/documents.py).

    `pdf`: U.S. federal works and other public-domain PDFs only; never a screenshot of a news page. For copyrighted
    sources use `text`: a short quoted line set on our own card, with its source.
    """
    pdf: Optional[str] = None  # URL
    page: int = Field(1, ge=1)
    highlight: Optional[str] = None  # exact text on that page, found in its text layer
    rects: list[tuple[float, float, float, float]] = Field(default_factory=list)  # scanned pages: line boxes (page fractions)
    text: Optional[str] = Field(None, max_length=320)  # clipping card
    title: Optional[str] = None  # document name, shown with the source
    source: str

    @model_validator(mode="after")
    def _kind(self):
        if (self.pdf is None) == (self.text is None):
            raise ValueError("document: give either 'pdf' (a public-domain page) or 'text' (a clipping card)")
        if self.pdf is None and self.rects:
            raise ValueError("document: 'rects' only mark lines on a pdf page")
        if self.text is not None and self.highlight and self.highlight not in self.text:
            raise ValueError("document: the clipping's 'highlight' must be part of its 'text'")
        return self


class MapPoint(BaseModel):  # v2 shorthand, still accepted
    label: str
    lon: float
    lat: float


# A place is a gazetteer name ("Cairo", "Strait of Hormuz", "Suez, Egypt") or [lon, lat].
PlaceRef = Union[str, tuple[float, float]]
SeaPassage = Literal["babalmandab", "bosporus", "gibraltar", "suez", "panama", "ormuz", "northwest", "malacca",
                     "sunda", "chili", "south_africa"]
Tint = Literal["accent", "alt", "red", "blue", "green", "neutral"]


# Map marker icons (Lucide, ISC; remotion/src/map/icons.ts): a round badge instead of the dot, popping in.
IconName = Literal["city", "conflict", "crops", "factory", "farm", "fire", "government", "military", "mine", "money",
                   "mountain", "oil", "people", "plane", "port", "power", "refugees", "sea", "ship", "train", "warning",
                   "water"]


class Place(BaseModel):
    name: str  # gazetteer lookup key and default label
    lon: Optional[float] = None
    lat: Optional[float] = None
    label: Optional[str] = None  # None -> name, "" -> marker only
    # default from the gazetteer; label = text only; pin = a dot with a thin line up to a small name (2026-12-13 look)
    kind: Optional[Literal["city", "capital", "port", "site", "event", "sea", "label", "pin"]] = None
    icon: Optional[IconName] = None  # badge with an icon instead of the dot (not for sea / label kinds)
    # marker colour (2026-12-07, user: "marked places in different colours"); default from the icon
    tint: Optional[Literal["red", "blue", "green", "gold", "purple", "teal", "white"]] = None

    @model_validator(mode="after")
    def _coords(self):
        if (self.lon is None) != (self.lat is None):
            raise ValueError(f"place {self.name!r}: give both lon and lat or neither")
        return self


class Route(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    from_: Optional[PlaceRef] = Field(None, alias="from")
    to: Optional[PlaceRef] = None
    path: Optional[str] = None  # a curated line from pipeline/lines.json instead of from/to (e.g. "Suez Canal")
    via: list[PlaceRef] = Field(default_factory=list)
    # sea: shipping lanes; air: great circle; line: straight segments; river: the same without the dot at its end
    mode: Literal["sea", "air", "line", "river"] = "sea"
    avoid: list[SeaPassage] = Field(default_factory=list)  # sea passages the route must not use
    label: Optional[str] = None
    color: Tint = "accent"
    seconds: float = Field(3.0, gt=0.3, le=15)  # time to draw the line
    # True: a river or road that runs on past the frame; it is drawn, but does not pull the camera back to show all of it
    cross: bool = False

    @model_validator(mode="after")
    def _ends(self):
        if self.path is None and (self.from_ is None or self.to is None):
            raise ValueError("route needs 'from' and 'to' (or a curated 'path')")
        return self


class Arrow(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    from_: PlaceRef = Field(alias="from")
    to: PlaceRef
    color: Tint = "red"
    label: Optional[str] = None
    bend: float = Field(0.2, ge=-0.6, le=0.6)  # curvature, sign picks the side


class Choropleth(BaseModel):
    title: str
    unit: str = ""
    values: dict[str, float] = Field(default_factory=dict)  # country -> value (fact-checked, inline)
    world_bank: Optional[str] = None  # World Bank indicator code, e.g. "NY.GDP.PCAP.CD" (CC BY 4.0)
    year: Optional[int] = None
    source: Optional[str] = None  # shown under the legend
    scale: Literal["linear", "log"] = "linear"

    @model_validator(mode="after")
    def _data(self):
        if not self.values and not self.world_bank:
            raise ValueError("choropleth needs inline 'values' or a 'world_bank' indicator")
        if self.world_bank and not self.year:
            raise ValueError("choropleth with 'world_bank' needs a 'year'")
        return self


class TrueSize(BaseModel):
    country: str
    to: PlaceRef  # where the outline is dragged (its centre ends here)
    label: Optional[str] = None


CalloutColor = Literal["white", "red", "blue", "gold", "teal"]


class Callout(BaseModel):
    """A number or a short word written ON the map (2026-12-13 style study): a big value with a small label under it,
    popping in at its place. With count_from the number counts from that value to its own (98,887 -> 16,878)."""
    where: PlaceRef  # the middle of the text: gazetteer name or [lon, lat]
    value: str = Field(max_length=14)  # as shown: "19%", "98,887", "11.9°", "211.7M"
    label: Optional[str] = Field(None, max_length=34)  # one small line under the value, e.g. "NEARLY FLAT LAND"
    count_from: Optional[float] = None
    color: CalloutColor = "white"


class MapCard(BaseModel):
    """A photograph in our frame lying ON the map beside its place (2026-12-25, the opening on one map: the user wants it lively but in the
    video's own look). A ring marks the place, a thin line leads to the print, its caption hangs under it as under every framed photograph.
    It grows out of its place, moves with the map, and goes back into its place when the next step begins (`keep`: with the next `clear`)."""
    photo: str  # as on a photo shot: "File:...", "nasa:...", "repo:..."
    at: PlaceRef  # the place it belongs to: gazetteer name or [lon, lat]
    where: PlaceRef  # the middle of the print
    width: float = Field(0.34, ge=0.16, le=0.6)  # its share of the frame's width
    caption: str = Field(max_length=60)  # what, where, when: words that belong to this very picture
    crop: Optional[tuple[float, float, float, float]] = None  # as Shot.photo_crop: left, top, right, bottom (fractions)
    restore: bool = False  # as Shot.photo_restore
    unfade: bool = False  # as Shot.photo_unfade
    keep: bool = False


class Measure(BaseModel):
    """A measuring line drawn a -> b with end ticks and its length (geodesic), e.g. across a valley floor."""
    model_config = ConfigDict(populate_by_name=True)
    from_: PlaceRef = Field(alias="from")
    to: PlaceRef
    label: Optional[str] = Field(None, max_length=34)  # "{d}" is replaced by the length; default "{d}"
    unit: Literal["m", "km", "mi", "ft"] = "m"


class Streets(BaseModel):
    """The streets of a close view as a net of light over its aerial photograph (San Luis Valley's opening, 2026-12-23: thin dirt
    roads in a beige plain did not read at a glance). The net grows out of the middle of the view, the photograph is a little
    darker under it, and both go back to normal with the step that says "clear": the empty land is the answer."""
    file: str  # "file:<name>.geojson" (episode geo/), lines only: tools/streets_geo.py cuts them out of the Census road file
    color: Tint = "accent"
    seconds: float = Field(2.0, ge=0.5, le=8)  # time until the last street is there
    veil: float = Field(0.4, ge=0, le=0.7)  # how much darker the photograph is under the net

    @model_validator(mode="after")
    def _file(self):
        if not (self.file.startswith("file:") and self.file.endswith(".geojson")):
            raise ValueError("streets.file must be 'file:<name>.geojson'")
        return self


class View(BaseModel):
    lon: float
    lat: float
    # degrees of longitude across the frame. Sentinel-2 holds up to ~0.12; closer only NAIP (US, satellite blocks, ~0.6-1 m:
    # 0.016 is its own pixel size). episode_check.close_views refuses the rest.
    span: float = Field(gt=0.012, le=360)


class Compare(BaseModel):
    """Before/after of the step's view: a wipe line reveals the 'after' image over the 'before' one."""
    before: str  # "YYYY-MM-DD/YYYY-MM-DD": least cloudy scenes in that window (or one "YYYY-MM-DD" day)
    after: str
    # sentinel-2: 10 m, from 2016, close views (up to ~2 degrees). modis: NASA MODIS Terra, 250 m, any day since
    # 2000, wide views (a whole bay or coast); give one hand-checked cloud-free day per side.
    # landsat: 30 m, 1982 on (Landsat 4-9), one clear day per side: for wipes back to the 1980s and 1990s.
    # naip: aerial photographs, about 1 m, US only, one flight year per side ("2016-01-01/2016-12-31"; California 2012,
    # 2014, 2016, 2018, 2020, 2022, 2024): a street, a pond, a road that moved (Salton Sea, the Niland mud spring).
    # A side may also be an old map: "topo:MT_Nashua_472866_1914_62500" (USGS scan, pipeline/topo.py), whatever the source.
    source: Literal["sentinel-2", "modis", "landsat", "naip"] = "sentinel-2"
    label_before: Optional[str] = None  # default: month and year of the scenes used, e.g. "MARCH 2020"
    label_after: Optional[str] = None
    hold: Optional[float] = Field(None, ge=0, le=12)  # seconds on 'before'; None = until the shot's next map step
    # The 'at' of a later step in the same map shot: 'before' holds through the steps in between (labels, icons)
    # and the wipe starts there. None = the next step.
    until: Optional[str] = None
    seconds: float = Field(3.6, gt=0.5, le=10)  # wipe duration

    @model_validator(mode="after")
    def _dates(self):
        for d in (self.before, self.after):
            if d.startswith("topo:"):  # a scanned USGS map of its own year (pipeline/topo.py)
                import topo
                topo.parse(d)
                continue
            parts = d.split("/")
            if len(parts) > 2 or (self.source == "modis" and len(parts) > 1):
                raise ValueError(f"compare date {d!r}: use YYYY-MM-DD or YYYY-MM-DD/YYYY-MM-DD (modis: one day)")
            for part in parts:
                date.fromisoformat(part)
            if self.source == "naip" and not (len(parts) == 2 and parts[0][4:] == "-01-01" and parts[1][4:] == "-12-31"):
                raise ValueError(f"compare date {d!r}: aerial photos (naip) take whole flight years, 2016-01-01/2016-12-31")
        return self


class Living(BaseModel):
    """A map that lives through the years (user, 2026-12-22): every area of a file changes colour while the year runs (red =
    fewer than in the first year, teal = more), and a panel beside the map shows the year, the total and its curve.
    look "lights" (New Jersey, 2026-12-23): the values are people per square mile, and the areas light up like towns at night, from dark
    (20 and under) to bright (10,000 and more); the total must then be given (densities do not add up), and areas outside the view are left out.
    The year moves from the first to the last over the shot; a later step's 'year' makes it reach that year on that word.
    Keep the panel's side of the view free of the areas (the panel takes the outer 40 % of the frame)."""
    file: str  # "file:<name>.geojson" (episode geo/): one feature per area
    key: str = "name"  # the feature property that names the area
    years: list[int] = Field(min_length=2)
    values: dict[str, list[float]]  # area -> one value per year (fact-checked)
    title: str = Field(max_length=30)  # panel heading, e.g. "PEOPLE IN 18 COUNTIES"
    total: Optional[list[float]] = None  # the curve; default: the areas' sum
    full: float = Field(0.6, gt=0.05, le=2)  # change (0.6 = 60 %) at which the colour is strongest
    side: Literal["right", "left"] = "right"
    look: Literal["change", "lights"] = "change"

    @model_validator(mode="after")
    def _data(self):
        if not self.file.startswith("file:"):
            raise ValueError("living.file must be 'file:<name>.geojson'")
        if self.look == "lights" and not self.total:
            raise ValueError("living.look 'lights' shows people per square mile: give the number of people as 'total'")
        if self.years != sorted(set(self.years)):
            raise ValueError("living.years must rise")
        for name, v in [*self.values.items(), *([("total", self.total)] if self.total else [])]:
            if len(v) != len(self.years):
                raise ValueError(f"living: {name!r} has {len(v)} values for {len(self.years)} years")
        bad = [n for n, v in self.values.items() if v[0] <= 0 and self.look == "change"]
        if bad:
            raise ValueError(f"living: {bad} start at zero; the colour compares each year with the first one")
        return self


class MapStep(BaseModel):
    at: Optional[Union[int, str]] = None  # word index / phrase in the paragraph; None = when the shot starts
    focus: list[PlaceRef] = Field(default_factory=list)  # countries / places / regions to frame
    view: Optional[View] = None
    world: bool = False  # frame the whole world
    # countries, states/provinces, "file:x.geojson" (episode geo/), or "seafloor:<basin>:<metres>": the bed a lake
    # or inland sea would lose if its level fell that far (NOAA ETOPO 2022; basins in bathy.BASINS)
    highlight: list[str] = Field(default_factory=list)
    dim: bool = False  # darken everything that is not highlighted
    places: list[Place] = Field(default_factory=list)
    routes: list[Route] = Field(default_factory=list)
    arrows: list[Arrow] = Field(default_factory=list)
    choropleth: Optional[Choropleth] = None
    true_size: Optional[TrueSize] = None
    callouts: list[Callout] = Field(default_factory=list)  # numbers / words written on the map
    cards: list[MapCard] = Field(default_factory=list)  # photographs lying on the map beside their places
    measures: list[Measure] = Field(default_factory=list)  # measuring lines with their length
    streets: Optional[Streets] = None  # the streets of a close view as a net of light (needs the step's view)
    # night = VIIRS city lights; rain = normal yearly rain and snow in seven classes with a legend (rain.py; the 48 states)
    layer: Optional[Literal["day", "night", "rain"]] = None
    # "YYYY-MM-DD": imagery of that day (events; on views wider than 2 degrees a MODIS image of that day, so the
    # backdrop shows today's coast instead of Blue Marble's 2004 one); "YYYY-MM-DD/YYYY-MM-DD": clearest in window
    date: Optional[str] = None
    compare: Optional[Compare] = None  # Sentinel-2 before/after wipe over this view
    living: Optional[Living] = None  # areas that change colour through the years, with the year and a curve
    year: Optional[int] = None  # a later step of a living map: its year reaches this one on this step's word
    # remove everything shown earlier in this shot first; a list takes away only these kinds (2026-12-25: a close view beside an
    # outline that stays: clear the arrow, whose tail would run out of the frame, and leave the outline standing)
    clear: bool | list[Literal["arrow", "route", "place", "callout", "card", "highlight", "measure"]] = False

    @model_validator(mode="after")
    def _camera(self):
        if sum([bool(self.focus), self.view is not None, self.world]) > 1:
            raise ValueError("a map step takes only one of focus / view / world")
        if self.compare and not self.view:
            raise ValueError("map step 'compare' needs a 'view' (the before/after imagery is fetched for it)")
        for name in self.highlight:  # maps.py refuses these too, but only an hour into a preparation (San Luis Valley: "@gold")
            tint, _, mode = name.partition("@")[2].partition(":")
            if tint and tint not in ("accent", "alt", "red", "blue", "green", "neutral") or mode not in ("", "quiet"):
                raise ValueError(f"map highlight {name!r}: the colour is accent, alt, red, blue, green or neutral, the mode only :quiet")
        if self.streets and not self.view:
            raise ValueError("map step 'streets' needs a 'view' (the net grows out of its middle)")
        if self.date:
            if not (self.focus or self.view):
                raise ValueError("map step 'date' needs a focus or view (the imagery is fetched for that view)")
            for part in self.date.split("/"):
                date.fromisoformat(part)
        return self


class MapNight(BaseModel):
    """Night on a map: golden lights come on, one for every hundred people (pipeline/detail.py, 2026-12-27). start / end: the numbers of the
    map block's steps (0 = the first) with which night falls and the day comes back; end None = it stays night."""
    lights: dict[str, int]  # name of geo/lights_<name>.npz -> the step with which these lights begin to come on
    start: int = 0
    end: Optional[int] = None
    lead: float = 0.0  # seconds the night and its lights begin before their step
    end_lead: float = 0.0
    seconds: float = Field(2.0, ge=0.5, le=8)  # until every light is on
    note: str = Field("EACH LIGHT = 100 PEOPLE", max_length=40)
    note_top: bool = False  # in the upper left corner instead of over the scale bar (something is marked down there)


class MapDetail(BaseModel):
    """What one finished map gets on top (Script.map_details): roads, towns and nights."""
    roads: bool = True
    drawn: bool = False  # what the first step marks is on the map already: this block goes on from the one before it (same view, another ground)
    towns: int = Field(14, ge=0, le=30)  # names per view, the biggest first
    also: list[str] = Field(default_factory=list)  # "Branson, MO": named before all others
    without: list[str] = Field(default_factory=list)
    nights: list[MapNight] = Field(default_factory=list)


class MapSpec(BaseModel):
    globe: bool = False  # open on a spinning globe that dives into the first view
    keep: bool = False  # keep the previous map shot's overlays instead of clearing them
    cut: bool = False  # start a new map block: a straight cut, no camera flight through coarse imagery
    # Satellite imagery although the script uses map_terrain (2026-12-14): before/after wipes, close views of a mine or a
    # town. One map block is all satellite or all terrain, so give the first shot of the block "cut" as well.
    satellite: bool = False
    # False: no quiet names of states and towns in the background, only the shot's own (a night photograph, a map of lights; New Jersey, 2026-12-23)
    names: bool = True
    steps: list[MapStep] = Field(default_factory=list)
    # v2 shorthand (one step): countries to highlight + labelled points
    highlight: list[str] = Field(default_factory=list)
    points: list[MapPoint] = Field(default_factory=list)

    @model_validator(mode="after")
    def _until(self):
        for j, step in enumerate(self.steps):
            u = step.compare.until if step.compare else None
            if u is not None and not any(later.at == u for later in self.steps[j + 1:]):
                raise ValueError(f"compare.until {u!r} must be the 'at' of a later step in the same map shot")
        return self

    @model_validator(mode="after")
    def _living_years(self):
        run = None
        for step in self.steps:
            if step.living:
                run, last = step.living.years, step.living.years[0]
            if step.year is not None:
                if run is None or step.living:
                    raise ValueError(f"map step 'year' {step.year}: only for a step after a 'living' map in the same shot")
                if not last < step.year <= run[-1]:
                    raise ValueError(f"map step 'year' {step.year}: must rise and stay within {run[0]}-{run[-1]}")
                last = step.year
        return self

    @model_validator(mode="after")
    def _shorthand(self):
        if not self.steps:
            if not (self.highlight or self.points):
                raise ValueError("map needs 'steps' (or the v2 'highlight'/'points' shorthand)")
            self.steps = [MapStep(highlight=self.highlight,
                                  places=[Place(name=p.label, lon=p.lon, lat=p.lat) for p in self.points])]
        elif self.highlight or self.points:
            raise ValueError("map: use either 'steps' or the 'highlight'/'points' shorthand, not both")
        return self


class Now(BaseModel):
    """Then and now (documentary device, 2026-12-07): the archive photo slowly turns into today's Sentinel-2 view of
    the same spot (a soft wipe), with a THEN / NOW corner tag. Only where the photo's place is exactly known."""
    lon: float
    lat: float
    span: float = Field(0.12, ge=0.04, le=1.0)  # degrees of longitude across the frame (10 m imagery: 0.08-0.3 reads best)
    at: Optional[Union[int, str]] = None  # word / phrase where the turn starts; None = a third into the shot
    then: Optional[str] = Field(None, max_length=12)  # tag over the photo, e.g. "1927"; default: the shot's 'year'
    date: Optional[str] = None  # imagery window "YYYY-MM-DD/YYYY-MM-DD"; default: the least cloudy recent scenes
    # short name beside the ring at the exact spot on today's view, e.g. "DALHART"; default "HERE IN <then>"
    label: Optional[str] = Field(None, max_length=24)

    @model_validator(mode="after")
    def _date(self):
        if self.date:
            for part in self.date.split("/"):
                date.fromisoformat(part)
        return self


class ProfileMark(BaseModel):
    """A name on a cross-section: a thin line up from the ground at that spot (a place is projected onto the line)."""
    text: str = Field(max_length=28)
    where: Optional[PlaceRef] = None
    km: Optional[float] = Field(None, ge=0)  # or the distance from the start of the line

    @model_validator(mode="after")
    def _one(self):
        if (self.where is None) == (self.km is None):
            raise ValueError(f"profile mark {self.text!r}: give either 'where' or 'km'")
        return self


class Profile(BaseModel):
    """Cross-section (2026-12-13 style study): the ground along a straight line a -> b from USGS 3DEP elevation (US
    only), seen from the side and drawn from left to right. Heights are exaggerated (said on screen)."""
    model_config = ConfigDict(populate_by_name=True)
    from_: PlaceRef = Field(alias="from")
    to: PlaceRef
    title: Optional[str] = Field(None, max_length=48)
    label_from: Optional[str] = Field(None, max_length=20)  # under the left end, e.g. "SOUTHEAST"
    label_to: Optional[str] = Field(None, max_length=20)
    marks: list[ProfileMark] = Field(default_factory=list, max_length=6)
    exaggerate: Optional[float] = Field(None, ge=1, le=10)  # None: chosen so the relief fills about 40 % of the height
    seconds: float = Field(3.2, gt=0.5, le=10)  # drawing the ground line
    # An illustration of a flood (2026-12-14): once the ground is drawn, rain runs down the slopes into the valley of the
    # first mark (else the lowest ground) and the water there rises this many metres. The screen says "illustration".
    flood_m: Optional[float] = Field(None, gt=0, le=40)


class Terrain3DMark(BaseModel):
    text: str = Field(max_length=28)
    where: PlaceRef


class Terrain3D(BaseModel):
    """3D terrain (2026-12-13, user OK'd a test clip first): a square of USGS 3DEP elevation (US only) seen from an
    angle, height-coloured like the terrain maps, the camera turning slowly round it. Heights exaggerated (on screen)."""
    center: PlaceRef
    size_km: float = Field(14.0, ge=2, le=120)  # width of the square
    exaggerate: float = Field(2.0, ge=1, le=4)
    orbit_deg: float = Field(28.0, ge=-120, le=120)  # how far the camera turns during the shot
    heading_deg: float = Field(0.0)  # where the camera looks from at the start (0 = from the south, 90 = from the east)
    tilt_deg: float = Field(36.0, ge=15, le=70)  # camera height angle above the ground
    title: Optional[str] = Field(None, max_length=48)
    marks: list[Terrain3DMark] = Field(default_factory=list, max_length=5)


class MadeMark(BaseModel):
    """A ring and a short name on a made picture, e.g. the coal mine on the satellite time-lapse."""
    text: str = Field(max_length=26)
    lon: float
    lat: float


class Made(BaseModel):
    """A moving picture the pipeline makes itself from open satellite data, for film shots (user, 2026-12-22;
    pipeline/moving.py). years: the same place year by year from Landsat (30 m, 1984 on) with a running year counter.
    storm: real clouds from the GOES-East weather satellite, one picture every 10 minutes; the archive holds only the last
    ~90 days, so the frames are kept in assets/made/ and committed.
    streets: every road of a US county (Census TIGER/Line) grows as glowing lines over dark ground, outward from the main
    roads, with a running counter of miles that stops on the measured total (San Luis Valley, 2026-12-23)."""
    kind: Literal["years", "storm", "streets"]
    county: Optional[str] = Field(None, pattern=r"^\d{5}(\+\d{5})*$")  # streets: state + county FIPS, e.g. 08023; several counties: "34029+34005"
    public: bool = False  # streets: only streets and highways, without sand tracks, driveways and private roads (New Jersey: the forest stays dark)
    view: View
    years: list[int] = Field(default_factory=list)  # years: from the first to the last; cloudy ones drop out by themselves
    season: tuple[str, str] = ("06-15", "09-20")  # years: "MM-DD" window searched for the clearest pictures of each year
    start: Optional[str] = None  # storm: first picture, UTC "YYYY-MM-DDTHH:MM" (daylight reads best: 14-22 UTC in Montana)
    hours: float = Field(7, ge=2, le=48)
    outline: Optional[str] = None  # "file:<name>.geojson" (episode geo/) drawn over the picture
    marks: list[MadeMark] = Field(default_factory=list, max_length=4)

    @model_validator(mode="after")
    def _kind(self):
        if self.kind == "years":
            if len(self.years) < 6 or self.years != sorted(set(self.years)) or self.years[0] < 1984:
                raise ValueError("made years: at least 6 rising years, from 1984 on")
            for d in self.season:
                date.fromisoformat(f"2000-{d}")
            if self.view.span > 1.5:
                raise ValueError("made years: a view of at most 1.5 degrees (Landsat, 30 m)")
        elif self.kind == "streets":
            if not self.county:
                raise ValueError("made streets needs 'county' (five-digit FIPS, several joined by +)")
        else:
            if not self.start:
                raise ValueError("made storm needs 'start' (UTC, YYYY-MM-DDTHH:MM)")
            datetime.fromisoformat(self.start)
            if self.view.span < 8:
                raise ValueError("made storm: a view of at least 8 degrees (the weather satellite sees about 1 km)")
        if self.outline and not self.outline.startswith("file:"):
            raise ValueError("made.outline must be 'file:<name>.geojson'")
        return self


class BoardPanel(BaseModel):
    """One picture of a board, with the name of who or what it shows."""
    photo: str  # as Shot.photo
    photo_crop: Optional[tuple[float, float, float, float]] = None  # then cut to the panel (about 3:4) around its middle
    photo_restore: bool = False
    photo_unfade: bool = False
    photo_negative: bool = False
    # the panel's own width : height, when the picture must be seen whole (a catfish lost head and tail in the usual 1.2, Ozarks 0:46,
    # 2026-12-27); give it to every panel of the board. Such a picture stands still.
    aspect: Optional[float] = Field(None, ge=0.6, le=2.4)
    label: str = Field(max_length=22)
    at: Optional[Union[int, str]] = None  # the word it appears on (the first panel comes with the shot)


class Board(BaseModel):
    """Two or three pictures side by side, each appearing when it is named (one sentence that lists several things: no four
    quick cuts). `leave`: the word on which the pictures go out one after the other and only their empty frames stay."""
    panels: list[BoardPanel] = Field(min_length=2, max_length=3)
    leave: Optional[Union[int, str]] = None

    @model_validator(mode="after")
    def _anchors(self):
        if self.panels[0].at is not None or any(p.at is None for p in self.panels[1:]):
            raise ValueError("board: the first panel comes with the shot (no 'at'), every other panel needs its word")
        return self


SignName = Literal[IconName, "sand", "hat", "person"]  # the map's icons and a few of our own (remotion/src/map/icons.ts)


class Sign(BaseModel):
    """One round sign of a row (or a group of small figures), with its name and, if it is judged, a stamp across it."""
    icon: SignName
    label: str = Field(max_length=22)
    count: int = Field(1, ge=1, le=8)  # more than one: a group of small figures ("seven chosen by the governor")
    at: Optional[Union[int, str]] = None  # the word it appears on; None = there when the shot starts
    stamp: Optional[str] = Field(None, max_length=16)  # "GUILTY", "CLEARED"
    stamp_at: Optional[Union[int, str]] = None  # the word the stamp lands on; None = it already carries it
    tint: Literal["accent", "red", "teal", "blue", "white"] = "accent"


class Signs(BaseModel):
    """A row of signs that fills up as the story goes on (New Jersey, 2026-12-23: the suspects of "who left the lights off?", and the
    fifteen people of a commission). `open`: how many places at the end of the row still wait with a question mark."""
    signs: list[Sign] = Field(min_length=1, max_length=7)
    title: Optional[str] = Field(None, max_length=48)
    open: int = Field(0, ge=0, le=6)

    @model_validator(mode="after")
    def _row(self):
        if len(self.signs) + self.open > 7:
            raise ValueError("signs: at most 7 places in a row")
        if any(s.stamp_at is not None and not s.stamp for s in self.signs):
            raise ValueError("signs: 'stamp_at' needs its 'stamp'")
        return self


class Clock(BaseModel):
    """A clock whose hands run through the night and stop at `end` on the word `at` (New Jersey, 2026-12-23: the session that ended at
    3:12 in the morning). Only the end time is written out: how long before it began is not claimed."""
    start: str = Field(pattern=r"^\d{1,2}:\d{2}$")  # 24 h, where the hands set off
    end: str = Field(pattern=r"^\d{1,2}:\d{2}$")  # 24 h, may be the next day
    at: Optional[Union[int, str]] = None  # the word the hands arrive on; None = near the end of the shot
    label: Optional[str] = Field(None, max_length=40)  # under the time, e.g. "JUNE 21, 1979"


class Shot(BaseModel):
    type: ShotType
    at: Union[int, str] = 0  # word index in the paragraph, or the word/phrase the cut lands on
    query: Optional[str] = None  # stock
    source: Literal["auto", "pexels", "pixabay"] = "auto"  # stock: auto = Pexels, then Pixabay if nothing fits
    prompt: Optional[str] = None  # ai_image
    photo: Optional[str] = None  # photo: Wikimedia Commons "File:..." (public domain / CC0 / CC BY only) or "nasa:<nasa_id>"
    # photo: keep only this part, as fractions (left, top, right, bottom), e.g. to cut a camera's date stamp off.
    # The credit then says "cropped" (CC BY asks us to mark changes).
    photo_crop: Optional[tuple[float, float, float, float]] = None
    # photo: a soft old scan that has no sharper copy (a large file whose detail is really that of a ~900 px picture):
    # shrunk to that size and rebuilt 4x with Real-ESRGAN, as small archive photos are. Only for photos the story needs.
    photo_restore: bool = False
    # photo: a colour slide that has faded to pink or red (the EPA's DOCUMERICA pictures of the 1970s): every colour channel is
    # stretched and evened out again (commons.unfade). Not for black-and-white or sepia prints: their tone is their own.
    photo_unfade: bool = False
    # photo: shown as the glass negative it was printed from (commons.negative), for a story about a photographer's plates.
    photo_negative: bool = False
    # photo: a line drawing or printed chart (a family tree): enlarged with clean edges, not judged like a photograph (commons.line_drawing).
    photo_drawing: bool = False
    # photo: fill the screen. A 4:3 or square picture (or a panorama) is otherwise shown framed; this keeps the band of it around this
    # height (0 = top, 1 = bottom; a panorama: 0 = left, 1 = right). For today's landscapes and streets; old prints stay framed.
    photo_wide: Optional[float] = Field(None, ge=0, le=1)
    # photo: shown whole, in a frame, although its shape would fill the screen: an old card or print whose own words the screen's edge would cut.
    photo_framed: bool = False
    # stat, quote, document, chart (landscape only): the photograph behind the card (pipeline/backdrop.py), "File:..." or "nasa:..." like `photo`. A portrait
    # stands at the right beside the text, any other picture fills the screen, dark and soft. `backdrop_crop` as photo_crop.
    backdrop: Optional[str] = None
    backdrop_crop: Optional[list[float]] = Field(None, min_length=4, max_length=4)
    board: Optional[Board] = None
    signs: Optional[Signs] = None  # a row of signs with names and stamps
    clock: Optional[Clock] = None
    # film: a Commons video "File:....webm", "nasa:<nasa_id>", "nps:<video id>" (National Park Service nature film) or
    # "archive:<Internet Archive id>[/<file>]" (archival film; same licence rules), from `film_start` seconds in, as long as
    # the shot lasts. A 4:3 film is shown whole in a frame; wide film fills the screen.
    film: Optional[str] = None
    film_start: float = Field(0.0, ge=0)
    # The year an old film was shot, on screen as long as the film runs: a 1936 film never passes for the story's own year.
    film_year: Optional[int] = Field(None, ge=1890, le=2100)
    made: Optional[Made] = None  # film: a moving picture made from satellite data instead of a film file
    on_screen_text: Optional[str] = None
    subtitle: Optional[str] = None
    chart: Optional[Chart] = None
    stat: Optional[Stat] = None
    document: Optional[Document] = None
    map: Optional[MapSpec] = None
    profile: Optional[Profile] = None  # cross-section
    terrain3d: Optional[Terrain3D] = None  # 3D terrain
    quote: Optional[str] = None
    author: Optional[str] = None
    where: Optional[PlaceRef] = None  # stock / photo / ai_image: "where are we" mini map in the corner
    where_label: Optional[str] = None  # default: the place name
    # Documentary devices (user, 2026-12-07; spread rules in pipeline/devices.py, checked by tools/episode_check.py).
    # photo right after a map shot: it first sits as a small card pinned at this place on that map, then grows to
    # fill the screen. true = the last place marked in that map shot; a gazetteer name or [lon, lat] otherwise.
    from_map: Optional[Union[Literal[True], str, tuple[float, float]]] = None
    now: Optional[Now] = None  # photo: turns into today's satellite view of the same spot (then and now)
    year: Optional[int] = Field(None, ge=1, le=2100)  # quiet year stamp (top right) when the story jumps in time
    # sound under this shot (opt-in): wind (dust storms, weather), paper, whoosh; none = no automatic sound here
    sfx: Optional[Literal["wind", "paper", "whoosh", "none"]] = None

    @model_validator(mode="after")
    def _required(self):
        need = {
            "stock": self.query,
            "ai_image": self.prompt,
            "photo": self.photo,
            "chart": self.chart,
            "map": self.map,
            "title_card": self.on_screen_text,
            "quote": self.quote,
            "stat": self.stat,
            "document": self.document,
            "film": self.film or self.made,
            "profile": self.profile,
            "terrain3d": self.terrain3d,
            "board": self.board,
            "signs": self.signs,
            "clock": self.clock,
        }[self.type]
        if not need:
            raise ValueError(f"shot type '{self.type}' is missing its required field")
        if self.where is not None and self.type not in ("stock", "photo", "ai_image", "film", "map"):
            raise ValueError("'where' (locator inset) is for stock, photo, film, ai_image and map (close-up) shots")
        if self.type != "film" and (self.made or self.film_year):
            raise ValueError("'made' and 'film_year' are for film shots")
        if self.made and (self.film or self.film_year):
            raise ValueError("a film shot takes 'film' or 'made', not both (and a made picture has its own years)")
        if (self.from_map is not None or self.now is not None) and self.type != "photo":
            raise ValueError("'from_map' and 'now' are for photo shots")
        return self


class Ask(BaseModel):
    """Engagement question: the narration asks it (at this word) and a question card shows it on screen."""
    at: Union[int, str] = 0
    text: str = Field(max_length=70)


class Paragraph(BaseModel):
    text: str
    shots: list[Shot] = Field(default_factory=list)
    ask: Optional[Ask] = None
    year: Optional[int] = Field(None, ge=1, le=2100)  # year stamp as the paragraph starts (see Shot.year)

    def _find(self, at: Union[int, str], start: int) -> int:
        """Word index of an anchor; phrases are searched from word `start` on."""
        toks = [norm(w) for w in words_of(self.text)]
        if isinstance(at, int):
            if not 0 <= at < len(toks):
                raise ValueError(f"anchor {at} is outside the paragraph ({len(toks)} words): {self.text[:60]!r}")
            return at
        phrase = [norm(w) for w in words_of(at)]
        idx = next((i for i in range(start, len(toks) - len(phrase) + 1) if toks[i:i + len(phrase)] == phrase), None)
        if idx is None:
            raise ValueError(f"anchor {at!r} not found (in order) in: {self.text[:60]!r}")
        return idx

    def anchor_indices(self) -> list[int]:
        """Word index each shot starts on. Phrase anchors are searched in order after the previous shot."""
        out: list[int] = []
        for shot in self.shots:
            idx = self._find(shot.at, out[-1] + 1 if out else 0)
            if out and idx <= out[-1]:
                raise ValueError(f"shots must have increasing anchors: {self.text[:60]!r}")
            out.append(idx)
        return out

    def step_indices(self) -> list[list[int]]:
        """For every shot: the word index of each map step, or of each chart reveal (empty for other shots).

        Steps live inside their shot: from the shot's anchor up to (not including) the next shot's anchor.
        """
        anchors = self.anchor_indices()
        n_words = len(words_of(self.text))
        out = []
        for k, (shot, start) in enumerate(zip(self.shots, anchors)):
            end = anchors[k + 1] if k + 1 < len(anchors) else n_words
            idxs: list[int] = []
            if shot.type == "chart" and shot.chart and (shot.chart.reveal or shot.chart.stress):
                for at in shot.chart.reveal + ([shot.chart.stress.at] if shot.chart.stress else []):
                    idx = self._find(at, idxs[-1] + 1 if idxs else start + 1)
                    if not start < idx < end:
                        raise ValueError(f"chart reveal anchor {at!r} is outside its shot (words {start + 1}-{end - 1}): {self.text[:60]!r}")
                    idxs.append(idx)
                out.append(idxs)
                continue
            if shot.board is not None:  # the panels after the first, then the word they leave on
                for at in [p.at for p in shot.board.panels[1:]] + ([shot.board.leave] if shot.board.leave is not None else []):
                    idx = self._find(at, idxs[-1] + 1 if idxs else start + 1)
                    if not start < idx < end:
                        raise ValueError(f"board anchor {at!r} is outside its shot (words {start + 1}-{end - 1}): {self.text[:60]!r}")
                    idxs.append(idx)
                out.append(idxs)
                continue
            if shot.signs is not None or shot.clock is not None:  # a sign and its stamp on their words; the hands' arrival
                ats = [a for s in shot.signs.signs for a in (s.at, s.stamp_at) if a is not None] if shot.signs else [shot.clock.at]
                for at in [a for a in ats if a is not None]:
                    idx = self._find(at, idxs[-1] + 1 if idxs else start + 1)
                    if not start < idx < end:
                        raise ValueError(f"{shot.type} anchor {at!r} is outside its shot (words {start + 1}-{end - 1}): {self.text[:60]!r}")
                    idxs.append(idx)
                out.append(idxs)
                continue
            if shot.now is not None and shot.now.at is not None:  # then and now: the turn is the photo's one step
                idx = self._find(shot.now.at, start + 1)
                if not start < idx < end:
                    raise ValueError(f"now.at {shot.now.at!r} is outside its photo shot (words {start + 1}-{end - 1}): {self.text[:60]!r}")
                out.append([idx])
                continue
            for j, step in enumerate(shot.map.steps if shot.type == "map" and shot.map else []):
                if step.at is None:
                    if j:
                        raise ValueError(f"only the first map step may omit 'at': {self.text[:60]!r}")
                    idx = start
                else:
                    idx = self._find(step.at, idxs[-1] + 1 if idxs else start)
                if not start <= idx < end:
                    raise ValueError(f"map step anchor {step.at!r} is outside its shot (words {start}-{end - 1}): {self.text[:60]!r}")
                if idxs and idx <= idxs[-1]:
                    raise ValueError(f"map steps must have increasing anchors: {self.text[:60]!r}")
                idxs.append(idx)
            out.append(idxs)
        return out

    def ask_index(self) -> int | None:
        return None if self.ask is None else self._find(self.ask.at, 0)

    @model_validator(mode="after")
    def _anchors(self):
        self.step_indices()
        self.ask_index()
        return self


class Chapter(BaseModel):
    title: str
    mood: Mood = "calm"
    # Full-screen chapter card only when set to true (the user's decision, 2026-11-08: no "CHAPTER N" cards; the title
    # shows as a small tag over the chapter's first picture instead, and YouTube chapters come from the description)
    card: Optional[bool] = None
    paragraphs: list[Paragraph] = Field(min_length=1)


class Thumbnail(BaseModel):
    text: str  # 2-4 words, rendered large on the thumbnail
    prompt: Optional[str] = None  # AI background for variants A-C; None = own imagery only (variant D)
    # Shorts cover: both panels show this same spot [lon, lat, span in degrees] instead of two halves of the view.
    # Use it when the change sits off-centre and would miss the "after" half.
    focus: Optional[tuple[float, float, float]] = None


class YouTubeMeta(PydanticModel):  # may carry notes of ours (title_candidates, title_v1)
    title: str = Field(max_length=100)
    description: str  # summary first (the search words up top); chapters, related links and hashtags are appended
    # Course (2026-12): ~3-8 core search phrases plus common misspellings of the place names, never a 500-char dump.
    tags: list[str] = Field(default_factory=list)
    hashtags: list[str] = Field(default_factory=list, max_length=3)  # at the END of the description; never in titles
    related: list[str] = Field(default_factory=list)  # "Title: https://youtu.be/ID" lines (related videos / playlist)
    pinned_comment: Optional[str] = None  # posted and pinned by hand after upload
    video_id: Optional[str] = None  # the uploaded video's id (tools/yt_analytics.py; else matched by title)


class Script(BaseModel):
    title: str
    format: Literal["long", "short"] = "long"  # short: 9:16 YouTube Short, up to 3 minutes
    voice: str = "am_michael"
    # Kokoro speed; None -> config.TTS_SPEED. Similar channels narrate at 165-185 words/min, ours ran ~136 at 1.0
    # (docs/channel-analysis-2026-11.md); pick by ear from the pace samples (render.yml pace_samples).
    voice_speed: Optional[float] = Field(None, ge=0.85, le=1.3)
    # ElevenLabs reads already made: played this many times faster at the same pitch (pipeline/tts.py _stretch, no
    # credits). New reads get their speed from ElevenLabs itself (docs/voice-pace.json settings.speed); keep 1.0 there.
    voice_tempo: float = Field(1.0, ge=0.9, le=1.2)
    # A closing shot after the last word (long videos): YouTube's end-screen boxes cover the last 5-20 s, so the
    # narration must be over by then (user, 2026-12-11). outro_sec counts from the end of the last word.
    outro: Optional["Shot"] = None
    # 12 s (user, 2026-12-12: 16 felt long): a short look at the recap map, then the last 9 s are the end screen
    outro_sec: float = Field(12.0, ge=5, le=25)
    auto_outro: bool = True  # long videos without an `outro`: a recap map (pipeline/outro.py), else the first map view
    outro_region: Optional[str] = None  # recap region, e.g. "file:nm.geojson@red"; default: the most used "@red" one
    outro_layer: Optional[Literal["day", "night"]] = None  # recap at night (city lights) or by day
    # Neon frames around YouTube's end screen boxes over the last 9 s (pipeline/endcard.py, user 2026-12-12) and the
    # related video set in Studio as the first box (an 11-character YouTube id): its cover is drawn inside that frame.
    end_card: bool = True
    end_screen_related: Optional[str] = Field(None, pattern=r"^[A-Za-z0-9_-]{11}$")

    @model_validator(mode="after")
    def _defaults_2026_12_11(self):
        """Pipeline defaults the user asked for every future video (2026-12-11), not per episode."""
        if self.captions is None:
            self.captions = self.format == "short"
        if self.test_clip:
            self.auto_outro, self.end_card, self.music, self.captions = False, False, "none", False
        if self.format == "long" and self.outro is None and self.auto_outro:
            first = next((sh for ch in self.chapters for pa in ch.paragraphs for sh in pa.shots
                          if sh.type == "map" and sh.map is not None and sh.map.steps
                          and getattr(sh.map.steps[0], "view", None) is not None
                          and sh.map.steps[0].view.span >= 1.0), None)  # never a valley from close by (West Virginia's end, 2026-12-25)
            if first is not None:
                v = first.map.steps[0].view
                vd = v.model_dump(exclude_none=True) if hasattr(v, "model_dump") else v
                self.outro = Shot.model_validate({"type": "map", "map": {"steps": [{"view": vd}]}})
        return self
    music: str = "auto"  # "auto" (a /music track if any, else procedural) | "procedural" | "library" (music/library/<mood>/) | file in /music | "none"
    # Burned-in word captions: None -> Shorts only (user 2026-12-11: long videos carry no burned-in captions; the
    # .srt from finalize goes to YouTube instead).
    captions: Optional[bool] = None
    map_style: Optional[Literal["satellite", "atlas", "midnight"]] = None  # None -> config.MAP_STYLE
    map_relief: bool = False  # shaded relief (ASTER) blended over satellite maps: terrain reads in depth
    # Height-coloured shaded relief from USGS 3DEP (US only) as the picture of map views up to ~16 degrees wide, fading
    # back to satellite imagery on wider views (2026-12-13 style study, pipeline/terrain.py)
    map_terrain: bool = False
    # "bright" (Michigan, 2026-12-25: after the vivid opening the maps looked like dusk): fresh greens by height, blue water, a
    # lighter satellite picture under it and half the darkness round a highlighted region
    map_light: Literal["normal", "bright"] = "normal"
    # Roads, towns and golden lights on single maps, by the id of the block's first shot ("c01p01s01", "outro"); not a field of the map itself:
    # that would change the key of every kept map (pipeline/detail.py)
    map_details: dict[str, MapDetail] = Field(default_factory=dict)
    # A device / style test clip (user 2026-12-13): any length, SILENT (Kokoro only times the pictures, nothing is
    # heard), no music, sound effects, outro or end card. Never uploaded.
    test_clip: bool = False
    photo_upscale: bool = False  # archive photos 600-1400 px are enlarged 4x with Real-ESRGAN instead of refused
    photo_motion: Literal["kenburns", "parallax"] = "kenburns"  # parallax: full-frame photos get a 2.5D move (depth map)
    sfx_bank: Literal["procedural", "earshot"] = "procedural"  # sound effects: own numpy ones or earshot's designed bank
    look: Literal["none", "warm", "cool"] = "none"  # one colour grade + vignette on every stock / photo / AI shot
    # The documentary devices as a toolkit (user, 2026-12-07): automatic sounds (soft whoosh on large map moves only,
    # paper on some archive photos; pipeline/devices.py) and episode_check demands each device within its per-video
    # range. The explicit fields (from_map, now, year, sfx) work without it.
    devices: bool = False
    # Episodes made before 2026-11-05 may keep their stock and AI shots when re-rendered; new ones may not.
    legacy_stock: bool = False
    # Episodes made before 2026-11-08 may stay outside 15-20 minutes when re-rendered; new ones may not (run.prepare).
    legacy_length: bool = False
    chapters: list[Chapter] = Field(min_length=1)
    sources: list[str] = Field(default_factory=list)  # fact-check notes, not rendered
    thumbnail: Optional[Thumbnail] = None
    youtube: Optional[YouTubeMeta] = None


    @model_validator(mode="after")
    def _no_stock(self):
        """No stock footage and no AI images (the user's decision, 2026-11-05): every shot shows the real place, thing
        or data: archive photos and film, satellite views, maps, charts, documents and cards."""
        if not self.legacy_stock:
            bad = [f"chapter {ci + 1}, paragraph {pi + 1}" for ci, ch in enumerate(self.chapters)
                   for pi, p in enumerate(ch.paragraphs) for s in p.shots if s.type in ("stock", "ai_image")]
            if bad:
                raise ValueError("no stock or AI shots (docs/script-rules.md): use real photos or film, satellite views, "
                                 "maps, charts or cards. Found in " + "; ".join(bad[:6]) + (" ..." if len(bad) > 6 else ""))
        return self
    def has_card(self, i: int) -> bool:
        return bool(self.chapters[i].card)

    @model_validator(mode="after")
    def _opening_shot(self):
        first = self.chapters[0].paragraphs[0]
        if not self.has_card(0) and not (first.shots and first.anchor_indices()[0] == 0):
            raise ValueError("the video must open with a visual: give the first paragraph a shot at word 0 or a chapter card")
        return self

    @model_validator(mode="after")
    def _short(self):
        if self.format != "short":
            return self
        if len(self.chapters) != 1 or self.has_card(0):
            raise ValueError("a short has one chapter and no chapter card")
        for p in self.chapters[0].paragraphs:
            for s in p.shots:
                if s.type != "map":
                    raise ValueError(f"short format: only map shots have a vertical layout so far, not {s.type!r}")
        return self


def load_script(path: Path) -> Script:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    script = Script.model_validate(data)
    if script.format == "long" and data.get("outro") is None and script.auto_outro:
        # the closing shot recaps the episode on its region map (user, 2026-12-12: the plain one looked empty)
        import outro
        shot = outro.recap(data, Path(path).parent, script.outro_region, script.outro_layer)
        if shot is not None:
            script.outro = Shot.model_validate(shot)
    return script
