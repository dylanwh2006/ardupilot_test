from launch import LaunchDescription
from launch_ros.actions import Node

from ardupilot_sitl.launch import SITLLaunch

def generate_launch_description():
    return LaunchDescription([
        # Start ArduPilot SITL
        SITLLaunch.generate_launch_description(),

        #MAVROS Bridge Stuff
        Node(
            package='mavros',
            executable='mavros_node',
            name='mavros',
            output='screen',
            parameters=[{
                'fcu_url': 'tcp://127.0.0.1:5760',
            }],


        )

        # Start your controller node
        Node(
            package='my_drone_controller',
            executable='my_test_node',
            name='my_test_node',
            output='screen'
        ),
    ])