# Design v2

A second design for the NP4SE website, built from the same content as the main one. Every page, address,
map, filter and form is the same; what changes is how the site looks and reads. The two are built side
by side so they can be compared before deciding which goes live.

| | Main design | v2 |
|---|---|---|
| Type | Source Serif 4 headings with an italic accent, Hanken Grotesk text | Source Serif 4 headings and figures, IBM Plex Sans for running text, labels and navigation. The design panel tries other typefaces on the same pages (see *Design panel*) |
| Colour | White and navy, four regional colours across the interface, tinted bands | The logo's colours: white and navy, the logo's teal for links and buttons, and one navy block per page. Gold appears once, as a short rule over that block. The regional colours stay on the maps and in the thin four-colour lines. The Glass design is on by default (`v2_design` in `content/data/site.yaml`; leave it empty for the plain layout) |
| Labels | Uppercase labels over most headings | Type labels on publication and event listings only; elsewhere a plain way back to the section |
| Shapes | Rounded buttons, pills, chips, caption pills over photos, round buttons | Square buttons with small corners, tags and statuses as plain text, captions under photos, no floating buttons |
| Home | Text beside a collage of two photos | One full-width photograph with the ring badge on its edge |
| Sections | Statistics strip, four-card grids, split headings | Figures as a short list beside the introduction, two-column lists with rules, section titles over a thin navy rule |
| Publications | Coloured covers drawn in CSS | The first page of each PDF (see *Covers*), with a plain title page until it exists |
| Motion | Sunrise intro, logo hover, rising titles, scroll reveals, count-ups, map sweep, four-colour progress bars | The same, with the home photo rising from its horizon |

## Build and look at it

```bash
python3 build.py --design v2                  # writes dist-v2/
python3 -m http.server -d dist-v2             # then open http://localhost:8000
python3 build.py --design v2 --preview        # self-contained copy in preview-v2/
```

Every production build of the main design, including the one the deploy workflow runs on GitHub, also
builds v2 into `/v2/` next to it while `build_v2: true` is set in `content/data/site.yaml`. On GitHub
Pages that's https://ben-keller.github.io/np4se-redesign/v2/, and its pages ask search engines not to
index them. Set `build_v2` to false to stop publishing it.

## Design panel

Every v2 page has a *Design* button in its bottom-right corner. It opens a temporary panel for trying
colours and typefaces on the real pages, so the direction can be chosen by looking at the site itself.
It opens on the Shortlist: the original and the combinations leading so far, each setting the design,
colours and type together. They are the `SHORT` list near the top of `v2/assets/js/look.js`:

| Shortlist | Design | Colours | Type |
|---|---|---|---|
| Original | Plain v2 | NP4SE blue | Hanken Grotesk |
| Logo colours with Serif and Plex | Plain v2 | Logo colours | Source Serif 4 and IBM Plex Sans |
| Logo colours with Hanken | Plain v2 | Logo colours | Hanken Grotesk |
| Glass in NP4SE blue | Glass | NP4SE blue | Source Serif 4 and IBM Plex Sans |
| Glass in logo colours (the default) | Glass | Logo colours | Source Serif 4 and IBM Plex Sans |

The next tab, Designs, holds five complete designs (see *Five designs* below), and the last, Logo, puts any
of the logo lab's drawings in place of the mark. The arrows at the top, or the arrow keys while the panel
is open, step through the shortlist, the designs and the logos on their tabs and fourteen presets on the
others. The colours and logo picked apply to whichever design is on.

| Preset | Typefaces | Colours and where they go |
|---|---|---|
| NP4SE blue (the default) | Hanken Grotesk | NP4SE blue links and bold block, a gold rule over it |
| Serif and Plex | Source Serif 4 headings, IBM Plex Sans text | NP4SE blue, as Valerie suggested |
| Previous site | Avenir Next | The previous site's blue headings and text colours |
| Navy and Plex | IBM Plex Sans | A navy bold block and footer, blue links |
| Logo colours | Libre Franklin headings, Public Sans text | The logo's navy, teal and gold |
| Teal and Newsreader | Newsreader headings, Source Sans 3 text | Teal, with plain labels and quieter photos |
| Paper and Literata | Literata headings, Fira Sans text, larger sizes | A warm paper ground and a deep blue block |
| Forest report | Bitter slab headings, Fira Sans text | Forest green and gold, a dark footer |
| Swiss graphite | Archivo with narrow headings, large sizes | Graphite and white, black-and-white photos, one blue |
| Data and mono | IBM Plex Sans, with Plex Mono for labels and figures | Navy, a dark header, duotone photos |
| Night | Hanken Grotesk | A dark ground with NP4SE blue and gold |
| Laterite and Jost | Jost headings, Source Serif 4 text | Terracotta and dark brown on warm paper |
| Blue bar | Instrument Sans | A blue header, a light blue bold block, a dark footer |

**Colour.** Fourteen colour sets (the last five are the palettes the designs were first drawn in), or a palette built from one base colour: its harmony (where the second
colour, used for the rule, sits on the colour wheel), vividness, the temperature of the greys, the ground
(white, paper, mist or dark) and the bold block (accent, deep, second colour, tint or ink). The builder
keeps every pair of text and background colours readable, at 4.5:1 or better.

*Where colour goes* is separate from the palette. It sets the header and footer colours (with the
reversed logo on dark ones), the section rules, the thin lines, how photos are treated (natural, muted,
black and white, duotone) and text contrast. Each colour can also be set by hand.

**Type.** Fourteen pairs, or a typeface for each role (headings, running text, labels and navigation,
figures and dates) from 30 typefaces in seven kinds: grotesque, humanist and geometric sans, serif, slab
serif, monospaced and handwriting. Heading sizes come in four scales, from compact to dramatic. Text size and line
spacing are set separately, as are the headings' weight, spacing and width and the labels' style
(capitals, small capitals or plain). On one of the designs, its own typefaces stay until the type is changed
here or a preset with other typefaces is picked.

**Logo.** The original mark, the five logos the designs were first drawn with, then all 200 from the logo
lab by style, each shown on the page's background. The one picked replaces the mark in the header and
footer of every page and design; Copy link adds `?logo=NNN`.

*Shuffle* buttons draw a random look from the same options, which is a quick way to see the range.
Whatever you choose stays on as you move between pages, in that browser only.

*Copy link* gives the page's address with the look in it (`?look=serif-plex`, or a longer code for a mix
of your own), so someone else sees the same thing. The self-contained preview copy built with `--preview`
leaves this button out, as it can't pass the look on through the address. *Copy settings* gives a block to
paste over the first one in `v2/assets/css/v2.css`, with the Google Fonts line its typefaces need and,
for coloured headers, footers or a dark ground, the few rules that go with it: that is how a chosen look
becomes the design. *Reset* goes back to the default.

Avenir Next is installed on Macs and iPhones only; elsewhere the panel shows Nunito Sans, a free typeface
close to it. Using Avenir Next for real would mean buying a web licence from Monotype, which is why the
previous site looked different on Windows. The panel itself is `v2/assets/js/look.js` and
`v2/assets/css/look.css`; setting `design_panel: false` in `content/data/site.yaml` takes it off the
pages, and the main design doesn't have it.

## Five designs

The Designs tab offers five designs that go further than type: each changes the structure of the pages as
well, and each makes a different choice of typeface, shape, navigation, sections and photographs. Colour
and the logo are not part of a design: every colour in `designs.css` is worked out from the palette in use,
so the palette picked under Presets or Colour, and the logo picked under Logo, apply to all five, and
switching designs keeps them.

| | Canopy | Glass | Atelier | Field | Journal |
|---|---|---|---|---|---|
| Type | Wide display: Unbounded and DM Sans | The look's: Source Serif 4 and IBM Plex Sans by default | Didone and geometric: Bodoni Moda and Manrope | Slab and rounded sans: Bitter and Nunito Sans | Serif: Newsreader and Source Serif 4 |
| Shape | Pills and circles | Lightly frosted panels (a quarter of the original glass) over a soft glow from the palette | Hairline double frames and arches | Very round, soft shadows | Square, hairline and double rules |
| Navigation | Dock at the foot of the window | Clear over the home photo, glass on scroll | Menu button, full-screen overlay | Floating pill | Centred masthead |
| Sections | Huge headlines in alternating bands | Glass cards | Split heads, title beside text | Rounded cards | Centred heads in small capitals, drop caps |
| Photos | Capsule crops | Vivid, with a glow | Arched, soft pastel | Warm, round corners | Warm sepia |
| First palette (under Colour) | Canopy forest | Glass aurora | Atelier blush | Field sand | Journal paper |
| First logo (under Logo) | 125 Faceted leaf | 174 Glow | 152 Gateway | 098 Sun and leaf | 009 Journal |

On phones and tablets every design uses the menu button; the overlay, dock and pill are for wide windows.

A design is set as `data-design` on the page and kept in the browser like the look and logo; Copy link adds
`?design=...` (with `look=` and `logo=` when they are set), so
`https://ben-keller.github.io/np4se-redesign/v2/?design=journal` opens the Journal design for anyone, in
the default colours and mark. Reset goes back to the plain v2. The rules are in `v2/assets/css/designs.css`,
one block per design, and the list the panel shows is at the top of the designs section in
`v2/assets/js/look.js`. The designs hide the sunrise intro, and so does any logo other than the mark.

## Logo lab

`/logo-lab/` (on GitHub Pages, https://ben-keller.github.io/np4se-redesign/v2/logo-lab/) is a temporary
page with 200 variations on the logo, twenty styles of ten drawn in two rounds. Round one: Deco sun, Solid
horizon, Radiant, Ring of 22, Monogram, Wordmark, Emblem, Mosaic, Contour and Transition. Round two:
Isometric, Globe, Faceted, Weave, Hand-drawn, Architectural, Constellation, Gradient, Op art and Pictogram.
It switches the backgrounds behind them and
shows them at header size, and each one can be downloaded as SVG. *Use this logo* puts one in place of the
mark everywhere, as the panel's Logo tab does, and the Logo tab links here.

`tools/make_logo_lab.py` draws them all from simple shapes (no fonts) into `assets/img/logo-lab/`, with
the list the page and the Logo tab read in `logos.json` (the build copies it next to the drawings). Change a drawing there and run it again:

```bash
python3 tools/make_logo_lab.py
```

The page is built for v2 only and only while `assets/img/logo-lab/logos.json` exists, so deleting that
folder removes it, and the Logo tab then has nothing to offer.

## Covers

`tools/make_covers.py` downloads each publication's PDF into `tools/.pdf-cache/` (not committed), draws
its first page and saves it as `assets/img/covers/<slug>.webp`. Run it once while the old site is still
up, from the project folder:

```bash
python3 tools/make_covers.py
```

It needs the internet and something that can draw a PDF page: on a Mac that's built in; elsewhere
install poppler or PyMuPDF. Then build as usual and commit `assets/img/covers/`. Publications whose PDF
is missing keep a plain title page; run the script again later to fill them in, or with `--force` to
redraw them all.

## How it is put together

- `v2/templates/` holds the templates that differ from `templates/`; the build looks there first and
  falls back to `templates/` for the rest, so content and page structure stay shared.
- `v2/assets/css/v2.css` is the whole stylesheet for this design. Its first block holds the look: colours,
  typefaces, sizes and the other variables the design panel changes. The second holds what stays the same
  in every look: the brand and map colours, layout sizes and easing.
- `v2/assets/css/designs.css` holds the five designs, each scoped to `html[data-design="..."]`; it only
  loads with the design panel.
- `assets/js/site.js` is shared. The v2 base template sets `window.NP_CFG` to point the count-ups at its
  own figures and add its blocks to the scroll animations.
- Headings that come from the content in title case (the workstreams, the spotlight titles) are shown in
  sentence case by the `sentence` filter in `build.py`. Country names, acronyms and the word after a
  dash or colon keep their capitals.

To make v2 the main design, copy `v2/templates/*` over `templates/` and `v2/assets/css/v2.css` into
`assets/css/`, set `build_v2: false` and build without `--design`. To drop it, set `build_v2: false` and
delete `v2/`.
