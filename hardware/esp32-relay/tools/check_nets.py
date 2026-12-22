"""Every pin in the schematic's netlist must match design.py, and every board pad must match the netlist."""
import os, sys, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
got = {}
for n in ET.parse(os.path.join(ROOT, "tools", "netlist.xml")).getroot().find("nets"):
    for q in n: got[q.get("ref"), q.get("pin")] = n.get("name").lstrip("/")
bad = 0; want = {(r, k): v for r, p in P.items() for k, v in p["nets"].items()}
for k, v in want.items():
    if got.get(k) != v: print("SCHEMATIC MISMATCH", k, "want", v, "got", got.get(k)); bad += 1
for k, v in got.items():
    if k not in want and not v.startswith("unconnected-"): print("UNEXPECTED", k, v); bad += 1
import pcbnew
b = pcbnew.LoadBoard(os.path.join(ROOT, NAME + ".kicad_pcb")); seen = set()
for f in b.GetFootprints():
    for pad in f.Pads():
        k = (f.GetReference(), pad.GetNumber()); seen.add(k)
        if k in want and pad.GetNetname().lstrip("/") != want[k]: print("BOARD MISMATCH", k, pad.GetNetname()); bad += 1
for k in want:
    if k not in seen: print("NO PAD FOR", k); bad += 1
print(len(want), "planned pin connections checked,", bad, "problems"); sys.exit(bool(bad))
