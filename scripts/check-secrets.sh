#!/usr/bin/env bash
# Look for keys and tokens in the whole git history (every commit, every branch).
# The repo goes public for Project Hub, and anything ever committed stays visible.
#
#   scripts/check-secrets.sh
#
# Prints only where something was found (commit and file), never the value itself.
# Exit code 1 if anything is found. CI runs it on every PR.
set -euo pipefail
cd "$(dirname "$0")/.."

# name|regex
PATTERNS=(
  "Supabase secret key|sb_secret_[A-Za-z0-9_-]{10,}"
  "JWT (legacy Supabase key, session token)|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}"
  "Telegram bot token|[0-9]{8,10}:AA[A-Za-z0-9_-]{33}"
  "private key|-----BEGIN [A-Z ]*PRIVATE KEY-----"
  "AWS access key|AKIA[0-9A-Z]{16}"
  "Google API key|AIza[0-9A-Za-z_-]{35}"
  "GitHub token|gh[pousr]_[A-Za-z0-9]{36}"
  "Tailscale auth key|tskey-[a-z]+-[A-Za-z0-9-]{10,}"
)
# The publishable key is public by design, but only the placeholder belongs in the repo.
PATTERNS+=("Supabase publishable key (use dashboard/.env.local)|sb_publishable_[A-Za-z0-9_-]{24,}")

found=0
for entry in "${PATTERNS[@]}"; do
  name="${entry%%|*}"
  regex="${entry#*|}"
  # -G: commits whose diff adds or removes a matching line.
  hits=$(git log --all -G"$regex" --format="%h %ad %s" --date=short || true)
  if [ -n "$hits" ]; then
    found=1
    echo "FOUND: $name in:"
    while read -r commit _; do
      files=$(git show --format= --name-only -G"$regex" "$commit" | tr '\n' ' ')
      echo "  $commit  $files"
    done <<< "$hits"
  fi
done

# Files that must never be committed, at any point in history.
banned=$(git log --all --name-only --format= | sort -u | grep -E '(^|/)\.env(\.[a-z]+)?$|(^|/)config\.json$|device-key|outbox\.db$' | grep -v '\.env\.example$' || true)
if [ -n "$banned" ]; then
  found=1
  echo "FOUND: files that should never be committed:"
  echo "$banned" | sed 's/^/  /'
fi

if [ "$found" -eq 0 ]; then
  echo "No secrets found in $(git rev-list --all | wc -l | tr -d ' ') commits."
fi
exit "$found"
