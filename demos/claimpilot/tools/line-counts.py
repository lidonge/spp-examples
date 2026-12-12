#!/usr/bin/env python3
"""Count nonblank, non-comment source lines for named Java definitions and S++."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
JAVA = ROOT / ".scratch/upstream/src/main/java/com/claimpilot"
SOURCES = {
    "rating": {
        "product/domain/rating/RatingEngine.java": ["public static RatingEngine standard", "public Premium price"],
        "product/domain/rating/HealthRating.java": ["public List<RatingStep> chain", "private static RatingStep requireAge"],
        "product/domain/rating/MotorRating.java": ["private static final int[] NCB", "public List<RatingStep> chain",
                                                    "static int ncbPercent", "private static RatingStep noClaimBonus"],
        "product/domain/rating/Steps.java": ["static RatingStep base", "static RatingStep bandFactors",
                                            "static RatingStep categoryFactors", "static RatingStep riders",
                                            "static RatingStep minimum", "static BigDecimal pct"],
        "product/domain/rating/RatingContext.java": ["public void set", "public void multiply"],
        "product/domain/rating/RatingInput.java": ["public RatingInput {"],
        "product/domain/Band.java": ["boolean openEnded"],
        "product/domain/BandTable.java": ["public BigDecimal lookup"],
    },
    "endorsement": {
        "policy/domain/EndorsementPlan.java": ["private static final BigDecimal YEAR_SECONDS", "public static EndorsementPlan plan"],
        "policy/domain/EndorsementChange.java": ["public EndorsementChange {", "private static Set<String> sorted", "public RatingInput applyTo"],
        "policy/domain/PolicyVersion.java": ["public boolean current", "public PolicyVersion segment"],
    },
    "claim": {
        "claim/domain/Triage.java": ["public static TriageResult decide"],
        "claim/domain/Claim.java": ["public Claim startTriage", "public Claim triaged", "public Claim assessed",
                                    "public Claim investigate", "public Claim approved", "public Claim settled",
                                    "private Claim with("],
        "claim/domain/ClaimStatus.java": ["static {", "public boolean canMoveTo", "public ClaimStatus moveTo",
                                         "public boolean open", "public boolean payable"],
        "claim/application/ClaimService.java": ["public ClaimView settle(", "private PaymentGateway.Result settleOnce"],
        "payment/application/PaymentService.java": ["public PaymentGateway.Result payout"],
    },
}

TOKENS = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'')


def count(text):
    clean = TOKENS.sub(lambda match: "\n" * match[0].count("\n") if match[0].startswith("/") else match[0], text)
    return sum(bool(line.strip()) for line in clean.splitlines())


def definitions(source, names):
    code = TOKENS.sub(lambda match: re.sub(r"[^\n]", " ", match[0]), source)
    for name in names:
        matches = list(re.finditer(r"^ *" + re.escape(name), code, re.MULTILINE))
        if len(matches) != 1:
            raise ValueError(f"{name}: expected one source declaration, found {len(matches)}")
        start = matches[0].start()
        if name.startswith("private static final "):
            yield source[start:code.index(";", start) + 1]
            continue
        opening = code.index("{", start)
        depth = 0
        for pos in range(opening, len(code)):
            char = code[pos]
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    yield source[start:pos + 1]
                    break
        else:
            raise ValueError(f"unclosed definition {name}")


def main():
    totals = [0, 0, 0]
    for unit, files in SOURCES.items():
        selected = whole = 0
        for path, names in files.items():
            source = (JAVA / path).read_text()
            file_selected = sum(count(definition) for definition in definitions(source, names))
            file_whole = count(source)
            selected += file_selected
            whole += file_whole
            print(f"  {path} selected={file_selected} whole={file_whole}")
        spp = count((ROOT / "spp" / f"{unit}.spp").read_text())
        print(f"{unit} spp={spp} selected={selected} whole={whole}")
        totals = [old + new for old, new in zip(totals, (spp, selected, whole), strict=True)]
    print("total spp={} selected={} whole={}".format(*totals))


if __name__ == "__main__":
    main()
