#!/bin/sh
# Prints the section of CHANGELOG.md for one version, without its heading: the notes of its release.
# A wrapped paragraph becomes one line, since GitHub breaks a release's lines where the text does.
# Exits 1 when there is no section or it is empty.
# Usage: release/changelog_section.sh 1.0.0
set -eu

awk -v version="$1" '
  /^## / { inside = ($2 == version); next }
  !inside || (!found && !NF) { next }
  { found = 1; fence = ($0 ~ /^ *```/); starts = (!NF || code || fence || $0 ~ /^#|^ *(- |[|])/) }
  fence { code = !code }
  starts { if (open) print ""; printf "%s", $0; open = 1; whole = (!NF || code || fence || /^#/); next }
  { if (whole) print ""; else if (open) { sub(/^ +/, ""); printf " " }
    printf "%s", $0; open = 1; whole = 0 }
  END { if (open) print ""; exit !found }
' CHANGELOG.md || { echo "CHANGELOG.md has no section for $1" >&2; exit 1; }
