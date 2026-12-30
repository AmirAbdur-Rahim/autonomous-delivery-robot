#include "drive.hpp"
#include <cassert>
#include <iostream>
#include <limits>

namespace {
void near(double got, double expected) {
    assert(std::abs(got - expected) < 1e-10);
}

template <class F>
void rejects(F action) {
    try {
        action();
    } catch (const std::invalid_argument&) {
        return;
    }
    assert(false && "expected invalid_argument");
}

void test_odometry() {
    const gadr::Drive rover(0.0625, 0.2775, 3000);
    const auto straight = rover.body(rover.measure(3000, 3000, 1.0));
    near(straight.forward_m_s, 0.39269908169872414);
    near(straight.yaw_rad_s, 0.0);
    const auto reverse = rover.body(rover.measure(-1500, -1500, 0.5));
    near(reverse.forward_m_s, -straight.forward_m_s);
    near(reverse.yaw_rad_s, 0.0);

    const auto left = rover.measure(0, 3000, 2.0);
    near(left.left_m_s, 0.0);
    near(left.right_m_s, straight.forward_m_s / 2.0);
    near(rover.body(left).yaw_rad_s, left.right_m_s / 0.2775);
    const auto pivot = rover.body(rover.measure(1000, -1000, 0.2));
    near(pivot.forward_m_s, 0.0);
    assert(pivot.yaw_rad_s < 0);
    const auto turn = rover.targets({0.7, 1.0});
    near(turn.left_m_s, 0.56125);
    near(turn.right_m_s, 0.83875);
    for (double v : {-0.5, 0.0, 0.7}) {
        for (double yaw : {-2.0, 0.0, 1.5}) {
            const auto result = rover.body(rover.targets({v, yaw}));
            near(result.forward_m_s, v);
            near(result.yaw_rad_s, yaw);
        }
    }
}

void test_pi() {
    gadr::WheelPI left(10, 4), right(10, 4);
    // Each half-second at unit error adds 2 to the proportional output of 10.
    assert(left.step(1, 0, 0.5) == 12);
    assert(left.step(1, 0, 0.5) == 14);
    assert(right.step(0, 0, 0.5) == 0);
    assert(left.step(0, 0, 0.5) == 4);
    left.reset();
    assert(left.step(0, 0, 0.5) == 0);
    assert(left.step(-1, 0, 0.25) == -11);
    left.reset();
    for (int sign : {-1, 1}) {
        for (int i = 0; i < 100; ++i)
            assert(left.step(sign * 1e6, 0, 1) == sign * 255);
        assert(left.step(0, 0, 1) == 0);
    }
    gadr::WheelPI integral(0, 10);
    assert(integral.step(2, 0, 10) == 200);
    assert(integral.step(1, 0, 10) == 255);
    assert(integral.step(-1, 0, 1) == 190);
}

void test_invalid_input() {
    const auto inf = std::numeric_limits<double>::infinity();
    const auto nan = std::numeric_limits<double>::quiet_NaN();
    rejects([] { gadr::Drive bad(0.0625, 0, 3000); });
    rejects([] { gadr::Drive bad(0.0625, 0.2775, 0); });
    rejects([&] { gadr::Drive bad(inf, 0.2775, 3000); });
    const gadr::Drive rover(0.0625, 0.2775, 3000);
    rejects([&] { rover.measure(1, 2, 0); });
    rejects([&] { rover.measure(1, 2, nan); });
    rejects([&] { rover.targets({0.0, inf}); });
    rejects([] { gadr::WheelPI bad(-1, 0); });
    gadr::WheelPI pi(1, 1);
    rejects([&] { pi.step(1, 0, -0.1); });
    rejects([&] { pi.step(nan, 0, 0.1); });
    assert(pi.step(0, 0, 1) == 0);
}
}  // namespace

int main() {
    test_odometry();
    test_pi();
    test_invalid_input();
    std::cout << "Passed odometry, PI and invalid input checks.\n";
}
