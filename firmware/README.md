# Wheel-speed control

The team’s Arduino PI function takes the instantaneous and accumulated errors as arguments. It has no `setup()` or `loop()` and cannot run alone. The [C++17 reconstruction](include/drive.hpp) lets you exercise the wheel calculations on a computer. It contains no board drivers or output pins.

## Run the example

From the repository root, use a POSIX shell and a C++17 compiler.

```sh
sh firmware/tests/run.sh
```

The script builds the tests and the [synthetic example](examples/replay.cpp) in a temporary directory. Set `CXX` to choose a different compiler. Expected output follows.

```text
Passed odometry, PI and invalid input checks.
Synthetic sample | 480 left ticks, 535 right ticks in 100 ms
Wheel speeds (m/s)    0.6283 left, 0.7003 right
Forward speed (m/s)   0.6643
Yaw rate (rad/s)      0.2594 (left turn)
PI corrections (PWM)  7 left, 0 right
```

Swap the values of `left_ticks` and `right_ticks` in the example and run the script again to reverse the yaw direction. For this experiment, the program prints the turn direction from the sign of the calculated yaw rate. The gains in the example illustrate the first update after reset. The final on-robot gains are unknown.

## What changed

- `Drive::measure` keeps independent signed tick deltas and uses a common interval in seconds. The caller supplies wheel radius, track width and effective ticks per wheel revolution.
- `Drive::body` estimates forward velocity and yaw rate. `Drive::targets` performs the inverse calculation.
- Each `WheelPI` owns its own integral state. It limits the floating-point result to ±255 before integer conversion and prevents further integral buildup during saturation.
- The [tests](tests/test_drive.cpp) compare PI outputs against hand calculations. They also cover unequal counts, reverse travel, pivots, round trips, state isolation, reset, saturation and invalid inputs.

See the [calculation notes](../docs/engineering-analysis.md) for units and assumptions.

## What survived in the course archive

| Sketch | Scope and limitations |
| --- | --- |
| PI_Controller | The preserved helper multiplies the two errors by gains and limits a signed command. The original conversion to a short happens before limiting. |
| speedometer | Both encoder interrupts share a counter, so the calculated left and right speeds are identical. The integer track width truncates to zero. Two missing statement terminators and repeated direction writes also prevent treating this as final firmware. |
| IMU_Controller | LSM6DS3 serial readout for acceleration in g and angular velocity in degrees per second. |
| PWM-motor-control | Open-loop duty ramp for two motor channels. Its pin assignments differ from the speedometer sketch. |
| Sample_Code | Single-channel direction and stop demonstration. |

The sketches remain private because they mix course examples with bench experiments. Their [attribution](../docs/design-process.md#attribution) is preserved. The archived speedometer issues concern that particular draft. They cannot establish the cause of the drift observed in the team’s later tests.

[Back to the project](../README.md)
