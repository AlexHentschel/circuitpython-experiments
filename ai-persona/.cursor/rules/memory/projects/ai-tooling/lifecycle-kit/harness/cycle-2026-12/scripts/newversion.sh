#!/bin/bash
# Copy-forward: personas/v<k-1> -> personas/v<k>. Never overwrites an existing version; never deletes.
set -euo pipefail
WD="$(cd "$(dirname "$0")/.." && pwd)"
prev="$1"; next="$2"
[ -d "$WD/personas/$prev" ] || { echo "no $prev"; exit 1; }
[ -e "$WD/personas/$next" ] && { echo "$next exists; refusing"; exit 1; }
cp -Rp "$WD/personas/$prev" "$WD/personas/$next"
echo "copied $prev -> $next"
