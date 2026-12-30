# Autonomous Delivery Robot

Our three-person team at Queen’s University programmed a four-wheel rover to map a lab using ROS 2 and a rotating LiDAR. We wanted to find out what it would take to carry concessions from a stadium food stand to a pickup point near the seats.

![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-22314E?style=flat-square&logo=ros&logoColor=white)
![SLAM Toolbox](https://img.shields.io/badge/SLAM_Toolbox-007C72?style=flat-square)
![Raspberry Pi 4](https://img.shields.io/badge/Raspberry_Pi_4-A22846?style=flat-square&logo=raspberrypi&logoColor=white)
![Arduino](https://img.shields.io/badge/Arduino-008184?style=flat-square&logo=arduino&logoColor=white)
![C++](https://img.shields.io/badge/C%2B%2B-00599C?style=flat-square&logo=cplusplus&logoColor=white)
[![Repository checks](https://github.com/AmirAbdur-Rahim/autonomous-delivery-robot/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/AmirAbdur-Rahim/autonomous-delivery-robot/actions/workflows/checks.yml)

<table>
  <tr>
    <td width="50%"><img src="docs/images/testing/model-view.png" width="100%" alt="RViz2 view of the Group 16 model with four wheels and an offset LiDAR"></td>
    <td width="50%"><img src="docs/images/testing/scan-view.png" width="100%" alt="RViz2 occupancy grid of a synthetic room with live laser returns overlaid"></td>
  </tr>
  <tr>
    <td align="center"><em>Rover geometry in RViz2</em></td>
    <td align="center"><em>SLAM Toolbox map · synthetic laser scan</em></td>
  </tr>
</table>

| Lab mapping | Wheel-speed target | Floor test |
|:---:|:---:|:---:|
| 2D map viewed in RViz2 | 0.7 m/s on both sides | Gradual drift to the left |

**Both wheel speeds reached their targets, yet the rover still pulled left.** We compared the [wheel response and floor tests](docs/testing.md) to understand how much we could infer from encoders alone.

## My contributions

**Amir Abdur-Rahim**

- Configured ROS 2 Humble on Ubuntu with the team and integrated RPLIDAR scans with SLAM Toolbox on the Raspberry Pi 4.
- Checked the flow of scan data between ROS 2 nodes and inspected the resulting 2D lab map in RViz2.
- Helped tune the wheel-speed controller and test how the rover tracked straight lines and turns.

## System architecture

The Arduino handled wheel speed and direction. The Raspberry Pi handled laser scans and mapping. We tested drive control and mapping in the lab. Stadium delivery remained a design proposal.

```mermaid
flowchart TD
    L["RPLIDAR"] -->|Laser scans| S["SLAM Toolbox on Raspberry Pi"]
    S -->|2D map| V["RViz2"]
    T["Wheel speed targets"] --> A["Arduino UNO WiFi Rev2"]
    A -->|PWM and direction| H["Dual H-bridge"]
    H --> W["Left and right motor pairs"]
    W --> E["Two rear encoders"]
    E -->|Wheel ticks| A
```

[Hardware and sensor placement](hardware/README.md) · [Mapping and frame conventions](ros2/README.md) · [Design decisions](docs/design-process.md)

## Mapping in RViz2

We used SLAM Toolbox to build a 2D lab map from the rover’s laser scans. To test the software without the rover, the repository also includes a **synthetic 4 × 3 m room** with two obstacles. In the 10° room test, all four wall segments passed the occupancy check at 5 cm per cell. The initial axis-aligned test found two of the four.

[View the test results](docs/rviz2.md) · [Run the integration test](tests/rviz/README.md)

## Wheel control

We tuned the left and right sides separately. The left side briefly overshot the target, while the right approached it from below. We tried increasing the left PWM command by a fixed amount. The same offset represents a larger fraction of the command at low speeds, which made it difficult to use across the full speed range.

At the same encoder speed, tyre slip or differences in rolling radius could still steer the rover off course. Our next test would compare encoder counts with measured sideways displacement at several speeds.

## What you can run

The [C++ example](firmware/README.md) turns a pair of encoder counts into a heading rate and two PI corrections. Its tests cover forward and reverse travel, pivots and controller saturation. The [ROS 2 viewer](ros2/README.md) displays a [parametric rover model](tools/build_model.py) based on the 2025 geometry.

From the repository root, run the offline checks with a POSIX shell, a C++17 compiler and Python 3.9 or later.

```sh
sh firmware/tests/run.sh
python3 tools/check_repo.py
```

Both checks run without ROS or hardware. For the live visualization test, follow the [ROS 2 instructions](tests/rviz/README.md).

## Engineering record

- [RViz2 test results](docs/rviz2.md) show the model, scan overlay and wall checks in the synthetic room.
- [Test results and limitations](docs/testing.md) cover wheel response, obstacle stops and the limits of IMU position estimates.
- [Control calculations](docs/engineering-analysis.md) connect encoder ticks to linear speed, yaw rate and PI output.
- [Design history and sources](docs/design-process.md) trace the project from early drivetrain tests to lab mapping and the stadium concept.

## Team and acknowledgements

[Amir Abdur-Rahim](https://github.com/AmirAbdur-Rahim), Alex McAulay and Ethan Powell · Group 16, Hot and Ready Robots<br>
Queen’s University · MREN 203, Mechatronics and Robotics Design II · January–April 2025

The [project record](docs/design-process.md#attribution) credits the course examples and identifies the later portfolio work.
