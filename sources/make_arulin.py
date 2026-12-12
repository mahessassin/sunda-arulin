"""Sunda Arulin: Sunda Pasangan yang sudutnya dibulatkan dan hurufnya bergoyang.

python make_arulin.py SUMBER.ttf KELUARAN.ttf --style Bold [--rconv 75] [--rconc 25] [--emb 0]

1. (opsional) tebalkan goresan sejauh --emb unit ke segala arah (untuk Black)
2. bulatkan setiap sudut garis-garis dengan lengkung kuadratik (tanpa mengikis bentuk)
3. tiap huruf diputar sedikit (berbeda per glyph); lebarnya ditambah supaya jarak tetap,
   dan titik tempel tanda bawah diturunkan sebanding putarannya
4. lookup GPOS kontekstual di akhir: huruf dinaikturunkan menurut dua huruf sebelumnya,
   sehingga huruf yang sama berturut-turut (ᮞᮞᮞ) tidak tampak kembar; pasangan dan
   panéléng ikut nilai huruf induknya
"""
import argparse, hashlib, math
import pathops
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot
from fontTools.otlLib import builder as otl
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib.tables.ttProgram import Program

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--style", default="Regular", choices=["Regular", "Bold", "Black"])
ap.add_argument("--rconv", type=float, default=75, help="jari-jari sudut cembung")
ap.add_argument("--rconc", type=float, default=25, help="jari-jari sudut cekung")
ap.add_argument("--emb", type=float, default=0, help="penebalan per sisi (unit)")
ap.add_argument("--tilt", type=float, default=6, help="kemiringan per glyph, maks (derajat)")
ap.add_argument("--ctx", type=float, default=40, help="naik-turun kontekstual, maks")
ap.add_argument("--pampush", type=float, default=12, help="pamingkal digeser ke kanan")
ap.add_argument("--pamgap", type=float, default=40, help="jarak tambahan sesudah huruf ber-ᮡ")
ap.add_argument("--track", type=float, default=12, help="spasi tambahan per sisi huruf")
ap.add_argument("--mode", default="rotate", choices=["rotate", "shear"])
ap.add_argument("--drop", type=float, default=3, help="penurunan tanda bawah per derajat putaran")
ap.add_argument("--version", default="0.3")
A = ap.parse_args()
MIN_TURN = math.radians(20)
# glyph yang dikerning sangat rapat di sumbernya: tidak dimiringkan dan/atau diberi
# ruang tambahan (kiri, kanan) supaya tidak bertabrakan setelah bergoyang
NO_TILT = {"uni1B97", "uni1B8C", "uni1B99", "uni1B8E"}
EXTRA = {"uni1B97": (35, 0), "uni1B9F": (0, 20), "uni1B82": (12, 0), "uni1BBD": (0, 25)}
EXTRA.update({f"uni{c:04X}": (40, 15) for c in range(0x1BB0, 0x1BBA)})
WEIGHT = {"Regular": 400, "Bold": 700, "Black": 900}[A.style]

f = TTFont(A.src)
gs = f.getGlyphSet()
order = f.getGlyphOrder()
gdef = f["GDEF"].table.GlyphClassDef.classDefs
is_mark = lambda n: gdef.get(n) == 3
is_sund = lambda n: n.startswith(("uni1B", "uni1CC"))


# ---------------------------------------------------------------- bentuk
def contours(name):
    """kontur bersih (opsional ditebalkan) sebagai daftar [(x, y, on_curve)]"""
    rec = DecomposingRecordingPen(gs)
    gs[name].draw(rec)
    if not rec.value:
        return None
    path = pathops.Path()
    rec.replay(path.getPen())
    path.simplify(fix_winding=True)
    if A.emb:
        st = pathops.Path()
        path.draw(st.getPen())
        st.stroke(2 * A.emb, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)
        path = pathops.op(path, st, pathops.PathOp.UNION, fix_winding=True)
        path = path.transform(1, 0, 0, 1, A.emb, 0)   # sisi kiri tetap sejajar
    out = RecordingPen()
    path.draw(Cu2QuPen(out, max_err=0.5, reverse_direction=False))
    res, cur = [], None
    for op, args in out.value:
        if op == "moveTo":
            cur = [(*args[0], True)]; res.append(cur)
        elif op == "lineTo":
            cur.append((*args[0], True))
        elif op == "qCurveTo":
            if cur is None:
                cur = []; res.append(cur)
            pts = list(args); last = pts.pop()
            cur.extend((*p, False) for p in pts)
            if last is not None:
                cur.append((*last, True))
        elif op in ("closePath", "endPath"):
            if cur and len(cur) > 1 and cur[0][:2] == cur[-1][:2] and cur[-1][2]:
                cur.pop()
            cur = None
        else:
            raise ValueError(op)
    return [c for c in res if len(c) >= 3]


def signed_area(pts):
    return sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts))) / 2


def fillet(contour, outer_sign):
    n, out = len(contour), []
    for i, (x, y, on) in enumerate(contour):
        px, py, pon = contour[i - 1]
        nx, ny, non = contour[(i + 1) % n]
        if not (on and pon and non):
            out.append((x, y, on)); continue
        ux, uy, vx, vy = px - x, py - y, nx - x, ny - y
        lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
        if lu < 1 or lv < 1:
            out.append((x, y, on)); continue
        ux, uy, vx, vy = ux / lu, uy / lu, vx / lv, vy / lv
        ang = math.acos(max(-1.0, min(1.0, ux * vx + uy * vy)))
        if math.pi - ang < MIN_TURN:
            out.append((x, y, on)); continue
        cross = (x - px) * (ny - y) - (y - py) * (nx - x)
        r = A.rconv if (cross > 0) == (outer_sign > 0) else A.rconc
        t = min(r / math.tan(ang / 2), 0.48 * lu, 0.48 * lv)
        if t < 2:
            out.append((x, y, on)); continue
        out += [(x + ux * t, y + uy * t, True), (x, y, False), (x + vx * t, y + vy * t, True)]
    return out


def jitter(i):
    u = (i * 0.6180339887) % 1.0
    v = (i * 0.7548776662 + 0.37) % 1.0
    return 0, (v * 2 - 1) * A.tilt


def affine(theta_deg, cx, cy, dx, dy):
    """--mode rotate: putar di sekitar titik tengah; --mode shear: geser miring"""
    t = math.radians(theta_deg)
    if A.mode == "shear":
        k = math.tan(t)
        return lambda x, y: (x + k * (y - cy) + dx, y + dy)
    c, s = math.cos(t), math.sin(t)
    return lambda x, y: (cx + (x - cx) * c - (y - cy) * s + dx, cy + (x - cx) * s + (y - cy) * c + dy)


# ---------------------------------------------------------------- anchor
gpos = f["GPOS"].table
base_anchors, mark_anchors = {}, {}
for lk in gpos.LookupList.Lookup:
    for st in lk.SubTable:
        if lk.LookupType == 4:
            for g, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                base_anchors.setdefault(g, []).extend(a for a in rec.BaseAnchor if a)
            for g, rec in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                mark_anchors.setdefault(g, []).append(rec.MarkAnchor)
        elif lk.LookupType == 6:
            for g, rec in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                base_anchors.setdefault(g, []).extend(a for a in rec.Mark2Anchor if a)
            for g, rec in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord):
                mark_anchors.setdefault(g, []).append(rec.MarkAnchor)

hmtx = f["hmtx"]
new_glyphs, seen_anchor = {}, set()
for i, name in enumerate(order):
    cs = contours(name)
    if not cs:
        continue
    outer_sign = math.copysign(1, signed_area(max(cs, key=lambda c: abs(signed_area(c)))))
    cs = [fillet(c, outer_sign) for c in cs]
    xs = [p[0] for c in cs for p in c]; ys = [p[1] for c in cs for p in c]
    th = jitter(i)[1]
    # tanda berjarak (ᮀ ᮁ ᮂ, ᮡ–ᮭ) dan glyph pasangan menempel rapat pada huruf lain:
    # tidak dimiringkan
    base_cp = name.split(".")[0]
    if name in NO_TILT or name.endswith(".pas") or base_cp in [f"uni{c:04X}" for c in list(range(0x1B80, 0x1B83)) + list(range(0x1BA1, 0x1BAE))]:
        th = 0
    is_spacing = (not is_mark(name)) and hmtx[name][0] > 0
    ex_l, ex_r = EXTRA.get(name, (0, 0)) if is_spacing else (0, 0)
    if A.emb and name in ("uni1BA6", "uni1BA7"):
        ex_l += round(1.5 * A.emb)
    if A.emb and name == "uni1B9F":
        ex_r += round(2 * A.emb)
    mpush = 2 * A.emb + A.pampush if name == "uni1BA1" else 0   # pamingkal menjauh
    sx = A.emb + (A.track + ex_l if is_spacing else 0)   # geser ke kanan; anchor ikut
    if is_mark(name):
        T = lambda x, y: (x, y)          # tanda tidak dimiringkan
    else:
        T0 = affine(th, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0, 0)
        tp = [T0(x, y) for c in cs for x, y, _ in c]
        nx0, nx1 = min(q[0] for q in tp), max(q[0] for q in tp)
        dxs = min(xs) - nx0                                  # sisi kiri tetap
        extra = (nx1 - nx0) - (max(xs) - min(xs))            # tambahan lebar tinta
        T = lambda x, y, T0=T0, dxs=dxs: (T0(x, y)[0] + dxs, T0(x, y)[1])
        if hmtx[name][0] > 0:
            hmtx[name] = (round(hmtx[name][0] + extra), hmtx[name][1])
    rec = RecordingPen()
    for c in cs:
        if not any(p[2] for p in c):
            c = [c[0], ((c[0][0] + c[1][0]) / 2, (c[0][1] + c[1][1]) / 2, True)] + c[1:]
        pts = [(*(round(v) for v in T(x + sx - A.emb + mpush, y)), on) for x, y, on in c]
        k = next(j for j, p in enumerate(pts) if p[2])
        pts = pts[k:] + pts[:k]
        rec.moveTo(pts[0][:2]); offs = []
        for x, y, on in pts[1:] + [pts[0]]:
            if on:
                if offs:
                    rec.qCurveTo(*offs, (x, y)); offs = []
                else:
                    rec.lineTo((x, y))
            else:
                offs.append((x, y))
        rec.closePath()
    apen = AreaPen(); rec.replay(apen)
    pen = TTGlyphPen(None)
    rec.replay(ReverseContourPen(pen) if apen.value > 0 else pen)
    new_glyphs[name] = pen.glyph()
    own = {id(a) for a in base_anchors.get(name, [])}
    for a in base_anchors.get(name, []) + mark_anchors.get(name, []):
        if id(a) in seen_anchor:
            continue
        seen_anchor.add(id(a))
        a.XCoordinate, a.YCoordinate = (round(v) for v in T(a.XCoordinate + sx, a.YCoordinate))
        # penebalan mendekatkan tanda ke huruf; jauhkan lagi titik tempel atas/bawah
        if A.emb and id(a) in own:
            a.YCoordinate += round(2 * A.emb) if a.YCoordinate > 400 else -round(2 * A.emb)
        # huruf yang diputar: sisi bawahnya miring, turunkan titik tempel tanda bawah
        if A.mode == "rotate" and id(a) in own and a.YCoordinate < 400:
            a.YCoordinate -= round(A.drop * abs(th))
        a.Format = 1
    if is_spacing:
        hmtx[name] = (round(hmtx[name][0] + 2 * A.emb + 2 * A.track + ex_l + ex_r), hmtx[name][1])

glyf = f["glyf"]
for name, g in new_glyphs.items():
    g.program = Program(); g.program.fromBytecode(b"")
    glyf[name] = g
for name in order:
    g = glyf[name]; g.recalcBounds(glyf)
    hmtx[name] = (hmtx[name][0], getattr(g, "xMin", 0))
for t in ("prep", "fpgm", "cvt "):
    if t in f:
        del f[t]

# ---------------------------------------------------------------- goyang kontekstual
# Huruf dibagi ke kelas 1-4; naik-turunnya ditentukan oleh kelas huruf itu dan dua huruf
# sebelumnya. Pengikut tidak punya nilai sendiri, tetapi ikut huruf induknya:
#   kelas 5 = panéléng ᮦ di depan huruf (ikut huruf sesudahnya)
#   kelas 6 = glyph pasangan *.pas (ikut huruf sebelumnya)
# Spasi dan glyph lain = kelas 0.
gid = f.getReverseGlyphMap()
F_PRE = {"uni1BA6"}
F_PAS = {n for n in order if n.endswith(".pas") and n in new_glyphs and not is_mark(n)}
letters = [n for n in order if is_sund(n) and not is_mark(n) and n in new_glyphs
           and n not in F_PRE and n not in F_PAS]
cls = {n: 1 + (gid[n] * 7 + 3) % 4 for n in letters}
cls.update({n: 5 for n in F_PRE if n in gid}); cls.update({n: 6 for n in F_PAS})
movers = sorted(cls, key=gid.get)
K = range(7)


def _h(*k):
    return hashlib.md5("-".join(map(str, k)).encode()).digest()[0]


def ctx_value(p, c, n):
    """naik-turun huruf kelas c, dengan huruf sebelumnya p dan sesudahnya n.
    Huruf sekelas dengan sebelumnya (mis. ᮞᮞ) selalu tinggi, sehingga tidak kembar."""
    if p == c:
        return round(A.ctx * (0.9 if n != c else 0.6))
    base = [-1, -2 / 3, -1 / 3, 0, 1 / 3][_h(p, c) % 5]
    return round(A.ctx * base + A.ctx / 6 * ((_h(p, c, n) % 3) - 1))


# CoreText mengabaikan seluruh lookup bila ada aturan dengan konteks belakang > 3 glyph,
# jadi setiap pola dibatasi: belakang <= 3, total (belakang + 1 + depan) <= 4.
P = [k for k in K if k != 5]     # huruf sebelumnya (panéléng tidak pernah "sebelumnya")
rules_for = {}   # kelas input -> [(backtrack, lookahead, nilai)]
for c in range(1, 5):
    R = []
    for pre in ([5], []):                       # didahului panéléng atau tidak
        R += [(pre + [p], [n], ctx_value(p, c, n)) for p in P for n in K]
        R += [(pre + [p], [], ctx_value(p, c, 0)) for p in P]
        R += [(pre, [n], ctx_value(0, c, n)) for n in K]
        R += [(pre, [], ctx_value(0, c, 0))]
    rules_for[c] = R
R = []                                           # pasangan: ikut huruf induknya (n = 6)
for h in range(1, 5):
    for pre in ([], [6]):
        for mid in ([], [5]):
            base = pre + [h] + mid
            if len(base) < 3:
                R += [(base + [p], [], ctx_value(p, h, 6)) for p in P]
            R += [(base, [], ctx_value(0, h, 6))]
rules_for[6] = R
R = []                                           # panéléng di depan huruf h
for h in range(1, 5):
    R += [([p], [h, n], ctx_value(p, h, n)) for p in P for n in K]
    R += [([p], [h], ctx_value(p, h, 0)) for p in P]
    R += [([], [h, n], ctx_value(0, h, n)) for n in K]
    R += [([], [h], ctx_value(0, h, 0))]
rules_for[5] = R

values = sorted({v for R in rules_for.values() for _, _, v in R})
# lookup baru diletakkan PALING DEPAN: huruf sudah naik/turun sebelum tanda
# (rarangkén) ditempelkan, sehingga tanda ikut bergeser di HarfBuzz maupun CoreText.
NEW = len(values) + 3   # nilai goyang + rantai goyang + (XAdvance, rantai pamingkal)
for lk in gpos.LookupList.Lookup:
    for st0 in lk.SubTable:
        st1 = st0.ExtSubTable if lk.LookupType == 9 else st0
        for attr in ("PosLookupRecord",):
            for rec in getattr(st1, attr, None) or []:
                rec.LookupListIndex += NEW
        for setname, rulename in (("PosRuleSet", "PosRule"), ("PosClassSet", "PosClassRule"),
                                  ("ChainPosRuleSet", "ChainPosRule"), ("ChainPosClassSet", "ChainPosClassRule")):
            for rs in getattr(st1, setname, None) or []:
                for rule in (getattr(rs, rulename, None) or []) if rs else []:
                    for rec in rule.PosLookupRecord:
                        rec.LookupListIndex += NEW
for fr in gpos.FeatureList.FeatureRecord:
    fr.Feature.LookupListIndex = [i + NEW for i in fr.Feature.LookupListIndex]
new_lookups = []
val_lookup = {}
for k, v in enumerate(values):
    vr = otl.buildValue({"YPlacement": v})
    subs = otl.buildSinglePos({n: vr for n in movers}, gid)
    new_lookups.append(otl.buildLookup(subs, flags=0))
    val_lookup[v] = k


def classdef(d):
    c = ot.ClassDef(); c.classDefs = dict(d); return c


st = ot.ChainContextPos()
st.Format = 2
st.Coverage = otl.buildCoverage(movers, gid)
st.BacktrackClassDef = classdef(cls)
st.InputClassDef = classdef(cls)
st.LookAheadClassDef = classdef(cls)
sets = [None] * 7
for c, R in rules_for.items():
    rules = []
    # pola terpanjang dicoba lebih dulu
    for back, ahead, v in sorted(R, key=lambda r: -(len(r[0]) + len(r[1]))):
        r = ot.ChainPosClassRule()
        r.Backtrack = list(back); r.BacktrackGlyphCount = len(back)
        r.Input = []; r.InputGlyphCount = 1
        r.LookAhead = list(ahead); r.LookAheadGlyphCount = len(ahead)
        rec = ot.PosLookupRecord(); rec.SequenceIndex = 0
        rec.LookupListIndex = val_lookup[v]
        r.PosLookupRecord = [rec]; r.PosCount = 1
        rules.append(r)
    s_ = ot.ChainPosClassSet(); s_.ChainPosClassRule = rules; s_.ChainPosClassRuleCount = len(rules)
    sets[c] = s_
st.ChainPosClassSet = sets; st.ChainPosClassSetCount = len(sets)
chain = otl.buildLookup([st], flags=otl.LOOKUP_FLAG_IGNORE_MARKS)
new_lookups.append(chain)
chain_idx = len(new_lookups) - 1

# huruf yang membawa pamingkal ᮡ: ekor ᮡ menjulur ke kanan, beri jarak tambahan
PAM = "uni1BA1"
marks_all = [n for n in order if is_mark(n) and n != PAM]
adv_lk = otl.buildLookup(otl.buildSinglePos({n: otl.buildValue({"XAdvance": round(A.pamgap)}) for n in movers}, gid), flags=0)
new_lookups.append(adv_lk)
adv_idx = len(new_lookups) - 1
pam_subs = []
for look in ([[PAM]], [marks_all, [PAM]]):
    c3 = ot.ChainContextPos(); c3.Format = 3
    c3.BacktrackCoverage = []; c3.BacktrackGlyphCount = 0
    c3.InputCoverage = [otl.buildCoverage(movers, gid)]; c3.InputGlyphCount = 1
    c3.LookAheadCoverage = [otl.buildCoverage(g, gid) for g in look]; c3.LookAheadGlyphCount = len(look)
    rec = ot.PosLookupRecord(); rec.SequenceIndex = 0; rec.LookupListIndex = adv_idx
    c3.PosLookupRecord = [rec]; c3.PosCount = 1
    pam_subs.append(c3)
new_lookups.append(otl.buildLookup(pam_subs, flags=0))
pam_idx = len(new_lookups) - 1
gpos.LookupList.Lookup[:0] = new_lookups
gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
for fr in gpos.FeatureList.FeatureRecord:
    if fr.FeatureTag == "kern":
        fr.Feature.LookupListIndex[:0] = [chain_idx, pam_idx]
        fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)

# ---------------------------------------------------------------- metrik vertikal
ymax = max(getattr(glyf[n], "yMax", 0) for n in order) + A.ctx
ymin = min(getattr(glyf[n], "yMin", 0) for n in order) - A.ctx
os2, hhea = f["OS/2"], f["hhea"]
os2.usWinAscent = max(os2.usWinAscent, math.ceil(ymax))
os2.usWinDescent = max(os2.usWinDescent, math.ceil(-ymin))

# ---------------------------------------------------------------- nama
FAM = "Sunda Arulin"
ribbi = A.style in ("Regular", "Bold")
ps = f"SundaArulin-{A.style}"
VER = f"Version {A.version}; berbasis Sunda Pasangan 1.102"
nm = f["name"]
for nid in (8, 12, 16, 17, 21, 22, 25):
    nm.removeNames(nameID=nid)
plats = {(r.platformID, r.platEncID, r.langID) for r in nm.names}
for pid, eid, lid in plats:
    vals = {1: FAM if ribbi else f"{FAM} {A.style}", 2: A.style if ribbi else "Regular",
            3: f"{A.version};{ps}", 4: f"{FAM} {A.style}" if A.style != "Regular" else FAM,
            5: VER, 6: ps}
    vals.update({
        0: "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/sundanese). "
           "Sunda Pasangan and Sunda Arulin modifications Copyright 2026 Mahesa Muhammad Elba.",
        10: "Sunda Arulin: a playful Sundanese font with rounded, bouncing letters and full "
            "pasangan support. Based on Sunda Pasangan and Noto Sans Sundanese.",
        11: "https://github.com/mahessassin/sunda-arulin"})
    if not ribbi:
        vals.update({16: FAM, 17: A.style})
    for nid, val in vals.items():
        nm.setName(val, nid, pid, eid, lid)
os2.usWeightClass = WEIGHT
sel = os2.fsSelection & ~0b1100001          # hapus ITALIC, BOLD, REGULAR
os2.fsSelection = sel | (0b100000 if A.style == "Bold" else 0b1000000)
f["head"].macStyle = 1 if A.style == "Bold" else 0
f["head"].fontRevision = float(A.version)
f.save(A.dst)
print(f"selesai: {A.dst} ({len(new_glyphs)} glyph, {len(values)} nilai goyang)")
