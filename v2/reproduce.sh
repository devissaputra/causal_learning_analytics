#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
: "${OULAD_ZIP:?Set absolute dataset archive path}"
python "$root/tests/check.py"
mkdir -p "$root/run"
cd "$root/run"
python "$root/src/reproduce_primary.py" > primary.log
python "$root/src/reproduce_fff.py" > fff.log
python "$root/src/phase1_remaining.py" > bbb.log
python "$root/tests/check_fresh.py" "$PWD"
