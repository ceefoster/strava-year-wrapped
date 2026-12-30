#!/usr/bin/env python3
"""Small multiples of every mapped activity, in date order, as one SVG.

usage: mapgrid.py WORKDIR/acts.json --colors '{"Run":"#9CC3D8","TrailRun":"#F26B4E","Hike":"#F26B4E","AlpineSki":"#F3F5F6","default":"#9CC3D8"}'
                 [--width 888] [--max-height 900] [--stroke 2.2] [--out map.svg]

Each route is scaled to its own tile, so the grid shows shape and repetition, not distance.
There is no basemap and no coordinates in the output. Wrap the SVG in data-sequence="START SECONDS"
to draw the year in date order. Prints the tile count and grid size.
"""
import json, math, argparse
ap = argparse.ArgumentParser()
ap.add_argument('acts'); ap.add_argument('--colors', default='{}'); ap.add_argument('--width', type=float, default=888)
ap.add_argument('--max-height', type=float, default=900); ap.add_argument('--stroke', type=float, default=2.2); ap.add_argument('--out', default='map.svg')
a = ap.parse_args()
col = json.loads(a.colors); acts = [x for x in json.load(open(a.acts)) if len(x['pts']) > 2]
n = len(acts)
best = None
for cols in range(4, 40):  # biggest tile that fits width and max height
    rows = math.ceil(n / cols); gap_ratio = .1
    tile = a.width / (cols + (cols - 1) * gap_ratio)
    if rows * tile * (1 + gap_ratio) <= a.max_height: best = (cols, rows, tile, tile * gap_ratio); break
cols, rows, tile, gap = best or (40, math.ceil(n / 40), a.width / 44, a.width / 440)
def path(pts, x0, y0, s, pad=3):
    la0 = sum(p[0] for p in pts) / len(pts); k = math.cos(math.radians(la0))
    xy = [(p[1] * k, -p[0]) for p in pts]
    mnx, mxx = min(p[0] for p in xy), max(p[0] for p in xy); mny, mxy = min(p[1] for p in xy), max(p[1] for p in xy)
    w, h = (mxx - mnx) or 1e-9, (mxy - mny) or 1e-9; sc = (s - 2 * pad) / max(w, h)
    ox, oy = x0 + pad + (s - 2 * pad - w * sc) / 2, y0 + pad + (s - 2 * pad - h * sc) / 2
    return 'M' + 'L'.join(f'{ox + (x - mnx) * sc:.1f},{oy + (y - mny) * sc:.1f}' for x, y in xy)
out = []
for i, x in enumerate(acts):
    r, c = divmod(i, cols); X, Y = c * (tile + gap), r * (tile + gap)
    out.append(f'<path data-sport="{x["sport"]}" data-month="{int(x["date"][5:7])}" d="{path(x["pts"], X, Y, tile)}" fill="none" stroke="{col.get(x["sport"], col.get("default", "currentColor"))}" stroke-width="{a.stroke}" stroke-linejoin="round" stroke-linecap="round"/>')
H = rows * (tile + gap) - gap
svg = f'<svg width="{a.width:.0f}" height="{H:.0f}" viewBox="0 0 {a.width:.0f} {H:.0f}" role="img" aria-label="{n} mapped activities as small route drawings, in date order">' + ''.join(out) + '</svg>'
open(a.out, 'w').write(svg)
print(f'{n} tiles, {cols} x {rows}, tile {tile:.1f}px, svg {a.width:.0f} x {H:.0f} -> {a.out}')
