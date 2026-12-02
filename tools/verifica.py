"""Trova i fotogrammi vuoti (pagina YouTube senza video) e li riscatta.
Uso: verifica.py <cartella_frames> [--rifai]
Un fotogramma e' vuoto se e' largo >= 1580 px o se oltre il 92% dei pixel e' grigio scuro uniforme (#0f0f0f circa)."""
import glob, os, re, subprocess, sys
from PIL import Image

base = sys.argv[1]
rifai = "--rifai" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def vuoto(f):
    im = Image.open(f)
    g = im.convert("L").resize((160, 90))
    px = list(g.getdata())
    scuri = sum(1 for p in px if p < 28)
    return scuri / len(px) > 0.92


tot = 0
for d in sorted(glob.glob(os.path.join(base, "*/"))):
    vid = os.path.basename(d[:-1])
    if "_" in vid and vid.endswith("_retry"):
        continue
    bad = [f for f in sorted(glob.glob(d + "*.jpg")) if vuoto(f)]
    if not bad:
        continue
    tot += len(bad)
    print(f"{vid}: {len(bad)} vuoti")
    if rifai:
        for f in bad:
            m = re.search(r"_(\d+)m(\d+)s\.jpg$", f)
            t = int(m.group(1)) * 60 + int(m.group(2))
            r = subprocess.run([PY, os.path.join(HERE, "frames.py"), vid, d, "1", str(t), str(t)],
                               capture_output=True, text=True)
            ok = os.path.exists(f) and not vuoto(f)
            print(f"  {os.path.basename(f)} -> {'ok' if ok else 'ancora vuoto'} {r.stderr.strip()[-120:] if r.returncode else ''}")
print("totale vuoti trovati:", tot)
