#!/usr/bin/env python3
"""Fair line count (one rule for both sides): code lines only, split into DECL (data declarations) and LOGIC (behaviour).

Usage: tools/loc.py UPSTREAM_DIR < tools/loc-slice.txt      original side
       tools/loc.py --spp spp/*.spp                          S++ side

Code line: not blank, not a comment line; import/using/use/package/namespace/require lines are not counted.
Ruby uses # comments (=begin/=end skipped); Go, C#, Java, Rust and S++ use // and /* */; Go import ( ... ) blocks are skipped.

Original side, one spec line per counted range:  KIND PATH[:RANGE[,RANGE...]], RANGE = FIRST-LAST or one LINE   (# starts a comment)
  KIND decl   class/struct/record/enum headers and their fields, properties, attributes, constants, ActiveRecord
              associations/attribute/enum lines, schema or migration column lines the slice reads or writes,
              exception and event types whose S++ counterpart is declared; closing braces/`end` of pure data types.
  KIND logic  signatures and bodies of the methods/functions that carry the translated behaviour (guards,
              validations, calculations, state changes), with their closing braces/`end`.
  Out of scope code (persistence wiring, DI, logging, serialization, API hosts, behaviour not translated) is not listed.
S++ side: every top-level service (check, calculate, query, update, ..., Scenario) and prefab function is LOGIC;
  everything else (domain, Enum, Entity, Role, Contract, const) is DECL. APP files are not counted."""
import re, sys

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
            if re.match(r"(require|require_relative)\s", s): continue
        else:
            if blk:
                if '*/' in s: blk = False; s = s.split('*/', 1)[1].strip()
                else: continue
            if s.startswith('/*'):
                if '*/' not in s: blk = True
                continue
            if not s or s.startswith('//') or s.startswith('*'): continue
            if s.startswith(('import ', 'package ')): continue
            if s.startswith(('using ', 'namespace ', 'use ')) and s.endswith(';') and not s.startswith('using ('): continue
        out.append(l)
    return out

def go_imports(lines):
    """Drop Go import blocks: import ( ... )."""
    out, blk = [], False
    for l in lines:
        s = l.strip()
        if s == 'import (': blk = True; continue
        if blk:
            if s == ')': blk = False
            continue
        out.append(l)
    return out

def read(path):
    return open(path, encoding='utf-8').read().split('\n')

def count(path, ranges=None):
    src = read(path)
    if ranges:
        sel = []
        for a, b in ranges: sel += src[a - 1:b]
        src = sel
    if path.endswith('.go'): src = go_imports(src)
    return len(code_lines(src, path.endswith('.rb')))

SERVICE = re.compile(r"^\s*(prefab\b|(readonly\s+)?Scenario\b|(quantum\s+)?(atomic\s+)?(check|calculate|query|update|insert|delete)\b)")

def spp_split(path):
    decl = logic = 0; depth = 0; kind = None
    for l in code_lines(read(path), False):
        if depth == 0:
            kind = 'logic' if SERVICE.match(l) else 'decl'
        if kind == 'logic': logic += 1
        else: decl += 1
        depth += l.count('{') - l.count('}')
    return decl, logic

def ratio(a, b): return ('%.2f' % (a / b)) if b else '-'

if sys.argv[1] == '--spp':
    td = tl = 0
    for p in sys.argv[2:]:
        d, g = spp_split(p); td += d; tl += g
        print('%5d decl %5d logic  %s' % (d, g, p))
    print('%5d decl %5d logic %5d TOTAL' % (td, tl, td + tl))
else:
    root = sys.argv[1]; tot = {'decl': 0, 'logic': 0}
    for spec in sys.stdin:
        spec = spec.split(' #')[0].strip()
        if not spec or spec.startswith('#'): continue
        kind, path = spec.split(None, 1)
        assert kind in tot, spec
        p, _, r = path.partition(':')
        ranges = [tuple(map(int, (x + '-' + x).split('-')[:2] if '-' not in x else x.split('-'))) for x in r.split(',')] if r else None
        n = count(root + '/' + p, ranges); tot[kind] += n
        print('%5d %-5s %s' % (n, kind, path))
    print('%5d decl %5d logic %5d TOTAL' % (tot['decl'], tot['logic'], tot['decl'] + tot['logic']))
