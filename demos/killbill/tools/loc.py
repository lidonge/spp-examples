#!/usr/bin/env python3
"""Code lines (non-blank, non-comment) of the Java methods the slice covers.
Usage: tools/loc.py KB_SRC < tools/loc-slice.txt ; spec lines: path [method ...] (no method = whole file)."""
import re, sys
root = sys.argv[1]
def code_lines(lines):
    out, inblk = [], False
    for l in lines:
        s = l.strip()
        if inblk:
            if '*/' in s: inblk = False; s = s.split('*/',1)[1].strip()
            else: continue
        if s.startswith('/*'):
            if '*/' not in s: inblk = True
            continue
        if not s or s.startswith('//') or s.startswith('*') or s.startswith(('import ', 'package ')): continue
        out.append(l)
    return out
def method_spans(src, name):
    # every declaration of name( at 4-space indent (overloads included), each up to its closing brace
    spans = []
    for i, l in enumerate(src):
        if re.match(r'^    \S.*\b' + re.escape(name) + r'\(', l) and not l.strip().startswith(('//','*','return')):
            j, depth, seen = i, 0, False
            while j < len(src):
                depth += src[j].count('{') - src[j].count('}')
                if '{' in src[j]: seen = True
                if seen and depth == 0: spans.append(src[i:j+1]); break
                j += 1
    if not spans: raise SystemExit('not found: ' + name)
    return spans
total = 0
for spec in sys.stdin:
    p = spec.split()
    if not p or p[0].startswith('#'): continue
    src = open(root + '/' + p[0]).read().split('\n')
    if len(p) == 1:
        n = len(code_lines(src)); print(f'{n:5d}  {p[0]}  (whole file)'); total += n
    else:
        for m in p[1:]:
            sp = method_spans(src, m); n = sum(len(code_lines(x)) for x in sp); print(f'{n:5d}  {p[0].split("/")[-1]}  {m}' + (f' ({len(sp)} overloads)' if len(sp) > 1 else '')); total += n
print(f'{total:5d}  TOTAL')
