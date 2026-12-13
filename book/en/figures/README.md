# Book figures

Hand-written SVG figures for the English book. This file is the house style for every illustrator; it is not
published as a book page. The book stays reserved-rights (`../../COPYRIGHT.md`); the figures are part of it.

## Files and references

- One SVG per figure: `book/en/figures/<part-dir>/<chapter-no>-<slug>.svg`, for example
  `part-04-consistency-and-execution/20-transfer-bounds.svg`. Appendices use `appendices/<letter>-<slug>.svg`.
- In the chapter, a figure is an image line, one blank line and a caption line:

  ```markdown
  ![Figure 20.1 — One transfer moves value; the total stays the same](../figures/part-04-consistency-and-execution/20-transfer-bounds.svg)

  *Figure 20.1 — One transfer moves value; the total stays the same.*
  ```

  `N` is the chapter number (the appendix letter in appendices) and `M` counts 1, 2, 3 ... within the chapter.
  The alt text and the caption carry the same words.
- Put the block after the paragraph it illustrates. Add figure blocks and captions only; do not rewrite the
  surrounding text in the same change. If the text and the figure disagree, the text or the figure is wrong:
  check the decisions and `origin/main` code, then fix the wrong one in a separate, reviewed change.
- `book/en/complete-manuscript.md` carries the same blocks with paths relative to `book/en` (`figures/...`).
  Run `python3 tools/book_figures.py --sync` after adding chapter figures; it inserts the missing blocks after the
  same paragraph in the manuscript.

## Checks

`python3 tools/book_figures.py` (also run by `website/build_book.py`) fails when:

- a referenced figure file is missing, or a figure file is not referenced by exactly one chapter;
- a figure lacks the caption line, the caption differs from the alt text, or the numbers do not run 1, 2, 3;
- the manuscript does not carry the chapter figures in the same order;
- an SVG lacks a `viewBox`, a `<title>` or a `<desc>`, is wider than 760 units, uses text below 12px, gradients,
  filters, raster images, scripts or external references.

The build copies the figures to `/book/figures/` on the website and renders each block as a `<figure>` with a
`<figcaption>`. The HTML export embeds the SVGs; the Markdown export points at `../en/figures/`; the PDF export
prints them from the built website.

## House style

- SVG with a `viewBox`, at most about 720 units wide, drawn at 1 unit = 1 px at 100% width. Do not set fixed
  `width`/`height` attributes larger than the viewBox. White background: start with
  `<rect width="100%" height="100%" fill="#ffffff"/>`.
- Font: `font-family="system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"`; text at least 12px
  (labels 13–14px, titles 15–16px bold). Code names in `ui-monospace, Menlo, Consolas, monospace`.
- Colours:

  | Use | Colour |
  |---|---|
  | Text, outlines | `#1f2937` |
  | Primary accent (main path, active box border) | `#2563eb` |
  | Light fill (boxes) | `#eff6ff` |
  | Secondary (notes, inactive, grid) | `#6b7280` (light fill `#f3f4f6`) |
  | Conservation / quantum highlight | `#059669` (light fill `#ecfdf5`) |
  | Error / reject | `#dc2626` (light fill `#fef2f2`) |

- Rounded boxes (`rx="8"`), stroke 1.5. Plain arrows (one shared `<marker>`), no gradients, shadows or 3D.
- Readable in grayscale print: never rely on colour alone. Use labels, dashed lines (`stroke-dasharray="6 4"`)
  for asynchronous or optional paths, and a cross or "rejected" label for failures.
- Every SVG has a `<title>` (the caption) and a `<desc>` (one or two sentences saying what the figure shows),
  directly inside `<svg>`, with `role="img"` and `aria-labelledby` pointing at both.
- Draw only what the book and the decisions state. No performance numbers, no GPU matching, no hot-account APP
  details, no closed-module internals, no customer or employer material.

## Skeleton

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-labelledby="t d">
  <title id="t">Figure 20.1 — One transfer moves value; the total stays the same</title>
  <desc id="d">Two accounts before and after a transfer of 30 ...</desc>
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M0,0 L10,5 L0,10 z" fill="#1f2937"/>
    </marker>
  </defs>
  <rect width="100%" height="100%" fill="#ffffff"/>
  <g font-family="system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="14" fill="#1f2937">
    <rect x="40" y="40" width="200" height="60" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
    <text x="140" y="75" text-anchor="middle">Payer</text>
    <path d="M240,70 H420" stroke="#1f2937" stroke-width="1.5" fill="none" marker-end="url(#arrow)"/>
  </g>
</svg>
```
