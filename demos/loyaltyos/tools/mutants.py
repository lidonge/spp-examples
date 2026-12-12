#!/usr/bin/env python3
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from difftest import ROOT, compare

MUTANTS = {
    "ignore-tier": ("&& (rule.tier == null || rule.tier == wallet.tier)", ""),
    "newest-tie-first": ("other.opened < lot.opened", "other.opened > lot.opened"),
    "exclude-expiry-boundary": ("lot.expiresOn <= wallet.today)", "lot.expiresOn < wallet.today)"),
    "skip-refund-lot-priority": ("wallet.preferOriginal = true;", "wallet.preferOriginal = false;"),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cases", type=Path)
    parser.add_argument("oracle", type=Path)
    args = parser.parse_args()
    source = (ROOT / "spp/loyalty.spp").read_text()
    scratch = ROOT / ".scratch"
    scratch.mkdir(exist_ok=True)
    for name, (old, new) in MUTANTS.items():
        if source.count(old) != 1:
            raise ValueError(f"Mutation {name} has no unique source anchor")
        with tempfile.TemporaryDirectory(dir=scratch, prefix=f"mutant-{name}.") as folder:
            work = Path(folder)
            variant = work / "loyalty.spp"
            variant.write_text(source.replace(old, new))
            build = work / "build"
            subprocess.run(["tools/build-spp.sh", variant, build], cwd=ROOT, env=os.environ, check=True)
            differences = compare(args.cases, args.oracle, build / "classpath")
            if not differences:
                raise SystemExit(f"Surviving mutant: {name}")
            print(f"Caught {name} with {differences} differences", flush=True)


if __name__ == "__main__":
    main()
