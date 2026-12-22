import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYM = os.path.join(os.path.dirname(sys.executable), "..", "share", "kicad", "symbols")

class Q(str): pass            # quoted atom
def parse(t):
    out, st = [], []
    cur = out
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', t):
        if m[2] == "(": st.append(cur); n = []; cur.append(n); cur = n
        elif m[2] == ")": cur = st.pop()
        elif m[3] is not None: cur.append(m[3])
        else: cur.append(Q(m[1]))
    return out[0]
def dump(x, d=0):
    if isinstance(x, Q): return '"%s"' % x
    if isinstance(x, str): return x
    if not isinstance(x, list): return str(x)
    s = " ".join(dump(i, d + 1) for i in x)
    return "(" + s + ")" + ("\n" if d < 4 else "")
get = lambda n, k: [c for c in n if isinstance(c, list) and c and c[0] == k]
libs, cache = {}, {}
def lib(n):
    if n not in libs: libs[n] = {str(s[1]): s for s in get(parse(open(os.path.join(SYM, n + ".kicad_sym"), encoding="utf8").read()), "symbol")}
    return libs[n]
import copy
def symbol(full):
    if full in cache: return cache[full]
    l, n = full.split(":"); s = copy.deepcopy(lib(l)[n]); ext = get(s, "extends")
    if ext:
        base = str(ext[0][1]); p = copy.deepcopy(lib(l)[base]); props = {str(a[1]): a for a in get(s, "property")}
        assert not get(p, "extends")
        body = [props.pop(str(c[1]), c) if isinstance(c, list) and c[0] == "property" else c for c in p[2:]]
        for c in body:
            if isinstance(c, list) and c[0] == "symbol": c[1] = Q(str(c[1]).replace(base, n, 1))
        i = next(k for k, c in enumerate(body) if isinstance(c, list) and c[0] == "symbol"); body[i:i] = list(props.values())
        s = ["symbol", Q(n)] + body
    s[1] = Q(full); cache[full] = s
    return s
def pins(full):
    r = []
    for u in get(symbol(full), "symbol"):
        for p in get(u, "pin"):
            a = get(p, "at")[0]; r.append((str(get(p, "number")[0][1]), str(get(p, "name")[0][1]), float(a[1]), float(a[2]), int(float(a[3])), p[1]))
    return r
F = lambda v: ("%.4f" % v).rstrip("0").rstrip(".")
snap = lambda v: round(v / 2.54) * 2.54
items, pwr = [], [0]
SHEET = uid("sheet")
def eff(just=None, hide=False, size=1.27, bold=False):
    f = ["effects", ["font", ["size", F(size), F(size)]] + ([["bold", "yes"]] if bold else [])]
    if just: f.append(["justify"] + just.split())
    if hide: f.append(["hide", "yes"])
    return f
def wire(x1, y1, x2, y2):
    items.append(["wire", ["pts", ["xy", F(x1), F(y1)], ["xy", F(x2), F(y2)]], ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Q(uid(f"w{x1},{y1},{x2},{y2}"))]])
def place(full, ref, val, x, y, fields, key, dnp=False, bom=True, hide_ref=False, rot=0):
    props = {str(p[1]): p for p in get(symbol(full), "property")}
    def prop(n, v, hide):
        a = get(props[n], "at")[0] if n in props else ["at", "0", "0", "0"]
        j = get(get(props[n], "effects")[0], "justify") if n in props else []
        dx, dy = float(a[1]), float(a[2])
        if full in ("Device:R", "Device:C", "Device:C_Polarized", "Device:Polyfuse") and n in ("Reference", "Value"): dx, dy, a, j = 2.54, (1.27 if n == "Reference" else -1.27), ["at", 0, 0, "0"], [["justify", "left"]]
        if full == "Device:LED" and n in ("Reference", "Value"): dy = 3.81 if n == "Reference" else -3.81
        return ["property", Q(n), Q(v), ["at", F(x + dx), F(y - dy), a[3]], eff(" ".join(j[0][1:]) if j else None, hide)]
    s = ["symbol", ["lib_id", Q(full)], ["at", F(x), F(y), F(rot)], ["unit", "1"], ["exclude_from_sim", "no"], ["in_bom", "yes" if bom else "no"], ["on_board", "yes"], ["dnp", "yes" if dnp else "no"],
         ["uuid", Q(uid(key))], prop("Reference", ref, hide_ref), prop("Value", val, False)]
    for k, v in fields.items(): s.append(prop(k, v, True))
    for p in pins(full): s.append(["pin", Q(p[0]), ["uuid", Q(uid(key + "/" + p[0]))]])
    s.append(["instances", ["project", Q(NAME), ["path", Q("/" + SHEET), ["reference", Q(ref)], ["unit", "1"]]]])
    items.append(s)
POWER = {"GND": "power:GND", "+5V": "power:+5V", "+3V3": "power:+3V3", "VBUS": "power:VBUS"}
def tie(net, x, y, d):       # end a stub at x,y pointing in direction d with the net's name
    if net in POWER:
        pwr[0] += 1; place(POWER[net], f"#PWR{pwr[0]:03d}", net, x, y, {}, f"pwr{pwr[0]}", hide_ref=True, rot=180 if (d == "D") != (net == "GND") and d in "UD" else 0)
    else:
        a, j = {"L": (180, "right bottom"), "R": (0, "left bottom"), "U": (90, "left bottom"), "D": (270, "right bottom")}[d]
        items.append(["label", Q(net), ["at", F(x), F(y), str(a)], eff(j), ["uuid", Q(uid(f"lbl{net}{x},{y}"))]])
for ref, p in P.items():
    x, y = snap(p["sx"]), snap(p["sy"])
    f = {"Footprint": p["fp"], "MPN": p["mpn"], "LCSC": p["lcsc"]}
    fit = not p.get("dnp")
    place(p["sym"], ref, p["val"], x, y, f, ref, dnp=(ref == "J2"), bom=fit)
    seen = set()
    for num, name, px, py, ang, typ in pins(p["sym"]):
        ex, ey = round(x + px, 3), round(y - py, 3)
        if (ex, ey) in seen: continue
        seen.add((ex, ey))
        nums = [num]
        if num.startswith("["):              # KiCad 10 stacked pin, such as [1,15,38-39]
            nums = []
            for q in num.strip("[]").split(","):
                lo, _, hi = q.partition("-"); nums += [str(k) for k in range(int(lo), int(hi) + 1)] if hi else [q.strip()]
        got = {p["nets"].get(k) for k in nums}; assert len(got) == 1, (ref, num, got)
        net = got.pop()
        if net is None:
            if num: items.append(["no_connect", ["at", F(ex), F(ey)], ["uuid", Q(uid(f"nc{ref}{num}"))]])
            continue
        d = {0: "L", 180: "R", 90: "D", 270: "U"}[ang]; L = 2.54
        tx, ty = {"L": (ex - L, ey), "R": (ex + L, ey), "U": (ex, ey - L), "D": (ex, ey + L)}[d]
        wire(ex, ey, tx, ty)
        # keep power symbols upright: turn side stubs down (GND) or up (rails)
        if net in POWER and d in "LR":
            k = 1.27 if net == "GND" else -1.27
            tie(net, tx, ty, d)
        else: tie(net, tx, ty, d)
for i, n in enumerate(["GND", "+5V", "VBUS", "VIR"]):
    x, y = snap(40 + 20 * i), snap(262)
    place("power:PWR_FLAG", f"#FLG{i+1:02d}", "PWR_FLAG", x, y, {}, f"flag{i}", hide_ref=True)
    wire(x, y, x, y + 2.54); tie(n, x, y + 2.54, "D")
def box(t, x1, y1, x2, y2):
    items.append(["rectangle", ["start", F(x1), F(y1)], ["end", F(x2), F(y2)], ["stroke", ["width", "0.15"], ["type", "dash"]], ["fill", ["type", "none"]], ["uuid", Q(uid("box" + t))]])
    items.append(["text", Q(t), ["exclude_from_sim", "no"], ["at", F(x1 + 2), F(y1 + 5), "0"], eff("left bottom", size=2.2, bold=True), ["uuid", Q(uid("txt" + t))]])
box("USB-C socket and power", 12, 14, 248, 104)
box("USB programming, automatic reset", 12, 108, 163, 205)
box("ESP32 module", 166, 108, 278, 240)
box("Infrared receiver", 282, 14, 406, 98)
box("Infrared transmitter: 3 strings of 2 LEDs", 282, 102, 406, 222)
box("Power light", 251, 14, 279, 104)
sch = ["kicad_sch", ["version", "20250114"], ["generator", Q("relay")], ["generator_version", Q("10.0")], ["uuid", Q(SHEET)], ["paper", Q("A3")],
       ["title_block", ["title", Q("ESP32 infrared relay board")], ["rev", Q("A")], ["comment", "1", Q("IR receive GPIO15, IR transmit GPIO4: matches the existing relay firmware")]],
       ["lib_symbols"] + [copy.deepcopy(s) for s in cache.values()]] + items + [["sheet_instances", ["path", Q("/"), ["page", Q("1")]]], ["embedded_fonts", "no"]]
open(os.path.join(ROOT, NAME + ".kicad_sch"), "w", encoding="utf8", newline="\n").write(dump(sch))
print("schematic written:", len(P), "parts")
