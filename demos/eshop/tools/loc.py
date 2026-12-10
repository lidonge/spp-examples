#!/usr/bin/env python3
"""Code lines (non-blank, non-comment) of the original files or line ranges a slice covers, and of the S++ files.
Usage: tools/loc.py UPSTREAM_DIR < tools/loc-slice.txt      spec lines: path | path:FIRST-LAST   (# starts a comment line in the spec)
       tools/loc.py --spp spp/*.spp                          S++ code lines per file
Ruby uses # comments, everything else // and /* */ (C#, Java, Rust, S++); Ruby =begin/=end blocks are skipped."""
import sys

def code_lines(lines, ruby):
    out, blk = [], False
    for l in lines:
        s = l.strip()
        if ruby:
            if s.startswith('=begin'): blk = True; continue
            if blk:
                if s.startswith('=end'): blk = False
                continue
            if not s or s.startswith('#'): continue
        else:
            if blk:
                if '*/' in s: blk = False; s = s.split('*/', 1)[1].strip()
                else: continue
            if s.startswith('/*'):
                if '*/' not in s: blk = True
                continue
            if not s or s.startswith('//') or s.startswith('*'): continue
            if s.startswith(('import ', 'package ', 'using ', 'namespace ')) and s.endswith(';'): continue
        out.append(l)
    return out

def count(path, first=None, last=None):
    src = open(path, encoding='utf-8').read().split('\n')
    if first: src = src[first - 1:last]
    return len(code_lines(src, path.endswith('.rb')))

if sys.argv[1] == '--spp':
    t = 0
    for p in sys.argv[2:]:
        n = count(p); t += n; print('%5d  %s' % (n, p))
    print('%5d  TOTAL' % t)
else:
    root, t = sys.argv[1], 0
    for spec in sys.stdin:
        spec = spec.strip()
        if not spec or spec.startswith('#'): continue
        p, _, r = spec.partition(':')
        n = count(root + '/' + p, *(map(int, r.split('-')) if r else ()))
        t += n; print('%5d  %s' % (n, spec))
    print('%5d  TOTAL' % t)
