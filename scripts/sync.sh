#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha=$(git rev-parse refs/heads/main)
for remote in origin mirror; do
  git push --dry-run "$remote" "$sha:refs/heads/main"
done
for remote in origin mirror; do
  git push "$remote" "$sha:refs/heads/main"
done
for remote in origin mirror; do
  test "$(git ls-remote "$remote" refs/heads/main | cut -f1)" = "$sha"
done
echo "Both main branches match $sha"
