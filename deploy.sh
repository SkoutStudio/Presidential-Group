#!/usr/bin/env bash
# Builds the public site into the `site` branch, which Cloudflare (Workers static assets) serves:
# the pages go to public/ and wrangler.jsonc tells `npx wrangler deploy` to serve that folder.
# The source files (src/, build.py, ...) never go to that branch.
#   ./deploy.sh https://presidentialgroup.gr/
#   REDIRECT_HOSTS="www.presidentialgroup.gr presidential-group.skoutioannis.workers.dev" ./deploy.sh https://presidentialgroup.gr/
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
# Small worker in front of the static files: sends the www host (and any host in
# REDIRECT_HOSTS) to the main domain with a 301, and serves the files otherwise.
HOST="$(python3 -c 'import sys,urllib.parse;print(urllib.parse.urlparse(sys.argv[1]).hostname)' "$SITE")"
REDIRECT_HOSTS="${REDIRECT_HOSTS:-www.$HOST presidential-group.skoutioannis.workers.dev}"
python3 - "$HOST" "$REDIRECT_HOSTS" > "$OUT/worker.js" <<'PY'
import json, sys
host, extra = sys.argv[1], sys.argv[2].split()
print(f"""const MAIN = {json.dumps(host)};
const REDIRECT = new Set({json.dumps(extra)});
export default {{
  async fetch(request, env) {{
    const url = new URL(request.url);
    if (REDIRECT.has(url.hostname)) {{
      url.protocol = "https:"; url.hostname = MAIN; url.port = "";
      return Response.redirect(url.toString(), 301);
    }}
    return env.ASSETS.fetch(request);
  }}
}};""")
PY
cat > "$OUT/wrangler.jsonc" <<'JSON'
{
  "name": "presidential-group",
  "compatibility_date": "2026-11-01",
  "main": "worker.js",
  "assets": {
    "directory": "./public",
    "binding": "ASSETS",
    "run_worker_first": true,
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
