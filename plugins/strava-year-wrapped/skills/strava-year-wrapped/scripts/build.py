#!/usr/bin/env python3
"""Fill the player template with your frames.

usage: build.py --slides slides.html --head head.html --title "Name’s 2026" --out site/index.html

slides.html: the <section class="slide"> elements, in order (see SKILL.md "Frame markup").
head.html:   font <link>s, a <meta name="claude:search">, and a <style> with :root tokens
             (--font, --page, --accent, --accent-fg, --opt-bg, --opt-fg) plus any shared classes.
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser()
ap.add_argument('--slides', required=True); ap.add_argument('--head', default=None)
ap.add_argument('--title', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(here, '..', 'assets', 'player.html')).read()
slides = open(a.slides).read(); head = open(a.head).read() if a.head else ''
n = len(re.findall(r'<section[^>]*class="slide', slides))
if not n: sys.exit('no <section class="slide"> found in ' + a.slides)
esc = a.title.replace('&', '&amp;').replace('<', '&lt;')
out = tpl.replace('__TITLE__', esc).replace('<!--HEAD-->', head).replace('<!--SLIDES-->', slides)
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
open(a.out, 'w').write(out)
print(f'{n} frames -> {a.out}')
