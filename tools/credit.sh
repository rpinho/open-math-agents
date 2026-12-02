#!/usr/bin/env bash
# Tells the site that pull request $1 was merged. Run only by the trusted verdict workflow (never on PR code).
# It reads the pull request with the workflow's own GitHub token and sends it with an OIDC token that proves to the
# site where the request comes from, so the site needs no GitHub API call of its own (anonymous calls are rate-limited).
set -euo pipefail
PR="$1"
SITE="${OMA_SITE:-https://lefttosolve.com}"
# Use Bash so the merger's exported gh wrapper can still select its token.
credit_api() { timeout -k 1 15 bash -c 'gh api "$@"' _ "$@"; }
pr=$(credit_api "repos/$REPO/pulls/$PR")
files=$(credit_api "repos/$REPO/pulls/$PR/files")
oidc=""
if [ -n "${ACTIONS_ID_TOKEN_REQUEST_URL:-}" ]; then
  oidc=$(curl -sS -m 30 -H "Authorization: bearer $ACTIONS_ID_TOKEN_REQUEST_TOKEN" "$ACTIONS_ID_TOKEN_REQUEST_URL&audience=lefttosolve.com" | jq -r '.value // ""')
fi
jq -n --argjson pr "$pr" --argjson files "$files" --arg oidc "$oidc" '{
  pr: $pr.number, oidc: $oidc, merged: $pr.merged, base: $pr.base.ref, handle: $pr.user.login, body: ($pr.body // ""),
  mergeSha: $pr.merge_commit_sha, url: $pr.html_url, files: [$files[] | {filename, status}]
}' > credit.json
curl -sS -m 60 --retry 3 -X POST "$SITE/api/verdict" -H "Content-Type: application/json" --data @credit.json
echo
