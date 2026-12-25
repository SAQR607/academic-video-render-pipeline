# Treatment — مبادئ الرياضيات والإحصاء (جزء الرياضيات)

Vertical (1080×1920) 30 fps, ~150 s, silent Phase-1 cut (music + SFX, no voice).
Voice arrives in Phase 2 from `Script.md` (ElevenLabs, per-scene files
`voiceover/scene_NN_voice.mp3`); scene timings are built to the narration
word counts in `Script.md` so Phase 2 only rebalances durations.

## Style chosen

**Dark Tech Keynote** (`styles/dark-keynote/STYLE.md`), invariants kept:
near-black stage, hairline grid, soft cool light, one accent (academic gold
`#D9B45B`), precision snap-to-beat motion, UI-expand/collapse transitions,
tuned-percussion + pad sound palette. Adapted to vertical: content column
centred, generous negative space, one focal mathematical object per scene.
Language on screen is Arabic (main) over English terminology (secondary),
per DIRECTOR §1; Arabic in IBM Plex Sans Arabic (OFL, self-hosted),
formulas in a serif math face. The user's brief fixes the topic, credits
and logos exactly; nothing is invented beyond the source PDF (`FACTS.md`).

## Three candidate structures

1. **The ascent (chosen).** One continuous camera journey: a dark stage
   grid where each mathematical object is *constructed* in turn — plane →
   line → circle → matrix tiles → determinant → solving system →
   sequences → order — and the construction carries into the next scene
   (the line becomes a circle's axis, matrix cells become the determinant,
   the determinant becomes Cramer's numerator). One subject (the course),
   one turn (geometry handing over to algebra at the matrices), ending
   back on the university logos.
2. **Chapter cards.** Ten separate title cards, one per topic. Clean but
   disconnected; reads as a slide deck, not a film.
3. **Countdown / syllabus ladder.** Topics revealed as a checklist being
   ticked off. Good rhythm, but the maths itself never gets *seen* being
   built, which is the point of a mathematics film.

Structure 1 chosen: it serves the academic content (every formula is drawn,
not flashed) and gives the transitions a grammar (objects morph, light
sweeps) instead of cuts.

## Logline and arc

Setup: the university stage lights up and the course title is set in type.
Turn: geometry is drawn, then algebra takes over — the same grid that held
the circle now holds matrices, determinants and a system being solved.
Ending: the machinery quiets, the logos return, credits and the closing
blessing hold.

## Benchmarks (grammar only)

- Keynote product reveals: black stage, one thing per screen, light as the
  reveal tool. Learn: restraint and precision. Don't take: branding, type,
  devices.
- Visual-mathematics explainers (animated geometry tradition): a line is
  *grown* from two points, a circle from a centre and a moving point at
  fixed radius. Learn: construction as storytelling. Don't take: their
  colour palette, fonts or pacing.

## Shot list (all vertical; camera = 2.5D push/track on the stage grid)

| # | t (s) | Framing | Camera | Why |
|---|---|---|---|---|
| 01 | 0–8 | Full logos lockup | slow push-in, light sweep | institutional opening; logos are the first light |
| 02 | 8–22 | Title + info card | lateral track across glyphs, settle | course identity before content |
| 03 | 22–43 | Coordinate plane, full | tilt to 3D plane, push to line | algebra↔geometry made visible |
| 04 | 43–57 | Circle, medium | track the moving point | radius = constant distance, drawn live |
| 05 | 57–74 | Matrix tiles, full | top-down plan, rows/cols sweep | order = the subject here |
| 06 | 74–90 | Determinant, close | push through brackets | one number from a whole matrix |
| 07 | 90–113 | System / augmented matrix | whip between Cramer and Gauss halves | two methods, one answer |
| 08 | 113–130 | Sequences, split | slow lateral track along terms | +d steps vs ×r steps read by eye |
| 09 | 130–137 | Order chips + example | locked, chips snap | a breath; the rule, then proof |
| 10 | 137–150 | Credits + logos | pull-back to wide, hold | rhyme with scene 01 framing |

## Beat sheet (second by second)

- 0.0 hook: grid breathes, a light band sweeps; emblem resolves (0.5–3 s),
  faculty lockup under it (3–5 s), hold to 8 s.
- 8–22: title words land one per beat on the score grid; info card builds
  line by line (name, course, level, programme, semester, year).
- 22–43: plane tilts in; axes draw (24–27); line grows point to point
  (27–31); slope triangle + intercepts (31–36); standard form card
  `Ax+By+C=0` (36–39); parallel/perpendicular pair (39–43).
- 43–57: centre (−3,−5) pulses; point orbits, trail draws the circle
  (46–52); radius line locks; both circle equations card (52–57).
- 57–74: tiles fly into a 3×3 grid (59–63); row/column sweeps + `m×n`
  (63–67); type chips (67–70); `A±B`, multiplication condition (70–74).
- 74–90: matrix brackets morph to determinant bars (76–79); 2×2 formula +
  source example = 4 (79–85); property chips (85–90).
- 90–113: Cramer half — system, three determinants 75/5/15 resolve to
  `x₁=5, x₂=1/3` (92–101); Gauss half — augmented matrix eliminates to
  `X=1, Y=−1, Z=2` (101–113).
- 113–130: arithmetic 8,11,14,17… `d=3`, `h₁₀=35` (114–121); geometric
  224,112,56,28… `r=1/2` (121–130).
- 130–137: four order chips snap (130–133); source example resolves to 44
  (133–137).
- 137–150: logos return (137–140); credits staggered (140–146); closing
  blessing + supervision line hold to 150.

## Cue map

72 BPM, 4/4. Bar = 3.333 s. Chord bed (synth pad, original):
Dm – B♭ – F – C per 4-bar phrase, plucked arpeggio in the same mode,
low sine pulse on beats 1/3. Every picture landing (tile snap, formula
lock, chip) falls on the beat grid; transitions start one frame early.
Freeze/near-silence: 0.8 s of near-silence before the Gaussian solution
lands (t≈110) and before the closing blessing (t≈146).

## Sound design table

| Section | Ambience | Foley (EV-driven) | Music state |
|---|---|---|---|
| 01 logos | quiet room tone | light-sweep shimmer, soft lock | pad enters, pulse starts |
| 02 title | — | type ticks per word | arpeggio joins |
| 03–04 geometry | — | draw-on strokes, point pulse | full bed |
| 05–06 matrices/determinants | — | tile snaps, bracket clicks | bed + tuned percussion |
| 07 solving | — | determinant locks, row whooshes | bed thins to pulse |
| 08 sequences | — | step ticks ascending / descending | arpeggio mirrors steps |
| 09 order | — | four chip snaps | near-silence under example |
| 10 closing | room tone returns | logo lock, final shimmer | pad resolves to Dm, decays |

Mix is generated with `mix.py` (original synthesis, no samples), driven by
`window.EV` exported from the page; mastered to −14 LUFS by `mux.sh`.

## Type / subtitle design

No burned narration in Phase 1 (per user brief). On-screen text = titles,
terms (Arabic over English), formulas and credits only, each held ≥ the
DIRECTOR §7 reading times. Phase 2 adds the ElevenLabs voice and an `.srt`
from `Script.md`; the picture already leaves the lower fifth clear for it.

## Credits

All student/supervisor information exactly as supplied in the brief
(2026/2027, أ.م.د. خالد عبد السلام متولي). Logos: user's own image,
black keyed to transparency, split into emblem + faculty lockup, never
redrawn. See `CREDITS` and `FACTS.md`.
