"""New offline viewer for the Group 16 visual model. No sensor or drive nodes."""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = Path(get_package_share_directory("gadr_description"))
    xml = (share / "urdf" / "rover.urdf").read_text(encoding="utf-8")
    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true", choices=["true", "false"]),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{"robot_description": ParameterValue(xml, value_type=str)}],
        ),
        Node(package="joint_state_publisher", executable="joint_state_publisher"),
        Node(
            package="rviz2",
            executable="rviz2",
            arguments=["-d", str(share / "rviz" / "display.rviz")],
            condition=IfCondition(LaunchConfiguration("rviz")),
        ),
    ])
