"""Package pinned COBOL and build the allowlist and source cross-references."""

import argparse
from bisect import bisect_right
from collections import Counter
from functools import cache
from html import escape
import json
from pathlib import Path
import re
import subprocess


# These are supplied by CICS and Db2. AWS does not redistribute them.
SYSTEM_INCLUDES = {"DFHAID", "DFHBMSCA", "SQLCA"}
NAME = r"[A-Z0-9][A-Z0-9_-]*"
MEMBER = rf"['\"]?{NAME}['\"]?"
LITERAL = rf"(?:'{NAME}'|\"{NAME}\")"
REFERENCES = re.compile(
    rf"(?<![\w-])(?:COPY\s+(?P<copy>{MEMBER})"
    rf"|EXEC\s+SQL\s+INCLUDE\s+(?P<include>{MEMBER})"
    rf"|(?:CALL\s+|EXEC\s+CICS\s+(?:XCTL|LINK)\s+PROGRAM\s*\(\s*)(?P<program>{LITERAL})"
    rf"|(?:PERFORM\s+|THR(?:U|OUGH)\s+)(?P<paragraph>{NAME}))"
    r"|'(?:''|[^'\n])*'|\"(?:\"\"|[^\"\n])*\"",
    re.IGNORECASE,
)
INLINE_COMMENT = re.compile(r"""'(?:''|[^'])*'|"(?:""|[^"])*"|(?P<comment>\*>.*)""")
LABEL = re.compile(rf"^ {{0,3}}({NAME})(?: +SECTION)?\s*\.\s*$", re.IGNORECASE)


def fixed_lines(source):
    return ["      " + line[6:72] if re.match(r"^[0-9 ]{6}", line)
            else line[:72] for line in source.splitlines()]


def code_lines(lines):
    for line in lines:
        if len(line) < 8 or line[6] in "*/":
            yield ""
            continue
        code = line[7:]
        for match in INLINE_COMMENT.finditer(code):
            if match.group("comment"):
                code = code[:match.start()]
                break
        yield code


def paragraphs(lines, starts_in_procedure=False):
    in_procedure = starts_in_procedure
    labels = {}
    for number, code in enumerate(code_lines(lines), 1):
        if re.match(r"\s*PROCEDURE\s+DIVISION\b", code, re.IGNORECASE):
            in_procedure = True
        match = LABEL.fullmatch(code)
        if in_procedure and match:
            labels.setdefault(match[1].upper(), number)
    return labels


def references(lines):
    code = list(code_lines(lines))
    starts = [0]
    for line in code:
        starts.append(starts[-1] + len(line) + 1)
    for match in REFERENCES.finditer("\n".join(code)):
        kind = match.lastgroup
        if kind is None:
            continue
        offset = match.start(kind)
        number = bisect_right(starts, offset)
        start = offset - starts[number - 1] + 7
        token = match[kind]
        yield kind, token.strip("'\"").upper(), number, start, start + len(token)


def index_members(paths, suffixes):
    index = {}
    for path in paths:
        if path.suffix.lower() in suffixes:
            index.setdefault(path.stem.upper(), []).append(path)
    return index


def resolve(index, name):
    candidates = index.get(name, [])
    if len(candidates) > 1:
        raise ValueError(f"Ambiguous COBOL member {name}: {candidates}")
    return candidates[0] if candidates else None


def write_page(path, name, lines, links, unavailable=False):
    title = f"{name} — {len(lines)} lines" if not unavailable else name
    body = []
    for number, line in enumerate(lines, 1):
        parts = [f'<span id="L{number}" class="source-line"><span class="line-number">{number:4d}  </span>']
        cursor = 0
        for link in links.get(number, []):
            start, end = link["start"], link["end"]
            href = link.get("page", "") + (f'#L{link["target"]}' if "target" in link else "")
            parts.append(escape(line[cursor:start]))
            parts.append(f'<a href="{escape(href)}">{escape(line[start:end])}</a>')
            cursor = end
        parts.extend((escape(line[cursor:]), "</span>"))
        body.append("".join(parts))
    listing = '<pre class="cobol source-code" tabindex="0">' + "".join(body) + "</pre>"
    if unavailable:
        listing = "<p>This system include is supplied by CICS or Db2 and is absent from the AWS CardDemo repository.</p>"
    path.write_text(
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{escape(title)}</title><link rel="stylesheet" href="../../style.css"></head>'
        f'<body class="source-listing"><h1>{escape(title)}</h1>{listing}</body></html>\n',
        encoding="utf-8",
    )


def package(upstream, pin, output, program_paths):
    def git(*args):
        return subprocess.check_output(["git", "-C", upstream, *args])

    @cache
    def read(path):
        return git("show", f"{pin}:{path.as_posix()}")

    @cache
    def lines(path):
        return fixed_lines(read(path).decode("utf-8"))

    candidates = [Path(p) for p in git("ls-tree", "-r", "--name-only", pin, "--", "app").decode().splitlines()]
    includes = index_members(candidates, {".cpy", ".dcl"})
    programs = index_members(candidates, {".cbl"})
    primary = set(program_paths)
    # Include literal callees of the displayed programs when AWS provides them.
    related = {resolve(programs, name) for path in primary for kind, name, *_ in references(lines(path))
               if kind == "program"}
    displayed = {path.name.upper(): path for path in primary | (related - {None})}

    @cache
    def dependencies(path):
        result = Counter()
        for kind, name, *_ in references(lines(path)):
            if kind in {"copy", "include"}:
                member = resolve(includes, name)
                if member is None and name not in SYSTEM_INCLUDES:
                    raise ValueError(f"{path}: missing {kind} {name}")
                result[(name, member)] += 1
        return result

    def expansion(path, stack=()):
        if path in stack:
            raise ValueError(f"Recursive COPY or INCLUDE in {path}")
        total = 0
        for (_, member), occurrences in dependencies(path).items():
            if member is not None:
                total += occurrences * (len(lines(member)) + expansion(member, (*stack, path)))
        return total

    def make_links(path):
        labels = paragraphs(lines(path), path.suffix.lower() != ".cbl")
        imported = {}
        for _, member in dependencies(path):
            if member is not None:
                imported.update({name: (member.name.upper(), number)
                                 for name, number in paragraphs(lines(member), True).items()})
        links = {}
        for kind, name, number, start, end in references(lines(path)):
            link = {"start": start, "end": end}
            if kind in {"copy", "include"}:
                member = resolve(includes, name)
                link["page"] = member.name.upper() if member else name
            elif kind == "program" and f"{name}.CBL" in displayed:
                link["page"] = f"{name}.CBL"
            elif kind == "paragraph" and name in labels:
                link["target"] = labels[name]
            elif kind == "paragraph" and name in imported:
                link["page"], link["target"] = imported[name]
            else:
                continue
            links.setdefault(number, []).append(link)
        return links

    pages = dict(displayed)
    pending = list(displayed.values())
    while pending:
        for name, member in dependencies(pending.pop()):
            page = member.name.upper() if member else name
            if page not in pages:
                pages[page] = member
                if member is not None:
                    pending.append(member)

    listings = output / "listings"
    listings.mkdir(parents=True)
    for name, path in sorted(pages.items()):
        write_page(listings / name, path.name if path else name,
                   lines(path) if path else [], make_links(path) if path else {}, path is None)
        if path:
            dest = output / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(read(path))
    for file in ("LICENSE", "NOTICE"):
        (output / file).write_bytes(read(Path(file)))

    manifest = {"pages": sorted(pages), "programs": {}}
    for path in program_paths:
        manifest["programs"][path.as_posix()] = {
            "links": make_links(path), "copybookLineCount": expansion(path),
            "paragraphs": paragraphs(lines(path)),
            "unavailableIncludes": sorted(name for name, member in dependencies(path) if member is None),
        }
    (output / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream")
    parser.add_argument("pin")
    parser.add_argument("output", type=Path)
    parser.add_argument("programs", type=Path, nargs="+")
    args = parser.parse_args()
    package(args.upstream, args.pin, args.output, args.programs)
