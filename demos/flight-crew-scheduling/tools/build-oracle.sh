#!/usr/bin/env bash
# Compile the unmodified upstream entities and constraint provider with the Timefold solver and run them behind oracle/Driver.java.
# Needs JDK 25 (or 21+) and Maven (for the Timefold solver jars); MAVEN_REPO names a local repository (default ~/.m2/repository).
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
up=$root/.scratch/upstream/use-cases/flight-crew-scheduling/src/main/java/org/acme/flightcrewscheduling
out=$root/.scratch/oracle
rm -rf "$out"; mkdir -p "$out/classes" "$out/lib"
mvn -q -B -f oracle/pom.xml -Dmaven.repo.local="${MAVEN_REPO:-$HOME/.m2/repository}" dependency:copy-dependencies -DoutputDirectory="$out/lib"
find oracle/stubs -name '*.java' > "$out/sources"
for f in domain/Airport domain/Employee domain/Flight domain/FlightAssignment domain/FlightCrewScheduleConstraintProperties \
         domain/justification/FlightCrewScheduleJustification solver/FlightCrewScheduleConstraintGroup \
         solver/FlightCrewSchedulingConstraintProvider; do
    echo "$up/$f.java" >> "$out/sources"
done
echo "$root/oracle/Driver.java" >> "$out/sources"
javac -nowarn -proc:none -parameters -cp "$out/lib/*" -d "$out/classes" "@$out/sources"
printf '%s\n' "$out/classes:$out/lib/*" > "$out/classpath"
