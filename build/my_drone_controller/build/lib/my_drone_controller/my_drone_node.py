#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

from launch import LaunchDescription
from ardupilot_sitl.launch import SITLLaunch

class MyDroneControllerNode(Node):
    """A simple ROS2 node for controlling a drone."""

    def __init__(self):
        super().__init__('my_test_node')
        self.get_logger().info('My Drone Controller Node has been started.')


    def generate_launch_description() -> LaunchDescription:
        """Generate a launch description for ArduPilot SITL."""
        return SITLLaunch.generate_launch_description()

def main(args=None):
    rclpy.init(args=args)
    node = MyDroneControllerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()