# From a rover to a delivery concept

We called the proposal the **Game-Time Accommodations Delivery Robot** (GADR). A fan would order food from a stadium vendor and meet the rover at a pickup point near the seating area. The lab project explored how the rover could move predictably and build a map.

## Drive first

The first base had trouble with its optical encoders. The team replaced the base before continuing the drive tests. PWM let us set the drive effort on each side. The encoders gave us a way to check whether the two sides actually turned at the same rate.

The two sides needed different PI tuning. We first checked speed against a reference, then drove on the floor to see how those local measurements translated into motion. The [test observations](testing.md) explain why a straight-line floor test mattered even after both traces reached the target.

## Estimating motion

For short moves we tried timing the drive at speeds we could repeat. When a front range sensor detected an obstruction, the program paused both the motors and the timer. Keeping the timer stopped preserved the remaining command duration.

Even small errors in that approach accumulated from one move to the next. We investigated a second estimate of travel by integrating accelerometer readings twice. A faster loop helped slightly. Filtering left substantial uncertainty in the distance estimate. The result motivated the use of external geometry to locate the rover.

## Mapping and the delivery concept

Ubuntu on the Pi let us work over Ethernet from a laptop. The team set up SSH and remote desktop access. The later lab work used ROS 2 Humble, RPLIDAR, SLAM Toolbox and RViz2 to build and inspect a 2D map. Gazebo was also used during development. The [mapping record](../ros2/README.md) identifies what survives.

The stadium concept raised a mechanical problem. A wide food container above the chassis could obstruct the scanner. The team proposed narrow supports at the corners, with their thin edges facing the LiDAR. A second limitation was the single scan plane. The concept assumed separate maps for each level and explicit annotations for changes in elevation.

The reports discuss localization, route planning, obstacle avoidance and pickup logistics. Those are proposals for the stadium application. The archive contains no completed stadium delivery trial.

## Project sources

| Group 16 document | Useful sections |
| --- | --- |
| *Technical Update I* | pp. 2–5 cover the hardware sketch, encoder equations, PI design, sensor assignments and replacement base. |
| *Conceptual Design Report* | pp. 1–5 describe the use case, pp. 6–7 show the controller results and p. 10 lists components. |
| *Technical Update II* | pp. 2–5 discuss sensing, proposed ROS nodes, network setup, stopping logic and IMU limitations. |

Page numbers refer to the printed pages. The conceptual report has two opening pages before printed page 1. Report headings reuse a date, so this history follows the recorded work rather than assuming a precise date for every test.

## Attribution

Alex McAulay, Amir Abdur-Rahim and Ethan Powell prepared the reports for Queen’s University MREN 203, Group 16, under Dr. Jonathan Gammell. The full course submissions, photos and video remain in a private archive.

The course IMU example credits Joshua Marshall and Thomas Sears. The PWM and encoder examples credit Joshua Marshall. The [sketch inventory](../firmware/README.md) describes these files. The portfolio uses a new C++ implementation and a [parametric visual model](../tools/build_model.py) based on the team’s dimensions.

Amir’s project portfolio and résumé supply the later lab-mapping account. OpenAI Codex assisted with the subsequent repository organization, documentation, offline C++ reconstruction, diagram, viewer and tests. The original lab results belong to the 2025 team.

[Back to the project](../README.md)
