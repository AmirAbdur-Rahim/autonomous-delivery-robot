# ROS 2 mapping and model viewer

The 2025 team used Ubuntu on a Raspberry Pi 4, ROS 2 Humble, an RPLIDAR and SLAM Toolbox. Amir’s project record describes viewing a 2D lab map in RViz2. The [visual model](gadr_description/urdf/rover.urdf) uses the dimensions and frame conventions of the team’s 2025 description. The [generator](../tools/build_model.py) derives the four wheel positions from the track width, wheelbase and rolling radius. To regenerate the model and plan view, run `python3 tools/build_model.py` followed by `python3 tools/draw_model.py` from the repository root.

The model viewer publishes the rover geometry and joint states. A [separate integration test](../tests/rviz/README.md) feeds synthetic scans and odometry to SLAM Toolbox and displays the map in RViz2. The original lab map and Gazebo project files are unavailable.

## Open the model

Use Ubuntu 22.04 with ROS 2 Humble Desktop installed. From the repository root in a Bash terminal, install the display and build dependencies if needed.

```sh
source /opt/ros/humble/setup.bash
sudo apt-get install python3-colcon-common-extensions ros-humble-joint-state-publisher \
  ros-humble-robot-state-publisher ros-humble-rviz2
colcon build --base-paths ros2 --packages-select gadr_description
source install/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=16
ros2 launch gadr_description display.launch.py
```

Look for a black chassis, four white cylinders and a white scanner above the front left of the deck. The fixed frame is `base_footprint`. Each grid square spans 0.1 m. Enable **Frames** to inspect the TF tree. The [plan view](../docs/images/model/plan.svg) shows the same geometry from above.

### Headless check

To check the model without opening a window, run `ros2 launch gadr_description display.launch.py rviz:=false` in the prepared terminal. In a second terminal at the repository root, run the following commands while the launcher is running.

```sh
source /opt/ros/humble/setup.bash
source install/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=16
python3 tools/check_tf.py
```

The check waits up to 30 seconds for six transforms. It compares the translation and zero-angle orientation of every child link with the model. Use Ctrl+C to stop the launcher. [GitHub Actions](../.github/workflows/checks.yml) runs the transform checks and a separate graphical test.

## Frames and dimensions

| Link | Parent | Joint | Translation from parent in metres |
| --- | --- | --- | --- |
| `base_link` | `base_footprint` | Fixed | (0, 0, 0.045) |
| `lidar_link` | `base_link` | Fixed | (−0.047, 0.065, 0.125) |
| `fl_wheel_link` | `base_link` | Continuous | (−0.14, 0.095, 0.015) |
| `fr_wheel_link` | `base_link` | Continuous | (0.14, 0.095, 0.015) |
| `bl_wheel_link` | `base_link` | Continuous | (−0.14, −0.095, 0.015) |
| `br_wheel_link` | `base_link` | Continuous | (0.14, −0.095, 0.015) |

The team labelled the front wheels along **+Y** and the right wheels along **+X**. All four joints rotate about X. The viewer preserves those axes. For a forward-X, left-Y navigation frame, express the old coordinates as `x_new = y_old` and `y_new = −x_old`. The LiDAR centre would then be 0.065 m forward and 0.047 m left of the base origin. Check scanner orientation on the physical mount before using this in localization.

## How to repeat the mapping experiment

The following describes a fresh test. Topic names are conventional examples. The original names and parameter values are unknown.

1. Verify the laser’s actual frame and mounting transform. Display a live `/scan` in RViz2 against a known wall. Check that moving the rover toward the wall reduces the measured range in the expected direction.
2. Supply time-aligned odometry and transforms from `odom` through the robot base to the scanner. Confirm that forward motion and a left turn have the expected signs. The offline viewer supplies no odometry.
3. Configure SLAM Toolbox with the verified scan topic and frame names. Display the output map and laser returns together. Travel a short loop and revisit the start.
4. Save the map, settings, timestamps and a bag containing at least the scan, odometry and TF streams. Compare a measured wall length and return-to-start error across repeated runs.

The URDF has visual primitives only. A Gazebo model would need measured inertial properties, collision geometry, contact parameters and sensor and drive interfaces. These remain unspecified.

[Back to the project](../README.md)
