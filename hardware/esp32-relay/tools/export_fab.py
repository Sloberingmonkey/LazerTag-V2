"""BOM and placement files for JLCPCB. Rotation and centre of each part are solved by laying the factory's
own outline (EasyEDA/LCSC data, folder given as argument) over our pads, pin by pin."""
import pcbnew, csv, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EE = sys.argv[1]; OUT = os.path.join(ROOT, "factory")
b = pcbnew.LoadBoard(os.path.join(ROOT, NAME + ".kicad_pcb")); M = pcbnew.ToMM
SWAP = {"1": "2", "2": "1"}   # factory numbers these LEDs anode = 1; KiCad numbers cathode = 1
MAP = {"D1": SWAP, "D2": SWAP, "D3": SWAP, "D4": SWAP, "D7": SWAP, "D8": SWAP,
       "J1": {"A1B12": "A1", "A4B9": "A4", "B4A9": "B4", "B1A12": "B1", "1": None, "2": None, "3": None, "4": None}}
rows, worst = [], 0
for ref, p in P.items():
    if p.get("dnp"): continue
    f = b.FindFootprintByReference(ref); d = json.load(open(os.path.join(EE, p["lcsc"] + ".json")))["result"]["packageDetail"]["dataStr"]
    ox, oy = float(d["head"]["x"]), float(d["head"]["y"]); ee = []
    for s in d["shape"]:
        if s.startswith("PAD~"):
            q = s.split("~"); n = MAP.get(ref, {}).get(q[8], q[8])
            if n: ee.append((n, (float(q[2]) - ox) * .254, (float(q[3]) - oy) * .254))
    mine = {}
    for pad in f.Pads():
        if pad.GetNumber(): mine.setdefault(pad.GetNumber(), []).append((M(pad.GetPosition().x) - 100, M(pad.GetPosition().y) - 100))
    if ref == "U2": ee = [(("2" if n == "4" else n), x, y) for n, x, y in ee]
    if ref == "U4": ee = [e for e in ee if e[0] != "39"]
    if ref.startswith("SW"): ee = [({"1": "1", "4": "2"}[n], x, y) for n, x, y in ee if n in "14"]
    best = None
    for r in (0, 90, 180, 270):
        c, s = round(math.cos(math.radians(r))), round(math.sin(math.radians(r)))
        rot = [(n, x * c + y * s, -x * s + y * c) for n, x, y in ee]                    # counter-clockwise seen from above, y down
        # translation from the average of pads that are unique by number
        uq = [(n, x, y) for n, x, y in rot if len(mine[n]) == 1 and sum(e[0] == n for e in ee) == 1] or rot
        pr = []
        for n, x, y in uq: m = min(mine[n], key=lambda t: (t[0] - p["x"] - x) ** 2 + (t[1] - p["y"] - y) ** 2); pr.append((m[0] - x, m[1] - y))
        tx, ty = sum(a for a, _ in pr) / len(pr), sum(a for _, a in pr) / len(pr)
        err = max(min(math.hypot(m[0] - tx - x, m[1] - ty - y) for m in mine[n]) for n, x, y in rot)
        if best is None or err < best[0] - 1e-6: best = (err, r, tx, ty)
    err, r, tx, ty = best; worst = max(worst, err)
    if err > .35: print("CHECK", ref, "pads differ by %.2f mm" % err)
    rows.append((ref, tx, ty, r, err))
os.makedirs(OUT, exist_ok=True)
nat = lambda r: (r.rstrip("0123456789"), int(r[len(r.rstrip("0123456789")):]))
rows.sort(key=lambda r: nat(r[0]))
with open(os.path.join(OUT, "CPL-placement.csv"), "w", newline="") as h:
    w = csv.writer(h); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for ref, x, y, r, _ in rows: w.writerow([ref, "%.3fmm" % (100 + x), "%.3fmm" % -(100 + y), "Top", r])
groups = {}
for ref, *_ in rows: groups.setdefault(P[ref]["lcsc"], []).append(ref)
with open(os.path.join(OUT, "BOM-parts.csv"), "w", newline="") as h:
    w = csv.writer(h); w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #", "MPN"])
    for l, refs in sorted(groups.items(), key=lambda g: nat(g[1][0])): q = P[refs[0]]; w.writerow([q["val"], ",".join(refs), q["fp"].split(":")[1], l, q["mpn"]])
print(len(rows), "parts placed,", len(groups), "part types; worst pad mismatch %.2f mm" % worst)
print("rotations", {r[0]: r[3] for r in rows if r[0][0] in "DUQJSF" or r[0] in ("C1", "C2")})
