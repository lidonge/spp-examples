#!/usr/bin/env python3
"""Count the compared upstream definitions, their containing files and the S++ slice."""
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PHP_COUNT = r'''
require '.scratch/vendor/autoload.php';
$definitions = json_decode(stream_get_contents(STDIN), true, flags: JSON_THROW_ON_ERROR);
$files = [];
foreach ($definitions as $class => $methods) {
    foreach ($methods as $method) {
        $ref = new ReflectionMethod("Cbox\\Tax\\$class", $method);
        $file = $ref->getFileName();
        for ($line = $ref->getStartLine(); $line <= $ref->getEndLine(); $line++) {
            $files[$file][$line] = true;
        }
    }
}
foreach ($files as $file => $selected) {
    $code = [];
    $line = 1;
    foreach (token_get_all(file_get_contents($file)) as $token) {
        if (is_array($token)) {
            [$kind, $text, $line] = $token;
        } else {
            $kind = null;
            $text = $token;
        }
        foreach (explode("\n", $text) as $index => $textLine) {
            if (!in_array($kind, [T_COMMENT, T_DOC_COMMENT, T_WHITESPACE, T_OPEN_TAG, T_CLOSE_TAG], true)
                && trim($textLine) !== '') {
                $code[$line + $index] = true;
            }
        }
        $line += substr_count($text, "\n");
    }
    $relative = substr($file, strpos($file, '/src/') + 1);
    echo json_encode([$relative, count(array_intersect_key($code, $selected)), count($code)]), PHP_EOL;
}
'''
DEFINITIONS = {
    r"DefaultTaxCalculator": ["assess", "assessLine", "assessSupply", "assessOrdinarily",
                             "assessUnderRegime", "gateCollection", "registeredToCollect", "applyExemption"],
    r"Regime\EuVatRegime": ["assess", "reverseChargeApplies", "reverseChargeTreatment", "intraCommunityGoods",
                            "sourcingPlace", "generalRulePlace", "qualifiesForOriginSourcing", "taxableCustomer"],
    r"Regime\DestinationTaxRegime": ["assess", "chargeAt", "reverseCharge", "applyRate"],
    r"Regime\Concerns\AppliesTaxRate": ["split", "unroundedTax", "requestedRounding", "treatmentFor"],
    r"RateSource\ResolvesRates": ["resolveRate"],
    r"ValueObjects\TaxRate": ["effectivePercentage", "taxOnNet", "netFromGross", "isZero"],
    r"ValueObjects\TaxExemption": ["appliesTo", "covers", "isValidAt"],
    r"ValueObjects\OssStatus": ["taxesAtDestination"],
    r"Enums\TaxClass": ["placeOfSupplyRule"],
    r"Register\Reader\CategoryMap": ["isGoods", "keyFor"],
    r"Concerns\AssessesOrders": ["assessOrder"],
    r"Concerns\RoundsInvoices": ["roundInvoice", "roundTaxGroups"],
    r"ValueObjects\OrderAssessment": ["net", "tax", "gross", "sum"],
}


def main():
    php = os.environ.get("PHP_BIN", str(ROOT / ".scratch/php"))
    process = subprocess.run([php, "-r", PHP_COUNT], cwd=ROOT, input=json.dumps(DEFINITIONS),
                             text=True, capture_output=True, check=False)
    if process.returncode:
        raise SystemExit(process.stderr)
    rows = sorted(json.loads(row) for row in process.stdout.splitlines())
    print(f"{'Upstream file':54} {'Definitions':>11} {'Whole file':>11}")
    for file, selected, whole in rows:
        print(f"{file:54} {selected:11d} {whole:11d}")
    print(f"{'Upstream total':54} {sum(row[1] for row in rows):11d} {sum(row[2] for row in rows):11d}")
    for file in ("spp/tax.spp", "spp/tax.app"):
        source = re.sub(r"/\*.*?\*/", "", (ROOT / file).read_text(), flags=re.S)
        print(f"{file:54} {sum(bool(line.partition('//')[0].strip()) for line in source.splitlines()):11d}")


if __name__ == "__main__":
    main()
