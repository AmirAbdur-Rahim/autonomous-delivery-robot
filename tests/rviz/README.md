# RViz2 and SLAM Toolbox integration test

The test runs a model of the Group 16 rover in RViz2, supplies known poses and synthetic laser scans, and checks the occupancy grid returned by SLAM Toolbox. It runs without a robot, a Gazebo world or an existing map.

## Test geometry

[room.py](room.py) casts 720 equally spaced rays over 360° in a 4 × 3 m room with two rectangular obstacles. The scanner sits 47 mm left and 65 mm forward of the rover origin. Each ray ends at its nearest intersection with a wall or obstacle.

The test broadcasts `odom → base_footprint` and publishes `/scan` at a nominal 10 Hz. The model supplies the transform from the base to `lidar_link`. The base moves along its +Y axis in 0.2 m steps from the origin to +0.6 m, reverses to −0.4 m and returns to zero. This gives 11 pose steps, including repeats. SLAM Toolbox supplies `map → odom` and `/map`. RViz2 displays the resulting grid, model and scan together.

## Run locally

Use Ubuntu 22.04 with ROS 2 Humble installed. Run these commands from the repository root in a clean Bash terminal. Stop any previous viewer in ROS domain 16 first.

```sh
source /opt/ros/humble/setup.bash
sudo apt-get update
sudo apt-get install xvfb xauth imagemagick python3-pil libgl1-mesa-dri \
  python3-colcon-common-extensions ros-humble-rviz2 ros-humble-slam-toolbox \
  ros-humble-joint-state-publisher ros-humble-robot-state-publisher ros-humble-tf2-ros-py
colcon build --base-paths ros2 --packages-select gadr_description
source install/setup.bash
xvfb-run -a -s "-screen 0 1280x840x24" bash tests/rviz/capture.sh
```

The [capture script](capture.sh) uses an isolated virtual X display and software OpenGL. It writes screenshots, logs and `map.json` to `results/`. The [workflow](../../.github/workflows/checks.yml) uploads the same outputs under `rviz2-validation` for seven days. The [recorded run](../../docs/rviz2.md) includes lasting copies of the two screenshots and the grid summary.

## Pass criteria

| Check | Condition |
| --- | --- |
| Model | Each of the six child frames resolves from `base_footprint` with the specified position and zero-angle orientation. |
| Grid | Frame `map`, 0.05 m per cell, consistent array length and at least 500 free cells. |
| Walls | For each wall, at least three occupied cell centres within 0.10 m of the expected wall across its central 0.50 m segment. Occupied means a grid value of at least 65. |
| Render | Both captures are 1280 × 840. The [image checks](check_render.py) look for the chassis and wheel colours in the model view, and for free space and orange scan returns in the map view. |

The test uses a room rotated 10° relative to the grid. To investigate boundary effects, prefix the last command with `ROOM_DEGREES=0`. In the initial axis-aligned run, two wall centres failed the distance check. Rotation moves the middle of each wall away from the edge of the rectangular grid. The test does not establish why the first run missed those cells.

These are software checks. There is no sensor noise model, measured wheel slip, physical ground truth or timed delivery task. The tolerance is an acceptance threshold for the synthetic room.

[Project overview](../../README.md) · [ROS 2 viewer](../../ros2/README.md)
