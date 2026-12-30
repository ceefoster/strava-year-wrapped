#!/usr/bin/env python3
"""Film each frame of the built page as a 1080x1920, 30 fps MP4 for Instagram Stories, plus one joined preview.

usage: render.py site/index.html OUTDIR [frame numbers to redo ...]

Steps the page's clock frame by frame (no real-time playback), takes JPEG screenshots until the
build ends, then repeats the last picture for the hold. Needs playwright, a Chromium and ffmpeg.
Files: OUTDIR/01 <title>.mp4 ... and OUTDIR/all frames.mp4. Silent; add music in Instagram if wanted.
"""
import sys, os, math, re, subprocess, time
from playwright.sync_api import sync_playwright
from browser import open_page
html, out, only = sys.argv[1], sys.argv[2], {int(x) for x in sys.argv[3:]}
os.makedirs(out, exist_ok=True)
safe = lambda s: re.sub(r'[^\w .-]', '', s).strip() or 'frame'
files = []
with sync_playwright() as pw:
    b, pg, errs = open_page(pw, html)
    info = pg.evaluate('slideInfo()')
    for i, s in enumerate(info):
        name = f"{out}/{i+1:02d} {safe(s['title'])}.mp4"; files.append(name)
        if only and i + 1 not in only: continue
        n = round(s['dur'] * 30); nb = min(n, math.ceil(s['build'] * 30) + 3); tmp = f'{out}/_tmp_{i}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-',
                               '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', tmp],
                              stdin=subprocess.PIPE)
        t0 = time.time(); last = None
        for f in range(n):
            if f < nb:
                pg.evaluate(f'seekTo({i},{f/30})'); last = pg.screenshot(type='jpeg', quality=92)
            ff.stdin.write(last)
        ff.stdin.close()
        if ff.wait() == 0: os.replace(tmp, name)
        print(f'{os.path.basename(name)}: {s["dur"]:.1f}s, {nb} frames drawn in {time.time()-t0:.0f}s', flush=True)
    b.close()
lst = f'{out}/_list.txt'
open(lst, 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files if os.path.exists(f)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', f'{out}/all frames.mp4'], check=True)
os.remove(lst)
print('joined ->', f'{out}/all frames.mp4', '| page errors:', errs[:5] or 'none')
