#!/usr/bin/env bash
# Builds the public site into the `site` branch, which Cloudflare (Workers static assets) serves:
# the pages go to public/ and wrangler.jsonc tells `npx wrangler deploy` to serve that folder.
# The source files (src/, build.py, ...) never go to that branch.
#   ./deploy.sh https://presidential-group.skoutioannis.workers.dev/      (or the real domain, ending in /)
set -euo pipefail
SITE="${1:?usage: ./deploy.sh https://your-domain/}"
cd "$(dirname "$0")"
OUT="$(mktemp -d)"
git fetch -q origin site:refs/remotes/origin/site 2>/dev/null || true
if git show-ref -q --verify refs/remotes/origin/site; then
  git worktree add -q "$OUT" -B site origin/site
else
  git worktree add -q --orphan -b site "$OUT"
fi
find "$OUT" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
python3 build.py --site "$SITE" --out "$OUT/public"
cat > "$OUT/wrangler.jsonc" <<'JSON'
{
  "name": "presidential-group",
  "compatibility_date": "2026-11-01",
  "assets": {
    "directory": "./public",
    "html_handling": "auto-trailing-slash",
    "not_found_handling": "404-page"
  }
}
JSON
git -C "$OUT" add -A
git -C "$OUT" commit -q -m "Publish site for $SITE" || echo "nothing changed"
git -C "$OUT" push -q origin site
git worktree remove --force "$OUT"
echo "pushed branch site for $SITE"
