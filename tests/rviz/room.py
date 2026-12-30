"""Emit synthetic LaserScan/TF pairs and check the grid produced by SLAM Toolbox."""
import json
import math
import os
from pathlib import Path
from time import monotonic

import rclpy
from rclpy.executors import ExternalShutdownException
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import OccupancyGrid
from rclpy.qos import DurabilityPolicy, QoSProfile
from sensor_msgs.msg import LaserScan
from tf2_ros import TransformBroadcaster

# 4 x 3 m room with two rectangular obstacles. All distances are metres.
BOXES = [
    (-2.0, -1.5, 2.0, 1.5),
    (0.65, 0.35, 1.15, 0.85),
    (-1.2, -0.9, -0.6, -0.55),
]
LIDAR_X, LIDAR_Y = -0.047, 0.065
# Rotate the scene so wall centres fall inside the map bounds, away from clipped edges.
ROOM_DEGREES = float(os.environ.get("ROOM_DEGREES", "10"))
ROTATION = math.radians(ROOM_DEGREES)
BEAMS = 720
STEP = 2.0 * math.pi / BEAMS
# The URDF labels +Y as forward. Move along Y, then reverse to the starting pose.
POSITIONS = (0.0, 0.2, 0.4, 0.6, 0.4, 0.2, 0.0, -0.2, -0.4, -0.2, 0.0)


def room_coordinates(x, y):
    c, s = math.cos(ROTATION), math.sin(ROTATION)
    return c * x + s * y, -s * x + c * y


def ray(x, y, angle):
    dx, dy = math.cos(angle), math.sin(angle)
    distance = math.inf
    for x0, y0, x1, y1 in BOXES:
        if abs(dx) > 1e-9:
            for edge in (x0, x1):
                t = (edge - x) / dx
                if 0 < t < distance and y0 <= y + t * dy <= y1:
                    distance = t
        if abs(dy) > 1e-9:
            for edge in (y0, y1):
                t = (edge - y) / dy
                if 0 < t < distance and x0 <= x + t * dx <= x1:
                    distance = t
    return distance


def scan_at(y):
    msg = LaserScan()
    msg.header.frame_id = "lidar_link"
    msg.angle_min = -math.pi
    msg.angle_max = math.pi - STEP
    msg.angle_increment = STEP
    msg.range_min, msg.range_max = 0.05, 6.0
    msg.scan_time = 0.1
    x_room, y_room = room_coordinates(LIDAR_X, y + LIDAR_Y)
    msg.ranges = [ray(x_room, y_room, -math.pi + i * STEP - ROTATION)
                  for i in range(BEAMS)]
    if not all(msg.range_min <= r <= msg.range_max for r in msg.ranges):
        raise ValueError("Out-of-range synthetic return")
    return msg


def evaluate(grid):
    info = grid.info
    cell = info.resolution
    w, h = info.width, info.height
    if grid.header.frame_id != "map" or abs(cell - 0.05) > 1e-6:
        raise ValueError("Unexpected frame or resolution")
    if len(grid.data) != w * h:
        raise ValueError("Invalid grid size")
    # Select four unobstructed wall segments, away from the corner cells.
    origin = info.origin.position
    hits = [room_coordinates(origin.x + (i % w + 0.5) * cell, origin.y + (i // w + 0.5) * cell)
            for i, value in enumerate(grid.data) if value >= 65]
    distances = []
    for axis, wall in ((0, -2.0), (0, 2.0), (1, -1.5), (1, 1.5)):
        candidates = [abs(p[axis] - wall) for p in hits if abs(p[1-axis]) < 0.25]
        # Require three supporting cells so a single stray pixel cannot pass the test.
        distances.append(sorted(candidates)[2] if len(candidates) >= 3 else math.inf)
    print("Grid", w, h, "occupied", len(hits), "wall offsets", distances, flush=True)
    if max(distances) > 0.10 or grid.data.count(0) < 500:
        raise ValueError("Missing wall or insufficient free space")
    return dict(input_type="synthetic", beams_per_scan=BEAMS, pose_steps=len(POSITIONS),
                room_angle_degrees=ROOM_DEGREES, frame=grid.header.frame_id,
                resolution_m=round(cell, 3), width_cells=w,
                height_cells=h, occupied_cells=len(hits), free_cells=grid.data.count(0),
                unknown_cells=grid.data.count(-1),
                wall_checks_passed=len(distances), wall_tolerance_m=0.10,
                required_cells_per_wall=3)


def main():
    rclpy.init()
    node = rclpy.create_node("group16_synthetic_room")
    tf = TransformBroadcaster(node)
    laser = node.create_publisher(LaserScan, "/scan", 10)
    tf_msg = TransformStamped()
    tf_msg.header.frame_id = "odom"
    tf_msg.child_frame_id = "base_footprint"
    tf_msg.transform.rotation.w = 1.0
    scans = {y: scan_at(y) for y in POSITIONS}
    maps = []
    qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
    node.create_subscription(OccupancyGrid, "/map", lambda m: maps.append(m), qos)
    progress = 0

    def publish():
        nonlocal progress
        y = POSITIONS[min(progress // 10, len(POSITIONS) - 1)]
        now = node.get_clock().now().to_msg()
        tf_msg.header.stamp = now
        tf_msg.transform.translation.y = y
        tf.sendTransform(tf_msg)
        scans[y].header.stamp = now
        laser.publish(scans[y])
        if laser.get_subscription_count():
            progress += 1

    node.create_timer(0.1, publish)
    deadline = monotonic() + 55
    try:
        while progress < 10 * len(POSITIONS) + 20 and monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
        if progress < 10 * len(POSITIONS) + 20:
            raise TimeoutError("The scan sequence did not complete")
        maps.clear()
        while not maps and monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
        if not maps:
            raise TimeoutError("SLAM Toolbox did not publish a fresh map")
        result = evaluate(maps[-1])
        print(json.dumps(result, sort_keys=True), flush=True)
        Path("results/map.json").write_text(json.dumps(result, indent=2) + "\n")
        # Keep publishing the final pose while RViz captures the map and the live scan.
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
