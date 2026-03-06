from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
import os


def generate_launch_description():
    urdf_file= os.path.join(FindPackageShare("linefollower_v1").find('linefollower_v1'), 'description','allinone.urdf.xacro')
    world_file= os.path.join(FindPackageShare("linefollower_v1").find('linefollower_v1'), 'worlds','line.sdf')
    gazebo_bridge_file = os.path.join(FindPackageShare("linefollower_v1").find('linefollower_v1'), 'config','gazebo_bridge.yaml')

    print(urdf_file)
    return LaunchDescription([
        
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            parameters=[{'robot_description': Command(['xacro ', urdf_file])}]

        ),
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            
        ),
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            name="joint_state_publisher_gui",
            
        ),
        

    ])