#!/usr/bin/env python3
"""Prepare a generated project for `spp test`: JUnit and H2 test dependencies, the spptestcompile goal, and the .spptest files.
usage: stage_spptest.py PROJECT_DIR SUITES_DIR"""
import shutil, sys
import xml.etree.ElementTree as ET
from pathlib import Path
M = "http://maven.apache.org/POM/4.0.0"
ET.register_namespace("", M)
project, suites = Path(sys.argv[1]), Path(sys.argv[2])
def el(parent, name, value=None):
    child = ET.SubElement(parent, "{%s}%s" % (M, name)); child.text = value; return child
tree = ET.parse(project / "pom.xml"); root = tree.getroot()
deps = root.find("{%s}dependencies" % M)
for g, a, v in (("org.junit.jupiter", "junit-jupiter", "5.10.2"), ("com.h2database", "h2", "2.2.224")):
    d = el(deps, "dependency"); el(d, "groupId", g); el(d, "artifactId", a); el(d, "version", v); el(d, "scope", "test")
plugin = el(root.find("{%s}build/{%s}plugins" % (M, M)), "plugin")
el(plugin, "groupId", "com.servpp"); el(plugin, "artifactId", "generator"); el(plugin, "version", "1.0-SNAPSHOT")
el(el(el(el(plugin, "executions"), "execution"), "goals"), "goal", "spptestcompile")
tree.write(project / "pom.xml", encoding="UTF-8", xml_declaration=True)
dest = project / "src/test/spp/medusa"; dest.mkdir(parents=True)
for f in sorted(suites.glob("*.spptest")): shutil.copyfile(f, dest / f.name)
