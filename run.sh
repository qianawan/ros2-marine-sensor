#!/bin/sh
set -eu
mode=${1:-reliable}
case "$mode" in reliable|best_effort) ;; *) echo 'Use reliable or best_effort'; exit 2;; esac
dir=$(mktemp -d "$PWD/results-$mode-XXXXXX")
echo "$dir"
docker run --rm --network none -e QOS="$mode" -e SKIP="${SKIP:-0.1}" -e SEED=42 -v "$dir:/ws/results" --entrypoint bash marine-qw:review -c '
source /opt/ros/jazzy/setup.bash && source install/setup.bash || exit 1
timeout --foreground -s INT 14 ros2 launch marine_sensor_comm demo.launch.py
code=$?
[ "$code" = 124 ] || exit "$code"'
python3 -B compare.py "$dir"
