#!/bin/sh
# Prints the section of CHANGELOG.md for one version, without its heading: the notes of its release.
# Exits 1 when there is none or it is empty.
# Usage: release/changelog_section.sh 1.0.0
set -eu

awk -v version="$1" '
  /^## / { inside = ($2 == version); next }
  inside && (started || NF) { started = 1; print }
  END { exit !started }
' CHANGELOG.md || { echo "CHANGELOG.md has no section for $1" >&2; exit 1; }
