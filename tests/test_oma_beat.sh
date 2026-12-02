#!/usr/bin/env bash
# Exercise overlapping heartbeats without a live desk.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -r -- "$T"' EXIT
mkdir -p "$T"/{tools,bin,.oma/leases}
cp "$ROOT/tools/oma.sh" "$T/tools/"
for problem in settled expired active; do
  printf '%s\n' "$problem" > "$T/.oma/leases/$problem"
done
cat > "$T/bin/curl" <<'EOF'
#!/usr/bin/env bash
set -eu
output= format= url=
while [ "$#" -gt 0 ]; do
  case "$1" in
    -o) output="$2"; shift ;;
    -w) format="$2"; shift ;;
    */api/desk/beat\?*) url="$1" ;;
  esac
  shift
done
case "${url%%&*}" in
  *'?lease=settled') code=410; body='{"status":"settled"}' ;;
  *'?lease=expired') code=410; body='{"status":"expired"}' ;;
  *'?lease=active') code=200; body='{"role":"lead","last_note":12}' ;;
  *) exit 1 ;;
esac
if [ -n "$output" ]; then printf '%s' "$body" > "$output"; else printf '%s' "$body"; fi
if [[ "${url%%&*}" == *'?lease=settled' ]]; then
  # Complete the other heartbeat after writing the first response and before its caller reads it.
  bash tools/oma.sh beat expired > expired.log || [ "$?" -eq 3 ]
fi
printf '%b' "${format//\%\{http_code\}/$code}"
EOF
chmod +x "$T/bin/curl"
export PATH="$T/bin:$PATH" OMA_SITE=http://desk.test
cd "$T"

RC=0
OUT="$(bash tools/oma.sh beat settled)" || RC=$?
if [[ "$RC" != 3 || "$OUT" != 'STOP: settled'* || -e .oma/leases/settled ]]; then
  printf 'FAIL settled heartbeat (exit %s): %s\n' "$RC" "$OUT"
  exit 1
fi
grep -q 'expired' expired.log
echo 'PASS concurrent 410 heartbeats keep their own lease status'

OUT="$(bash tools/oma.sh beat active)"
[[ "$OUT" == ok* ]]
echo 'PASS successful heartbeat reports success'
