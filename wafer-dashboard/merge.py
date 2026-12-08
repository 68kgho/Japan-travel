"""Merge new briefing entries into the dashboard's embedded seed data.

Usage: python3 merge.py index.html new.json
new.json: {"key":[...optional 3 items...], "items":[...], "info":[...]}
Entries with the same title (t) replace older ones; newest first; caps applied.
"""
import json, re, sys, datetime

MAX_ITEMS, MAX_INFO = 30, 24
page, new_path = sys.argv[1], sys.argv[2]
html = open(page, encoding="utf-8").read()
m = re.search(r'(<script id="seed" type="application/json">)(.*?)(</script>)', html, re.S)
data = json.loads(m.group(2))
new = json.load(open(new_path, encoding="utf-8"))

def merge(old, add, cap, need_src):
    add = [x for x in add if x.get("t") and len(x.get("src", [])) >= need_src
           and all(str(s[1]).startswith("https://") for s in x["src"])]
    titles = {x["t"] for x in add}
    out = add + [x for x in old if x["t"] not in titles]
    out.sort(key=lambda x: str(x.get("date", "")), reverse=True)
    return out[:cap]

data["items"] = merge(data.get("items", []), new.get("items", []), MAX_ITEMS, 2)
data["info"] = merge(data.get("info", []), new.get("info", []), MAX_INFO, 1)
if new.get("key"):
    data["key"] = new["key"][:3]
kst = datetime.timezone(datetime.timedelta(hours=9))
data["updatedAt"] = datetime.datetime.now(kst).replace(microsecond=0).isoformat()

blob = json.dumps(data, ensure_ascii=False, indent=0).replace("<", "\\u003c")
html = html[:m.start(2)] + blob + html[m.end(2):]
open(page, "w", encoding="utf-8").write(html)
print(f"items={len(data['items'])} info={len(data['info'])} updatedAt={data['updatedAt']}")
