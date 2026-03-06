from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import os


def generate_launch_description():
    urdf_file= os.path.join(FindPackageShare("linefollower_v1").find('linefollower_v1'), 'description','allinone.urdf.xacro')
    world_file= os.path.join(FindPackageShare("linefollower_v1").find('linefollower_v1'), 'worlds','grading_world.sdf')
    gazebo_bridge_file = os.path.join(FindPackageShare("linefollower_v1").find('linefollower_v1'), 'config','gazebo_bridge.yaml')

    print(urdf_file)
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                PathJoinSubstitution([
                    FindPackageShare('ros_gz_sim'),
                    'launch',
                    'gz_sim.launch.py'
                ])
            ]),launch_arguments={'gz_args':'-r ' + world_file}.items()
            ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            parameters=[{'robot_description': Command(['xacro ', urdf_file])}]

        ),
        Node(
            package="ros_gz_sim",
            name="ros_gz_sim",
            executable="create",
            arguments=[
                '-topic', 'robot_description'
            ],
            output="screen"
        ),
        Node(
            package="ros_gz_bridge",
            name="ros_gz_bridge",
            executable="parameter_bridge",
            parameters=[{'config_file': gazebo_bridge_file}]
        ),
        Node(
            package="linefollower_v1",
            name="linefollower_v1",
            executable="image_analyser",
        
            
        )

    ])