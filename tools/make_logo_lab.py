#!/usr/bin/env python3
"""The logo lab: 200 variations on the NP4SE mark, twenty styles of ten in two rounds, for comparing directions.

    python3 tools/make_logo_lab.py

writes assets/img/logo-lab/NNN-style-name.svg and assets/img/logo-lab/logos.json. The v2 build reads the
list and shows every logo at /logo-lab/ (a temporary page), and the design panel's Logo tab offers the
same list: the logo picked there replaces the mark in the header and footer. Everything is drawn here from circles, bands, rectangles and arcs, so the files
need no fonts. Each style starts from the idea behind the mark: a sun rising over a horizon, for a
group of countries new to oil and gas and looking for a sustainable path.
"""
import json
import math
import sys
from pathlib import Path

import yaml

OUT = Path(__file__).resolve().parent.parent / 'assets' / 'img' / 'logo-lab'

C = dict(
    gold='#DDA12E', gold_l='#E9B54A', teal='#008C82', teal_d='#00665F', teal_l='#2BB3A6', navy='#0F2B3D',
    laterite='#D0603E', atlantic='#3C7BC4', blue='#0C6AB5', white='#FFFFFF', black='#111111', red='#E10600',
    green='#1E5B44', terra='#B4532A', olive='#6B7B3A', coral='#FF6B4A', electric='#2457FF', indigo='#13205C',
    cyan='#22B8E6', phos='#2BD9C4', amber='#F5B841', sand='#F3EADF', mist='#E9ECEF',
)
# one colour per member and observer country, in ring order, as in the secondary logo (tools/make_ring.py)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_ring import ring_dots   # noqa: E402
REGION = [c for _, _, c in ring_dots(yaml.safe_load((OUT.parent.parent.parent / 'content' / 'data' / 'members.yaml').read_text(encoding='utf-8'))['members'])[0]]
N = len(REGION)
N_WORD = {20: 'Twenty', 21: 'Twenty-one', 22: 'Twenty-two', 23: 'Twenty-three', 24: 'Twenty-four', 25: 'Twenty-five', 26: 'Twenty-six'}.get(N, str(N))


def n(x):
    return ('%.2f' % x).rstrip('0').rstrip('.').replace('-0', '-0') if abs(x) >= 0.005 else '0'


def pts(points):
    return ' '.join(n(x) + ',' + n(y) for x, y in points)


# ---------------------------------------------------------------- shapes
def band(cx, cy, r, y0, y1, fill, extra=''):
    """The part of a disc between two horizontal lines."""
    y0, y1 = max(y0, cy - r), min(y1, cy + r)
    if y1 - y0 < 0.01:
        return ''
    half = lambda y: math.sqrt(max(0.0, r * r - (y - cy) ** 2))
    a0, a1 = half(y0), half(y1)
    d = (f'M{n(cx - a0)} {n(y0)}H{n(cx + a0)}A{n(r)} {n(r)} 0 0 1 {n(cx + a1)} {n(y1)}'
         f'H{n(cx - a1)}A{n(r)} {n(r)} 0 0 1 {n(cx - a0)} {n(y0)}Z')
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def disc(cx, cy, r, fill, extra=''):
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}"{extra}/>'


def ring(cx, cy, r, stroke, w, extra=''):
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="none" stroke="{stroke}" stroke-width="{n(w)}"{extra}/>'


def rect(x, y, w, h, fill, rx=0, extra=''):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(rx)}"' if rx else '') + f' fill="{fill}"{extra}/>'


def poly(points, fill, extra=''):
    return f'<polygon points="{pts(points)}" fill="{fill}"{extra}/>'


def path(d, fill='none', stroke=None, w=None, extra=''):
    s = f'<path d="{d}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{n(w)}"'
    return s + extra + '/>'


def line(x1, y1, x2, y2, stroke, w, cap='butt'):
    return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{n(w)}" stroke-linecap="{cap}"/>'


def half_disc(cx, cy, r, fill, extra=''):
    """A disc cut at its centre line: the sun half risen."""
    return path(f'M{n(cx - r)} {n(cy)}A{n(r)} {n(r)} 0 0 1 {n(cx + r)} {n(cy)}Z', fill, extra=extra)


def arc_path(cx, cy, r, a0, a1):
    """An arc from angle a0 to a1 (degrees, 0 = right, counter-clockwise as on a clock face seen normally)."""
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 0 if a1 > a0 else 1
    return f'M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 {large} {sweep} {n(x1)} {n(y1)}'


def stripes(cx, cy, r, top, bottom, bands, gap0, grow=1.6, shrink=0.82, fill=C['gold']):
    """The part of a disc between top and bottom, cut into bands by gaps that widen downwards."""
    gaps = [gap0 * grow ** i for i in range(bands - 1)]
    weights = [shrink ** i for i in range(bands)]
    unit = (bottom - top - sum(gaps)) / sum(weights)
    out, y = [], top
    for i in range(bands):
        h = unit * weights[i]
        out.append(band(cx, cy, r, y, y + h, fill))
        y += h + (gaps[i] if i < bands - 1 else 0)
    return ''.join(out)


def deco(cx, cy, r, horizon, bands, gap0, grow=1.6, shrink=0.82, fill=C['gold']):
    """The Deco sun: the part of a disc above the horizon, cut by gaps that widen towards it."""
    return stripes(cx, cy, r, cy - r, horizon, bands, gap0, grow, shrink, fill)


def rays(cx, cy, r0, r1, count, a0, a1, stroke, w, cap='butt', alt=None):
    out = []
    for i in range(count):
        a = math.radians(a0 + (a1 - a0) * i / (count - 1)) if count > 1 else math.radians(a0)
        rr = r1 if not alt or i % 2 == 0 else alt
        out.append(line(cx + r0 * math.cos(a), cy - r0 * math.sin(a), cx + rr * math.cos(a), cy - rr * math.sin(a), stroke, w, cap))
    return ''.join(out)


def svg(view, body, title, defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{title}">'
            f'<title>{title}</title>' + (f'<defs>{defs}</defs>' if defs else '') + body + '</svg>\n')


V = '0 0 120 120'   # square marks
W = '0 0 120 80'    # sunrise marks, wider than tall


# ---------------------------------------------------------------- the ten styles
LOGOS = []


def logo(style, name, note, view, body, defs='', ground=None):
    LOGOS.append(dict(style=style, name=name, note=note, view=view, body=body, defs=defs, ground=ground))


STYLES = [
    ('deco', 'Deco sun', 'The current mark and its family: a sun more than half risen, cut by gaps that widen as it nears the horizon.'),
    ('solid', 'Solid horizon', 'Flat geometry with no cuts: a disc and a bar, eclipses, reflections and split suns.'),
    ('radiant', 'Radiant', 'The sun with rays, bursts and glows: warmer and more optimistic, closer to a classic sunrise.'),
    ('ring', f'Ring of {N}', f'The {N} countries as dots, in rings, arcs, a spiral and a rising half, in the four regional colours.'),
    ('monogram', 'Monogram', 'N and P built from geometry, for places where a short form works better than a picture.'),
    ('wordmark', 'Wordmark', 'NP4SE in a constructed alphabet drawn for the lab, in several weights and arrangements.'),
    ('emblem', 'Emblem', 'The mark held in a shape: seal, shield, arch, hexagon, app icon and stamp.'),
    ('mosaic', 'Mosaic', 'The sun made of pixels, dots and bars: data, grids and measurement.'),
    ('contour', 'Contour', 'Lines instead of fills: concentric arcs, contour lines, waves and a spiral.'),
    ('transition', 'Transition', 'Forms that move from one state to another: a drop, a leaf, a flame and a cycle.'),
]

# 1. Deco sun ---------------------------------------------------------------
s = 'deco'
logo(s, 'Original', 'The current mark: five bands, the gaps widening towards a teal horizon.', '-36 -28 72 39.4',
     deco(0, 0, 24, 4.6, 5, 1.0, 1.55, 0.86) + rect(-36, 8, 72, 3.4, C['teal_d']))
logo(s, 'Three bands', 'Fewer, heavier bands that stay clear at small sizes.', W,
     deco(60, 50, 34, 52, 3, 3.2, 1.6, 0.8) + rect(14, 58, 92, 5, C['teal_d']))
logo(s, 'Seven bands', 'Fine stripes, for large uses and print.', W,
     deco(60, 50, 34, 52, 7, 0.9, 1.35, 0.86) + rect(14, 57, 92, 3, C['teal_d']))
logo(s, 'Low sun', 'Only a third of the sun above the horizon: the very start of the day.', W,
     deco(60, 64, 40, 54, 4, 1.6, 1.5, 0.8) + rect(10, 58, 100, 4, C['teal_d']))
logo(s, 'Risen', 'A whole sun clear of the horizon, its lower half striped.', V,
     band(60, 50, 32, 18, 50, C['gold']) + stripes(60, 50, 32, 52.5, 80, 4, 2, 1.5, 0.8) + rect(16, 84, 88, 5, C['teal_d']))
logo(s, 'Even rhythm', 'Equal bands and equal gaps: calmer and more architectural.', W,
     deco(60, 50, 34, 52, 6, 2.2, 1.0, 1.0) + rect(14, 58, 92, 4, C['teal_d']))
logo(s, 'Navy', 'One colour, for stamps, embossing and documents printed in black.', W,
     deco(60, 50, 34, 52, 5, 1.4, 1.5, 0.85, C['navy']) + rect(14, 58, 92, 4, C['navy']))
logo(s, 'Reversed', 'Light gold and light teal on navy, for dark grounds and photographs.', W,
     rect(0, 0, 120, 80, C['navy'], 10) + deco(60, 50, 30, 50, 5, 1.3, 1.5, 0.85, C['gold_l']) + rect(18, 56, 84, 3.6, C['teal_l']), ground='own')
logo(s, 'Journal', 'In forest green with a slimmer horizon, engraved rather than printed.', W,
     deco(60, 50, 34, 52, 6, 1.0, 1.45, 0.86, C['green']) + rect(8, 57.5, 104, 1.4, C['green']) + rect(8, 60.4, 104, 0.7, C['green']))
logo(s, 'Long horizon', 'A horizon that tapers to points at each end, wider than the sun.', W,
     deco(60, 50, 30, 52, 5, 1.2, 1.5, 0.85) + poly([(2, 59), (60, 56.5), (118, 59), (60, 61.5)], C['teal_d']))

# 2. Solid horizon ------------------------------------------------------------
s = 'solid'
logo(s, 'Half disc', 'The simplest form: half a sun on a bar.', W, half_disc(60, 54, 34, C['gold']) + rect(14, 58, 92, 6, C['teal_d']))
logo(s, 'Signal', 'A red disc over a heavy black bar, squared up.', V,
     disc(60, 48, 30, C['red']) + rect(14, 86, 92, 14, C['black']))
logo(s, 'Eclipse', 'A navy disc in front of the sun, leaving a gold rim: what comes next is not yet clear.', W,
     half_disc(60, 54, 34, C['gold']) + half_disc(64, 54, 29, C['navy']) + rect(14, 58, 92, 5, C['navy']))
logo(s, 'Reflection', 'The sun on water: its reflection breaks into bars below the horizon.', V,
     half_disc(60, 58, 32, C['gold']) + rect(14, 61, 92, 4, C['teal_d'])
     + ''.join(rect(60 - w / 2, 69 + i * 8, w, 4, C['gold'], 2) for i, w in enumerate([52, 38, 24, 12])))
logo(s, 'Ring', 'An open circle cut by the horizon.', W,
     path(arc_path(60, 54, 30, 180, 0), stroke=C['gold'], w=8) + rect(14, 58, 92, 6, C['teal_d']))
logo(s, 'Corner', 'A quarter sun rising from the corner of a navy square.', V,
     rect(10, 10, 100, 100, C['navy'], 6) + path('M22 98V38A60 60 0 0 1 82 98Z', C['gold']) + rect(10, 92, 100, 6, C['teal_l']))
logo(s, 'Split', 'Half navy, half gold: the two energies the group works between.', V,
     path('M60 22A38 38 0 0 0 60 98Z', C['navy']) + path('M60 22A38 38 0 0 1 60 98Z', C['gold']))
logo(s, 'Double horizon', 'A low sun behind two horizons, teal and laterite.', W,
     band(60, 58, 36, 0, 50, C['gold']) + rect(10, 52, 100, 5, C['teal_d']) + rect(24, 61, 72, 5, C['laterite']))
logo(s, 'Four regions', 'The horizon in the four regional colours.', W,
     half_disc(60, 54, 32, C['gold']) + ''.join(rect(14 + i * 23, 58, 23, 6, c) for i, c in enumerate([C['teal'], C['gold'], C['laterite'], C['atlantic']])))
logo(s, 'Inset', 'A sun inside a sun, in one colour.', W,
     half_disc(60, 54, 34, C['navy']) + half_disc(60, 54, 20, C['white']) + half_disc(60, 54, 12, C['navy']) + rect(14, 58, 92, 5, C['navy']))

# 3. Radiant -------------------------------------------------------------------
s = 'radiant'
tri_rays = ''.join(poly([(60 + 40 * math.cos(math.radians(a - 4)), 54 - 40 * math.sin(math.radians(a - 4))),
                         (60 + 54 * math.cos(math.radians(a)), 54 - 54 * math.sin(math.radians(a))),
                         (60 + 40 * math.cos(math.radians(a + 4)), 54 - 40 * math.sin(math.radians(a + 4)))], C['gold'])
                   for a in range(10, 171, 20))
logo(s, 'Nine rays', 'Half a sun with nine pointed rays.', '0 -6 120 80', half_disc(60, 54, 30, C['gold']) + tri_rays + rect(4, 58, 112, 5, C['teal_d']))
logo(s, 'Fine rays', 'Fifteen hairline rays.', W, half_disc(60, 56, 22, C['gold']) + rays(60, 56, 28, 46, 15, 0, 180, C['gold'], 1.6) + rect(8, 60, 104, 3, C['teal_d']))
logo(s, 'Long and short', 'Rays of two lengths with round ends.', W,
     half_disc(60, 56, 22, C['gold']) + rays(60, 56, 29, 48, 11, 0, 180, C['gold'], 4, 'round', alt=39) + rect(8, 60, 104, 4, C['teal_d']))
dot_rays = ''.join(disc(60 + rr * math.cos(math.radians(a)), 56 - rr * math.sin(math.radians(a)), 2.4 - k * 0.4, C['gold'])
                   for a in range(0, 181, 20) for k, rr in enumerate([30, 37, 44]))
logo(s, 'Dotted rays', 'Rays made of dots that fade outwards.', W, half_disc(60, 56, 22, C['gold']) + dot_rays + rect(8, 60, 104, 4, C['teal_d']))
logo(s, 'Full sun', 'A whole sun with sixteen rays, no horizon.', V,
     disc(60, 60, 24, C['gold']) + rays(60, 60, 31, 46, 17, 0, 360, C['gold'], 5, 'round'))
caps = ''.join(f'<rect x="-3.5" y="-52" width="7" height="16" rx="3.5" fill="{C["black"]}" transform="translate(60 58) rotate({a})"/>'
               for a in range(-80, 81, 20))
logo(s, 'Capsules', 'A coral sun with thick black outlines and capsule rays.', '0 -4 120 80',
     half_disc(60, 58, 28, C['coral'], f' stroke="{C["black"]}" stroke-width="3.5" stroke-linejoin="round"') + caps + rect(6, 58, 108, 7, C['black'], 3.5))
logo(s, 'Rays only', 'No disc: the light fans out from a point on the horizon.', W,
     rays(60, 58, 8, 50, 13, 0, 180, C['gold'], 3) + rect(8, 58, 104, 5, C['teal_d']))
burst = []
for i in range(25):
    a = math.radians(180 * i / 24)
    rr = 44 if i % 2 == 0 else 30
    burst.append((60 + rr * math.cos(a), 58 - rr * math.sin(a)))
logo(s, 'Burst', 'A sunburst star, cut by the horizon.', W, poly(burst, C['gold']) + half_disc(60, 58, 20, C['laterite']) + rect(8, 58, 104, 5, C['teal_d']))
logo(s, 'Glow', 'Rings of fading light around the sun.', W,
     ''.join(half_disc(60, 56, r_, C['gold'], f' opacity="{o}"') for r_, o in [(50, .18), (41, .35), (32, .6)]) + half_disc(60, 56, 23, C['gold']) + rect(6, 56, 108, 4, C['teal_d']))
logo(s, 'Badge burst', 'Gold rays inside a navy disc.', V,
     disc(60, 60, 50, C['navy']) + rays(60, 66, 20, 40, 9, 15, 165, C['gold'], 3.5, 'round') + half_disc(60, 66, 15, C['gold']) + rect(18, 68, 84, 3.5, C['teal_l']))

# 4. Ring of countries ----------------------------------------------------------------
s = 'ring'


def ring22(cx, cy, r, size, colours, sizes=None, start=90, sweep=360, count=None):
    out = []
    count = count or N
    for i in range(count):
        a = math.radians(start - sweep * i / (count if sweep == 360 else count - 1))
        out.append(disc(cx + r * math.cos(a), cy - r * math.sin(a), sizes[i] if sizes else size, colours[i % len(colours)]))
    return ''.join(out)


logo(s, 'Ring', f'The secondary logo: one dot for each of the {N} countries, in the four regional colours.', V, ring22(60, 60, 40, 5.3, REGION))
logo(s, 'Rising half', f'The {N} dots as half a ring, rising over the horizon.', W,
     ring22(60, 60, 44, 3.6, REGION, start=180, sweep=180) + rect(8, 64, 104, 4, C['teal_d']))
logo(s, 'Growing', 'Dots that grow around the ring: a network gaining weight.', V, ring22(60, 60, 40, 0, REGION, sizes=[2 + i * 0.23 * 21 / (N - 1) for i in range(N)]))
spiral = ''.join(disc(60 + (8 + i * 1.95) * math.cos(math.radians(90 - i * 33)), 60 - (8 + i * 1.95) * math.sin(math.radians(90 - i * 33)),
                      2 + i * 0.12, REGION[i]) for i in range(N))
logo(s, 'Spiral', f'The {N} dots on a spiral, outward from a centre.', V, spiral)
dashes = ''.join(line(60 + 30 * math.cos(math.radians(90 - i * 360 / N)), 60 - 30 * math.sin(math.radians(90 - i * 360 / N)),
                      60 + 46 * math.cos(math.radians(90 - i * 360 / N)), 60 - 46 * math.sin(math.radians(90 - i * 360 / N)), REGION[i], 5, 'round')
                 for i in range(N))
logo(s, 'Dashes', f'{N_WORD} radial dashes, like a dial.', V, dashes)
atlas_cols = [C['electric']] * 8 + [C['cyan']] * 8 + [C['indigo']] * (N - 16)
logo(s, 'Atlas', f'A rising half ring of {N} dots over an indigo sun, in electric blue and cyan.', W,
     ring22(60, 62, 46, 3.4, atlas_cols, start=180, sweep=180) + half_disc(60, 62, 24, C['indigo']) + rect(6, 62, 108, 4, C['electric']))
arcs = ''.join(path(arc_path(60, 60, 40, 90 - q * 90 - 8, 90 - (q + 1) * 90 + 8), stroke=c, w=9, extra=' stroke-linecap="round"')
               for q, c in enumerate([C['teal'], C['gold'], C['laterite'], C['atlantic']]))
logo(s, 'Arcs', 'Four arcs, one for each region, joined into a ring.', V, arcs)
logo(s, 'Ring and sun', 'A navy ring of dots around a gold sun.', V, ring22(60, 60, 42, 3.8, [C['navy']]) + disc(60, 60, 22, C['gold']))
logo(s, 'Horizon of dots', f'The horizon drawn as {N} dots, the sun rising behind it.', W,
     half_disc(60, 56, 30, C['gold']) + ''.join(disc(7 + i * 106.05 / (N - 1), 61, 2.1, REGION[i]) for i in range(N)))
logo(s, 'Navy ring', 'The ring in one colour, dots alternating in size.', V,
     ring22(60, 60, 40, 0, [C['navy']], sizes=[5.4 if i % 2 == 0 else 3.2 for i in range(N)]))

# 5. Monogram ------------------------------------------------------------------
s = 'monogram'


def letter_n(x, y, w, h, t, fill):
    return rect(x, y, t, h, fill) + rect(x + w - t, y, t, h, fill) + poly([(x, y), (x + t * 1.25, y), (x + w, y + h), (x + w - t * 1.25, y + h)], fill)


def letter_p(x, y, w, h, t, fill, bowl=None):
    bh = h * 0.58
    r = bh / 2
    outer = f'M{n(x)} {n(y)}H{n(x + w - r)}A{n(r)} {n(r)} 0 0 1 {n(x + w - r)} {n(y + bh)}H{n(x)}Z'
    ri = r - t
    inner = f'M{n(x + t)} {n(y + t)}H{n(x + w - r)}A{n(ri)} {n(ri)} 0 0 1 {n(x + w - r)} {n(y + bh - t)}H{n(x + t)}Z'
    stem = rect(x, y, t, h, fill)
    if bowl:
        return stem + path(outer, bowl)
    return stem + path(outer + inner, fill, extra=' fill-rule="evenodd"')


logo(s, 'NP', 'A geometric N and P side by side.', V, letter_n(14, 30, 42, 60, 11, C['navy']) + letter_p(64, 30, 42, 60, 11, C['navy']))
logo(s, 'Ligature', 'N and P sharing a stem.', V, letter_n(16, 30, 44, 60, 11, C['navy']) + letter_p(49, 30, 50, 60, 11, C['navy']))
logo(s, 'Sun bowl', 'The bowl of the P as a gold half sun.', V,
     letter_n(14, 30, 42, 60, 11, C['navy']) + rect(64, 30, 11, 60, C['navy']) + path('M64 30H86A17.4 17.4 0 0 1 86 64.8H64Z', C['gold']))
cuts = ''.join(rect(0, y, 120, 3, 'black') for y in (46, 62, 78))
logo(s, 'Stencil', 'Cut through with three gaps, like a stencil.', V,
     f'<g mask="url(#m)">' + letter_n(14, 30, 42, 60, 11, C['teal_d']) + letter_p(64, 30, 42, 60, 11, C['teal_d']) + '</g>',
     defs='<mask id="m">' + rect(0, 0, 120, 120, 'white') + cuts + '</mask>')
logo(s, 'Rounded', 'Drawn with a round-ended pen.', V,
     path('M20 88V32L52 88V32', stroke=C['teal'], w=10, extra=' stroke-linecap="round" stroke-linejoin="round"')
     + path('M70 88V32H86A14 14 0 0 1 86 60H70', stroke=C['teal'], w=10, extra=' stroke-linecap="round" stroke-linejoin="round"'))
logo(s, 'In a circle', 'White letters on a navy disc.', V,
     disc(60, 60, 52, C['navy']) + letter_n(24, 38, 33, 44, 8.5, C['white']) + letter_p(63, 38, 33, 44, 8.5, C['white']) + rect(24, 86, 72, 3, C['gold']))
logo(s, 'In a square', 'White letters on a teal square.', V,
     rect(8, 8, 104, 104, C['teal_d'], 4) + letter_n(22, 34, 36, 50, 9.5, C['white']) + letter_p(64, 34, 36, 50, 9.5, C['white']))
logo(s, 'Outline', 'The letters as outlines only.', V,
     path('M14 90V30H25L45 70V30H56V90H45L25 50V90Z', stroke=C['navy'], w=2.4, extra=' stroke-linejoin="round"')
     + path('M64 90V30H88.6A17.4 17.4 0 0 1 88.6 64.8H75V90Z M75 41V53.8H86.6A6.4 6.4 0 0 0 86.6 41Z', stroke=C['navy'], w=2.4, extra=' stroke-linejoin="round"'))
stripe_cuts = ''.join(rect(0, y, 120, g, 'black') for y, g in [(48, 1.4), (61, 2.2), (72, 3.2), (81, 4.4)])
logo(s, 'Striped', 'The letters cut like the Deco sun, gaps widening downwards.', V,
     '<g mask="url(#m)">' + letter_n(14, 30, 42, 60, 12, C['gold']) + letter_p(64, 30, 42, 60, 12, C['gold']) + '</g>' + rect(10, 94, 100, 4, C['teal_d']),
     defs='<mask id="m">' + rect(0, 0, 120, 120, 'white') + stripe_cuts + '</mask>')
logo(s, 'Swiss pair', 'Heavy black letters and a red square.', V,
     letter_n(12, 30, 40, 60, 14, C['black']) + letter_p(58, 30, 40, 60, 14, C['black']) + rect(100, 76, 14, 14, C['red']))

# 6. Wordmark ------------------------------------------------------------------
s = 'wordmark'
GW = {'N': 26, 'P': 24, '4': 26, 'S': 24, 'E': 21}


def glyph(ch, x, y, h=40):
    w = GW[ch] * h / 40
    k = h / 40
    if ch == 'N':
        return f'M{n(x)} {n(y + h)}V{n(y)}L{n(x + w)} {n(y + h)}V{n(y)}'
    if ch == 'P':
        r = 11 * k
        return f'M{n(x)} {n(y + h)}V{n(y)}H{n(x + w - r)}A{n(r)} {n(r)} 0 0 1 {n(x + w - r)} {n(y + 2 * r)}H{n(x)}'
    if ch == '4':
        return f'M{n(x + w * .72)} {n(y + h)}V{n(y)}L{n(x)} {n(y + h * .7)}H{n(x + w)}'
    if ch == 'S':
        return (f'M{n(x + w)} {n(y + 6 * k)}C{n(x + w - 3 * k)} {n(y + 1 * k)} {n(x + w * .7)} {n(y)} {n(x + w / 2)} {n(y)}'
                f'C{n(x + 3 * k)} {n(y)} {n(x)} {n(y + 5 * k)} {n(x)} {n(y + 10 * k)}C{n(x)} {n(y + 17 * k)} {n(x + 7 * k)} {n(y + 18.5 * k)} {n(x + w / 2)} {n(y + 20 * k)}'
                f'C{n(x + w - 6 * k)} {n(y + 21.5 * k)} {n(x + w)} {n(y + 23 * k)} {n(x + w)} {n(y + 30 * k)}C{n(x + w)} {n(y + 36 * k)} {n(x + w - 4 * k)} {n(y + h)} {n(x + w / 2)} {n(y + h)}'
                f'C{n(x + w * .28)} {n(y + h)} {n(x + 2 * k)} {n(y + 38 * k)} {n(x)} {n(y + 34 * k)}')
    if ch == 'E':
        return f'M{n(x + w)} {n(y)}H{n(x)}V{n(y + h)}H{n(x + w)}M{n(x)} {n(y + h / 2)}H{n(x + w - 3 * k)}'


def word(text, x, y, h, track, colour, sw, cap='butt', join='miter', colours=None):
    out, cx = [], x
    for i, ch in enumerate(text):
        col = colours[i] if colours else colour
        out.append(path(glyph(ch, cx, y, h), stroke=col, w=sw, extra=f' stroke-linecap="{cap}" stroke-linejoin="{join}"'))
        cx += GW[ch] * h / 40 + track
    return ''.join(out), cx - track


def width(text, h, track):
    return sum(GW[c] * h / 40 for c in text) + track * (len(text) - 1)


def centred(text, view_w, y, h, track, colour, sw, **kw):
    x = (view_w - width(text, h, track)) / 2
    return word(text, x, y, h, track, colour, sw, **kw)[0]


WV = '0 0 200 80'
logo(s, 'Regular', 'NP4SE in the constructed alphabet, a half sun over the 4.', WV,
     centred('NP4SE', 200, 24, 40, 10, C['navy'], 5.5) + half_disc(109.5, 17, 7, C['gold']))
logo(s, 'Bold', 'Heavy strokes for signs and small sizes.', WV, centred('NP4SE', 200, 22, 40, 12, C['navy'], 9.5))
logo(s, 'Light', 'Hairline strokes for large, quiet uses.', WV, centred('NP4SE', 200, 22, 40, 11, C['navy'], 2.2))
logo(s, 'Rounded', 'Round ends and joins, friendlier.', WV, centred('NP4SE', 200, 22, 40, 11, C['teal_d'], 6.5, cap='round', join='round'))
logo(s, 'Spaced', 'Wide letter spacing, a gold dot as a sun above.', WV,
     centred('NP4SE', 200, 30, 30, 18, C['navy'], 3.6) + disc(100, 16, 5, C['gold']))
st1 = centred('NP4', 120, 14, 40, 9, C['navy'], 6)
st2 = centred('SE', 120, 66, 40, 9, C['navy'], 6)
logo(s, 'Stacked', 'NP4 over SE, for square spaces.', '0 0 120 120', st1 + st2 + rect(14, 59, 92, 3, C['gold']))
pw = width('N', 40, 10)
x0 = (200 - width('NP4SE', 40, 10)) / 2
logo(s, 'Sun counter', 'The bowl of the P filled with a gold half sun.', WV,
     path(f'M{n(x0 + pw + 10)} 22H{n(x0 + pw + 10 + 13)}A11 11 0 0 1 {n(x0 + pw + 10 + 13)} 44H{n(x0 + pw + 10)}Z', C['gold'])
     + centred('NP4SE', 200, 22, 40, 10, C['navy'], 5.5))
logo(s, 'Horizon', 'The word on a teal horizon, the sun rising behind it.', WV,
     half_disc(100, 62, 40, C['gold'], ' opacity=".35"') + centred('NP4SE', 200, 18, 40, 10, C['navy'], 5.5) + rect(16, 64, 168, 4, C['teal_d']))
logo(s, 'Reversed', 'White letters on navy, the sun in gold.', WV,
     rect(0, 0, 200, 80, C['navy'], 10) + centred('NP4SE', 200, 22, 36, 10, C['white'], 5) + half_disc(100, 70, 9, C['gold_l']), ground='own')
logo(s, 'Regions', 'Each letter in a regional colour, the E in navy.', WV,
     centred('NP4SE', 200, 22, 40, 10, None, 7, colours=[C['teal'], C['gold'], C['laterite'], C['atlantic'], C['navy']]))

# 7. Emblem ---------------------------------------------------------------------
s = 'emblem'
logo(s, 'Seal', 'The Deco sun inside a navy seal.', V,
     disc(60, 60, 52, C['navy']) + deco(60, 66, 30, 66, 5, 1.2, 1.5, 0.85, C['gold_l']) + rect(22, 70, 76, 3.2, C['teal_l']) + ring(60, 60, 46, C['gold_l'], 1))
logo(s, 'Shield', 'A teal shield with the sun rising inside it.', V,
     path('M60 8L102 20V58C102 84 84 102 60 112C36 102 18 84 18 58V20Z', C['teal_d']) + half_disc(60, 66, 26, C['gold_l']) + rect(28, 69, 64, 4, C['white']))
hexp = [(60 + 50 * math.cos(math.radians(90 + i * 60)), 60 - 50 * math.sin(math.radians(90 + i * 60))) for i in range(6)]
logo(s, 'Hexagon', 'A navy outline hexagon around the sun and horizon.', V,
     poly(hexp, 'none', f' stroke="{C["navy"]}" stroke-width="5" stroke-linejoin="round"') + half_disc(60, 66, 24, C['gold']) + rect(24, 69, 72, 4, C['teal_d']))
logo(s, 'App icon', 'A rounded square for phones and profiles: the sun in navy on gold.', V,
     rect(6, 6, 108, 108, C['gold'], 26) + deco(60, 70, 32, 70, 4, 2, 1.5, 0.82, C['navy']) + rect(20, 75, 80, 5, C['navy']), ground='own')
ticks = ''.join(line(60 + 46 * math.cos(math.radians(90 - i * 360 / N)), 60 - 46 * math.sin(math.radians(90 - i * 360 / N)),
                     60 + 52 * math.cos(math.radians(90 - i * 360 / N)), 60 - 52 * math.sin(math.radians(90 - i * 360 / N)), C['navy'], 2.5) for i in range(N))
logo(s, 'Dial', 'Twenty-two ticks around the sun, like a dial.', V, ticks + half_disc(60, 66, 28, C['gold']) + rect(26, 69, 68, 4, C['teal_d']))
logo(s, 'Day and sea', 'A circle split by the horizon: gold above, teal below.', V,
     path('M10 58A50 50 0 0 1 110 58Z', C['gold']) + path('M10 64H110A50 50 0 0 1 10 64Z', C['teal_d']) + disc(60, 61, 1, 'none'))
logo(s, 'Arch', 'An arched window with the sun at its foot.', V,
     path('M22 108V52A38 38 0 0 1 98 52V108Z', C['navy']) + half_disc(60, 96, 26, C['gold_l']) + rect(22, 96, 76, 4, C['teal_l']))
logo(s, 'Diamond', 'The sun held in a turned square.', V,
     poly([(60, 6), (114, 60), (60, 114), (6, 60)], C['teal_d']) + half_disc(60, 66, 26, C['gold_l']) + rect(28, 69, 64, 3.5, C['white']))
octp = [(60 + 52 * math.cos(math.radians(22.5 + i * 45)), 60 - 52 * math.sin(math.radians(22.5 + i * 45))) for i in range(8)]
logo(s, 'Octagon', 'A navy octagon cut by the Deco gaps.', V,
     '<g mask="url(#m)">' + poly(octp, C['navy']) + '</g>' + half_disc(60, 64, 22, C['gold']),
     defs='<mask id="m">' + rect(0, 0, 120, 120, 'white') + ''.join(rect(0, y, 120, g, 'black') for y, g in [(66, 2), (78, 3), (90, 4.5)]) + '</mask>')
scal = []
for i in range(73):
    a = math.radians(i * 5)
    rr = 52 if i % 2 == 0 else 48.5
    scal.append((60 + rr * math.cos(a), 60 + rr * math.sin(a)))
logo(s, 'Stamp', 'A laterite stamp with a scalloped edge.', V,
     poly(scal, C['laterite']) + half_disc(60, 66, 24, C['white']) + rect(28, 69, 64, 3.5, C['white']) + ring(60, 60, 42, C['white'], 1.2))

# 8. Mosaic ----------------------------------------------------------------------
s = 'mosaic'


def pixel_sun(cx, cy, r, cell, fill, horizon=None, gap=0.8, shape='square', cut=0):
    out = []
    cols = int(2 * r / cell) + 2
    for i in range(-cols, cols + 1):
        for j in range(-cols, 1):
            x, y = cx + i * cell, cy + j * cell
            if (x + cell / 2 - cx) ** 2 + (y + cell / 2 - cy) ** 2 <= r * r and y + cell <= cy - cut:
                if shape == 'square':
                    out.append(rect(x + gap / 2, y + gap / 2, cell - gap, cell - gap, fill))
                else:
                    out.append(disc(x + cell / 2, y + cell / 2, (cell - gap) / 2, fill))
    if horizon:
        for i in range(-cols - 2, cols + 2):
            out.append(rect(cx + i * cell + gap / 2, cy + gap / 2, cell - gap, cell - gap, horizon))
    return ''.join(out)


logo(s, 'Pixels', 'The sun drawn in coarse pixels over a pixel horizon.', W, pixel_sun(60, 56, 36, 8, C['gold'], C['teal_d'], 1.2))
logo(s, 'Fine pixels', 'Smaller pixels, closer to the round sun.', W, pixel_sun(60, 56, 36, 4, C['gold'], C['teal_d'], 0.6))
logo(s, 'Console', 'An amber pixel sun over a phosphor teal horizon, drawn for dark screens.', W,
     pixel_sun(60, 56, 34, 6, C['amber'], C['phos'], 1.4), ground='dark')
logo(s, 'Dot grid', 'The sun as a grid of dots.', W, pixel_sun(60, 56, 36, 6, C['gold'], C['teal_d'], 1.6, shape='dot'))
half = []
for i in range(-9, 10):
    for j in range(-9, 1):
        x, y = 60 + i * 5.2, 58 + j * 5.2
        d = math.hypot(x - 60, y - 58)
        if d <= 46:
            half.append(disc(x, y, max(0.4, 2.6 * (1 - d / 52) + 0.3), C['gold'] if d < 30 else C['laterite']))
logo(s, 'Halftone', 'Dots that shrink away from the centre, like a printed photograph.', W, ''.join(half) + rect(8, 61, 104, 4, C['teal_d']))
bars = ''.join(rect(14 + i * 7.6, 58 - math.sqrt(max(0, 46 ** 2 - (14 + i * 7.6 + 3 - 60) ** 2)), 5.6,
                    math.sqrt(max(0, 46 ** 2 - (14 + i * 7.6 + 3 - 60) ** 2)), REGION[(i * 2) % N]) for i in range(13))
logo(s, 'Bar chart', 'Thirteen bars whose tops trace the rising sun: a chart and a sunrise at once.', W, bars + rect(10, 59, 100, 4, C['navy']))
dith = []
for i in range(-9, 9):
    for j in range(-9, 0):
        x, y = 60 + i * 4, 56 + j * 4
        if (x + 2 - 60) ** 2 + (y + 2 - 56) ** 2 <= 36 ** 2:
            depth = -j
            if depth > 3 or (i + j) % (2 if depth > 1 else 3) == 0:
                dith.append(rect(x, y, 4, 4, C['gold']))
logo(s, 'Dither', 'The sun dissolves into a dither pattern near the horizon.', W, ''.join(dith) + rect(10, 57, 100, 4, C['teal_d']))
tris = []
for i in range(-6, 6):
    for j in range(-5, 0):
        x, y = 60 + i * 6, 58 + j * 6
        if (x + 3 - 60) ** 2 + (y + 3 - 58) ** 2 <= 34 ** 2:
            tris.append(poly([(x, y + 6), (x + 6, y + 6), (x + 6, y)] if (i + j) % 2 else [(x, y), (x, y + 6), (x + 6, y + 6)], C['gold'] if (i * j) % 3 else C['laterite']))
logo(s, 'Triangles', 'Half squares in gold and laterite.', W, ''.join(tris) + rect(10, 59, 100, 4, C['teal_d']))
quad = []
for i in range(4):
    for j in range(4):
        quad.append(rect(28 + i * 16, 28 + j * 16, 14, 14, [C['teal'], C['gold'], C['laterite'], C['atlantic']][(i // 2) + 2 * (j // 2)], 2 if (i + j) % 3 else 7))
logo(s, 'Quadrants', 'Four blocks of tiles, one for each region.', V, ''.join(quad))
sq = ''.join(rect(60 - k * 6, 60 - k * 6, k * 12, k * 12, 'none', 0, f' stroke="{[C["gold"], C["laterite"], C["navy"]][k % 3]}" stroke-width="3"') for k in range(1, 8))
logo(s, 'Squares', 'Concentric squares, a sun drawn by a machine.', V, sq)

# 9. Contour ---------------------------------------------------------------------
s = 'contour'
logo(s, 'Arcs', 'Five concentric half circles over the horizon.', W,
     ''.join(path(arc_path(60, 58, r_, 180, 0), stroke=C['gold'], w=3.2) for r_ in (12, 20, 28, 36, 44)) + rect(8, 58, 104, 3.5, C['teal_d']))
topo = []
for k, r_ in enumerate([12, 19, 26, 33, 40, 47]):
    ptsl = []
    for i in range(0, 181, 6):
        a = math.radians(i)
        rr = r_ + 1.6 * math.sin(3 * a + k) + 1.1 * math.sin(5 * a + 2 * k)
        ptsl.append((60 + rr * math.cos(a), 58 - rr * math.sin(a)))
    topo.append(f'<polyline points="{pts(ptsl)}" fill="none" stroke="{C["teal_d"] if k % 2 else C["gold"]}" stroke-width="2" stroke-linejoin="round"/>')
logo(s, 'Topographic', 'Contour lines, as on a map of the land.', W, ''.join(topo) + rect(8, 58, 104, 2.5, C['navy']))
waves = ''.join(path(f'M10 {64 + k * 6}' + ''.join(f'q6.25 {-3 + k * 0.4} 12.5 0t12.5 0' for _ in range(4)), stroke=C['teal_d'], w=2.2) for k in range(3))
logo(s, 'Waves', 'The sun over three waves: the sea, and offshore energy.', W, half_disc(60, 58, 28, C['gold']) + waves)
logo(s, 'One line', 'Horizon, sun and horizon again in a single stroke.', W,
     path('M6 58H30A30 30 0 0 1 90 58H114', stroke=C['navy'], w=3.2, extra=' stroke-linejoin="round"') + half_disc(60, 58, 18, C['gold']))
logo(s, 'Isolines', 'Full circles in shifting weights, like the sun seen through heat.', V,
     ''.join(ring(60, 60, r_, C['gold'] if i % 2 == 0 else C['laterite'], w_) for i, (r_, w_) in enumerate([(10, 6), (19, 4.5), (27, 3.5), (34, 2.5), (40, 1.8), (45, 1.2), (49, .8)])))
logo(s, 'Open arcs', 'Arcs that open at different places, never closing.', W,
     ''.join(path(arc_path(60, 58, r_, 180 - o, o), stroke=C['gold'], w=4, extra=' stroke-linecap="round"') for r_, o in [(14, 0), (22, 12), (30, 24), (38, 36), (46, 50)])
     + rect(8, 58, 104, 3.5, C['teal_d']))
drop = 'M60 {t}C{l} {m1} {cl} {m2} {cl} {b}A{rr} {rr} 0 0 0 {cr} {b}C{cr} {m2} {r} {m1} 60 {t}Z'


def drop_path(cx, top, bottom, w):
    rr = w / 2
    b = bottom - rr
    return (f'M{n(cx)} {n(top)}C{n(cx - rr * .3)} {n(top + (b - top) * .35)} {n(cx - rr)} {n(top + (b - top) * .6)} {n(cx - rr)} {n(b)}'
            f'A{n(rr)} {n(rr)} 0 0 0 {n(cx + rr)} {n(b)}C{n(cx + rr)} {n(top + (b - top) * .6)} {n(cx + rr * .3)} {n(top + (b - top) * .35)} {n(cx)} {n(top)}Z')


logo(s, 'Drop contours', 'Contour lines inside a drop: oil, and what lies under the ground.', V,
     ''.join(path(drop_path(60, 12 + k * 9, 108 - k * 4, 74 - k * 15), stroke=[C['navy'], C['teal_d'], C['gold'], C['laterite']][k], w=3) for k in range(4)))
logo(s, 'Echo', 'The sun repeated upwards as it rises.', W,
     ''.join(path(arc_path(60, 58 - k * 7, 30, 180, 0), stroke=C['gold'], w=3, extra=f' opacity="{1 - k * .22}"') for k in range(4)) + rect(8, 58, 104, 3.5, C['teal_d']))
logo(s, 'Monoline sun', 'A drawn sun with short rays on a long horizon.', W,
     path(arc_path(60, 58, 22, 180, 0), stroke=C['navy'], w=3) + rays(60, 58, 28, 36, 9, 10, 170, C['navy'], 3, 'round') + line(4, 58, 116, 58, C['navy'], 3, 'round'))
sp = []
for i in range(0, 721, 8):
    a = math.radians(i)
    rr = 2 + i / 720 * 44
    sp.append((60 + rr * math.cos(a), 60 - rr * math.sin(a)))
logo(s, 'Spiral', 'A spiral sun: growth, turning outwards.', V, f'<polyline points="{pts(sp)}" fill="none" stroke="{C["gold"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')

# 10. Transition -----------------------------------------------------------------
s = 'transition'
logo(s, 'Drop and sun', 'A navy drop holding a gold sun: resources turned towards the future.', V,
     path(drop_path(60, 8, 112, 76), C['navy']) + half_disc(60, 84, 22, C['gold_l']) + rect(32, 87, 56, 3.5, C['teal_l']))
leaf = 'M60 10C96 30 100 80 60 110C20 80 24 30 60 10Z'
logo(s, 'Leaf', 'A teal leaf whose vein is the horizon, the sun rising on it.', V,
     path(leaf, C['teal_d']) + half_disc(60, 72, 18, C['gold_l']) + rect(30, 73, 60, 3, C['white']) + line(60, 76, 60, 104, C['white'], 2.5))
logo(s, 'Two halves', 'A drop that is half oil, half leaf.', V,
     path('M60 8C56 40 22 62 22 80A38 38 0 0 0 60 112Z', C['navy']) + path('M60 8C64 40 98 62 98 80A38 38 0 0 1 60 112Z', C['teal']))
logo(s, 'Flame to leaf', 'A flame in laterite that turns into a teal leaf.', V,
     path('M60 8C78 34 92 52 92 76A32 32 0 0 1 28 76C28 60 38 50 44 40C46 54 52 58 56 58C54 40 52 24 60 8Z', 'url(#g)'),
     defs=f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["laterite"]}"/><stop offset=".55" stop-color="{C["gold"]}"/><stop offset="1" stop-color="{C["teal"]}"/></linearGradient>')
logo(s, 'Cycle', 'Two arrows closing a circle: one energy giving way to another.', V,
     path(arc_path(60, 60, 38, 160, 10), stroke=C['gold'], w=9) + poly([(90, 36), (106, 58), (80, 54)], C['gold'])
     + path(arc_path(60, 60, 38, -20, -170), stroke=C['teal_d'], w=9) + poly([(30, 84), (14, 62), (40, 66)], C['teal_d']))
logo(s, 'Interlock', 'Two rings linked, navy and gold: partners in the transition.', V,
     ring(46, 60, 28, C['navy'], 8) + ring(74, 60, 28, C['gold'], 8) + path(arc_path(46, 60, 28, 30, -30), stroke=C['navy'], w=8))
logo(s, 'Gradient sun', 'A sun that runs from navy to gold as it rises.', W,
     half_disc(60, 58, 40, 'url(#g)') + rect(8, 61, 104, 4, C['teal_d']),
     defs=f'<linearGradient id="g" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{C["navy"]}"/><stop offset="1" stop-color="{C["gold"]}"/></linearGradient>')
logo(s, 'Sun and leaf', 'A terracotta sun with an olive leaf rising across it.', V,
     disc(54, 52, 32, C['terra']) + path('M40 104C44 70 70 46 108 40C102 78 78 100 40 104Z', C['olive']) + path('M46 98C62 80 80 62 98 50', stroke=C['sand'], w=2.4, extra=' stroke-linecap="round"'))
leaf_rays = ''.join(f'<path d="M0 -30C5 -38 5 -46 0 -54C-5 -46 -5 -38 0 -30Z" fill="{C["teal"]}" transform="translate(60 64) rotate({a})"/>' for a in range(-80, 81, 20))
logo(s, 'Leaf rays', 'Rays drawn as leaves.', '0 -2 120 80', half_disc(60, 64, 22, C['gold']) + leaf_rays + rect(8, 64, 104, 4, C['teal_d']))
logo(s, 'Spark', 'A lightning bolt cut out of the sun: electricity from the new energy.', V,
     disc(60, 60, 48, C['gold']) + poly([(66, 18), (40, 66), (58, 66), (52, 102), (82, 50), (63, 50)], C['navy']))


# ================================================================ round two: ten more styles
import random

C.update(plum='#5B2148', blush='#F6E7E1', pink='#FF5FA2', inkblue='#1F2A55', forest='#0F3D2E', lime='#C6F432',
         violet='#140B2E', lavender='#C4A1FF', aqua='#5EE7F2', stone='#8A8F98', sky='#9CC9F0')

STYLES2 = [
    ('isometric', 'Isometric', 'The sun and the horizon given depth: cubes, slabs and steps drawn in three dimensions.'),
    ('globe', 'Globe', 'The network on the planet: meridians, orbits, a compass and a pin.'),
    ('faceted', 'Faceted', 'Low-poly and folded-paper forms: the sun cut into flat planes like a crystal or origami.'),
    ('weave', 'Weave', 'Bands passing over and under each other: countries working together, held in one fabric.'),
    ('hand', 'Hand-drawn', 'Drawn by hand: an ink sun, a brush circle, scribbles and hatching, warmer and less official.'),
    ('arch', 'Architectural', 'The institution as a building: columns, arches, steps and a keystone.'),
    ('network', 'Constellation', f'Nodes and links: the {N} countries as a network, a star map or a circuit.'),
    ('gradient', 'Gradient', 'Light rather than shape: glowing orbs, a sunset fade and aurora ribbons.'),
    ('opart', 'Op art', 'Optical patterns: moiré, sunbursts and suns made only from changes in line weight.'),
    ('pictogram', 'Pictogram', 'The energy itself: a derrick and a turbine, a pylon, solar panels, a platform at sea.'),
]

ISO = math.cos(math.radians(30)), 0.5


def iso(x, y, z, ox=60, oy=70, s=1.0):
    return (ox + (x - y) * ISO[0] * s, oy + (x + y) * ISO[1] * s - z * s)


def box(x, y, z, w, d, h, top, left, right, **kw):
    """An isometric box: its top, left and right faces."""
    P = lambda a, b, c: iso(a, b, c, **kw)
    return (poly([P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)], left)
            + poly([P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)], right)
            + poly([P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)], top))


def wobble(cx, cy, r, seed, amp=1.6, k=72, a0=0, a1=360):
    rnd = random.Random(seed)
    phase = [rnd.uniform(0, 6.28) for _ in range(3)]
    out = []
    for i in range(k + 1):
        a = math.radians(a0 + (a1 - a0) * i / k)
        rr = r + amp * (math.sin(3 * a + phase[0]) * .6 + math.sin(7 * a + phase[1]) * .3 + math.sin(13 * a + phase[2]) * .25)
        out.append((cx + rr * math.cos(a), cy - rr * math.sin(a)))
    return out


def wline(x0, y, x1, seed, amp=1.2, k=24):
    rnd = random.Random(seed)
    return [(x0 + (x1 - x0) * i / k, y + rnd.uniform(-amp, amp)) for i in range(k + 1)]


def polyline(points, stroke, w, extra=''):
    return f'<polyline points="{pts(points)}" fill="none" stroke="{stroke}" stroke-width="{n(w)}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'


def mix(a, b, t):
    A = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    B = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join('%02X' % round(A[i] + (B[i] - A[i]) * t) for i in range(3))


# 11. Isometric -------------------------------------------------------------------
s = 'isometric'
logo(s, 'Cube', 'A gold cube, its three faces in three shades of the sun.', V,
     box(-22, -22, 0, 44, 44, 44, C['gold_l'], C['gold'], C['laterite'], oy=78))
logo(s, 'Layers', 'Three slabs stacked: navy, teal and gold, one stage of the transition on another.', V,
     box(-26, -26, 0, 52, 52, 9, mix(C['navy'], '#FFFFFF', .25), C['navy'], '#0A1E2B', oy=84)
     + box(-26, -26, 13, 52, 52, 9, C['teal'], C['teal_d'], '#004A45', oy=84)
     + box(-26, -26, 26, 52, 52, 9, C['gold_l'], C['gold'], '#B98320', oy=84))
steps = ''.join(box(-30 + i * 12, -16, 0, 12, 32, 10 + i * 10, mix(C['gold_l'], '#FFFFFF', .1), C['gold'], C['laterite'], oy=88, ox=56) for i in range(5))
logo(s, 'Steps', 'Five steps rising: progress made one stage at a time.', V, steps)
logo(s, 'Prism', 'A triangular prism catching the light.', V,
     poly([(44, 30), (78, 14), (98, 80), (64, 96)], C['laterite']) + poly([(24, 96), (64, 96), (44, 30)], C['gold']) + poly([(44, 30), (78, 14), (64, 96)], '#E07A55', ' opacity=".0"'))
hexo = [iso(-22, -22, 44, oy=78), iso(22, -22, 44, oy=78), iso(22, -22, 0, oy=78), iso(22, 22, 0, oy=78), iso(-22, 22, 0, oy=78), iso(-22, 22, 44, oy=78)]
logo(s, 'Wireframe', 'The cube as lines only, its inner edges meeting at a point.', V,
     poly(hexo, 'none', f' stroke="{C["navy"]}" stroke-width="3" stroke-linejoin="round"')
     + path(f'M{n(iso(22, 22, 44, oy=78)[0])} {n(iso(22, 22, 44, oy=78)[1])}L{n(iso(-22, 22, 44, oy=78)[0])} {n(iso(-22, 22, 44, oy=78)[1])}M{n(iso(22, 22, 44, oy=78)[0])} {n(iso(22, 22, 44, oy=78)[1])}L{n(iso(22, -22, 44, oy=78)[0])} {n(iso(22, -22, 44, oy=78)[1])}M{n(iso(22, 22, 44, oy=78)[0])} {n(iso(22, 22, 44, oy=78)[1])}L{n(iso(22, 22, 0, oy=78)[0])} {n(iso(22, 22, 0, oy=78)[1])}', stroke=C['gold'], w=3))
four = ''.join(box(x, y, 0, 18, 18, h, mix(c, '#FFFFFF', .3), c, mix(c, '#000000', .25), oy=80) for (x, y, h, c) in
               [(-24, -24, 30, C['teal']), (2, -24, 20, C['gold']), (-24, 2, 24, C['laterite']), (2, 2, 14, C['atlantic'])])
logo(s, 'Four blocks', 'Four towers, one for each region, at different heights.', V, four)
top_c = iso(0, 0, 40, oy=80)
logo(s, 'Sun on a cube', 'A navy cube with the sun lying on its top face.', V,
     box(-22, -22, 0, 44, 44, 40, mix(C['navy'], '#FFFFFF', .2), C['navy'], '#081923', oy=80)
     + f'<ellipse cx="{n(top_c[0])}" cy="{n(top_c[1])}" rx="24" ry="13.9" fill="{C["gold"]}"/>')
ext = path('M22 72A38 38 0 0 1 98 72Z', '#B98320', extra=' transform="translate(6 6)"') + path('M22 72A38 38 0 0 1 98 72Z', C['gold'])
logo(s, 'Extruded', 'The half sun pushed out into a solid, its depth in darker gold.', '6 24 112 74', ext + rect(14, 76, 92, 6, C['teal_d']) + rect(20, 82, 92, 4, '#004A45'))
tower = ''.join(box(-24 + i * 3, -24 + i * 3, i * 9, 48 - i * 6, 48 - i * 6, 6, C['gold_l'], C['gold'], C['laterite'], oy=86) for i in range(5))
logo(s, 'Ziggurat', 'Five shrinking slabs: the Deco stripes stacked in depth.', V, tower)
logo(s, 'Plinth', 'The sun set on a teal plinth, like a monument.', V,
     box(-34, -34, 0, 68, 68, 12, C['teal'], C['teal_d'], '#004A45', oy=78) + half_disc(60, 66, 26, C['gold']))

# 12. Globe ------------------------------------------------------------------------
s = 'globe'
merid = ''.join(f'<ellipse cx="60" cy="60" rx="{rx}" ry="44" fill="none" stroke="{C["navy"]}" stroke-width="2.4"/>' for rx in (14, 30))
lats = ''.join(line(60 - math.sqrt(44 ** 2 - d ** 2), 60 + d, 60 + math.sqrt(44 ** 2 - d ** 2), 60 + d, C['navy'], 2.4) for d in (-22, 0, 22))
logo(s, 'Graticule', 'The globe as lines of longitude and latitude.', V, ring(60, 60, 44, C['navy'], 3.2) + merid + lats)
logo(s, 'Earth and sun', 'The sun rising over the curve of the earth.', W,
     disc(60, 34, 15, C['gold']) + path('M2 80Q60 30 118 80Z', C['teal_d']) + path('M14 80Q60 44 106 80', stroke=C['teal_l'], w=1.5))
rnd = random.Random(7)
gpts = []
while len(gpts) < N:
    x, y = rnd.uniform(22, 98), rnd.uniform(22, 98)
    if (x - 60) ** 2 + (y - 60) ** 2 < 38 ** 2 and all((x - a) ** 2 + (y - b) ** 2 > 90 for a, b in gpts):
        gpts.append((x, y))
links = ''.join(line(*gpts[i], *gpts[j], C['atlantic'], 1) for i in range(N) for j in range(i) if (gpts[i][0] - gpts[j][0]) ** 2 + (gpts[i][1] - gpts[j][1]) ** 2 < 330)
logo(s, 'Networked globe', f'{N_WORD} points on a globe, linked to their neighbours.', V,
     disc(60, 60, 46, '#EAF2F8') + ring(60, 60, 46, C['navy'], 2) + links + ''.join(disc(x, y, 2.6, REGION[i]) for i, (x, y) in enumerate(gpts)))
logo(s, 'Pin', 'A map pin holding the rising sun.', V,
     path('M60 112C60 112 22 70 22 46A38 38 0 0 1 98 46C98 70 60 112 60 112Z', C['navy']) + half_disc(60, 52, 22, C['gold_l']) + rect(36, 54, 48, 3.5, C['teal_l']))
logo(s, 'Hemisphere', 'The southern half of a globe, where most of the members are.', W,
     path('M14 20A46 46 0 0 0 106 20Z', C['teal_d']) + ''.join(path(f'M{n(60 - math.sqrt(46 ** 2 - d ** 2))} {20 + d}H{n(60 + math.sqrt(46 ** 2 - d ** 2))}', stroke=C['gold_l'], w=1.6) for d in (12, 24, 34))
     + f'<ellipse cx="60" cy="20" rx="46" ry="5" fill="{C["gold"]}"/>')
logo(s, 'Orbit', 'A small sun on an orbit around the earth.', V,
     disc(60, 62, 30, C['teal_d']) + '<ellipse cx="60" cy="62" rx="52" ry="16" fill="none" stroke="' + C['navy'] + '" stroke-width="2.4" transform="rotate(-18 60 62)"/>'
     + disc(104, 46, 8, C['gold']))
logo(s, 'Compass', 'A compass with a gold needle: finding direction.', V,
     ring(60, 60, 46, C['navy'], 3) + ''.join(line(60 + 40 * math.cos(math.radians(a)), 60 - 40 * math.sin(math.radians(a)), 60 + 46 * math.cos(math.radians(a)), 60 - 46 * math.sin(math.radians(a)), C['navy'], 2) for a in range(0, 360, 30))
     + poly([(60, 18), (68, 60), (60, 102), (52, 60)], C['navy']) + poly([(60, 18), (68, 60), (52, 60)], C['gold']) + disc(60, 60, 4, C['white']))
lat_bands = ''.join(band(60, 60, 46, 14 + i * 18.4, 14 + (i + 1) * 18.4 - 2.4, [C['teal'], C['gold'], C['laterite'], C['atlantic'], C['navy']][i]) for i in range(5))
logo(s, 'Latitudes', 'A globe of five bands, the regions and the network.', V, lat_bands)
logo(s, 'Tilted axis', 'The earth on its axis, the sun beside it.', V,
     disc(48, 64, 34, C['teal_d']) + line(30, 26, 66, 102, C['navy'], 3, 'round') + ring(48, 64, 34, C['navy'], 2) + disc(96, 30, 13, C['gold']))
logo(s, 'Flat map', 'A flat map with its grid and the sun on the horizon.', W,
     rect(8, 10, 104, 60, '#EAF2F8', 4) + ''.join(line(8 + i * 13, 10, 8 + i * 13, 70, '#B9D3E6', 1) for i in range(1, 8)) + ''.join(line(8, 10 + i * 12, 112, 10 + i * 12, '#B9D3E6', 1) for i in range(1, 5))
     + half_disc(60, 52, 18, C['gold']) + rect(8, 52, 104, 3, C['teal_d']))

# 13. Faceted ----------------------------------------------------------------------
s = 'faceted'
fac = []
rr = [0, 18, 36]
for ring_i in range(2):
    k = 4 + ring_i * 4
    for j in range(k):
        a0, a1 = 180 * j / k, 180 * (j + 1) / k
        p = lambda r_, a: (60 + r_ * math.cos(math.radians(a)), 66 - r_ * math.sin(math.radians(a)))
        shade = mix(C['gold_l'], C['laterite'], ((j * 37 + ring_i * 11) % 7) / 9)
        if ring_i == 0:
            fac.append(poly([(60, 66), p(36, a0), p(36, a1)], shade))
        else:
            fac.append(poly([p(36, a0), p(52, a0), p(52, a1)], shade) + poly([p(36, a0), p(52, a1), p(36, a1)], mix(shade, '#FFFFFF', .15)))
logo(s, 'Low-poly sun', 'The half sun cut into flat triangles of gold and laterite.', W, ''.join(fac).replace('66 -', '66 -') + rect(4, 66, 112, 4, C['teal_d']), )
LOGOS[-1]['view'] = '0 4 120 72'
logo(s, 'Origami', 'A square folded into triangles, like paper.', V,
     poly([(16, 16), (104, 16), (60, 60)], C['gold']) + poly([(104, 16), (104, 104), (60, 60)], C['laterite']) + poly([(16, 104), (104, 104), (60, 60)], C['teal_d']) + poly([(16, 16), (16, 104), (60, 60)], C['teal']))
gem = [(60, 12), (98, 36), (98, 84), (60, 108), (22, 84), (22, 36)]
logo(s, 'Crystal', 'A cut gem: six outer facets around a table.', V,
     ''.join(poly([gem[i], gem[(i + 1) % 6], (60, 60)], mix(C['teal'], C['navy'], (i % 3) / 3)) for i in range(6)) + poly([(60, 38), (79, 49), (79, 71), (60, 82), (41, 71), (41, 49)], C['gold_l']))
logo(s, 'Folded ribbon', 'The horizon as a ribbon folded twice, the sun above it.', W,
     half_disc(60, 40, 22, C['gold']) + poly([(6, 46), (44, 52), (44, 62), (6, 56)], C['teal']) + poly([(44, 52), (76, 46), (76, 56), (44, 62)], C['teal_d']) + poly([(76, 46), (114, 52), (114, 62), (76, 56)], C['teal']))
logo(s, 'Faceted leaf', 'A leaf of folded planes.', V,
     poly([(60, 10), (60, 110), (24, 66)], '#9ED11F') + poly([(60, 10), (96, 54), (60, 110)], C['lime']) + poly([(24, 66), (60, 110), (34, 92)], '#7FB017') + poly([(96, 54), (88, 86), (60, 110)], '#B7E62A'), ground='dark')
logo(s, 'Paper plane', 'Folded triangles moving forward.', V,
     poly([(12, 56), (108, 18), (50, 72)], C['gold']) + poly([(50, 72), (108, 18), (70, 100)], C['laterite']) + poly([(50, 72), (58, 98), (70, 100)], '#9C4127'))
star = []
for i in range(16):
    a = math.radians(90 + i * 22.5)
    rr_ = 52 if i % 2 == 0 else 22
    star.append((60 + rr_ * math.cos(a), 60 - rr_ * math.sin(a)))
logo(s, 'Star facets', 'An eight-pointed star, each point split light and dark.', V,
     ''.join(poly([(60, 60), star[i], star[(i + 1) % 16]], C['gold'] if i % 2 == 0 else C['laterite']) for i in range(16)))
logo(s, 'Faceted drop', 'A drop made of planes: a resource seen from all sides.', V,
     poly([(60, 8), (86, 62), (60, 54)], C['atlantic']) + poly([(60, 8), (60, 54), (34, 62)], '#2E5F99') + poly([(34, 62), (60, 54), (60, 112)], C['navy']) + poly([(60, 54), (86, 62), (60, 112)], '#1D4560')
     + poly([(34, 62), (60, 112), (30, 84)], '#16394F') + poly([(86, 62), (90, 84), (60, 112)], '#264E6E'))
logo(s, 'Mountain sunrise', 'A faceted mountain with the sun behind it.', W,
     disc(78, 34, 18, C['gold']) + poly([(6, 74), (46, 20), (62, 74)], C['teal_d']) + poly([(46, 20), (62, 74), (86, 74), (60, 40)], C['teal']) + poly([(60, 40), (86, 74), (114, 74), (84, 34)], '#00524C'))
logo(s, 'Kite', 'A diamond folded down its middle, gold over teal.', V,
     poly([(60, 8), (100, 52), (60, 60)], C['gold_l']) + poly([(60, 8), (60, 60), (20, 52)], C['gold']) + poly([(20, 52), (60, 60), (60, 112)], C['teal']) + poly([(60, 60), (100, 52), (60, 112)], C['teal_d']))

# 14. Weave ------------------------------------------------------------------------
s = 'weave'
weave = []
for i in range(4):
    weave.append(rect(16, 22 + i * 20, 88, 12, C['gold']))
for j in range(4):
    for i in range(4):
        if (i + j) % 2 == 0:
            weave.append(rect(22 + j * 20, 16 + i * 20, 12, 24 if i < 3 else 12, C['teal_d']))
    weave.append(rect(22 + j * 20, 16, 12, 4, C['teal_d']) + rect(22 + j * 20, 100, 12, 4, C['teal_d']))
logo(s, 'Woven square', 'Gold and teal strips woven over and under.', V, ''.join(weave))
braid = ''
for k, col in enumerate([C['teal'], C['gold'], C['laterite']]):
    p_ = [(10 + i * 2.5, 40 + 14 * math.sin((i * 2.5) / 14 + k * 2.09)) for i in range(41)]
    braid += polyline(p_, col, 6)
logo(s, 'Braid', 'Three strands twisted into one line.', W, braid)
logo(s, 'Three rings', 'Three rings linked so none can be taken away without freeing the others.', V,
     ring(60, 44, 26, C['gold'], 6) + ring(44, 72, 26, C['teal'], 6) + ring(76, 72, 26, C['laterite'], 6) + path(arc_path(60, 44, 26, 250, 290), stroke=C['gold'], w=6))
knot = 'M40 40H80V80H40ZM28 52H92M28 68H92M52 28V92M68 28V92'
logo(s, 'Endless knot', 'Lines that cross and return: a knot with no ends.', V,
     path(knot, stroke=C['navy'], w=6, extra=' stroke-linecap="round"') + path('M28 52H40M80 52H92M52 28V40M52 80V92', stroke=C['gold'], w=6, extra=' stroke-linecap="round"'))
basket = ''.join(path(arc_path(60, 70, r_, 180, 0), stroke=C['gold'] if i % 2 else C['laterite'], w=6) for i, r_ in enumerate((14, 24, 34, 44))) + ''.join(
    line(60 + 10 * math.cos(math.radians(a)), 70 - 10 * math.sin(math.radians(a)), 60 + 48 * math.cos(math.radians(a)), 70 - 48 * math.sin(math.radians(a)), C['teal_d'], 3) for a in (30, 60, 90, 120, 150))
logo(s, 'Basket', 'Half rings crossed by spokes, like a basket.', W, basket + rect(8, 70, 104, 4, C['teal_d']))
LOGOS[-1]['view'] = '0 12 120 66'
logo(s, 'Ribbon loop', 'A ribbon tied in a loop.', V,
     path('M60 60C30 20 14 46 30 60C14 74 30 100 60 60C90 20 106 46 90 60C106 74 90 100 60 60Z', stroke=C['laterite'], w=7, extra=' stroke-linejoin="round"') + disc(60, 60, 7, C['gold']))
logo(s, 'Plaid sun', 'The half sun filled with crossing stripes, like cloth.', W,
     half_disc(60, 62, 44, 'url(#pl)') + rect(8, 62, 104, 4, C['teal_d']),
     defs=f'<pattern id="pl" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="{C["gold"]}"/><rect width="4" height="10" fill="{C["laterite"]}" opacity=".55"/><rect width="10" height="4" fill="{C["laterite"]}" opacity=".55"/></pattern>')
pegs = [(24, 30), (96, 30), (96, 90), (24, 90)]
logo(s, 'Thread', 'One thread wound around four pegs: four regions joined.', V,
     path('M24 30L96 90L96 30L24 90Z', stroke=C['navy'], w=2.5) + path('M24 30H96M24 90H96', stroke=C['navy'], w=2.5) + ''.join(disc(x, y, 6, c) for (x, y), c in zip(pegs, [C['teal'], C['gold'], C['laterite'], C['atlantic']])))
lattice = ''.join(line(i, 0, i + 120, 120, C['teal_d'], 3) + line(i + 120, 0, i, 120, C['gold'], 3) for i in range(-120, 121, 16))
logo(s, 'Lattice', 'A lattice of crossing lines inside a circle.', V,
     f'<g clip-path="url(#c)">{lattice}</g>' + ring(60, 60, 48, C['navy'], 3), defs='<clipPath id="c"><circle cx="60" cy="60" r="48"/></clipPath>')

chain = ''.join(f'<ellipse cx="{24 + i * 24}" cy="60" rx="18" ry="11" fill="none" stroke="{c}" stroke-width="6" transform="rotate({-12 if i % 2 else 12} {24 + i * 24} 60)"/>'
                for i, c in enumerate([C['teal'], C['gold'], C['laterite'], C['atlantic']]))
logo(s, 'Chain', 'Four links in the regional colours, each holding the next.', '0 24 120 72', chain)

# 15. Hand-drawn ---------------------------------------------------------------------
s = 'hand'
logo(s, 'Ink sun', 'A sun outlined in ink and coloured in with a pink highlighter.', W,
     poly(wobble(61, 56, 27, 3, 1.2, 60, 0, 180), C['pink'], ' opacity=".85"') + polyline(wobble(59, 57, 29, 4, 1.4, 60, -4, 184), C['inkblue'], 2.8)
     + polyline(wline(8, 58, 112, 4, 1), C['inkblue'], 3.2))
enso = []
for i in range(0, 331, 5):
    a = math.radians(i + 100)
    w_ = 2 + 6 * math.sin(math.radians(i / 330 * 180))
    enso.append(((60 + (44 + w_ / 2) * math.cos(a), 60 - (44 + w_ / 2) * math.sin(a)), (60 + (44 - w_ / 2) * math.cos(a), 60 - (44 - w_ / 2) * math.sin(a))))
logo(s, 'Brush circle', 'An open brush circle, thick in the middle of the stroke.', V, poly([o for o, _ in enso] + [i_ for _, i_ in enso[::-1]], C['navy']))
scr = []
rnd = random.Random(11)
for i in range(26):
    x = 30 + i * 2.4
    h_ = math.sqrt(max(0, 30 ** 2 - (x - 60) ** 2))
    scr.append((x, 58 - h_ * rnd.uniform(.85, 1)))
    scr.append((x + 1.2, 58))
logo(s, 'Scribble', 'The sun filled with a quick scribble.', W, polyline(scr, C['gold'], 2.2) + polyline(wline(10, 60, 110, 9, .8), C['teal_d'], 3.5))
cray = ''.join(polyline(wline(0, 0, 18, 20 + i, .8, 6), C['laterite'], 3, f' transform="translate(60 58) rotate({-i * 22.5 - 12}) translate(28 0)"') for i in range(8))
logo(s, 'Crayon rays', 'Wobbly rays drawn with a crayon.', W, poly(wobble(60, 58, 20, 5, 1, 50, 0, 180), C['gold']) + cray + polyline(wline(8, 60, 112, 8, 1), C['teal_d'], 3))
brush = [(8, 64)] + [(8 + i * 5.2, 64 - 4 * math.sin(i / 20 * math.pi) - 1.5 * math.sin(i)) for i in range(21)] + [(112, 66)] + [(112 - i * 5.2, 68 + 1.5 * math.sin(i * 1.3)) for i in range(21)]
logo(s, 'Brush horizon', 'One broad brush stroke and a dot of sun.', W, poly(brush, C['teal_d']) + poly(wobble(60, 38, 13, 6, 1.2), C['gold']))
logo(s, 'Wobbly rings', 'Rings drawn freehand, none quite round.', V, ''.join(polyline(wobble(60, 60, r_, 30 + r_, 1.8), c, 3) for r_, c in [(14, C['gold']), (26, C['laterite']), (38, C['teal']), (48, C['navy'])]))
torn = []
rnd = random.Random(21)
for i in range(61):
    a = math.radians(i * 3)
    rr_ = 34 + rnd.uniform(-2.5, 2.5)
    torn.append((60 + rr_ * math.cos(a), 60 - rr_ * math.sin(a)))
logo(s, 'Torn paper', 'A half sun torn from paper, its edge rough.', W, poly(torn, C['laterite']) + poly(wline(6, 62, 114, 22, 1.8, 30) + [(114, 68), (6, 68)], C['teal_d']))
LOGOS[-1]['view'] = '0 14 120 66'
blot = poly(wobble(60, 60, 40, 8, 3.5, 90), C['gold']) + ''.join(disc(60 + rnd.uniform(-26, 26), 60 + rnd.uniform(-26, 26), rnd.uniform(1, 2.6), '#F3D58F') for _ in range(18))
logo(s, 'Stamp print', 'A printed blot of sun with gaps where the ink missed.', V, blot)
hatch = ''.join(line(i, 0, i - 60, 60, C['navy'], 1.6) for i in range(0, 181, 6))
logo(s, 'Hatching', 'The sun shaded with pen hatching.', W,
     f'<g clip-path="url(#c)">{hatch}</g>' + polyline(wobble(60, 58, 32, 13, 1, 50, 0, 180), C['navy'], 2.4) + polyline(wline(8, 58, 112, 14, .8), C['navy'], 2.8),
     defs='<clipPath id="c"><path d="M28 58A32 32 0 0 1 92 58Z"/></clipPath>')
logo(s, 'Doodle', 'An outline sun drawn in one go, a dab of gold inside it.', W,
     poly(wobble(60, 56, 12, 40, 1.2), C['gold']) + polyline(wobble(60, 56, 30, 41, 1.6, 80, -10, 190), C['laterite'], 2.6) + polyline(wline(6, 60, 114, 42, .7), C['navy'], 2.6))

# 16. Architectural --------------------------------------------------------------------
s = 'arch'
logo(s, 'Colonnade', 'Five columns under the sun, which stands in for a pediment.', V,
     half_disc(60, 46, 40, C['gold']) + rect(18, 46, 84, 6, C['navy']) + ''.join(rect(24 + i * 16, 56, 8, 38, C['navy']) for i in range(5)) + rect(14, 94, 92, 7, C['navy']))
logo(s, 'Gateway', 'A tall plum archway with the sun showing through it.', V,
     path('M28 110V52A32 32 0 0 1 92 52V110H80V54A20 20 0 0 0 40 54V110Z', C['plum']) + half_disc(60, 96, 16, C['gold']) + rect(40, 96, 40, 1.5, C['plum']))
logo(s, 'Stairway', 'Steps climbing towards the sun.', V, disc(86, 34, 14, C['gold']) + poly([(14, 104), (14, 92), (32, 92), (32, 80), (50, 80), (50, 68), (68, 68), (68, 56), (86, 56), (86, 104)], C['navy']))
logo(s, 'Pillars', 'Four pillars of different heights, one for each region, under the sun.', V,
     disc(60, 26, 12, C['gold']) + ''.join(rect(20 + i * 22, 104 - h, 14, h, c) for i, (h, c) in enumerate([(44, C['teal']), (62, C['gold']), (54, C['laterite']), (36, C['atlantic'])])) + rect(12, 104, 96, 4, C['navy']))
logo(s, 'Bridge', 'An arch bridge with its reflection completing a circle.', W,
     path('M6 40H114V46H100A40 40 0 0 0 20 46H6Z', C['navy']) + path('M20 50A40 40 0 0 0 100 50', stroke=C['teal'], w=2, extra=' stroke-dasharray="5 4"') + half_disc(60, 40, 12, C['gold']))
logo(s, 'Dome', 'A dome on a drum, a classic civic building.', V,
     half_disc(60, 58, 32, C['gold']) + rect(26, 58, 68, 26, C['navy']) + ''.join(rect(32 + i * 12, 64, 6, 16, C['gold_l']) for i in range(5)) + rect(18, 84, 84, 8, C['navy']) + rect(58, 18, 4, 10, C['navy']))
mull = ''.join(line(60, 96, 60 + 44 * math.cos(math.radians(a)), 96 - 44 * math.sin(math.radians(a)), C['navy'], 2.4) for a in (36, 72, 108, 144))
logo(s, 'Fanlight', 'An arched window whose glazing bars are the sun\'s rays.', V,
     path('M16 96A44 44 0 0 1 104 96Z', C['gold_l']) + mull + path('M16 96A44 44 0 0 1 104 96Z', stroke=C['navy'], w=4) + rect(12, 96, 96, 6, C['navy']))
vous = []
for i in range(9):
    a0, a1 = 180 - i * 20 + 1, 180 - (i + 1) * 20 - 1
    p = lambda r_, a: (60 + r_ * math.cos(math.radians(a)), 92 - r_ * math.sin(math.radians(a)))
    vous.append(poly([p(28, a0), p(46, a0), p(46, a1), p(28, a1)], C['gold'] if i == 4 else C['navy']))
logo(s, 'Keystone', 'An arch of stones, its keystone in gold.', V, ''.join(vous) + rect(10, 92, 100, 6, C['navy']))
logo(s, 'Skyline', 'Buildings of different heights against a rising sun.', W,
     half_disc(64, 60, 26, C['gold']) + ''.join(rect(x, 60 - h, w_, h, C['navy']) for x, w_, h in [(10, 14, 20), (26, 10, 34), (38, 16, 26), (56, 12, 14), (70, 14, 40), (86, 10, 22), (98, 12, 30)]) + rect(6, 60, 108, 4, C['navy']))
logo(s, 'Tower', 'A tall tower casting a beam of light.', V,
     poly([(60, 30), (114, 14), (114, 40)], C['gold_l'], ' opacity=".6"') + poly([(48, 104), (54, 34), (66, 34), (72, 104)], C['navy']) + rect(50, 24, 20, 12, C['gold']) + rect(40, 104, 40, 6, C['navy']))

# 17. Constellation --------------------------------------------------------------------
s = 'network'
rnd = random.Random(3)
nodes = []
while len(nodes) < N:
    x, y = rnd.uniform(12, 108), rnd.uniform(12, 108)
    if all((x - a) ** 2 + (y - b) ** 2 > 220 for a, b in nodes):
        nodes.append((x, y))
edges = ''.join(line(*nodes[i], *nodes[j], C['line'] if False else '#9FB3C2', 1.4) for i in range(N) for j in range(i) if (nodes[i][0] - nodes[j][0]) ** 2 + (nodes[i][1] - nodes[j][1]) ** 2 < 640)
logo(s, 'Network', f'{N_WORD} nodes linked to their neighbours.', V, edges + ''.join(disc(x, y, 3.6, REGION[i]) for i, (x, y) in enumerate(nodes)))
starpts = [(60 + 34 * math.cos(math.radians(a)), 66 - 34 * math.sin(math.radians(a))) for a in range(0, 181, 30)]
logo(s, 'Star map', 'Stars joined into the shape of the rising sun.', W,
     polyline(starpts, C['navy'], 1.4) + ''.join(line(60, 66, x, y, C['navy'], .8) for x, y in starpts[1:-1]) + ''.join(disc(x, y, 3.2, C['gold']) for x, y in starpts) + disc(60, 66, 4.5, C['gold']))
LOGOS[-1]['view'] = '0 20 120 56'
hub = ''.join(line(60, 60, 60 + 44 * math.cos(math.radians(90 - i * 360 / N)), 60 - 44 * math.sin(math.radians(90 - i * 360 / N)), '#B3C3CF', 1.2) for i in range(N))
logo(s, 'Hub and spokes', f'A centre linked to {N} points: the group and its members.', V, hub + ring22(60, 60, 44, 3.6, REGION) + disc(60, 60, 12, C['gold']))
mesh_p = [(60, 66)] + [(60 + r_ * math.cos(math.radians(a)), 66 - r_ * math.sin(math.radians(a))) for r_ in (22, 42) for a in range(0, 181, 45 if r_ == 22 else 30)]
mesh_e = ''.join(line(*mesh_p[i], *mesh_p[j], C['teal_d'], 1.4) for i in range(len(mesh_p)) for j in range(i) if (mesh_p[i][0] - mesh_p[j][0]) ** 2 + (mesh_p[i][1] - mesh_p[j][1]) ** 2 < 600)
logo(s, 'Mesh', 'A triangular mesh in the shape of the sun.', W, mesh_e + ''.join(disc(x, y, 2.8, C['gold']) for x, y in mesh_p))
LOGOS[-1]['view'] = '0 16 120 60'
clusters = [(34, 36, C['teal']), (86, 36, C['gold']), (34, 84, C['laterite']), (86, 84, C['atlantic'])]
cl = ''.join(line(a[0], a[1], b[0], b[1], C['navy'], 2) for a in clusters for b in clusters if a < b)
for cx_, cy_, c in clusters:
    cl += disc(cx_, cy_, 9, c) + ''.join(disc(cx_ + 16 * math.cos(math.radians(a)), cy_ + 16 * math.sin(math.radians(a)), 3, c) for a in range(0, 360, 72))
logo(s, 'Four clusters', 'Four regional clusters, each joined to the others.', V, cl)
logo(s, 'Circuit', 'Circuit traces running out from a sun.', V,
     path('M60 40V14M44 46L24 26H12M76 46L96 26H108M40 62H12M80 62H108M46 76L30 96V108M74 76L90 96V108', stroke=C['teal_d'], w=3)
     + ''.join(disc(x, y, 4, C['teal_d']) for x, y in [(60, 14), (12, 26), (108, 26), (12, 62), (108, 62), (30, 108), (90, 108)]) + disc(60, 60, 20, C['gold']))
hexn = [(60 + 30 * math.cos(math.radians(90 + i * 60)), 60 - 30 * math.sin(math.radians(90 + i * 60))) for i in range(6)]
logo(s, 'Molecule', 'Six atoms bonded in a ring around a seventh.', V,
     poly(hexn, 'none', f' stroke="{C["navy"]}" stroke-width="3"') + ''.join(line(60, 60, x, y, C['navy'], 2) for x, y in hexn) + ''.join(disc(x, y, 7, c) for (x, y), c in zip(hexn, [C['teal'], C['gold'], C['laterite'], C['atlantic'], C['teal'], C['gold']])) + disc(60, 60, 9, C['navy']))
logo(s, 'Orbits', 'Nodes on three orbits, like a small solar system.', V,
     ''.join(ring(60, 60, r_, '#B3C3CF', 1.4) for r_ in (18, 32, 46)) + disc(60, 60, 9, C['gold']) + ''.join(disc(60 + r_ * math.cos(math.radians(a)), 60 - r_ * math.sin(math.radians(a)), 4, c) for r_, a, c in [(18, 40, C['teal']), (32, 160, C['laterite']), (32, 300, C['atlantic']), (46, 80, C['teal_d']), (46, 220, C['gold'])]))
logo(s, 'Bridge of nodes', 'Two groups of nodes, joined by one strong link.', W,
     ''.join(disc(x, y, 3.2, C['navy']) for x, y in [(14, 30), (24, 50), (12, 62), (32, 36), (100, 28), (108, 48), (92, 58), (110, 66)])
     + path('M14 30L32 36L24 50L12 62M100 28L108 48L92 58L110 66', stroke=C['navy'], w=1.4) + path('M32 36Q60 6 92 58', stroke=C['gold'], w=4) + disc(60, 22, 6, C['gold']))
grid_nodes = ''.join(disc(20 + i * 16, 20 + j * 16, 2.4, '#B3C3CF') for i in range(6) for j in range(6))
logo(s, 'Route', 'A path picked out across a grid of points.', V,
     grid_nodes + polyline([(20, 100), (36, 84), (52, 84), (68, 52), (84, 52), (100, 20)], C['laterite'], 3.4) + disc(100, 20, 6, C['gold']))

# 18. Gradient --------------------------------------------------------------------------
s = 'gradient'
logo(s, 'Orb', 'A glowing orb from gold to laterite.', V, disc(60, 60, 46, 'url(#g)'),
     defs=f'<radialGradient id="g" cx=".38" cy=".34" r=".75"><stop offset="0" stop-color="#FFE29A"/><stop offset=".55" stop-color="{C["gold"]}"/><stop offset="1" stop-color="{C["laterite"]}"/></radialGradient>')
logo(s, 'Sunset', 'A sun fading from gold to laterite as it meets the horizon.', W,
     half_disc(60, 62, 40, 'url(#g)') + rect(8, 62, 104, 4, C['navy']),
     defs=f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD36B"/><stop offset="1" stop-color="{C["laterite"]}"/></linearGradient>')
logo(s, 'Aurora', 'A ribbon of light from teal through blue to violet.', W,
     path('M6 54C30 20 50 70 72 36C86 16 104 30 114 22L114 40C104 46 88 34 74 54C52 86 30 38 6 72Z', 'url(#g)'),
     defs=f'<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{C["teal"]}"/><stop offset=".5" stop-color="{C["atlantic"]}"/><stop offset="1" stop-color="#8A5CF6"/></linearGradient>')
logo(s, 'Glow', 'A lavender sun with a cyan halo, drawn for dark grounds.', V,
     disc(60, 60, 50, 'url(#h)') + disc(60, 60, 26, 'url(#g)'),
     defs=f'<radialGradient id="h"><stop offset=".45" stop-color="{C["aqua"]}" stop-opacity=".55"/><stop offset="1" stop-color="{C["aqua"]}" stop-opacity="0"/></radialGradient>'
          f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="{C["lavender"]}"/></linearGradient>', ground='dark')
logo(s, 'Diagonal tile', 'An app tile running from teal to gold, a white sun on it.', V,
     rect(6, 6, 108, 108, 'url(#g)', 26) + half_disc(60, 74, 26, C['white']) + rect(26, 77, 68, 4, C['white']),
     defs=f'<linearGradient id="g" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{C["teal_d"]}"/><stop offset="1" stop-color="{C["gold"]}"/></linearGradient>', ground='own')
logo(s, 'Gradient rings', 'Rings shading from dark to light.', V,
     ''.join(ring(60, 60, r_, mix(C['navy'], C['gold_l'], i / 4), 7) for i, r_ in enumerate((10, 20, 30, 40, 50))))
logo(s, 'Dawn sky', 'The sky lightening behind a dark sun.', W,
     rect(6, 6, 108, 68, 'url(#g)', 8) + half_disc(60, 60, 22, C['navy']) + rect(6, 60, 108, 14, C['navy'], 0),
     defs=f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["atlantic"]}"/><stop offset=".7" stop-color="#F6B26B"/><stop offset="1" stop-color="{C["gold_l"]}"/></linearGradient>', ground='own')
wheel = ''.join(poly([(60, 64), (60 + 48 * math.cos(math.radians(180 - i * 10)), 64 - 48 * math.sin(math.radians(180 - i * 10))),
                      (60 + 48 * math.cos(math.radians(180 - (i + 1) * 10 - .5)), 64 - 48 * math.sin(math.radians(180 - (i + 1) * 10 - .5)))],
                     mix(C['teal'], C['gold'], i / 9) if i < 9 else mix(C['gold'], C['laterite'], (i - 9) / 8)) for i in range(18))
logo(s, 'Colour fan', 'A half wheel of colour from teal to gold to laterite.', W, wheel + rect(8, 64, 104, 4, C['navy']))
LOGOS[-1]['view'] = '0 10 120 62'
logo(s, 'Gradient drop', 'A drop running from navy to teal.', V, path(drop_path(60, 8, 112, 72), 'url(#g)'),
     defs=f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["teal_l"]}"/><stop offset="1" stop-color="{C["navy"]}"/></linearGradient>')
logo(s, 'Overlap', 'Four translucent circles, one for each region, overlapping in the middle.', V,
     ''.join(disc(x, y, 30, c, ' opacity=".72" style="mix-blend-mode:multiply"') for (x, y), c in zip([(46, 46), (74, 46), (46, 74), (74, 74)], [C['teal'], C['gold'], C['laterite'], C['atlantic']])))

# 19. Op art ------------------------------------------------------------------------------
s = 'opart'
logo(s, 'Moiré', 'Two sets of rings slightly apart, making ripples.', V,
     ''.join(ring(54, 60, r_, C['navy'], 1.2) for r_ in range(4, 50, 4)) + ''.join(ring(66, 60, r_, C['navy'], 1.2) for r_ in range(4, 50, 4)))
shift = ''.join(rect(10, y, 100, 3, C['navy']) for y in range(12, 108, 6))
shift_in = ''.join(rect(10, y + 3, 100, 3, C['gold']) for y in range(12, 108, 6))
logo(s, 'Shifted stripes', 'Stripes that step half a line inside the sun, so the sun is seen without being drawn.', V,
     f'{shift}<g clip-path="url(#c)">{rect(10, 10, 100, 100, "#FFFFFF")}{shift_in}</g>', defs='<clipPath id="c"><circle cx="60" cy="60" r="34"/></clipPath>')
vert = ''.join(rect(x, 10, 3, 100, C['gold']) for x in range(12, 108, 6))
logo(s, 'Turned stripes', 'Horizontal stripes outside, vertical inside: a sun made only of direction.', V,
     shift + f'<g clip-path="url(#c)">{rect(10, 10, 100, 100, "#FFFFFF")}{vert}</g>', defs='<clipPath id="c"><path d="M26 64A34 34 0 0 1 94 64Z"/></clipPath>')
logo(s, 'Inverted halves', 'A half-black, half-white square with the sun in the opposite colours.', V,
     rect(10, 10, 100, 50, C['navy']) + rect(10, 60, 100, 50, '#FFFFFF') + rect(10, 10, 100, 100, 'none', 0, f' stroke="{C["navy"]}" stroke-width="2"')
     + half_disc(60, 60, 32, '#FFFFFF') + path('M28 60A32 32 0 0 0 92 60Z', C['navy']))
logo(s, 'Ripple', 'Rings alternating thick and thin.', V, ''.join(ring(60, 60, r_, C['teal_d'], 6 if i % 2 == 0 else 1.5) for i, r_ in enumerate(range(6, 52, 6))))
lw = ''.join(rect(8, y, 104, 1.2 + (3.2 * max(0, 1 - ((y - 40) ** 2 + 0) / 900) if True else 0), C['navy']) for y in range(8, 72, 5))
lw = ''
for y in range(10, 72, 5):
    for x in range(8, 112, 2):
        d = math.hypot(x - 60, y - 64)
        t = 3.4 if d < 32 and y < 64 else 1
        lw += rect(x, y - t / 2, 2.1, t, C['navy'])
logo(s, 'Line weight', 'Lines that thicken inside the sun, drawing it with weight alone.', W, lw)
LOGOS[-1]['view'] = '0 4 120 72'
wedges = ''.join(poly([(60, 60), (60 + 70 * math.cos(math.radians(i * 15)), 60 - 70 * math.sin(math.radians(i * 15))), (60 + 70 * math.cos(math.radians((i + 1) * 15)), 60 - 70 * math.sin(math.radians((i + 1) * 15)))], C['navy'])
                 for i in range(0, 24, 2))
logo(s, 'Sunburst', 'Black and white wedges turning around a gold centre.', V,
     f'<g clip-path="url(#c)">{wedges}</g>' + disc(60, 60, 14, C['gold']) + ring(60, 60, 50, C['navy'], 2), defs='<clipPath id="c"><circle cx="60" cy="60" r="50"/></clipPath>')
logo(s, 'Turning squares', 'Squares inside squares, each turned a little further.', V,
     ''.join(rect(60 - s_ / 2, 60 - s_ / 2, s_, s_, 'none', 0, f' stroke="{C["laterite"] if i % 2 else C["navy"]}" stroke-width="2.2" transform="rotate({i * 7} 60 60)"') for i, s_ in enumerate(range(96, 10, -10))))
logo(s, 'Bullseye', 'Concentric rings of the four regional colours.', V,
     ''.join(disc(60, 60, r_, [C['teal'], C['gold'], C['laterite'], C['atlantic'], C['white']][i % 5]) for i, r_ in enumerate((50, 40, 30, 20, 10))))
checks = ''.join(rect(10 + i * 10, 10 + j * 10, 10, 10, C['navy']) for i in range(10) for j in range(10) if (i + j) % 2 == 0)
checks_in = ''.join(rect(10 + i * 10, 10 + j * 10, 10, 10, C['gold']) for i in range(10) for j in range(10) if (i + j) % 2 == 1)
logo(s, 'Checked sun', 'A chequerboard whose squares swap colour inside the sun.', V,
     checks + f'<g clip-path="url(#c)">{rect(10, 10, 100, 100, "#FFFFFF")}{checks_in}</g>', defs='<clipPath id="c"><circle cx="60" cy="60" r="34"/></clipPath>')

# 20. Pictogram -------------------------------------------------------------------------
s = 'pictogram'
turbine = (line(86, 104, 86, 46, C['teal_d'], 4) + ''.join(f'<path d="M86 46L84 18Q86 14 88 18Z" fill="{C["teal_d"]}" transform="rotate({a} 86 46)"/>' for a in (0, 120, 240)) + disc(86, 46, 4, C['teal_d']))
derrick = path('M22 104L34 30L46 104M26 80H42M30 56H38M24 92L44 68M44 92L24 68', stroke=C['navy'], w=3)
logo(s, 'Derrick and turbine', 'An oil derrick beside a wind turbine: where the members are and where they are going.', V, derrick + turbine + rect(10, 104, 100, 4, C['navy']))
logo(s, 'Pylon', 'An electricity pylon under the sun.', V,
     disc(86, 28, 12, C['gold']) + path('M44 108L56 30H64L76 108M50 70H70M46 92H74M40 44H80M44 56H76M56 30L52 44M64 30L68 44M48 108L70 70M72 108L50 70', stroke=C['navy'], w=2.8, extra=' stroke-linejoin="round"'))
panel = ''.join(poly([(20 + i * 22, 84), (40 + i * 22, 84), (48 + i * 22, 60), (28 + i * 22, 60)], C['atlantic']) + poly([(20 + i * 22, 84), (40 + i * 22, 84), (48 + i * 22, 60), (28 + i * 22, 60)], 'none', ' stroke="#FFFFFF" stroke-width="1.4"') for i in range(3))
logo(s, 'Solar array', 'Three solar panels turned to the sun.', V, disc(60, 32, 16, C['gold']) + panel + rect(16, 84, 88, 4, C['navy']) + rect(30, 88, 4, 16, C['navy']) + rect(86, 88, 4, 16, C['navy']))
logo(s, 'Barrel and leaf', 'An oil barrel with a leaf growing from it.', V,
     rect(34, 50, 52, 58, C['navy'], 6) + rect(34, 66, 52, 4, C['gold']) + rect(34, 88, 52, 4, C['gold'])
     + path('M60 50C60 34 66 22 84 16C86 32 76 44 60 50Z', C['teal']) + path('M60 50C58 38 52 30 38 28C38 40 46 48 60 50Z', C['teal_l']))
logo(s, 'Turbine', 'A single wind turbine, its blades turning.', V,
     line(60, 112, 60, 50, C['navy'], 5) + ''.join(f'<path d="M60 50L57 12Q60 6 63 12Z" fill="{C["teal"]}" transform="rotate({a} 60 50)"/>' for a in (15, 135, 255)) + disc(60, 50, 6, C['gold']))
logo(s, 'Plug', 'A plug whose body is the sun.', V,
     half_disc(60, 62, 30, C['gold']) + rect(30, 62, 60, 14, C['gold']) + rect(46, 76, 28, 24, C['navy'], 4) + rect(50, 18, 6, 18, C['navy'], 2) + rect(64, 18, 6, 18, C['navy'], 2) + rect(56, 100, 8, 14, C['navy']))
LOGOS[-1]['body'] = rect(46, 14, 6, 20, C['navy'], 2) + rect(68, 14, 6, 20, C['navy'], 2) + path('M30 34H90V62A30 30 0 0 1 30 62Z', C['gold']) + rect(54, 92, 12, 20, C['navy'], 2)
logo(s, 'Gas flame', 'A gas flame inside a circle.', V,
     ring(60, 60, 48, C['navy'], 4) + path('M60 26C70 42 80 54 80 70A20 20 0 0 1 40 70C40 60 46 52 50 46C52 56 56 58 58 58C56 46 54 36 60 26Z', C['atlantic']) + path('M60 56C66 64 70 70 70 76A10 10 0 0 1 50 76C50 70 56 64 60 56Z', C['gold']))
logo(s, 'Platform at sea', 'An offshore platform standing over the waves.', V,
     rect(28, 44, 64, 8, C['navy']) + rect(34, 52, 6, 40, C['navy']) + rect(80, 52, 6, 40, C['navy']) + rect(56, 52, 6, 40, C['navy']) + rect(66, 20, 6, 24, C['navy']) + path('M72 20Q86 18 88 8', stroke=C['laterite'], w=3)
     + ''.join(path(f'M10 {92 + k * 8}' + ''.join('q6.25 -4 12.5 0t12.5 0' for _ in range(4)), stroke=C['teal'], w=2.6) for k in range(2)))
logo(s, 'Charge', 'A battery charging from the sun, three bars full.', V,
     disc(60, 22, 12, C['gold']) + rect(26, 46, 64, 40, 'none', 6, f' stroke="{C["navy"]}" stroke-width="5"') + rect(92, 58, 6, 16, C['navy'], 2) + ''.join(rect(34 + i * 15, 54, 11, 24, C['teal']) for i in range(3)))
logo(s, 'Bulb', 'A light bulb with the rising sun inside it.', V,
     path('M60 14A34 34 0 0 1 80 76V88H40V76A34 34 0 0 1 60 14Z', 'none', C['navy'], 4.5) + half_disc(60, 58, 18, C['gold']) + rect(42, 58, 36, 3, C['teal_d']) + rect(44, 94, 32, 5, C['navy'], 2) + rect(48, 102, 24, 5, C['navy'], 2))

STYLES_ALL = [(k, nm, note, 1) for k, nm, note in STYLES] + [(k, nm, note, 2) for k, nm, note in STYLES2]


# ---------------------------------------------------------------- write
def slug(text):
    return ''.join(c if c.isalnum() else '-' for c in text.lower()).strip('-').replace('--', '-')


def main():
    assert len(LOGOS) == 200, len(LOGOS)
    OUT.mkdir(parents=True, exist_ok=True)
    styles = {k: dict(key=k, name=nm, note=note, round=rd, logos=[]) for k, nm, note, rd in STYLES_ALL}
    files = set()
    for i, lg in enumerate(LOGOS, 1):
        file = f'{i:03d}-{lg["style"]}-{slug(lg["name"])}.svg'
        files.add(file)
        title = f'NP4SE logo {i:03d}: {styles[lg["style"]]["name"]}, {lg["name"]}'
        (OUT / file).write_text(svg(lg['view'], lg['body'], title, lg['defs']), encoding='utf-8')
        w, h = (float(x) for x in lg['view'].split()[2:])   # its proportions, for drawing it at header size
        styles[lg['style']]['logos'].append(dict(n=f'{i:03d}', name=lg['name'], note=lg['note'], file=file,
                                                 w=round(w, 2), h=round(h, 2), ground=lg['ground']))
    for old in OUT.glob('*.svg'):   # drawings that have been renamed or dropped
        if old.name not in files:
            try:
                old.unlink()
            except OSError:
                print(f'  could not remove {old.name}; delete it by hand')
    data = dict(count=len(LOGOS), styles=[styles[k] for k, _, _, _ in STYLES_ALL])
    (OUT / 'logos.json').write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Wrote {len(LOGOS)} logos in {len(STYLES_ALL)} styles to {OUT}')


if __name__ == '__main__':
    main()
