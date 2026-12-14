#!/usr/bin/env python3
"""Write the Markdown and self-contained HTML book exports from book/en and a built website/dist."""
from pathlib import Path
import base64
import re

root = Path(__file__).resolve().parent.parent
exports = root / 'book/exports'
dist = root / 'website/dist'

text = (root / 'book/en/complete-manuscript.md').read_text()


def relink(match):
    label, url = match.group(1), match.group(2)
    if re.match(r'(https?:|mailto:|#|\.\./|/)', url):
        return match.group(0)
    return f'[{label}](../en/{url})'


(exports / 'Role-Oriented-Service-Architecture-en.md').write_text(re.sub(r'\[([^\]]*)\]\(([^)\s]+)\)', relink, text))

page = (dist / 'book/complete-manuscript/index.html').read_text()
page = re.sub(r'<link rel="stylesheet" href="(/[^"]+\.css)">',
              lambda m: '<style>' + (dist / m.group(1).lstrip('/')).read_text() + '</style>', page)
# Figures are embedded so the HTML export stays self-contained.
page = re.sub(r'src="(/book/figures/[^"]+\.svg)"',
              lambda m: 'src="data:image/svg+xml;base64,' + base64.b64encode((dist / m.group(1).lstrip('/')).read_bytes()).decode() + '"', page)
page = re.sub(r'<script src="/[^"]+"[^>]*></script>', '', page)
page = re.sub(r'(href|src)="/(?!/)', r'\1="https://servpp.com/', page)
(exports / 'Role-Oriented-Service-Architecture-en.html').write_text(page)
print('Exported Markdown and HTML book publications')
