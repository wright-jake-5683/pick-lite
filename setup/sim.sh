#!/usr/bin/env bash
# Runs both simulations without a window and watches the arm: setup/sim.sh [sort] [pick]
cd "$(dirname "$0")/.."
set -m  # otherwise programs in the background ignore the stop signal
source install/setup.bash
result=0
for job in ${*:-sort pick}; do
  log=$(mktemp)
  if [ "$job" = sort ]; then set -- bringup sort.launch.py; else set -- bringup pick.launch.py world:=gazebo window:=false; fi
  ros2 launch "$@" > "$log" 2>&1 &
  started=$!
  echo "== $job"
  python3 src/bringup/test/sim/watch.py "$job" "${LIMIT:-90}" || { result=1; tail -30 "$log" | cut -c1-200; }
  kill -INT $started; wait $started
  pkill -f 'gz sim.*pick_sim/worlds/table.sdf'  # Gazebo's server likes to stay behind
done
exit $result
