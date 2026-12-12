#!/usr/bin/env python3
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / ".scratch/upstream/packages/core/src"
SELECTED = {
    "service.ts": (
        "isUniqueViolation", "PointsService.earn", "PointsService.redeem", "PointsService.reverse",
        "PointsService.expire", "PointsService.backfillLotExpiry", "PointsService.expireLots",
        "PointsService.expireInactiveAccounts", "PointsService.lockAccount", "PointsService.consumeLots",
        "PointsService.programHoldDays", "PointsService.programExpiry", "PointsService.ensureAccount",
        "PointsService.idempotentEarn", "PointsService.idempotentResult",
    ),
    "repository.ts": (
        "createRepository.findProgramHoldDays", "createRepository.findProgramExpiry",
        "createRepository.findTxByIdempotencyKey", "createRepository.findTxById",
        "createRepository.findActiveRules", "createRepository.findExpiredLots",
        "createRepository.findActiveAccounts", "createRepository.findLotsWithoutExpiry",
    ),
    "rules.ts": ("evaluateRules", "matchesConditions", "calculateEffectiveAmount"),
    "expiry.ts": ("addMonths", "lotExpiresAt"),
    "ledger.ts": ("applyTxToBalance",),
}


def code_lines(text):
    return sum(bool(line.strip()) and not line.lstrip().startswith("//")
               for line in re.sub(r"/\*[\s\S]*?\*/", "", text).splitlines())


def definition(text, qualified_name):
    name = qualified_name.split(".")[-1]
    if qualified_name.startswith("PointsService."):
        prefix = r"^  (?:private )?(?:async )?"
        suffix = r"^  }$"
    elif qualified_name.startswith("createRepository."):
        prefix = r"^    (?:async )?"
        suffix = r"^    },$"
    else:
        prefix = r"^(?:export )?function "
        suffix = r"^}$"
    return re.search(prefix + name + r"\([\s\S]*?" + suffix, text, re.MULTILINE)[0]


def main():
    print(f"S++ {code_lines((ROOT / 'spp/loyalty.spp').read_text())} spp/loyalty.spp")
    selected_total = whole_total = 0
    for file, names in SELECTED.items():
        text = (UPSTREAM / file).read_text()
        selected = sum(code_lines(definition(text, name)) for name in names)
        whole = code_lines(text)
        selected_total += selected
        whole_total += whole
        print(f"{selected:4} selected, {whole:4} whole  packages/core/src/{file}")
        print(f"    {', '.join(names)}")
    print(f"{selected_total:4} selected, {whole_total:4} whole  total")


if __name__ == "__main__":
    main()
