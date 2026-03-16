import os
import yaml
from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from uf_ros_lib.moveit_configs_builder import MoveItConfigsBuilder
from uf_ros_lib.uf_robot_utils import generate_ros2_control_params_temp_file

DOF = "7"
ROBOT_TYPE = "xarm"
HW_NS = "xarm"
FAKE_SYSTEM_PLUGIN = "uf_robot_hardware/UFRobotFakeSystemHardware"


def launch_setup(context, *args, **kwargs):
    shapes_file = LaunchConfiguration("shapes_file")

    ros2_control_params = generate_ros2_control_params_temp_file(
        os.path.join(
            get_package_share_directory("xarm_controller"),
            "config",
            "xarm7_controllers.yaml",
        ),
        ros_namespace="",
        robot_type="xarm",
    )

    moveit_config = MoveItConfigsBuilder(
        context=context,
        controllers_name="fake_controllers",
        dof=DOF,
        robot_type=ROBOT_TYPE,
        hw_ns=HW_NS,
        ros2_control_plugin=FAKE_SYSTEM_PLUGIN,
        ros2_control_params=ros2_control_params,
    ).to_moveit_configs()
    moveit_config_dict = moveit_config.to_dict()

    robot_description_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [
                    FindPackageShare("xarm_description"),
                    "launch",
                    "_robot_description.launch.py",
                ]
            )
        ),
        launch_arguments={
            "robot_description": yaml.dump(moveit_config.robot_description),
        }.items(),
    )

    moveit_common_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [
                    FindPackageShare("xarm_moveit_config"),
                    "launch",
                    "_robot_moveit_common2.launch.py",
                ]
            )
        ),
        launch_arguments={
            "no_gui_ctrl": "false",
            "show_rviz": "false",
            "use_sim_time": "false",
            "moveit_config_dump": yaml.dump(moveit_config_dict),
        }.items(),
    )

    ros2_control_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [
                    FindPackageShare("xarm_controller"),
                    "launch",
                    "_ros2_control.launch.py",
                ]
            )
        ),
        launch_arguments={
            "robot_description": yaml.dump(moveit_config.robot_description),
            "ros2_control_params": ros2_control_params,
        }.items(),
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=[
            "-d",
            PathJoinSubstitution(
                [
                    FindPackageShare("xarm_moveit_config"),
                    "rviz",
                    "planner.rviz",
                ]
            ),
        ],
        parameters=[
            {
                "robot_description": moveit_config_dict["robot_description"],
                "robot_description_semantic": moveit_config_dict[
                    "robot_description_semantic"
                ],
                "robot_description_kinematics": moveit_config_dict[
                    "robot_description_kinematics"
                ],
                "robot_description_planning": moveit_config_dict[
                    "robot_description_planning"
                ],
                "planning_pipelines": moveit_config_dict["planning_pipelines"],
                "use_sim_time": False,
            }
        ],
        remappings=[
            ("/tf", "tf"),
            ("/tf_static", "tf_static"),
        ],
    )

    shape_tracer_node = Node(
        package="avatar_challenge",
        executable="shape_tracer",
        output="screen",
        parameters=[{"shapes_file": shapes_file}],
    )

    return [
        robot_description_launch,
        moveit_common_launch,
        ros2_control_launch,
        TimerAction(period=4.0, actions=[rviz_node]),
        TimerAction(period=6.0, actions=[shape_tracer_node]),
    ]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "shapes_file",
                default_value=PathJoinSubstitution(
                    [
                        FindPackageShare("avatar_challenge"),
                        "config",
                        "example_shapes.yaml",
                    ]
                ),
                description="Path to the YAML file describing shapes to trace",
            ),
            OpaqueFunction(function=launch_setup),
        ]
    )
