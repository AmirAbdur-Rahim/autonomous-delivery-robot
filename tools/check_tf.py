"""Check the installed ROS 2 viewer in a separate, headless ROS domain."""
from math import isclose
from time import monotonic

import rclpy
from rclpy.time import Time
from tf2_ros import Buffer, TransformListener

# Positions relative to the floor, including base_joint's 45 mm offset.
EXPECTED = {
    "base_link": (0.0, 0.0, 0.045),
    "lidar_link": (-0.047, 0.065, 0.17),
    "fl_wheel_link": (-0.14, 0.095, 0.06),
    "fr_wheel_link": (0.14, 0.095, 0.06),
    "bl_wheel_link": (-0.14, -0.095, 0.06),
    "br_wheel_link": (0.14, -0.095, 0.06),
}


def main():
    rclpy.init()
    node = rclpy.create_node("check_group16_frames")
    buffer = Buffer()
    listener = TransformListener(buffer, node)
    pending = set(EXPECTED)
    deadline = monotonic() + 30
    try:
        while pending and monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
            for frame in pending.copy():
                if not buffer.can_transform("base_footprint", frame, Time()):
                    continue
                tf = buffer.lookup_transform("base_footprint", frame, Time())
                p = tf.transform.translation
                actual = (p.x, p.y, p.z)
                if not all(isclose(a, b, abs_tol=1e-7) for a, b in zip(actual, EXPECTED[frame])):
                    raise ValueError(f"{frame}: got {actual}, expected {EXPECTED[frame]}")
                q = tf.transform.rotation
                if max(abs(q.x), abs(q.y), abs(q.z), abs(abs(q.w) - 1.0)) > 1e-7:
                    raise ValueError(f"{frame}: nonzero orientation at zero joint angles")
                pending.remove(frame)
        if pending:
            raise TimeoutError(f"Missing transforms: {sorted(pending)}")
        print("All six transforms match the original model.")
    finally:
        listener.unregister()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
