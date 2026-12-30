# Rover hardware

The Lynxmotion 4WD1 has four geared motors and two independently commanded sides. Each rear encoder measures one side of the drivetrain. A laser scanner sits above the electronics, offset to the front left.

![Top view of the rover model with wheel spacing, wheelbase and LiDAR position](../docs/images/model/plan.svg)

The team’s layout sketch in *Technical Update I* shows where the motor controller, Arduino and Raspberry Pi sat on the platform. The model above includes only the chassis, wheels and LiDAR.

## Component inventory

| Subsystem | Team’s records | Role in the prototype |
| --- | --- | --- |
| Drive | Four HN-GH12-1634T geared DC motors, 30:1 | One motor per wheel, paired by side |
| Power stage | Dual H-bridge, listed as L298 | PWM and direction control for each pair |
| Controller | Arduino UNO WiFi Rev2 | Motor control, encoder measurement and onboard IMU access |
| Feedback | Two rear incremental optical encoders, listed as US Digital E4T | Estimate left and right wheel speeds |
| Inertial sensing | LSM6DS3 accelerometer and gyroscope | Investigate drift and orientation changes |
| Computing | Raspberry Pi 4 Model B running Ubuntu | ROS 2 Humble and mapping |
| Range sensing | SLAMTEC RPLIDAR, listed as A1, and three Sharp IR sensors | Planar scans and near-field obstacle detection |

The build description comes from *Technical Update I, pp. 2–3* and *Technical Update II, pp. 2–4*. The *concept report’s parts list* supplies model names. It is a planning document, so exact part revisions remain unverified.

## Geometry matters

| Quantity | Visual model | Control calculations |
| --- | ---: | ---: |
| Wheel radius | 60 mm | 62.5 mm |
| Left-to-right wheel centre spacing | 280 mm | 277.5 mm |
| Front-to-rear wheel centre spacing | 190 mm | — |
| Chassis block, width × length × height | 200 × 253 × 55 mm | — |

The [URDF](../ros2/gadr_description/urdf/rover.urdf) represents the chassis as a box and the wheels as cylinders. It puts the LiDAR centre 47 mm left and 65 mm forward of the chassis origin, 170 mm above the ground plane. These values describe the model. The [control example](../firmware/README.md) uses the separate values in the speedometer sketch.

The early report describes a 12 V drive battery. The concept report lists a different voltage and contains a conflicting Arduino revision in its narrative. The controller shown above follows the technical updates, the parts list and the IMU sketch. The sketches also disagree on the motor pins. There is no verified final wiring diagram or battery specification here.

[Back to the project](../README.md)
