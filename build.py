"""Build daken-race.html: embed the used stickers (WebP base64) into the src template.

    python3 build.py
"""
import base64, io, json, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).parent
CUT = HERE / 'cut'
# name -> max height in px (keeps the file small; houses are big on screen)
USE = {
    'houses3': 420, 'house_brown': 420,
    'piet_sack': 380, 'piet_run': 380, 'piet_wave': 380, 'piet_read': 200,
    'gift_orange': 160, 'pn1a': 96, 'pn3a': 120,
    'sint_gift': 320, 'sint_staff': 320, 'horse': 200,
}

def enc(name, maxh):
    im = Image.open(CUT / f'{name}.png').convert('RGBA')
    if im.height > maxh:
        im = im.resize((round(im.width * maxh / im.height), maxh), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'WEBP', quality=86, method=6)
    return {'src': 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode(), 'w': im.width, 'h': im.height}

assets = {n: enc(n, h) for n, h in USE.items()}
src = (HERE / 'daken-race.src.html').read_text()
assert '"__ASSETS__"' in src
out = src.replace('"__ASSETS__"', json.dumps(assets, separators=(',', ':')))
# GoatCounter (cookieless analytics) goes into the GitHub Pages build only, never the artifact.
# Set GC_CODE to the site code from https://<code>.goatcounter.com; empty = no analytics.
GC_CODE = 'annpochinok'
page = out
if GC_CODE:
    tag = f'<script data-goatcounter="https://{GC_CODE}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n'
    assert '</head>' in page
    page = page.replace('</head>', tag + '</head>', 1)
(HERE / 'daken-race.html').write_text(page)
print(f'daken-race.html: {len(page) / 1024:.0f} KB' + (f' (GoatCounter: {GC_CODE})' if GC_CODE else ' (no analytics)'))

# Artifact variant: the publish skeleton adds doctype/html/head/body, so strip ours.
import re
art = re.sub(r'^<!doctype html>\s*<html[^>]*>\s*<head>\s*<meta charset="utf-8">\s*<meta name="viewport"[^>]*>\s*', '', out, flags=re.I)
art = art.replace('</head>\n<body>\n', '', 1)
art = re.sub(r'</body>\s*</html>\s*$', '', art)
art = art.replace(':root{\n', ':root{\n  color-scheme:dark;\n', 1)
assert art.startswith('<title>') and '<body' not in art and '</html>' not in art
(HERE / 'daken-race.artifact.html').write_text(art)
print(f'daken-race.artifact.html: {len(art) / 1024:.0f} KB')
