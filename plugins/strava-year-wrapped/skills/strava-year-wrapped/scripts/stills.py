#!/usr/bin/env python3
"""Contact sheet of chosen moments, to look at before rendering video.

usage: stills.py site/index.html sheet.jpg 3:1.5 3:end 7:4.0 ...   (frame number from 1 : seconds or 'end')
       stills.py site/index.html sheet.jpg all          (every frame at mid-build and at the end)
Prints each frame's build and duration, and any page errors. Open the sheet and look at it.
"""
import sys, io, json
from playwright.sync_api import sync_playwright
from PIL import Image
from browser import open_page
html, out, specs = sys.argv[1], sys.argv[2], sys.argv[3:]
W = 300
with sync_playwright() as pw:
    b, pg, errs = open_page(pw, html)
    info = pg.evaluate('slideInfo()')
    if specs == ['all']:
        specs = [f'{i+1}:{x["build"]*0.55:.2f}' for i, x in enumerate(info)] + [f'{i+1}:end' for i in range(len(info))]
        specs = [s for pair in zip(specs[:len(info)], specs[len(info):]) for s in pair]
    ims = []
    for s in specs:
        i, t = s.split(':'); i = int(i) - 1
        t = info[i]['dur'] - .01 if t == 'end' else float(t)
        pg.evaluate(f'seekTo({i},{t})')
        ims.append(Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=88))).convert('RGB').resize((W, int(W * 1920 / 1080))))
    b.close()
cols = min(len(ims), 6); rows = -(-len(ims) // cols); h = ims[0].height
sheet = Image.new('RGB', (cols * W + (cols - 1) * 8, rows * h + (rows - 1) * 8), 'gray')
for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * (W + 8), (k // cols) * (h + 8)))
sheet.save(out, quality=88)
print(json.dumps([[i + 1, x['title'], x['build'], x['dur']] for i, x in enumerate(info)]))
print('page errors:', errs[:8] or 'none')
