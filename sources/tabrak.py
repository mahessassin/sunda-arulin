"""Uji tabrakan: bandingkan font uji dengan font acuannya (HarfBuzz + pathops).

python tabrak.py ACUAN.ttf UJI.ttf [DEKAT] [hasil.json]

Untuk tiap teks uji, setiap pasang glyph dicek:
  tabrakan : tinta benar-benar bertumpuk (> 40 unit²) di UJI, padahal di ACUAN tidak
  nyaris   : jarak tinta < DEKAT unit di UJI, padahal di ACUAN tidak
Yang sudah bersentuhan di ACUAN (memang begitu desainnya) tidak dihitung.
"""
import sys, hashlib, json
from multiprocessing import Pool
import pathops, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

REF, TST = sys.argv[1], sys.argv[2]
NEAR = float(sys.argv[3]) if len(sys.argv) > 3 else 12
AREA = 40

U = lambda a, b: [chr(c) for c in range(a, b + 1)]
CONS = U(0x1B8A, 0x1BA0) + ["ᮮ", "ᮯ", "ᮽ"]
VOW = U(0x1B83, 0x1B89) + ["ᮻ", "ᮼ"]
DIG = U(0x1BB0, 0x1BB9); BIN = U(0x1CC0, 0x1CC7); OTH = ["ᮂ", "ᮾ", "ᮿ", "ᮺ"]
MARKS = ["ᮤ", "ᮥ", "ᮦ", "ᮧ", "ᮨ", "ᮩ", "ᮀ", "ᮂ", "ᮁ", "᮪", "ᮡ", "ᮢ", "ᮣ"]
T = "ᮒ"


def texts():
    firsts = CONS + VOW + DIG + BIN + OTH
    for c in CONS:
        firsts += [c + m for m in MARKS] + [T + "᮫" + c] + [T + "᮫" + c + m for m in MARKS]
    seconds = CONS + VOW + DIG + OTH + [c + "ᮦ" for c in CONS] + [c + "ᮢ" for c in CONS] + [c + "ᮤ" for c in CONS]
    ctx = ["", "ᮊ", "ᮘ", "ᮞ", "ᮙ", "ᮔ"]
    out = []
    for a in firsts:
        for b in seconds:
            h = hashlib.md5((a + b).encode()).digest()[0]
            out.append(ctx[h % len(ctx)] + a + b)
    out += [c * 3 for c in CONS] + [c + "᮫" + c + c for c in CONS]
    return out


class Font:
    def __init__(self, path):
        self.tt = TTFont(path); self.gs = self.tt.getGlyphSet()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        self.paths, self.fat = {}, {}

    def path(self, g):
        if g not in self.paths:
            rec = DecomposingRecordingPen(self.gs); self.gs[g].draw(rec)
            p = pathops.Path(); rec.replay(p.getPen()); p.simplify(fix_winding=True)
            self.paths[g] = p
        return self.paths[g]

    def fat_path(self, g):
        if g not in self.fat:
            p = self.path(g)
            s = pathops.Path(); p.draw(s.getPen())
            s.stroke(2 * NEAR, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
            s.convertConicsToQuads()
            self.fat[g] = pathops.op(p, s, pathops.PathOp.UNION, fix_winding=True)
        return self.fat[g]

    def shape(self, t):
        b = hb.Buffer(); b.add_codepoints([ord(c) for c in t]); b.guess_segment_properties()
        hb.shape(self.hb, b, {})
        x, out = 0, []
        for i, p in zip(b.glyph_infos, b.glyph_positions):
            out.append((self.hb.glyph_to_string(i.codepoint), x + p.x_offset, p.y_offset))
            x += p.x_advance
        return out


def contacts(font, run):
    """{(i, j): 'tabrakan' | 'nyaris'}"""
    res = {}
    for i in range(len(run)):
        gi, xi, yi = run[i]
        pi = font.path(gi)
        if not pi.bounds or pi.bounds == (0, 0, 0, 0):
            continue
        for j in range(i + 1, len(run)):
            gj, xj, yj = run[j]
            pj = font.path(gj)
            if not pj.bounds or pj.bounds == (0, 0, 0, 0):
                continue
            a = pi.bounds; b = pj.bounds
            if (a[2] + xi + NEAR < b[0] + xj or b[2] + xj + NEAR < a[0] + xi or
                    a[3] + yi + NEAR < b[1] + yj or b[3] + yj + NEAR < a[1] + yi):
                continue
            A_ = pi.transform(1, 0, 0, 1, xi, yi)
            ov = pathops.op(A_, pj.transform(1, 0, 0, 1, xj, yj), pathops.PathOp.INTERSECTION).area
            if ov > AREA:
                res[(i, j)] = "tabrakan"; continue
            near = pathops.op(A_, font.fat_path(gj).transform(1, 0, 0, 1, xj, yj),
                              pathops.PathOp.INTERSECTION).area
            if near > 1:
                res[(i, j)] = "nyaris"
    return res


ref = tst = None


def init():
    global ref, tst
    ref, tst = Font(REF), Font(TST)


def check(t):
    r, s = ref.shape(t), tst.shape(t)
    if [g for g, _, _ in r] != [g for g, _, _ in s]:
        return [(t, "beda-glyph", "")]
    cr, cs = contacts(ref, r), contacts(tst, s)
    out = []
    for k, v in cs.items():
        if k in cr and (cr[k] == "tabrakan" or v == "nyaris"):
            continue                      # sudah begitu di acuan
        out.append((t, v, f"{s[k[0]][0]}+{s[k[1]][0]}"))
    return out


if __name__ == "__main__":
    TX = texts()
    with Pool(10, initializer=init) as pool:
        found = [x for L in pool.imap(check, TX, chunksize=200) for x in L]
    kinds = {}
    for t, v, g in found:
        kinds.setdefault(v, []).append((t, g))
    print(f"{TST}: {len(TX)} teks diuji")
    for v in ("tabrakan", "nyaris", "beda-glyph"):
        L = kinds.get(v, [])
        print(f"  {v}: {len(L)}")
        pairs = {}
        for t, g in L:
            pairs.setdefault(g, []).append(t)
        for g, ts in sorted(pairs.items(), key=lambda x: -len(x[1]))[:12]:
            print(f"     {len(ts):5}  {g:30} contoh: {' '.join(ts[:4])}")
    if len(sys.argv) > 4:
        json.dump(found, open(sys.argv[4], "w"), ensure_ascii=False)
