#!/bin/sh
# Exits 1 unless the tag is annotated, its commit is on origin/main and the Quality workflow
# passed there on exactly that commit.
# Usage: GH_TOKEN=... release/check_release_commit.sh v1.0.0
set -eu

refuse() {
  echo "$1" >&2
  exit 1
}

# the ref itself: actions/checkout may leave a local tag that points straight at the commit
kind=$(git ls-remote origin "refs/tags/$1^{}")
[ -n "$kind" ] || refuse "$1 is not an annotated tag"
commit=$(printf '%s' "$kind" | cut -f1)
[ "$commit" = "$(git rev-parse HEAD)" ] || refuse "$1 is not the commit checked out here"
git merge-base --is-ancestor "$commit" origin/main || refuse "$1 is not on main"
passed=$(gh run list --workflow quality.yml --branch main --event push --commit "$commit" \
  --limit 1 --json conclusion --jq '.[0].conclusion')
[ "$passed" = success ] || refuse "the Quality workflow has not passed on $commit: ${passed:-no run}"
