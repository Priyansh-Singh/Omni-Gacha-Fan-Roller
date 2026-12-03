"""Export the gacha sheet's rollable data to compact JSON files for the page.

Keeps: items marked Done, every curse, and quests and challenges marked Done.
Entries flagged NSFW on the sheet are kept with an nsfw flag, so the page can
hide them until someone turns them on. A few unflagged entries that are plainly
sexual get the flag too, and a short list of NSFW entries is left out entirely.
NSFW entries only go out once they've been reviewed: tools/nsfw_reviewed.json
lists a fingerprint of each reviewed entry, and a new or changed NSFW entry is
held back until someone approves it. Verifies each item's rank against the
sheet's own formula (sum of stat values, then the Rank_Values lookup).

Usage (needs openpyxl: pip install openpyxl):
    python3 tools/export.py "The Omni Gacha Developer Sheet.xlsx" .

Approve held-back NSFW entries after reading them on the sheet, then commit
tools/nsfw_reviewed.json:
    python3 tools/export.py sheet.xlsx . --approve items:1234 "curses:Curse Name"
"""
import argparse
import hashlib
import json
import os
import re
import openpyxl

ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
ap.add_argument("src", help="the developer sheet, downloaded as an .xlsx file")
ap.add_argument("outdir", help="folder to write items.json, curses.json, quests.json and challenges.json to")
ap.add_argument("--approve", nargs="+", default=[], metavar="KIND:KEY",
                help="mark NSFW entries as reviewed: items:<item number>, or curses:, quests: or challenges: plus the name")
ap.add_argument("--reviewed", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "nsfw_reviewed.json"),
                help="the list of reviewed NSFW entries (default: tools/nsfw_reviewed.json)")
args = ap.parse_args()
src, outdir = args.src, args.outdir
wb = openpyxl.load_workbook(src, data_only=True, read_only=True)

RANKS = ["F", "E", "D", "C", "B", "A", "S", "SS", "SSS", "EX"]
STAT_VAL = {"F": 0, "E": 1, "D": 5, "C": 10, "B": 50, "A": 100, "S": 500, "SS": 1000, "SSS": 5000, "EX": 10000}
RANK_MIN = [0, 5, 10, 50, 100, 500, 1000, 5000, 10000, 50000]
STATS = ["Magic", "Memetic", "Might", "Mind", "Motion", "Moxie", "Mutation", "Myth"]
TAGS = ["Tech", "Magitech", "Magic (G)", "Magic (E)", "Magic (W)", "Beast", "Human", "Mech", "Inanimate", "Tome"]

# Unflagged entries that are plainly sexual: they get the nsfw flag too.
EXTRA_ITEMS = {217, 412, 415, 665, 1177, 3325}
EXTRA_CURSES = {"The Even More Amazing Super Modular Doll!"}

# Left out entirely: NSFW entries that involve minors or childlike characters.
WITHHELD_ITEMS = {141, 434, 786, 2036, 2038, 2043, 2047, 2050, 3476, 3519, 4322}
WITHHELD_CHALLENGES = {"A Stop in Every Port"}


def clean(v):
    if v is None:
        return ""
    s = str(v).replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", s).strip()


def rows(name, ncols):
    it = wb[name].iter_rows(values_only=True)
    header = list(next(it))[:ncols]
    out = []
    for r in it:
        d = dict(zip(header, list(r)[:ncols]))
        out.append(d)
    return out


def rank_of(total):
    idx = 0
    for i, m in enumerate(RANK_MIN):
        if total >= m:
            idx = i
    return idx


# ---------------- items
items = [d for d in rows("Item List", 34) if clean(d["Name"])]
kept, mismatches = [], []
dropped = {"not_done": 0, "withheld": 0}
for d in items:
    num = int(d["#"])
    if not d["Done"]:
        dropped["not_done"] += 1
        continue
    if num in WITHHELD_ITEMS:
        dropped["withheld"] += 1
        continue
    nsfw = 1 if d["NSFW"] or num in EXTRA_ITEMS else 0
    stats = [clean(d[s]) for s in STATS]
    for s in stats:
        assert s in STAT_VAL, (num, stats)
    total = sum(STAT_VAL[s] for s in stats)
    r = rank_of(total)
    if clean(d["Rank"]) != RANKS[r] or float(d["Stats"]) != total:
        mismatches.append((num, d["Name"], d["Rank"], RANKS[r], d["Stats"], total))
    tagbits = 0
    for b, t in enumerate(TAGS):
        if d[t]:
            tagbits |= 1 << b
    kept.append([
        num, clean(d["Name"]), clean(d["Series"]), clean(d["Category"]), clean(d["Gender"]),
        "".join(str(RANKS.index(s)) for s in stats), r,
        clean(d["Growth Type"]), clean(d["Growth Rate"]), clean(d["Restock"]), clean(d["Return"]),
        1 if d["Gift"] else 0, tagbits, clean(d["Short Description"]), nsfw,
    ])

for m in mismatches[:10]:
    print("   mismatch", m)

ITEM_HEAD = ["id", "name", "series", "category", "gender", "stats", "rank", "growthType", "growthRate", "restock", "return", "gift", "tagBits", "desc", "nsfw"]

# ---------------- curses
curses = []
for d in rows("Curses", 8):
    if not clean(d["Curse Name"]):
        continue
    nsfw = 1 if d["NSFW"] or clean(d["Curse Name"]) in EXTRA_CURSES else 0
    rew = clean(d["Reward"])
    assert re.fullmatch(r"\dx (\d|EX) Star", rew), rew
    curses.append([clean(d["Curse Name"]), clean(d["Short Description"]), clean(d["Resolution"]), clean(d["Level"]), clean(d["Target"]), clean(d["Affects"]), rew, nsfw])
CURSE_HEAD = ["name", "desc", "resolution", "level", "target", "affects", "reward", "nsfw"]

# ---------------- quests
quests = []
qd = {"not_done": 0}
for d in rows("Quests", 9):
    if not clean(d["Quest Name"]):
        continue
    if not d["Done"]:
        qd["not_done"] += 1
        continue
    rk = clean(d["Rank"])
    assert rk in RANKS, rk
    quests.append([clean(d["Quest Name"]), clean(d["Fandom"]), clean(d["Description"]), RANKS.index(rk), clean(d["Time"]), clean(d["Reward"]), 1 if d["NSFW"] else 0])
QUEST_HEAD = ["name", "fandom", "desc", "rank", "time", "reward", "nsfw"]

# ---------------- challenges
chall = []
chd = {"withheld": 0, "not_done": 0}
for d in rows("Challenges", 14):
    if not clean(d["Challenge Name"]):
        continue
    if clean(d["Challenge Name"]) in WITHHELD_CHALLENGES:
        chd["withheld"] += 1
        continue
    if not d["Done"]:
        chd["not_done"] += 1
        continue
    na = lambda v: "" if clean(v) in ("N/A", "None") else clean(v)
    chall.append([
        clean(d["Challenge Name"]), clean(d["Challenge Description"]), na(d["Boon"]), na(d["Complication"]),
        [na(d[k]) for k in ("Item 1", "Item 2", "Item 3") if na(d[k])],
        [na(d[k]) for k in ("Curse 1", "Curse 2", "Curse 3") if na(d[k])],
        na(d["Goal"]), 1 if d["NSFW"] else 0,
    ])
CH_HEAD = ["name", "desc", "boon", "complication", "items", "curses", "goal", "nsfw"]

# ---------------- NSFW review gate
# An entry is known by its item number, or by a hash of its name, so the review
# list holds no entry text. Its fingerprint covers every exported field, so an
# edit on the sheet sends the entry back for review.
digest = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
KINDS = {"items": (kept, lambda r: str(r[0])), "curses": (curses, lambda r: digest(r[0])),
         "quests": (quests, lambda r: digest(r[0])), "challenges": (chall, lambda r: digest(r[0]))}
fingerprint = lambda r: digest(json.dumps(r[:-1], ensure_ascii=False))
try:
    reviewed = json.load(open(args.reviewed, encoding="utf-8"))
except FileNotFoundError:
    reviewed = {}
for kind in KINDS:
    reviewed.setdefault(kind, {})

if args.approve:
    for a in args.approve:
        kind, _, name = a.partition(":")
        assert kind in KINDS and name, f"--approve takes items:<number> or curses:/quests:/challenges:<name>, not {a!r}"
        data, key = KINDS[kind]
        hits = [r for r in data if r[-1] and (str(r[0]) == name if kind == "items" else r[0] == name)]
        assert hits, f"no NSFW {kind[:-1]} called {name!r} on this sheet"
        for r in hits:
            reviewed[kind][key(r)] = fingerprint(r)
            print(f"approved {kind[:-1]}: {r[1] if kind == 'items' else r[0]}")
    with open(args.reviewed, "w", encoding="utf-8") as f:
        json.dump({k: dict(sorted(v.items())) for k, v in reviewed.items()}, f, indent=0, sort_keys=True)
        f.write("\n")

held = []
for kind, (data, key) in KINDS.items():
    keep = []
    for r in data:
        if r[-1] and reviewed[kind].get(key(r)) != fingerprint(r):
            held.append((kind, r[0], r[1] if kind == "items" else r[0]))
            continue
        keep.append(r)
    data[:] = keep

print(f"items: sheet={len(items)} kept={len(kept)} nsfw={sum(r[-1] for r in kept)} dropped={dropped} rank-mismatches={len(mismatches)}")
print(f"curses: kept={len(curses)} nsfw={sum(r[-1] for r in curses)}")
print(f"quests: kept={len(quests)} nsfw={sum(r[-1] for r in quests)} dropped={qd}")
print(f"challenges: kept={len(chall)} nsfw={sum(r[-1] for r in chall)} dropped={chd}")
if held:
    print(f"held back for review: {len(held)} new or changed NSFW entries")
    for kind, k, name in held:
        print(f"  {kind}:{k}  ({name})" if kind == "items" else f"  {kind}:{name}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"### {len(held)} NSFW entries held back for review\n\n"
                    "They stay off the site until someone reads them on the sheet and approves them "
                    "with `tools/export.py --approve`.\n\n")
            f.write("\n".join(f"- `{kind}:{k}`" if kind == "items" else f"- `{kind}:{name}`" for kind, k, name in held) + "\n")


def write(name, head, data):
    path = f"{outdir}/{name}"
    with open(path, "w", encoding="utf-8") as f:
        f.write("[\n")
        lines = [json.dumps(head, ensure_ascii=False)] + [json.dumps(r, ensure_ascii=False) for r in data]
        f.write(",\n".join(lines))
        f.write("\n]\n")
    raw = open(path, "rb").read()
    json.loads(raw)
    print(f"  wrote {path}: {len(raw):,} bytes")
    return len(raw)


sizes = {}
sizes["items"] = write("items.json", ITEM_HEAD, kept)
sizes["curses"] = write("curses.json", CURSE_HEAD, curses)
sizes["quests"] = write("quests.json", QUEST_HEAD, quests)
sizes["challenges"] = write("challenges.json", CH_HEAD, chall)

# counts per token tier for the check later
TIERS = [("1★", 0, 2), ("2★", 1, 3), ("3★", 2, 4), ("4★", 3, 5), ("5★", 4, 6), ("6★", 5, 7), ("7★", 6, 8), ("EX★", 7, 9)]
by_rank = [0] * 10
for r in kept:
    by_rank[r[6]] += 1
print("items by rank:", dict(zip(RANKS, by_rank)))
for name, lo, hi in TIERS:
    n = sum(by_rank[lo:hi + 1])
    print(f"  {name} ({RANKS[lo]}-{RANKS[hi]}): {n} items  " + " ".join(f"{RANKS[i]}={by_rank[i] / n:.1%}" for i in range(lo, hi + 1)))
