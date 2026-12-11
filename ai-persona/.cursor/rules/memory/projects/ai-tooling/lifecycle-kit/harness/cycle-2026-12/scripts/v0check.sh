#!/bin/bash
# Re-check the frozen v0 against ref.sha256 (drift = hard stop).
WD="$(cd "$(dirname "$0")/.." && pwd)"
cd "$WD/personas/v0" && shasum -a 256 -c --quiet "$WD/ref.sha256" && echo "v0 digest OK ($(wc -l < "$WD/ref.sha256") files)"
