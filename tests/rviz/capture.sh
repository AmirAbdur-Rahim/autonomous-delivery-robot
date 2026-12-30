#!/usr/bin/env bash
# Run inside a clean Xvfb display after sourcing the ROS workspace.
set -eo pipefail
mkdir -p results
rm -f results/map.json
export LIBGL_ALWAYS_SOFTWARE=1
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=16
export XDG_RUNTIME_DIR="$(mktemp -d)"
trap 'jobs -pr | xargs -r kill 2>/dev/null || true; rmdir "$XDG_RUNTIME_DIR" 2>/dev/null || true' EXIT

ros2 launch gadr_description display.launch.py rviz:=false >results/model.log 2>&1 &
python3 tools/check_tf.py
ros2 run slam_toolbox async_slam_toolbox_node --ros-args \
  -p use_sim_time:=false -p map_update_interval:=1.0 -p resolution:=0.05 \
  -p minimum_travel_distance:=0.1 -p minimum_time_interval:=0.1 \
  -p min_laser_range:=0.10 -p max_laser_range:=5.9 -p use_map_saver:=false >results/slam.log 2>&1 &
python3 -u tests/rviz/room.py >results/room.log 2>&1 &
fixture=$!

capture() {
    local config=$1 output=$2 pid
    rviz2 -d "$config" >"results/$output.log" 2>&1 &
    pid=$!
    sleep 9
    kill -0 "$pid"
    import -window root "results/$output.png"
    kill -INT "$pid" || true
    wait "$pid" || true
}

capture ros2/gadr_description/rviz/display.rviz model-view
for i in {1..60}; do
    if test -s results/map.json; then break; fi
    kill -0 "$fixture"
    sleep 1
done
test -s results/map.json
cat results/map.json
capture tests/rviz/room.rviz scan-view
kill -0 "$fixture"
python3 tests/rviz/check_render.py
