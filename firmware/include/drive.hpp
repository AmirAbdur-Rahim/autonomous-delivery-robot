// Offline reconstruction of the Group 16 wheel equations. No board I/O.
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <stdexcept>

namespace gadr {

struct Wheels {
    double left_m_s;
    double right_m_s;
};

struct Twist {
    double forward_m_s;
    double yaw_rad_s;
};

inline double positive(double value) {
    if (!std::isfinite(value) || value <= 0.0)
        throw std::invalid_argument("expected a positive, finite value");
    return value;
}

inline double finite_value(double value) {
    if (!std::isfinite(value))
        throw std::invalid_argument("expected a finite value");
    return value;
}

class Drive {
public:
    Drive(double radius_m, double track_m, int ticks_per_wheel_rev)
        : track_(positive(track_m)),
          metres_per_tick_(2.0 * pi * positive(radius_m) / positive(ticks_per_wheel_rev)) {}

    // Counts are signed deltas over a common interval. Forward is positive on both sides.
    Wheels measure(std::int32_t left, std::int32_t right, double seconds) const {
        const double scale = metres_per_tick_ / positive(seconds);
        return {finite_value(left * scale), finite_value(right * scale)};
    }

    Twist body(Wheels w) const {
        return {finite_value((w.left_m_s + w.right_m_s) * 0.5),
                finite_value((w.right_m_s - w.left_m_s) / track_)};
    }

    Wheels targets(Twist command) const {
        const double delta = 0.5 * track_ * command.yaw_rad_s;
        return {finite_value(command.forward_m_s - delta),
                finite_value(command.forward_m_s + delta)};
    }

private:
    static constexpr double pi = 3.14159265358979323846;
    double track_;
    double metres_per_tick_;
};

// One instance per side. Gains are inputs, never inferred from the report plots.
class WheelPI {
public:
    WheelPI(double kp, double ki) : kp_(finite_value(kp)), ki_(finite_value(ki)) {
        if (kp < 0 || ki < 0) throw std::invalid_argument("negative PI gain");
    }

    int step(double target_m_s, double measured_m_s, double seconds) {
        const double error = finite_value(target_m_s - measured_m_s);
        const double increment = finite_value(ki_ * error * positive(seconds));
        const double candidate = finite_value(integral_pwm_ + increment);
        const double raw = finite_value(kp_ * error + candidate);
        // Allow the integral to unwind, but do not accumulate further into saturation.
        if (!((raw > limit && increment > 0) || (raw < -limit && increment < 0)))
            integral_pwm_ = candidate;
        return static_cast<int>(std::clamp(raw, -limit, limit));
    }

    void reset() { integral_pwm_ = 0.0; }

private:
    static constexpr double limit = 255.0;
    double kp_;
    double ki_;
    double integral_pwm_ = 0.0;
};

}  // namespace gadr
