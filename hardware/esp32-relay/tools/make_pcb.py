import pcbnew, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KFP = os.path.join(os.path.dirname(sys.executable), "..", "share", "kicad", "footprints")
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
out = os.path.join(ROOT, NAME + ".kicad_pcb")
if os.path.exists(out): os.remove(out)
b = pcbnew.NewBoard(out)
ds = b.GetDesignSettings()
ds.m_TrackMinWidth = mm(0.15); ds.m_ViasMinSize = mm(0.5); ds.m_MinThroughDrill = mm(0.3); ds.m_MinClearance = mm(0.15)
ds.m_CopperEdgeClearance = mm(0.3); ds.SetBoardThickness(mm(1.6))
import xml.etree.ElementTree as ET
nets, pinnet = {}, {}          # every connection comes from the schematic
for n in ET.parse(os.path.join(ROOT, "tools", "netlist.xml")).getroot().find("nets"):
    nm = n.get("name"); nets[nm] = pcbnew.NETINFO_ITEM(b, nm); b.Add(nets[nm])
    for q in n: pinnet[q.get("ref"), q.get("pin")] = nm
for ref, p in P.items():
    lib, n = p["fp"].split(":")
    f = pcbnew.FootprintLoad(os.path.join(ROOT, "relay.pretty") if lib == "relay" else os.path.join(KFP, lib + ".pretty"), n)
    assert f, p["fp"]
    f.SetFPID(pcbnew.LIB_ID(lib, n)); f.SetReference(ref); f.SetValue(p["val"]); b.Add(f)
    f.SetPosition(V(p["x"], p["y"])); f.SetOrientationDegrees(p["rot"])
    f.SetPath(pcbnew.KIID_PATH("/" + uid(ref)))
    if p.get("dnp"): f.SetExcludedFromPosFiles(True); f.SetExcludedFromBOM(True)
    if ref == "J2": f.SetDNP(True)
    for k in ("MPN", "LCSC"):
        if ref[0] != "H" or True: f.SetField(k, p[k.lower()]); f.GetField(k).SetVisible(False)
    if ref.startswith("H"): f.Reference().SetVisible(False)
    for pad in f.Pads():
        num = pad.GetNumber()
        if (ref, num) in pinnet: pad.SetNet(nets[pinnet[ref, num]])
        if p['fp'] == LEDTH: pad.SetDrillSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))   # leads are up to 0.65 x 0.8
        if ref == "U4" and num == "39" and pad.GetDrillSize().x: pad.SetDrillSize(pcbnew.VECTOR2I(mm(0.3), mm(0.3))); pad.SetSize(pcbnew.VECTOR2I(mm(0.6), mm(0.6)))
    f.Value().SetVisible(False); f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); f.Reference().SetTextThickness(mm(0.12))
# outline with 3 mm corner radius
import math
R = 3.0
def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
def arc(cx, cy, a):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    pt = lambda d: V(cx + R * math.cos(math.radians(d)), cy + R * math.sin(math.radians(d)))
    s.SetArcGeometry(pt(a), pt(a + 45), pt(a + 90)); b.Add(s)
seg(R, 0, W - R, 0); seg(W, R, W, H - R); seg(W - R, H, R, H); seg(0, H - R, 0, R)
arc(R, R, 180); arc(W - R, R, 270); arc(W - R, H - R, 0); arc(R, H - R, 90)
b.BuildListOfNets(); b.Save(out)
# export geometry for the router
data = dict(W=W, H=H, pads=[], keep=[])
for f in b.GetFootprints():
    for z in f.Zones():
        bb = z.GetBoundingBox(); data["keep"].append([pcbnew.ToMM(v) - o for v, o in ((bb.GetLeft(), OX), (bb.GetTop(), OY), (bb.GetRight(), OX), (bb.GetBottom(), OY))])
    for pad in f.Pads():
        for L, nm in ((pcbnew.F_Cu, 0), (pcbnew.B_Cu, 1)):
            hole = pad.GetDrillSize().x
            if not pad.IsOnLayer(L) and not hole: continue
            ps = pcbnew.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(ps, L, 0, mm(0.02), pcbnew.ERROR_OUTSIDE)
            pts = []
            if ps.OutlineCount():
                o = ps.Outline(0); pts = [[pcbnew.ToMM(o.CPoint(i).x) - OX, pcbnew.ToMM(o.CPoint(i).y) - OY] for i in range(o.PointCount())]
            data["pads"].append(dict(ref=f.GetReference(), num=pad.GetNumber(), net=pad.GetNetname(), layer=nm, thru=bool(hole),
                x=pcbnew.ToMM(pad.GetPosition().x) - OX, y=pcbnew.ToMM(pad.GetPosition().y) - OY, poly=pts, npth=pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH))
json.dump(data, open(os.path.join(ROOT, "tools", "geom.json"), "w"))
print("placed", len(P), "parts,", len(nets), "nets,", len(data["pads"]), "pad shapes, keepouts", data["keep"])
