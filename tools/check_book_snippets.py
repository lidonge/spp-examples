#!/usr/bin/env python3
"""Compile every SPP, APP and PHY code block of the English book with the S++ compiler.

Most book blocks are excerpts. tools/book_snippet_contexts.py gives each excerpt the declarations
it needs (a prelude) or a wrapper; a block that starts with `domain` is compiled as a whole file.
The compiler is the `spp-basic` CLI jar of a built S++ SDK (JDK 25):

    python3 tools/check_book_snippets.py --jar path/to/spp-basic-cli.jar [--only N] [--list]

Exit status is the number of blocks that do not compile. A context with 'skip': '<reason>' (an S++ Enterprise example) is reported and not compiled; one with 'reject': '<CODE>' shows rejected code and must fail with that diagnostic. This check needs the SDK, so it is run by
the book maintainer before a release and is not part of the Python-only CI job.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_snippet_contexts import CONTEXTS  # noqa: E402

BASIC_ROOT = ''
FENCE = re.compile(r'^```(spp|app|phy)\n(.*?)^```', re.S | re.M)


def blocks():
    book = ROOT / 'book/en'
    files = sorted(book.glob('part-*/*.md')) + sorted((book / 'appendices').glob('*.md'))
    files += sorted((book / 'quickstarts').glob('*.md'))
    for path in files:
        text = path.read_text()
        for number, match in enumerate(FENCE.finditer(text)):
            yield f'{path.name}#{number}', path.relative_to(book).as_posix(), match.group(1), match.group(2)


def squash(text):
    return re.sub(r'\s+', '', text)


COMMENT = re.compile(r'//[^\n]*|/\*.*?\*/', re.S)


def corpus(roots):
    """The compiled sources, comments removed and whitespace squashed, one string per file."""
    files = []
    for root in roots:
        for path in sorted(Path(root).rglob('*')):
            if path.suffix in ('.spp', '.app', '.phy') and path.is_file():
                files.append(squash(COMMENT.sub(' ', path.read_text(errors='replace'))))
    return files


def found_in(code, files, by_line=False):
    """True when the block is an ordered excerpt of one compiled file: comments and `/* ... */` gaps split it
    into pieces, and with by_line every line is a piece (an excerpt that leaves out lines in between)."""
    stripped = [COMMENT.sub('\n', code)] if by_line else COMMENT.split(code)
    pieces = [squash(piece) for text in stripped for piece in (text.splitlines() if by_line else [text]) if squash(piece)]
    for text in files:
        at = 0
        for piece in pieces:
            at = text.find(piece, at)
            if at < 0:
                break
            at += len(piece)
        else:
            return True
    return False


def assemble(key, lang, code, library=None):
    """Return {extension: text} for one block, using its context."""
    context = CONTEXTS.get(key, {})
    files = {'spp': context.get('spp', ''), 'app': context.get('app', ''), 'phy': context.get('phy', '')}
    domain = context.get('domain', 'bk')
    for sibling in context.get('siblings', []):
        other_lang, other_code = (library or {})[sibling]
        files[other_lang] = (files[other_lang] + '\n' if files[other_lang] else '') + other_code
    whole = re.match(r'\s*domain\s+(\w+)\s*;', code)
    if whole:
        files[lang] = code
        # sibling files of a whole-file block must use the same domain name
        for other in ('spp', 'app', 'phy'):
            if other != lang and files[other]:
                files[other] = re.sub(r'^domain\s+\w+\s*;', f'domain {whole.group(1)};', files[other], count=1)
        out = {ext: text for ext, text in files.items() if text}
        out.update(context.get('extra', {}))
        return out
    for before, after in context.get('rewrite', []):
        code = code.replace(before, after)
    wrap = context.get('wrap')
    body = wrap.replace('{code}', code) if wrap else code
    files[lang] = (files[lang] + '\n' if files[lang] else '') + body
    out = {}
    for ext, text in files.items():
        if text:
            out[ext] = text if re.match(r'\s*domain\s', text) else f'domain {domain};\n{text}'
    out.update(context.get('extra', {}))
    return out


def compile_block(jar, java, key, lang, code, environment, library=None):
    work = Path(tempfile.mkdtemp(prefix='book-snippet-'))
    try:
        demo = CONTEXTS.get(key, {}).get('demo')
        if demo:
            # compile the excerpt inside a copy of a real demo, so that it sees the demo's declarations
            shutil.copytree(ROOT / demo, work, dirs_exist_ok=True)
        base = CONTEXTS.get(key, {}).get('basic')
        if base:
            # the same, inside a copy of a test source directory of the S++ Basic checkout (--basic-root)
            shutil.copytree(Path(BASIC_ROOT) / base, work, dirs_exist_ok=True)
        names = CONTEXTS.get(key, {}).get('files', {})
        for name, text in assemble(key, lang, code, library).items():
            (work / (names.get(name) or (name if '.' in name else f'bk.{name}'))).write_text(text)
        command = [java, '-jar', jar, 'check', '--source', str(work)]
        if environment:
            command += ['--environment', environment]
        done = subprocess.run(command, capture_output=True, text=True)
        lines = [l.strip() for l in (done.stdout + done.stderr).splitlines() if l.strip() and not l.lstrip().startswith(('[warn]', '{', 'at ', 'Caused')) ]
        ok = done.returncode == 0 and '"ok":true' in done.stdout
        reject = CONTEXTS.get(key, {}).get('reject')
        if reject:  # a block that shows rejected code: it must fail with exactly this diagnostic
            ok = not ok and reject in done.stdout + done.stderr
        return ok, '\n'.join(lines[:8]) or (done.stdout + done.stderr)[-600:]
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--jar', default='')
    parser.add_argument('--java', default='java')
    parser.add_argument('--only', help='substring of the block key, for example 16-calculation')
    parser.add_argument('--excerpt-root', action='append', default=[], help='directory of compiled sources; a block found verbatim in it counts as verified')
    parser.add_argument('--basic-root', default='', help='checkout of spp-basic, for the excerpts that extend its test sources')
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--json', help='write results here')
    args = parser.parse_args()
    global BASIC_ROOT
    BASIC_ROOT = args.basic_root
    results = []
    failed = 0
    text = corpus(args.excerpt_root)
    library = {key: (lang, code) for key, _, lang, code in blocks()}
    for key, relative, lang, code in blocks():
        if args.only and args.only not in key:
            continue
        if args.list:
            print(key, lang, len(code.splitlines()))
            continue
        skip = CONTEXTS.get(key, {}).get('skip')
        if skip:
            results.append({'key': key, 'lang': lang, 'ok': True, 'how': 'skipped', 'reason': skip})
            print(f'skip {key} [{lang}] ({skip})')
            continue
        if not CONTEXTS.get(key, {}).get('compile') and found_in(code, text, CONTEXTS.get(key, {}).get('by_line', False)):
            results.append({'key': key, 'lang': lang, 'ok': True, 'how': 'excerpt'})
            print(f'ok   {key} [{lang}] (verbatim excerpt of compiled source)')
            continue
        ok, detail = compile_block(args.jar, args.java, key, lang, code, CONTEXTS.get(key, {}).get('environment'), library)
        results.append({'key': key, 'lang': lang, 'ok': ok})
        print(('ok   ' if ok else 'FAIL ') + f'{key} [{lang}]')
        if not ok:
            failed += 1
            print('     ' + detail.replace('\n', '\n     '))
    total = len(results)
    print(f'{total - failed}/{total} blocks compile')
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=1))
    return failed


if __name__ == '__main__':
    sys.exit(min(main(), 125))
