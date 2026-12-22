import pcbnew, json, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, NAME + ".kicad_pcb"); b = pcbnew.LoadBoard(F)
mm = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(mm(100 + x), mm(100 + y)); M = pcbnew.ToMM
net = lambda n: b.FindNet(n)
done = set()
def via(x, y, n):
    if (x, y) in done: return
    done.add((x, y))
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(net(n)); b.Add(v)
segs, vias = [], []
for t in json.load(open(os.path.join(ROOT, "tools", "tracks.json"))):
    if "via" in t: via(*t["via"], t["net"]); vias.append((*t["via"], t["net"])); continue
    for (x1, y1), (x2, y2) in zip(t["pts"], t["pts"][1:]):
        s = pcbnew.PCB_TRACK(b); s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetWidth(mm(t["w"])); s.SetLayer(pcbnew.B_Cu if t["L"] else pcbnew.F_Cu); s.SetNet(net(t["net"])); b.Add(s)
        segs.append((x1, y1, x2, y2, t["w"] / 2))
# ground stitching vias on a grid wherever there is room on both layers
def sd(x, y, a, c, d, e):
    dx, dy = d - a, e - c; l = dx * dx + dy * dy; t = max(0, min(1, ((x - a) * dx + (y - c) * dy) / l)) if l else 0
    return math.hypot(x - a - t * dx, y - c - t * dy)
pads = [p for f in b.GetFootprints() for p in f.Pads()]
pb = []
for p in pads:
    q = p.GetBoundingBox(); pb.append((M(q.GetLeft()) - 100, M(q.GetTop()) - 100, M(q.GetRight()) - 100, M(q.GetBottom()) - 100))
n = 0
for i in range(1, int(W / 5) + 1):
    for j in range(1, int(H / 5) + 1):
        x, y = i * 5.0 - 0.5, j * 5.0 - 1.0
        if not (1.2 < x < W - 1.2 and 1.2 < y < H - 1.2): continue
        if any(l - 0.8 < x < r + 0.8 and t - 0.8 < y < u + 0.8 for l, t, r, u in pb): continue
        if any(sd(x, y, *s[:4]) < s[4] + 0.6 for s in segs) or any(math.hypot(x - a, y - c) < 1.2 for a, c, _ in vias): continue
        if any(math.hypot(x - a, y - c) < 4.2 for a, c in ((4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4))): continue
        via(x, y, "GND"); vias.append((x, y, "GND")); n += 1
print("stitching vias", n)
for L in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b); z.SetLayer(L); z.SetNet(net("GND")); z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.25))
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in ((0.4, 0.4), (W - 0.4, 0.4), (W - 0.4, H - 0.4), (0.4, H - 0.4)): o.Append(V(x, y))
    b.Add(z)
def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0, bold=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * (0.18 if bold else 0.15))); t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t); return t
fixed = [text("RESET", 8.4, 23.9, .9), text("BOOT", 8.4, 38.3, .9), text("POWER", 19.6, 43.9, .9), text("SENDING", 76.6, 37.6, .8),
         text("INFRARED RECEIVER", 13.4, 22.0, .9), text("INFRARED OUT", 64.9, 12.6, 1.0), text("5V", 56, 41.2, .8), text("G", 63.6, 41.2, .8), text("USB-C 5V", 32.0, 44.4, 1.0)]
text("ESP32 INFRARED RELAY  REV A", 42, 30, 1.6, pcbnew.B_SilkS, bold=True); text("IR in GPIO15   IR out GPIO4   5V USB-C only", 42, 33.5, 1.1, pcbnew.B_SilkS)
text("JLCJLCJLCJLC", 42, 37, 1.0, pcbnew.B_SilkS)
# reference labels: first free spot around each part
box = lambda q, g=0: (M(q.GetLeft()) - 100 - g, M(q.GetTop()) - 100 - g, M(q.GetRight()) - 100 + g, M(q.GetBottom()) - 100 + g)
hit = lambda a, c: a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]
taken = [box(t.GetBoundingBox(), .1) for t in fixed] + [(l - .15, t - .15, r + .15, u + .15) for l, t, r, u in pb]
for f in b.GetFootprints():
    for g in f.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS: taken.append(box(g.GetBoundingBox(), .1)) if g.GetClass() != "PCB_SHAPE" or f.GetReference() != "U4" else None
hidden = []
for f in sorted(b.GetFootprints(), key=lambda f: -f.GetCourtyard(pcbnew.F_CrtYd).Area()):
    ref = f.GetReference()
    if ref[0] == "H": continue
    if ref == "U4": f.Reference().SetTextAngleDegrees(90); f.Reference().SetPosition(V(31.6, 15.5)); taken.append((31, 14, 32.2, 17)); continue
    r = f.Reference(); cb = f.GetBoundingBox(False); l, t, rr, u = box(cb); cx, cy = (l + rr) / 2, (t + u) / 2; ok = False
    if ref == "U4": l, t, rr, u = 33, 0, 51, 19.6; cx = 42
    r.SetLayer(pcbnew.F_SilkS)
    for a in (0, 90):
        r.SetTextAngleDegrees(a); w = 0.35 + 0.72 * len(ref); hw, hh = (w / 2, .5) if a == 0 else (.5, w / 2)
        for x, y in ((cx, t - hh - .1), (cx, u + hh + .1), (l - hw - .1, cy), (rr + hw + .1, cy), (l - hw - .1, t + hh), (rr + hw + .1, t + hh), (l - hw - .1, u - hh), (rr + hw + .1, u - hh)):
            q = (x - hw, y - hh, x + hw, y + hh)
            if q[0] < .6 or q[1] < .6 or q[2] > W - .6 or q[3] > H - .6 or any(hit(q, k) for k in taken): continue
            r.SetPosition(V(x, y)); taken.append(q); ok = True; break
        if ok: break
    if not ok: r.SetVisible(False); hidden.append(ref)
print("labels left off for lack of room:", hidden)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(F)
