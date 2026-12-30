// A synthetic 100 ms encoder sample. These are not recorded robot measurements.
#include "drive.hpp"
#include <iomanip>
#include <iostream>

int main() {
    const gadr::Drive rover(0.0625, 0.2775, 3000);
    const int left_ticks = 480, right_ticks = 535;
    const double dt = 0.1;
    const auto wheels = rover.measure(left_ticks, right_ticks, dt);
    const auto motion = rover.body(wheels);
    const char* direction = motion.yaw_rad_s > 0 ? "left turn"
                          : motion.yaw_rad_s < 0 ? "right turn" : "straight";
    const auto request = rover.targets({0.7, 0.0});
    gadr::WheelPI left(100, 50), right(100, 50);  // Example gains only.
    std::cout << std::fixed << std::setprecision(4)
              << "Synthetic sample | " << left_ticks << " left ticks, " << right_ticks
              << " right ticks in " << static_cast<int>(dt * 1000) << " ms\n"
              << "Wheel speeds (m/s)    " << wheels.left_m_s << " left, "
              << wheels.right_m_s << " right\n"
              << "Forward speed (m/s)   " << motion.forward_m_s << '\n'
              << "Yaw rate (rad/s)      " << motion.yaw_rad_s << " (" << direction << ")\n"
              << "PI corrections (PWM)  " << left.step(request.left_m_s, wheels.left_m_s, dt)
              << " left, " << right.step(request.right_m_s, wheels.right_m_s, dt)
              << " right\n";
}
