#!/bin/bash
# Build the oracle driver: the unmodified Ordering.Domain sources plus MediatR 13.1.0 from nuget.org. Needs the .NET 11 SDK.
set -e
cd "$(dirname "$0")/.."
tools/fetch-upstream.sh; . tools/env.sh
cd oracle/driver && dotnet build -c Release 2>&1 | tail -3
