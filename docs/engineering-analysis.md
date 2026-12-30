# Control calculations

## From ticks to body motion

For a signed change in encoder count $\Delta n_i$ on side $i$, let $N$ be the number of counted ticks per wheel revolution, $r$ the rolling radius and $\Delta t$ the sample duration in seconds. Both sides use positive counts for forward travel.

$$
v_i = \frac{2\pi r\Delta n_i}{N\Delta t}
$$

For an effective left-to-right spacing $b$, the ideal differential-drive approximation gives forward speed $v$ and yaw rate $\omega$.

$$
v = \frac{v_L+v_R}{2}, \qquad \omega = \frac{v_R-v_L}{b}
$$

A faster right side gives a positive yaw rate, a left turn. Fixed wheels can scrub during a turn, so this estimate needs a floor test before it can be used to predict a path.

The reverse calculation converts a desired forward speed and turn rate into two targets.

$$
v_L^* = v^* - \frac{b\omega^*}{2}, \qquad v_R^* = v^* + \frac{b\omega^*}{2}
$$

*Technical Update I, pp. 3–4* gives the original equations. The [new implementation](../firmware/include/drive.hpp) takes elapsed time in seconds. The original sketch used milliseconds.

## Parameter choices

| Input | Offline example | Basis |
| --- | ---: | --- |
| Wheel radius | 0.0625 m | Technical Update I and speedometer sketch |
| Track width | 0.2775 m | Decimal literal in the sketch, before its accidental integer conversion |
| Counts per wheel revolution | 3,000 | Working interpretation of the sketch’s TPR constant |
| Sample interval | 0.100 s | Chosen for the example |

The sketch calls TPR a motor-revolution count but applies it directly to wheel speed. Its 3,000 value is consistent with multiplying 100 counts by a 30:1 ratio, assuming a single counted edge per cycle. Confirm the encoder location, edge mode and actual count over one wheel revolution before relying on that interpretation. Applying the gear ratio twice would understate speed.

## A worked example

Take **480 left** and **535 right** ticks in 100 ms. These counts are synthetic. They produce 0.6283 m/s on the left and 0.7003 m/s on the right. Their mean is 0.6643 m/s and the estimated yaw rate is +0.2594 rad/s. At a 0.7 m/s straight-line command, the left side needs a larger correction.

The team’s original PI helper accepts the current error and a precomputed integral. The reconstruction keeps separate integral contributions for the two sides. At each step it calculates a candidate integral contribution and a bounded signed command.

$$
e_k = v_k^* - v_k, \qquad I'_k = I_{k-1} + K_i e_k \Delta t
$$

$$
u_k = \operatorname{clip}(K_p e_k + I'_k,-255,255)
$$

When the integral increment would push a saturated command further into saturation, the new code keeps the previous integral for the next step. It permits increments that unwind saturation. This behaviour and the time scaling are reconstruction choices. The original report uses a sum of errors, so gains from that formulation would depend on the sample period.

## Two limits on distance estimates

At an ideal constant 0.7 m/s, a 3 m move takes $3/0.7 \approx 4.29$ s. The illustrative 2.49 s in *Technical Update II, p. 4* is inconsistent with the stated speed and distance. Neither number is a measured travel time.

For an accelerometer with a constant residual bias $a_b$, integrating twice produces a position error of $a_b t^2/2$ even at rest. This helps explain why smoothing noise alone may leave a large error. The team did not report an estimated bias.

[Back to the project](../README.md)
