"""Szybkie wersje zdjęć: photos/w/{640,1080,1600}/*.webp + mikropodgląd (lq) w meta.json.
Uruchom po każdej zmianie zdjęć:  python tools/optimize.py"""
import json, base64, io, pathlib
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent / 'photos'
SIZES = {640: 78, 1080: 80, 1600: 82}
meta = json.loads((R / 'meta.json').read_text())
for m in meta:
    src = Image.open(R / m['file']).convert('RGB')
    name = m['file'].rsplit('.', 1)[0] + '.webp'
    for w, q in SIZES.items():
        d = R / 'w' / str(w); d.mkdir(parents=True, exist_ok=True)
        im = src.copy(); im.thumbnail((w, w * 3), Image.LANCZOS)
        im.save(d / name, 'WEBP', quality=q, method=6)
        if w == 1600: m['w'], m['h'] = im.size
    lq = src.copy(); lq.thumbnail((24, 24)); b = io.BytesIO(); lq.save(b, 'WEBP', quality=40)
    m['lq'] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    m['webp'] = name
(R / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False))
print(len(meta), 'gotowe')
