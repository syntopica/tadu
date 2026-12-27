#!/usr/bin/env bash
# Uses an installed tadu the way a new user does, on the system it runs on.
# Usage: .github/scripts/smoke.sh   (needs tadu, git and curl on PATH)
set -euo pipefail

export GIT_AUTHOR_NAME=Ana GIT_AUTHOR_EMAIL=ana@example.com
export GIT_COMMITTER_NAME=Ana GIT_COMMITTER_EMAIL=ana@example.com
work=$(mktemp -d)
cd "$work"
git init -q shop
cd shop

expect() { # expect TEXT COMMAND...: the command succeeds and prints TEXT
  local text=$1 out
  shift
  out=$("$@" 2>&1) || { printf 'failed: %s\n%s\n' "$*" "$out"; exit 1; }
  grep -qF -- "$text" <<<"$out" || { printf 'no "%s" from: %s\n%s\n' "$text" "$*" "$out"; exit 1; }
}

tadu --version
expect "tadu.json: created" tadu init --write
expect "wrote" tadu add --title "Reject duplicate webhook deliveries" --type bug --kind task --priority high --write
expect "wrote" tadu add --title "¿Ask for a phone number?" --kind decision --write
git add -A && git commit -qm "Add the first tasks"
expect "Reject duplicate webhook deliveries" tadu next
expect "¿Ask for a phone number?" tadu inbox
expect "closed" tadu close --match "duplicate webhook" --evidence "tests pass" --write
git add -A && git commit -qm "Close the webhook task"
id=$(basename .tadu/closed/*.json .json)
expect "webhook" tadu show "$id" --history
expect "$id" tadu reopen "$id" --reason "It came back" --write
expect "closed" tadu close --id "$id" --evidence "fixed again" --write
git add -A && git commit -qm "Close it again"
expect "Closed (1)" tadu changes
expect '"done"' tadu list --history --json
tadu doctor .

# As Git for Windows checks files out.
git clone -q -c core.autocrlf=true "$work/shop" "$work/clone"
cd "$work/clone"
expect "would rewrite 0 files" tadu fmt
expect "closed" tadu close --match "phone number" --decided "Only for deliveries" --write
tadu doctor .
git add -A && git commit -qm "Decide about the phone number"
expect "1 file changed" git show --stat --format= HEAD

git init -q "$work/old"
cd "$work/old"
expect "TODO.md: created" tadu init --format 1 --write
expect "added" tadu add --title "Write the guide" --category Docs --write
git add -A && git commit -qm "Start a Markdown backlog"
expect "wrote 1 open" tadu migrate --write
expect "Write the guide" tadu list
tadu sync --write >/dev/null
tadu doctor .
git add -A && git commit -qm "Use task files"
expect "moved" tadu move "$(basename .tadu/open/*.json .json)" --to "$work/shop" --category general --write
expect "Write the guide" tadu list "$work/shop"

cd "$work/shop"
expect "wrote" tadu fact init --write
expect "" tadu fact list
tadu doctor .
call='{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"inbox","arguments":{}}}'
expect "phone number" tadu mcp <<<"$call"
expect "Write the guide" tadu prime

PYTHONUNBUFFERED=1 tadu board --port 0 >"$work/board.log" 2>&1 &
board=$!
trap 'kill "$board" 2>/dev/null || true' EXIT
url=
for _ in $(seq 50); do
  url=$(grep -oE 'http://127[^ ]+' "$work/board.log" | head -1 || true)
  [ -n "$url" ] && break
  sleep 0.2
done
expect "<title>" curl -fsSL -c "$work/cookies" -b "$work/cookies" "$url"
echo "smoke: everything works"
