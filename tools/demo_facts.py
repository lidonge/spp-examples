#!/usr/bin/env python3
"""One source of truth for the "S++ at a glance" fact box of every demo.

Data: demos/facts.json. Renders the Markdown box at the top of demos/<name>/README.md
and the HTML box on the website. `--write` refreshes the README boxes; without it the
tool only checks that every README carries the current box (used by CI).
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / 'demos' / 'facts.json'
BEGIN = '<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->'
END = '<!-- facts:end -->'
GITHUB = 'https://github.com/lidonge/spp-examples/tree/main/demos/'


def load():
    return json.loads(FACTS.read_text(encoding='utf-8'))


def n(value):
    return f'{value:,}'


def rows(name, data):
    """Return the box as a list of (label, text) pairs, plain text."""
    c, d = data['common'], data['demos'][name]
    o, s = d['original'], d['spp']
    if o['system'].startswith('None'):
        original = f'{o["system"]}.'
    else:
        original = f'{o["system"]}, {o["language"]}, {o["licence"]}.'
        if o['lines']:
            original += f' {n(o["lines"])} lines in scope ({o["basis"]}).'
    if o['basis'] == 'physical lines':
        spp = f'{n(s["total"])} physical lines.'
    else:
        spp = f'{n(s["total"])} effective lines: {n(s["declarations"])} declarations, {n(s["logic"])} logic.'
    if d['ratio'] is not None:
        spp += f' S++ is {d["ratio"]:.2f} of the original.'
    spp += ' ' + d['count_note']
    perf = c['performance_pending']
    if d.get('performance') == 'exchange':
        perf = c['performance_exchange'] + ' ' + c['performance_hardware']
    enterprise = c['deployment_enterprise'] + (c['deployment_enterprise_quantum'] if d['quantum'] else '')
    adv = []
    if d['quantum']:
        adv.append(c['advantage_quantum'])
    if d['ratio'] is not None:
        adv.append(f'Concise: {d["ratio"]:.2f} of the original size, with the equivalence evidence above.')
    elif not d['quantum']:
        adv.append('Business rules written once in S++.')
    return [
        ('Original', original),
        ('S++ lines', spp),
        ('Equivalence', d['equivalence'] + '.'),
        ('Performance', perf),
        ('Deployment', c['deployment_community'] + ' ' + enterprise + ' ' + c['deployment_same']),
        ('Advantages', ' '.join(adv)),
    ]


def video_link(d):
    v = d.get('video') or {}
    parts = []
    if v.get('youtube'):
        parts.append(f'[Watch the explainer video](https://www.youtube.com/watch?v={v["youtube"]})')
    if v.get('mp4'):
        mp4 = v['mp4'] if not v['mp4'].startswith('/') else 'https://servpp.com' + v['mp4']
        parts.append(f'[Download the video (mp4)]({mp4})')
    return ' · '.join(parts)


def markdown(name, data):
    lines = [BEGIN, '', '**S++ at a glance**', '', '| | |', '| --- | --- |']
    for label, text in rows(name, data):
        lines.append(f'| {label} | {text.replace("|", "/")} |')
    video = video_link(data['demos'][name])
    if video:
        lines += ['', video]
    lines += ['', END]
    return '\n'.join(lines)


def video_html(d):
    v = d.get('video') or {}
    if not (v.get('youtube') or v.get('mp4')):
        return ''
    out = '<div class="demo-video">'
    if v.get('youtube'):
        yid = html.escape(v['youtube'], quote=True)
        out += (f'<iframe src="https://www.youtube-nocookie.com/embed/{yid}" title="Explainer video" loading="lazy" '
                'allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen '
                'style="width:100%;aspect-ratio:16/9;border:0"></iframe>')
    if v.get('mp4'):
        out += f'<p><a class="link-arrow" href="{html.escape(v["mp4"], quote=True)}">Download the video (mp4)</a></p>'
    return out + '</div>'


def box_html(name, data):
    body = ''.join(f'<tr><th scope="row">{html.escape(l)}</th><td>{html.escape(t)}</td></tr>' for l, t in rows(name, data))
    return (f'<div class="table-wrap demo-facts" role="region" aria-label="S++ at a glance: {html.escape(name)}" tabindex="0">'
            f'<table><caption>S++ at a glance</caption><tbody>{body}</tbody></table></div>' + video_html(data['demos'][name]))


def readme_with_box(text, box):
    pattern = re.compile(re.escape(BEGIN.split(' (')[0]) + r'.*?' + re.escape(END), re.S)
    if pattern.search(text):
        return pattern.sub(lambda m: box, text, count=1)
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if line.startswith('# '):
            return '\n'.join(lines[:i + 1] + ['', box, ''] + lines[i + 1:]).replace('\n\n\n', '\n\n')
    return box + '\n\n' + text


def check(write=False):
    data = load()
    errors = []
    demos = sorted(p.name for p in (ROOT / 'demos').iterdir() if p.is_dir())
    for name in demos:
        if name not in data['demos']:
            errors.append(f'demos/{name}: no entry in demos/facts.json')
            continue
        d = data['demos'][name]
        if d['ratio'] is not None and d['original']['lines'] and d['spp']['total'] > d['original']['lines'] and d['original']['basis'] != 'physical lines':
            errors.append(f'demos/{name}: S++ is longer than the original; do not publish')
        readme = ROOT / 'demos' / name / 'README.md'
        text = readme.read_text(encoding='utf-8')
        new = readme_with_box(text, markdown(name, data))
        if new != text:
            if write:
                readme.write_text(new, encoding='utf-8')
            else:
                errors.append(f'demos/{name}/README.md: S++ at a glance box missing or out of date (run tools/demo_facts.py --write)')
    for name in data['demos']:
        if name not in demos:
            errors.append(f'demos/facts.json: unknown demo {name}')
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    errors = check(parser.parse_args().write)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print('Every demo README carries the current S++ at a glance box.')
