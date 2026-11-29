---
id: wjRxWjA=
type: implementation
parents:
- YGhmCrA=
sources:
- path: tools/readme_figures.py
- path: docs/images/why-how-light.svg
- path: docs/images/why-how-dark.svg
- path: docs/images/spectrum-light.svg
- path: docs/images/spectrum-dark.svg
- path: docs/images/revise-light.svg
- path: docs/images/revise-dark.svg
- path: docs/images/direct-light.svg
- path: docs/images/direct-dark.svg
- path: README.md
- path: tests/test_repository_docs.py
---
# Draw the README figures with a deterministic outlining script

tools/readme_figures.py instances Manrope at weights 500, 650 and 700 with fontTools,
applies GPOS pair kerning and balanced title wrapping, and emits compact relative path
data on a 0.1 px grid; DejaVu Sans Mono outlines file references. It writes
docs/images/{why-how,spectrum,revise,direct}-{light,dark}.svg with identical geometry per
theme and repeatable bytes. The default Manrope path is the sibling brand kit; options
select other font files. README.md embeds each pair. The why-how figure draws the pictogram across the page width above its spectrum band on a transparent background: the canvas keeps a panel's space, and the ring's centre and the cards' text lines are cut out of their shapes. Its labels why and how are italics made by slanting Manrope's outlines. tools/social_preview.py draws the same pictogram from this script, with those openings painted in its surface color. The shared planning graph has five levels with branches of different depth. The direct figure shades the area where the owner started and the area they went into since in two neutral tones, and the revise figure keeps a sibling conclusion beside the replaced one. When fontTools and the fonts are available, a
repository test regenerates the figures and compares them byte for byte.

The repository documentation test checks every figure as an accessible SVG image with
a labelled title and description, unique IDs and only local gradient references,
without scripts, foreign content or external links.
