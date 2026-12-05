"""Rozpakowuje alan_instagram.zip -> photos/ (1800 px) + photos/t/ (480 px) + meta.json."""
import sys, zipfile, json, io, pathlib
from PIL import Image
zp = sys.argv[1]; out = pathlib.Path(__file__).resolve().parent.parent / 'photos'
(out / 't').mkdir(parents=True, exist_ok=True)
z = zipfile.ZipFile(zp); meta = json.loads(z.read('meta.json'))
for m in meta:
    im = Image.open(io.BytesIO(z.read(m['file']))).convert('RGB')
    big = im.copy(); big.thumbnail((1800, 1800), Image.LANCZOS)
    big.save(out / m['file'], 'JPEG', quality=84, optimize=True, progressive=True)
    m['w'], m['h'] = big.size
    th = im.copy(); th.thumbnail((480, 480), Image.LANCZOS)
    th.save(out / 't' / m['file'], 'JPEG', quality=78, optimize=True)
(out / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False))
print(len(meta), 'zdjęć gotowych')
