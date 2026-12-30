# Lab testing

The most informative comparison came from two tests. The plots show how the wheels responded to a speed command. The floor run shows where the chassis went.

## Wheel-speed response

The team requested **0.7 m/s** on both sides. We read the following values from the plots in the *Conceptual Design Report*, p. 7.

| Side | Approach to the target | Final speed |
| --- | --- | --- |
| Left | Peaked near 0.75 m/s before settling back | About 0.7 m/s |
| Right | Approached from below with a small dip | About 0.7 m/s |

The source plots lack readable time labels. Without raw samples or a sample interval, we cannot compare settling times.

## Straight driving

On the floor, the rover gradually veered left. The team tried adding a constant amount to the left PWM command. A constant adjustment changes the two sides’ relative effort by different amounts at different speeds. The report gives no before-and-after lateral error or final correction value.

A wheel encoder measures shaft rotation. Wheel slip or a difference in effective rolling radius could produce unequal ground speeds even when the calculated wheel speeds match. The records do not identify which effect dominated. A useful repeat test would log both tick streams, PWM and heading alongside measured lateral displacement at several speeds.

## Other observations

| Test | What the team recorded | What remains open |
| --- | --- | --- |
| Front obstacle | The motors and the travel timer paused together and resumed after clearance. | Detection threshold and stopping distance |
| IMU distance estimate | The rover sometimes overshot a target and backed up. A faster loop helped slightly, with little improvement from filtering. | Bias calibration and repeatable position error |
| Lab mapping | The team generated a 2D lab map and viewed it in RViz2. | Map resolution, drift, loop closures and independent ground truth |
| Gazebo | The project author reports simulation work. | World, settings, recordings and outcomes |

The *second technical update, pp. 4–5* describes the first two observations. The later mapping account comes from the project portfolio and résumé. The map illustrations in the team reports explain the proposed system. They do not establish lab performance.

## Software checks

The [host tests](../firmware/tests/test_drive.cpp) exercise the wheel equations with known inputs. The [transform check](../tools/check_tf.py) verifies the position and orientation of the six child frames. The [RViz2 integration test](../tests/rviz/README.md) checks the mapping pipeline and visual output using a room with known geometry. These tests measure software behaviour independently of the original hardware.

[Back to the project](../README.md)
