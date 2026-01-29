from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():

    # Path to ArduPilot SITL launch file
    sitl_launch = os.path.join(
        get_package_share_directory('ardupilot_sitl'),
        'launch',
        'sitl.launch.py'
    )

    return LaunchDescription([

        # Start ArduPilot SITL
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sitl_launch)
        ),

        # Start MAVROS (simple, non-container)
        Node(
            package='mavros',
            executable='mavros_node',
            name='mavros_sitl',
            output='screen',
            parameters=[{
                'fcu_url': 'tcp://127.0.0.1:5760',
            }],
        ),

        # Start your controller node
        Node(
            package='my_drone_controller',
            executable='my_test_node',
            name='my_test_node',
            output='screen',
        ),
    ])
