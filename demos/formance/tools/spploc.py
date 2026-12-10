#!/usr/bin/env python3
"""Code lines of S++/APP/PHY/XML files: not blank, not comment-only (// for spp/app/phy, <!-- --> for xml). Also splits .spp into
declarations (Entity/Role/Contract/Enum/const/take/atomic declarations without body) and logic (calculate/check/quantum update/Scenario bodies)."""
import sys, re
tot = {}
for f in sys.argv[1:]:
    code = decl = 0; depth = 0; in_logic = False; in_xml_comment = False
    for line in open(f):
        t = line.strip()
        if f.endswith(".xml"):
            if in_xml_comment:
                if "-->" in t: in_xml_comment = False
                continue
            if t.startswith("<!--"):
                if "-->" not in t: in_xml_comment = True
                continue
        if not t or t.startswith("//"): continue
        code += 1
        if f.endswith(".spp"):
            if depth == 0: in_logic = bool(re.match(r"(atomic (calculate|check)|quantum update|(readonly )?Scenario)", t))
            if not in_logic: decl += 1
            depth += t.count("{") - t.count("}")
    print("%-60s code %4d%s" % (f, code, ("  declarations %d  logic %d" % (decl, code - decl)) if f.endswith(".spp") else ""))
