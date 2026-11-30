# KLayout (-zz) generator for cmomf unit-cap arrays.  Config via env CFG (JSON):
#   a [µm] unit side, nx, ny, s [µm] spacing, recog (keep Recog.momf marker), out (gds path)
# Units are mirrored in x on odd columns and in y on odd rows, so facing edges always belong to the
# same net and are bridged in Metal4; TopMetal1 straps (one per bridged gap) join everything into PLUS/MINUS.
import pya, os, json

cfg = json.loads(os.environ["CFG"])
a, nx, ny, s = cfg["a"], cfg["nx"], cfg["ny"], cfg["s"]
G = 0.005
def sn(x): return round(x / G) * G

ly = pya.Layout(); ly.technology_name = "sg13cmos5l"; ly.dbu = 0.001
unit = ly.create_cell("cap_cmomf", "SG13_dev", {"w": a*1e-6, "l": a*1e-6, "mmin": 1, "mmax": 4})
top = ly.create_cell(cfg.get("name", "arr"))
M4 = ly.layer(50, 0); TV1 = ly.layer(125, 0); TM1 = ly.layer(126, 0)
TM1t = ly.layer(126, 25); M4t = ly.layer(50, 25)

# edge geometry read from the PCell itself (it changes with a): bar width, edge finger width, bar end gap
_m4 = []
_it = unit.begin_shapes_rec(ly.layer(50, 0))
while not _it.at_end():
    _m4.append(_it.shape().dbbox().transformed(_it.dtrans())); _it.next()
_bars = [b for b in _m4 if b.height() > b.width() and b.left < 1e-6]
_fing = [b for b in _m4 if b.width() > b.height() and b.bottom < 1e-6]
BAR = round(_bars[0].width(), 3)
GAPC = round(a - _bars[0].top, 3)
FING = round(_fing[0].height(), 3)
print("unit edge geometry: BAR", BAR, "FING", FING, "GAPC", GAPC)
p = a + s
def mx(c): return c % 2 == 1
def my(r): return r % 2 == 1
def trans(c, r):
    x0, y0 = c*p, r*p
    if not mx(c) and not my(r): return pya.DTrans(x0, y0)
    if mx(c) and not my(r):     return pya.DTrans(pya.DTrans.M90, x0 + a, y0)
    if my(r) and not mx(c):     return pya.DTrans(pya.DTrans.M0, x0, y0 + a)
    return pya.DTrans(pya.DTrans.R180, x0 + a, y0 + a)

for c in range(nx):
    for r in range(ny):
        top.insert(pya.DCellInstArray(unit.cell_index(), trans(c, r)))

# local (unmirrored) bar y-ranges: PLUS bar left [0, a-GAPC], MINUS bar right [GAPC, a]
def bar_yrange(r, net):
    lo, hi = (0, a - GAPC) if net == "P" else (GAPC, a)
    if my(r): lo, hi = a - hi, a - lo
    return r*p + lo, r*p + hi
def right_net(c): return "P" if mx(c) else "M"       # net of the bar on the right side of column c
def top_net(r):   return "P" if my(r) else "M"       # net of the finger on the top side of row r

straps = []   # (x_center, net)
# column gaps: M4 bridges between facing bars + edge rails
for c in range(-1, nx):
    if c == -1:   net, xl, xr = ("P" if not mx(0) else "M"), -0.62, BAR          # left edge rail
    elif c == nx-1: net, xl, xr = right_net(c), c*p + a - BAR, c*p + a + 0.62    # right edge rail
    else:         net, xl, xr = right_net(c), c*p + a - BAR, (c+1)*p + BAR
    for r in range(ny):
        y1, y2 = bar_yrange(r, net)
        top.shapes(M4).insert(pya.DBox(sn(xl), sn(y1), sn(xr), sn(y2)))
        xc, yc = sn((xl + xr)/2), sn((y1 + y2)/2)
        top.shapes(TV1).insert(pya.DBox(xc-0.21, yc-0.21, xc+0.21, yc+0.21))
    straps.append((sn((xl + xr)/2), net))
# row gaps: optional M4 bridges between facing edge fingers (redundant: every unit already hangs on its
# column bridges/straps with both bars; the merged wide finger next to a 0.21 µm gap violates M4.e)
for r in (range(ny - 1) if cfg.get("rowbridge", False) else []):
    for c in range(nx):
        x0 = c*p
        top.shapes(M4).insert(pya.DBox(sn(x0), sn(r*p + a - FING), sn(x0 + a), sn((r+1)*p + FING)))

H = ny*p - s
WT, D, WB = 1.64, 2.0, 2.0     # TM1 strap width, bus distance, bus width
for xc, net in straps:
    if net == "P": y1, y2 = -D - WB, H
    else:          y1, y2 = 0, H + D + WB
    top.shapes(TM1).insert(pya.DBox(sn(xc - WT/2), sn(y1), sn(xc + WT/2), sn(y2)))
xs = [x for x, _ in straps]
# both buses span the full array width (PLUS below, MINUS above; the straps of the other net stop short of them)
xb1, xb2 = sn(min(xs) - WT/2), sn(max(xs) + WT/2)
top.shapes(TM1).insert(pya.DBox(xb1, -D - WB, xb2, -D))
top.shapes(TM1).insert(pya.DBox(xb1, sn(H + D), xb2, sn(H + D + WB)))
xP = [x for x, n in straps if n == "P"]; xM = [x for x, n in straps if n == "M"]
top.shapes(TM1t).insert(pya.DText("PLUS", pya.DTrans(sn(xP[0]), -D - WB/2)))
top.shapes(TM1t).insert(pya.DText("MINUS", pya.DTrans(sn(xM[-1]), sn(H + D + WB/2))))
if cfg.get("port"):   # in-plane Palace port sheet (layer 201) between the two TM1 buses, in a strap-free x range
    xl = sn(sorted(xs)[0] + WT/2 + 0.5)       # just right of the first strap, before the next one
    top.shapes(ly.layer(201, 0)).insert(pya.DBox(xl, -D, sn(xl + 1.0), sn(H + D)))

top.flatten(-1, True)
if not cfg.get("recog", False):
    for li in ly.layer_indexes():
        inf = ly.get_info(li)
        if (inf.layer, inf.datatype) in [(99, 40), (160, 0), (63, 0)]:   # Recog.momf, NoMetFiller, C label
            top.shapes(li).clear()
ly.write(cfg["out"])
print("wrote", cfg["out"], "bbox", top.dbbox())
