# Sumber / Sources

Sunda Arulin dibangun otomatis dari font Sunda Pasangan 1.102 dengan skrip Python (fontTools).
Sunda Arulin is generated from the Sunda Pasangan 1.102 fonts with Python scripts (fontTools).

| Berkas / File | Isi / Contents |
|---|---|
| `sunda-pasangan/` | Sunda Pasangan 1.102 Medium and Bold, OFL 1.1, from [mahessassin/sunda-pasangan](https://github.com/mahessassin/sunda-pasangan) |
| `make_arulin.py` | Builds one weight: rounded corners, rotation, contextual bounce (GPOS), spacing fixes |
| `build.py` | Builds the three weights (Regular, Bold, Black) with their settings |
| `tabrak.py` | Collision test: compares a built font with its Sunda Pasangan source (HarfBuzz + pathops) |
| `specimen.swift` | Renders the sample images in `images/` (macOS, CoreText) |

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install fonttools brotli skia-pathops uharfbuzz
cd sources
python build.py
python tabrak.py sunda-pasangan/SundaPasangan-Bold.ttf ../fonts/ttf/SundaArulin-Bold.ttf
for w in Regular Bold Black; do
  pyftsubset ../fonts/ttf/SundaArulin-$w.ttf --unicodes=U+0020,U+00A0,U+200C,U+200D,U+25CC,U+1B80-1BBF,U+1CC0-1CC7 \
    --layout-features='*' --flavor=woff2 --output-file=../fonts/webfonts/SundaArulin-$w.woff2
done
```

Catatan: CoreText (macOS/iOS) mengabaikan seluruh lookup GPOS kontekstual bila ada aturan dengan
konteks belakang lebih dari 3 glyph, jadi `make_arulin.py` membatasi panjang setiap pola.
Note: CoreText (macOS/iOS) ignores a whole contextual GPOS lookup if any rule has more than 3
backtrack glyphs, so `make_arulin.py` keeps every pattern within that limit.
