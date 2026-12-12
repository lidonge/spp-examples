#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
pin=3e6c39c3757b67393ff9447178771ad81354f281
tag=v2.8.9
upstream="$PWD/.scratch/upstream"
base="https://raw.githubusercontent.com/Kamra-PMS/kamra-pms/$pin"
files=(license.txt kamra/api.py kamra/booking_requests.py kamra/kamra/doctype/reservation/reservation.py kamra/folio.py kamra/ledger.py kamra/pricing.py kamra/reservation_state.py kamra/siu/availability.py)
mkdir -p "$upstream/kamra/siu" "$upstream/kamra/kamra/doctype/reservation"
pids=()
for path in "${files[@]}"; do
    (
        if [[ ! -s "$upstream/$path" ]]; then
            curl --fail --silent --show-error --location --retry 2 --max-time 90 \
                "$base/$path" -o "$upstream/$path.download"
            mv "$upstream/$path.download" "$upstream/$path"
        fi
    ) &
    pids+=("$!")
done
failed=0
for pid in "${pids[@]}"; do
    wait "$pid" || failed=1
done
(( failed == 0 ))
(cd "$upstream" && sha256sum --check --quiet "$OLDPWD/oracle/upstream.sha256")
printf 'Kamra %s %s (%s)\n' "$tag" "$pin" "$upstream"
