#!/usr/bin/env python3
"""Check publication boundaries and local Markdown file targets without the private SDK."""
from pathlib import Path
import re
from urllib.parse import unquote,urlsplit
from check_english_demo_docs import violations

ROOT=Path(__file__).resolve().parent.parent
site_markdown=(
 ROOT/'website/articles',
 ROOT/'website/policies',
 ROOT/'website/walkthroughs',
 ROOT/'website/partners',
 ROOT/'website/releases',
 ROOT/'book/en/quickstarts',
)
errors=violations(ROOT)
ignored={'.git','target','__pycache__','.venv'}
files=[p for p in ROOT.rglob('*') if p.is_file() and not ignored.intersection(p.relative_to(ROOT).parts) and not p.is_relative_to(ROOT/'website/dist')]
for p in files:
 rel=p.relative_to(ROOT)
 if p.suffix.lower()=='.cob' and rel.parts[:3]==('demos','carddemo','oracle'):
  pass  # our own GnuCOBOL oracle stubs/drivers for the public AWS CardDemo sample (Apache-2.0); no customer COBOL
 elif p.suffix.lower() in {'.cbl','.cob','.cpy','.pem','.key','.jks','.p12','.mv.db','.sqlite','.rdb','.jar','.class'}:
  errors.append(f'Excluded file type: {rel}')
 if p.name in {'.env','.git-credentials'}:
  errors.append(f'Local credential file: {rel}')
 if p.suffix in {'.md','.py','.sh','.json','.yml','.yaml','.properties','.xml','.spp','.app','.phy','.enum','.js','.html','.css','.svg'}:
  text=p.read_text()
  if re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',text):
   errors.append(f'Private key material: {rel}')
  if re.search(r'gh[pousr]_[A-Za-z0-9]{30,}',text):
   errors.append(f'GitHub credential material: {rel}')
 if p.suffix=='.md':
  # Fenced code blocks show Markdown examples, not links.
  for href in re.findall(r'\]\(([^)]+)\)',re.sub(r'^ *```.*?^ *```',' ',p.read_text(),flags=re.S|re.M)):
   parsed=urlsplit(href)
   if parsed.scheme or parsed.netloc or not parsed.path:continue
   path=unquote(parsed.path.split(' "',1)[0])
   # These pages use public site routes, checked after rendering by check_site.py.
   if path.startswith('/') and any(p.is_relative_to(section) for section in site_markdown):continue
   # Pinned SDK manual inputs are checksum-verified copies; their rendered links are checked by check_site.py.
   if p.is_relative_to(ROOT/'website/manuals/inputs'):continue
   if not (p.parent/path).resolve().exists():
    errors.append(f'{rel}: missing local link {href}')
for private in ['generator','lang','appframe','appframe-seata']:
 if (ROOT/private).exists():errors.append(f'Private toolchain directory included: {private}')
if 'All rights reserved' not in (ROOT/'book/COPYRIGHT.md').read_text():errors.append('Missing book reserved-rights notice')
if 'does not apply to `book/`' not in (ROOT/'LICENSE').read_text():errors.append('Missing code/book license boundary')
if errors:raise SystemExit('\n'.join(errors))
print(f'Checked {len(files)} public source files, Markdown targets and book/code license boundaries.')
