#!/bin/sh
# Fails when published content carries something only one machine knows, or
# when a forked skill lost the notice its licence requires.
#
#   scripts/check.sh            the source tree
#   scripts/check.sh <dir>      an unpacked release, the same way (scan only)
#
# On the source tree it also compiles sweep.py and merge_turn.py and runs tests/*.py, as CI does.
#
# A line that must name a pattern for a generic reason ends with
# `check: allow (<why>)`.
set -eu
root=$(cd "${1:-$(dirname "$0")/..}" && pwd)

PATTERN='daddyshome|/Users/|\.netrc|mtls|homelab|fredericrous/decisions|\bwork\.[a-z][a-z-]+|ADR-[0-9]{4}|~/\.claude/tools/|relais:begin|greenlift:begin'
rc=0
for f in "$root/parts" "$root/README.md" "$root/LICENSE"; do
    [ -e "$f" ] || { echo "check: $f is missing" >&2; exit 2; }
done
# grep exits 1 on no match and 2 on an error; an error must never read as clean.
grc=0
raw=$(grep -rnEIi "$PATTERN" "$root/parts" "$root/README.md" "$root/LICENSE") || grc=$?
if [ "$grc" -ge 2 ]; then
    echo "check: the scan itself failed (grep exit $grc)" >&2
    exit 2
fi
hits=$(printf '%s\n' "$raw" | grep -v 'check: allow (' | grep -v '^$' || true)
if [ -n "$hits" ]; then
    printf '%s\n' "$hits"
    echo "check: machine-specific content above (pattern: $PATTERN)" >&2
    rc=1
fi

# Skills forked from another repository keep its NOTICE.md.
for d in interface interface-review accessibility layout writing motion-design diagnosing-bugs retro; do
    f="$root/parts/workflow/skills/$d/NOTICE.md"
    if [ ! -f "$f" ]; then
        echo "check: $f is missing" >&2
        rc=1
    fi
done

# The source tree also runs the Python tests CI runs; a release has no tests.
if [ "$#" -eq 0 ]; then
    command -v python3 >/dev/null 2>&1 || { echo "check: python3 is missing" >&2; exit 2; }
    # compile() in memory: py_compile would write a __pycache__ into the checkout.
    for script in parts/workflow/skills/worktree-sweep/sweep.py parts/gate/skills/merge-when-green/merge_turn.py; do
        echo "check: compile ${script##*/}"
        python3 -B -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec")' \
            "$root/$script" || rc=1
    done
    echo "check: sh -n retro-weekly"
    sh -n "$root/tools/retro-weekly/retro-weekly" || rc=1
    [ -x "$root/tools/retro-weekly/retro-weekly" ] || { echo "check: retro-weekly is not executable" >&2; rc=1; }
    echo "check: unittest tests/"
    python3 -B -m unittest discover -s "$root/tests" || rc=1
fi
exit "$rc"
