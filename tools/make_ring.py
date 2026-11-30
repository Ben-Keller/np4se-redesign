#!/usr/bin/env python3
"""The secondary logo: a ring of dots, one for each member and observer country, in the four regional colours.

    python3 tools/make_ring.py

reads content/data/members.yaml and writes brand/logo/secondary/np4se-ring{,-navy,-white}.svg and the colour PNGs
at 600 and 2000 px. The site draws the same ring from the same list at build time (ring_dots in build.py, used by
the ring macro), so only the brand files need this script when the membership changes.
"""
import math
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'brand' / 'logo' / 'secondary'
# region order around the ring, clockwise from the top, and each region's colour
REGIONS = [('car', '#008C82'), ('wa', '#DDA12E'), ('ces', '#D0603E'), ('mea', '#3C7BC4')]
CENTRE, RADIUS, DOT_22 = 20.0, 16.2, 2.05   # the ring as first drawn for 22 countries, in a 40-unit square


def ring_dots(members):
    """[(cx, cy, colour)] and the dot radius, for a ring of one dot per active country."""
    cols = [c for k, c in REGIONS for m in members if m['region'] == k and m['role'] in ('member', 'observer')]
    n = len(cols)
    r = round(DOT_22 * min(1.0, 22 / n), 2)   # more countries, smaller dots, the same gaps between them
    dots = [(round(CENTRE + RADIUS * math.sin(2 * math.pi * i / n), 2), round(CENTRE - RADIUS * math.cos(2 * math.pi * i / n), 2), c)
            for i, c in enumerate(cols)]
    return dots, r


def svg(dots, r, mono=None):
    n = len(dots)
    body = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{mono or c}"/>' for x, y, c in dots)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="1.5 1.5 37 37" width="400" height="400" role="img">'
            f'<title>NP4SE secondary logo: a ring of {n} dots, one for each country in the network</title>{body}</svg>\n')


def png(dots, r, size, path):
    k = 4   # drawn four times larger, then reduced, for smooth edges
    big = Image.new('RGBA', (size * k, size * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    s = size * k / 37
    for x, y, c in dots:
        cx, cy = (x - 1.5) * s, (y - 1.5) * s
        d.ellipse([cx - r * s, cy - r * s, cx + r * s, cy + r * s], fill=c)
    big.resize((size, size), Image.LANCZOS).save(path, optimize=True)


def main():
    members = yaml.safe_load((ROOT / 'content' / 'data' / 'members.yaml').read_text(encoding='utf-8'))['members']
    dots, r = ring_dots(members)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'np4se-ring.svg').write_text(svg(dots, r), encoding='utf-8')
    (OUT / 'np4se-ring-navy.svg').write_text(svg(dots, r, '#0F2B3D'), encoding='utf-8')
    (OUT / 'np4se-ring-white.svg').write_text(svg(dots, r, '#FFFFFF'), encoding='utf-8')
    for size in (600, 2000):
        png(dots, r, size, OUT / f'np4se-ring-{size}.png')
    print(f'Wrote the ring of {len(dots)} dots to {OUT.relative_to(ROOT)}/')


if __name__ == '__main__':
    main()
