#!/usr/bin/env python3
"""Stage a disposable test project for the unmodified Basic functional runner."""
import argparse
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

MAVEN = "http://maven.apache.org/POM/4.0.0"
ET.register_namespace("", MAVEN)


def source(spp, target):
    target.mkdir(parents=True)
    for path in sorted(spp.iterdir()):
        if path.suffix in (".app", ".phy", ".spp"):
            shutil.copyfile(path, target / path.name)
    # The test-only APP declares the technical request header that every scenario call carries.
    (target / "spptest-header.app").write_text(
        "domain genapp;\n"
        "header spptestRequest { String globalSerialNumber; }\n"
        "header spptestReply { String status; }\n\n"
        "scope {\n    local(in spptestRequest, out spptestReply) {\n    }\n}\n")


def element(parent, name, value=None):
    child = ET.SubElement(parent, f"{{{MAVEN}}}{name}")
    child.text = value
    return child


def project(target, suites):
    pom_file = target / "pom.xml"
    pom = ET.parse(pom_file)
    root = pom.getroot()
    dependencies = root.find(f"{{{MAVEN}}}dependencies")
    for group, artifact, version in (("org.junit.jupiter", "junit-jupiter", "5.10.2"),
                                     ("com.h2database", "h2", "2.2.224")):
        dependency = element(dependencies, "dependency")
        element(dependency, "groupId", group)
        element(dependency, "artifactId", artifact)
        element(dependency, "version", version)
        element(dependency, "scope", "test")
    plugins = root.find(f"{{{MAVEN}}}build/{{{MAVEN}}}plugins")
    plugin = element(plugins, "plugin")
    element(plugin, "groupId", "com.servpp")
    element(plugin, "artifactId", "generator")
    element(plugin, "version", "1.0-SNAPSHOT")
    execution = element(element(plugin, "executions"), "execution")
    element(element(execution, "goals"), "goal", "spptestcompile")
    pom.write(pom_file, encoding="UTF-8", xml_declaration=True)
    test_dir = target / "src/test/spp/genapp"
    test_dir.mkdir(parents=True)
    for path in sorted(suites.glob("*.spptest")):
        shutil.copyfile(path, test_dir / path.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_subparsers(dest="mode", required=True)
    stage_source = mode.add_parser("source")
    stage_source.add_argument("spp", type=Path)
    stage_source.add_argument("path", type=Path)
    stage_project = mode.add_parser("project")
    stage_project.add_argument("path", type=Path)
    stage_project.add_argument("suites", type=Path)
    args = parser.parse_args()
    if args.mode == "source":
        source(args.spp, args.path)
    else:
        project(args.path, args.suites)


if __name__ == "__main__":
    main()
