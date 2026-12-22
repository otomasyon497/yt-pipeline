"""Claim log for an episode's script: every sentence that states a checkable fact, ready for the fact-check.

    python tools/claim_log.py neom-the-line           # writes episodes/<slug>/factcheck.md (keeps an existing one)
    python tools/claim_log.py neom-the-line --force   # after a text change: a claim whose words did not change keeps
                                                      # its source and status, only new or changed ones come back empty

A sentence is a claim when it has a number, a year or date, a currency or percentage, an attribution ("said",
"reported", "according to") or a causal word. Stat cards and chart values are listed too, because they put
numbers on screen. The fact-check skill fills the Source and Status columns from research.md.

Every other sentence of the narration follows in a second table: "In Terry you can still see her pictures in the
museum" has no number and is a claim all the same (2026-12-22). Those that state a fact need a source too; the rest
(questions, bridges, pictures of speech) get "no claim".
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from schema import load_script  # noqa: E402

CHECKABLE = re.compile(
    r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|twenty|hundred|thousand|million|billion|trillion|"
    r"half|third|double|twice|percent)\b|\b(January|February|March|April|May|June|July|August|September|October|"
    r"November|December)\b|\b(said|says|reported|according|announced|denied|confirmed|estimated|found|warned|"
    r"told|claimed)\b|\b(because|caused|led to|so that)\b", re.IGNORECASE)
SENTENCE = re.compile(r"(?<=[.!?])(?<!\bSt\.)(?<!\bMt\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bU\.S\.)\s+(?=[A-Z\"'])")


ROW = re.compile(r"^\| s?\d+ \| \S+ \|([^|]+)\|(.*)\|([^|]*)\|([^|]*)\|\s*$")


def known(path: Path) -> dict:
    """{(kind, claim): (source, status)} of the rows already filled in."""
    if not path.exists():
        return {}
    found = (ROW.match(line) for line in path.read_text(encoding="utf-8").splitlines())
    return {(m[1].strip(), m[2].strip()): (m[3].strip(), m[4].strip()) for m in found if m and m[4].strip()}


def main():
    slug = sys.argv[1]
    out = ROOT / "episodes" / slug / "factcheck.md"
    if out.exists() and "--force" not in sys.argv:
        sys.exit(f"{out.relative_to(ROOT)} exists (pass --force to rewrite it)")
    script = load_script(ROOT / "episodes" / slug / "script.json")
    rows, others, n = [], [], 0
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for sentence in SENTENCE.split(p.text):
                if CHECKABLE.search(sentence):
                    n += 1
                    rows.append(f"| {n} | c{ci:02d}p{pi:02d} | narration | {sentence.strip()} | | |")
                else:
                    others.append(f"| s{len(others) + 1} | c{ci:02d}p{pi:02d} | sentence | {sentence.strip()} | | |")
            for s in p.shots:
                if s.stat:
                    n += 1
                    text = f"{s.stat.value}: {s.stat.label}" + (f" ({s.stat.note})" if s.stat.note else "")
                    rows.append(f"| {n} | c{ci:02d}p{pi:02d} | stat card | {text} | {s.stat.source or ''} | |")
                if s.chart:
                    n += 1
                    d = s.chart.data
                    vals = ", ".join(f"{k} {v:g}" for k, v in d) if len(d) <= 12 else f"{len(d)} values, {d[0][0]}-{d[-1][0]}"
                    rows.append(f"| {n} | c{ci:02d}p{pi:02d} | chart | {s.chart.title}: {vals} | {s.chart.source or ''} | |")
                for st in (s.map.steps if s.map else []):
                    if st.living:
                        n += 1
                        v = st.living
                        total = v.total or [sum(x[k] for x in v.values.values()) for k in range(len(v.years))]
                        vals = ", ".join(f"{y} {t:,.0f}" for y, t in zip(v.years, total))
                        rows.append(f"| {n} | c{ci:02d}p{pi:02d} | living map | {v.title}: {vals}; {len(v.values)} areas from {v.file} | | |")
                if s.film_year:
                    n += 1
                    rows.append(f"| {n} | c{ci:02d}p{pi:02d} | film year | {s.film} was made in {s.film_year} | | |")
                if s.on_screen_text and CHECKABLE.search(s.on_screen_text):
                    n += 1
                    rows.append(f"| {n} | c{ci:02d}p{pi:02d} | on screen | {s.on_screen_text} | | |")
    head = [f"# {slug} - fact-check", "",
            "Status: verified (primary source) | attributed (secondary source, said in the script as \"X reported\") | "
            "own (our measurement or calculation, reproducible) | FIX (wrong, unsupported or quoted without the "
            "original text). Sources: R-items of research.md or a URL.", "",
            "| # | Where | Kind | Claim | Source | Status |", "|---|---|---|---|---|---|"]
    tail = ["", "## Every other sentence (no number, date or name of a source in it)", "",
            "A fact without a number is a claim too: give it a source. Questions, bridges and pictures of speech: \"no claim\".",
            "", "| # | Where | Kind | Sentence | Source | Status |", "|---|---|---|---|---|---|"]
    old = known(out)

    def filled(row: str) -> str:
        m = ROW.match(row)
        source, status = old.get((m[1].strip(), m[2].strip()), ("", "")) if m else ("", "")
        return f"{row.rsplit('|', 3)[0]}| {source} | {status} |" if status else row

    rows, others = [filled(r) for r in rows], [filled(r) for r in others]
    out.write_text("\n".join(head + rows + tail + others) + "\n", encoding="utf-8")
    empty = sum(r.rstrip().endswith("| |") for r in rows + others)
    print(f"{n} claims and {len(others)} other sentences -> {out.relative_to(ROOT)}; {empty} still without a status")


if __name__ == "__main__":
    main()
