#!/usr/bin/env python3
"""Check the book figures and copy chapter figure blocks into the complete manuscript.

  python3 tools/book_figures.py          check (run by website/build_book.py)
  python3 tools/book_figures.py --sync   insert missing chapter figure blocks into complete-manuscript.md, then check

A figure block in a chapter is an image line, a blank line and a caption line:

  ![Figure 20.1 — Caption](../figures/part-04-consistency-and-execution/20-transfer.svg)

  *Figure 20.1 — Caption.*

The manuscript carries the same block with the path relative to book/en (figures/...). Conventions: book/en/figures/README.md.
"""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / 'book/en'
FIGURES = BOOK / 'figures'
MANUSCRIPT = BOOK / 'complete-manuscript.md'
IMAGE = re.compile(r'^!\[(Figure (\d+|[A-I])\.(\d+) — [^\]]+)\]\(([^)\s]+)\)\s*$')
CAPTION = re.compile(r'^\*(Figure (\d+|[A-I])\.(\d+) — .+)\*\s*$')
ANY_IMAGE = re.compile(r'!\[[^\]]*\]\(([^)\s]+)\)')


def chapters():
    entries = json.loads((BOOK / 'translation-map.json').read_text())['sections']
    return [BOOK / entry['english'] for entry in entries]


def figure_pages():
    """The book front page (Figure 0.x, overview) followed by every chapter in reading order."""
    return [BOOK / 'README.md'] + chapters()


def blocks(lines):
    """Yield (index of image line, image match, caption match or None)."""
    for i, line in enumerate(lines):
        m = IMAGE.match(line)
        if m:
            cap = CAPTION.match(lines[i + 2]) if i + 2 < len(lines) and not lines[i + 1].strip() else None
            yield i, m, cap


def check_svg(path, errors):
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding='utf-8')
    head = re.search(r'<svg\b[^>]*>', text)
    if not head:
        errors.append(f'{rel}: not an SVG document')
        return
    if 'viewBox=' not in head.group(0):
        errors.append(f'{rel}: <svg> needs a viewBox')
    vb = re.search(r'viewBox="\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+[\d.]+"', head.group(0))
    if vb and float(vb.group(1)) > 760:
        errors.append(f'{rel}: viewBox wider than 760 (house maximum is about 720)')
    for tag in ('title', 'desc'):
        if not re.search(fr'<{tag}\b[^>]*>[^<]+</{tag}>', text):
            errors.append(f'{rel}: needs a non-empty <{tag}>')
    for bad, label in ((r'<(?:linear|radial)Gradient\b', 'gradients'), (r'<filter\b', 'filters/shadows'),
                       (r'<image\b', 'embedded raster images'), (r'<script\b', 'scripts'),
                       (r'(?:href|src)="(?:https?:)?//', 'external references')):
        if re.search(bad, text):
            errors.append(f'{rel}: house style forbids {label}')
    for size in re.findall(r'font-size(?:="|:\s*)([\d.]+)', text):
        if float(size) < 12:
            errors.append(f'{rel}: font size {size} below 12')
    if re.search(r'XBOD|CBOD', text, re.I):
        errors.append(f'{rel}: forbidden word')


def check():
    errors, referenced = [], {}
    order = figure_pages()
    for path in order:
        rel = path.relative_to(ROOT)
        lines = path.read_text(encoding='utf-8').splitlines()
        seen = []
        for i, m, cap in blocks(lines):
            target = (path.parent / m.group(4)).resolve()
            if not target.is_relative_to(FIGURES.resolve()):
                errors.append(f'{rel}:{i + 1}: figure outside book/en/figures: {m.group(4)}')
            elif not target.is_file():
                errors.append(f'{rel}:{i + 1}: missing figure file {m.group(4)}')
            referenced.setdefault(target, []).append(f'{rel}:{i + 1}')
            if not cap:
                errors.append(f'{rel}:{i + 1}: figure needs a caption line "*Figure N.M — ...*" after one blank line')
            elif cap.group(1).rstrip('.') != m.group(1).rstrip('.'):
                errors.append(f'{rel}:{i + 1}: caption differs from image alt text')
            seen.append((m.group(2), int(m.group(3))))
        for i, line in enumerate(lines):
            for src in ANY_IMAGE.findall(line):
                if not IMAGE.match(line):
                    errors.append(f'{rel}:{i + 1}: image not in figure form "![Figure N.M — caption](../figures/...)": {src}')
        numbers = [n for _, n in seen]
        if numbers != list(range(1, len(numbers) + 1)):
            errors.append(f'{rel}: figure numbers must run 1, 2, 3 ... in order, found {numbers}')
        if len({c for c, _ in seen}) > 1:
            errors.append(f'{rel}: figures carry more than one chapter number')
    for svg in sorted(FIGURES.rglob('*.svg')):
        check_svg(svg, errors)
        if svg.resolve() not in referenced:
            errors.append(f'{svg.relative_to(ROOT)}: figure file not referenced by any chapter')
    for target, where in referenced.items():
        if len(where) > 1:
            errors.append(f'figure used more than once: {", ".join(where)}')
    # The manuscript must carry every chapter figure, with the same caption, in the same order.
    manuscript = MANUSCRIPT.read_text(encoding='utf-8').splitlines()
    expected = []
    for path in order:
        for _, m, _ in blocks(path.read_text(encoding='utf-8').splitlines()):
            expected.append((m.group(1), (path.parent / m.group(4)).resolve()))
    found = []
    for i, m, cap in blocks(manuscript):
        target = (MANUSCRIPT.parent / m.group(4)).resolve()
        if not target.is_file():
            errors.append(f'{MANUSCRIPT.relative_to(ROOT)}:{i + 1}: missing figure file {m.group(4)}')
        if not cap:
            errors.append(f'{MANUSCRIPT.relative_to(ROOT)}:{i + 1}: figure needs a caption line')
        found.append((m.group(1), target))
    if found != expected:
        errors.append(f'{MANUSCRIPT.relative_to(ROOT)}: figures differ from the chapters '
                      f'({len(found)} vs {len(expected)}); run tools/book_figures.py --sync')
    return errors, len(expected)


def paragraph_end(lines, start):
    i = start
    while i + 1 < len(lines) and lines[i + 1].strip():
        i += 1
    return i


def unlinked(line):
    return re.sub(r'\]\([^)\s]*\)', ']()', line)


def sync():
    text = MANUSCRIPT.read_text(encoding='utf-8')
    lines = text.splitlines()
    present = {m.group(1) for _, m, _ in blocks(lines)}
    inserted = 0
    for index, path in enumerate(chapters()):
        chapter = path.read_text(encoding='utf-8').splitlines()
        for i, m, cap in blocks(chapter):
            if m.group(1) in present or not cap:
                continue
            j = i - 1
            while j >= 0 and not chapter[j].strip():
                j -= 1
            anchor = chapter[j]
            start = lines.index(f'<a id="section-{index:02d}"></a>')
            end = next((k for k in range(start + 1, len(lines)) if lines[k].startswith('<a id="section-')), len(lines))
            # The manuscript rewrites relative link targets, so compare lines with link targets removed.
            hits = [k for k in range(start, end) if unlinked(lines[k]) == unlinked(anchor)]
            if len(hits) != 1:
                sys.exit(f'{path.relative_to(ROOT)}:{i + 1}: cannot place figure in manuscript '
                         f'(anchor line found {len(hits)} times in section-{index:02d}): {anchor[:80]}')
            at = paragraph_end(lines, hits[0])
            figure_path = (path.parent / m.group(4)).resolve().relative_to(MANUSCRIPT.parent).as_posix()
            block = ['', f'![{m.group(1)}]({figure_path})', '', chapter[i + 2]]
            lines[at + 1:at + 1] = block
            present.add(m.group(1))
            inserted += 1
    MANUSCRIPT.write_text('\n'.join(lines) + ('\n' if text.endswith('\n') else ''), encoding='utf-8')
    print(f'Inserted {inserted} figure blocks into {MANUSCRIPT.relative_to(ROOT)}')


if __name__ == '__main__':
    if '--sync' in sys.argv:
        sync()
    errors, count = check()
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Checked {count} book figures: files exist, all referenced, captions, house style, manuscript in step.')
