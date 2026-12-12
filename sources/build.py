"""Bangun ketiga ketebalan Sunda Arulin dari Sunda Pasangan 1.102.

python build.py [folder_keluaran]      (bawaan: ../fonts/ttf)
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "fonts", "ttf")
SP = os.path.join(HERE, "sunda-pasangan")
os.makedirs(OUT, exist_ok=True)

# gaya: (sumber Sunda Pasangan, argumen tambahan)
STYLES = {
    "Regular": ("SundaPasangan-Medium.ttf", ["--rconv", "55", "--rconc", "20", "--pamgap", "75",
                                             "--tilt", "5", "--ctx", "35"]),
    "Bold":    ("SundaPasangan-Bold.ttf",   []),
    "Black":   ("SundaPasangan-Bold.ttf",   ["--emb", "15", "--rconv", "85", "--tilt", "5", "--ctx", "35"]),
}
for style, (src, extra) in STYLES.items():
    subprocess.run([sys.executable, os.path.join(HERE, "make_arulin.py"), os.path.join(SP, src),
                    os.path.join(OUT, f"SundaArulin-{style}.ttf"), "--style", style] + extra, check=True)
