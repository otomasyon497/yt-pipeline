"""The Instagram calendar docs/instagram-2027.json (date, time TR, files, caption, link): what is still to be scheduled in Business Suite.

    python tools/ig_plan.py                     # what is open, by week, and when its window opens (Meta takes dates up to 29 days ahead)
    python tools/ig_plan.py due                 # every open piece that can be scheduled now, with files, sticker and caption
    python tools/ig_plan.py done <id> [<id> ...]  # tick off after it was SEEN in the planner
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
F = Path(__file__).resolve().parents[1] / "docs/instagram-2027.json"
items, args, now = json.loads(F.read_text(encoding="utf-8")), sys.argv[1:], datetime.now()
when = lambda x: datetime.fromisoformat(f"{x['date']}T{x['time']}")
opened = lambda x: when(x) - timedelta(days=29)
if args[:1] == ["done"]:
    known = {x["id"]: x for x in items}
    for i in args[1:]:
        known[i]["scheduled"] = True
    F.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
elif args[:1] == ["due"]:
    for x in (x for x in items if not x["scheduled"] and opened(x) <= now < when(x)):
        print(f"{x['id']}  {x['date']} {x['time']}  {x['slug']}/{', '.join(x['files'])}" + (f"  sticker \"{x['sticker']}\" -> {x['link']}" if "link" in x else ""))
        if "caption" in x:
            print("    " + x["caption"].replace("\n", "\n    "))
left = [x for x in items if not x["scheduled"]]
print(f"{len(items) - len(left)} of {len(items)} scheduled; {sum(opened(x) <= now for x in left)} of the open ones can be scheduled now")
if not args:
    for x in left:
        print(f"  {x['id']:22} {x['date']} {x['time']}  window opens {opened(x):%d.%m %H:%M}")
