#!/usr/bin/env python3
import rclpy
from rclpy.node import Node


from mavros_msgs.srv import CommandBool, SetMode, CommandTOL
# ^ MAVROS service definitions:
#   - CommandBool: arm / disarm
#   - SetMode: change flight mode (GUIDED, LAND, etc.)
#   - CommandTOL: takeoff and land

from geometry_msgs.msg import Twist
# ^ Message type used to send velocity commands (linear + angular)

class MyDroneControllerNode(Node):
    # ^ Define our own ROS 2 node by inheriting from rclpy's Node class
    """A simple ROS2 node for controlling a drone."""

    
    def __init__(self):
        # ^ Constructor runs once when the node starts

        super().__init__('my_test_node') #Node name, file name is "my_drone_node.py"
        # ^ Initialize the Node with the name "my_test_node"

        from mavros_msgs.msg import State

        self.current_state = State()
        self.create_subscription(
            State,
            '/mavros/state',
            self.state_callback,
            10
        )

        #self.get_logger().info('My Drone Controller Node has been started.')

        #"self" is the node so the rclpy node
        #"create_publisher" actually creates the publisher. 
        #"Twist" is the message type for the topic.
        #'/mavros/setpoint_velocity/cmd_vel' is the name of the topic
        #10 is the queue size
        self.velocity_publisher = self.create_publisher(
            Twist, '/mavros/setpoint_velocity/cmd_vel', 10
        )
        # ^ Publisher that sends velocity commands to MAVROS

        #'CommandBool' is the service type for arming
        #'/mavros/cmd/arming' is the name of the service
        self.arm_client = self.create_client(
            CommandBool, '/mavros/cmd/arming'
        )
        # ^ Service client to arm/disarm the vehicle

        #'SetMode' is the service type for changing flight modes
        #'/mavros/set_mode' is the name of the service
        self.set_mode_client = self.create_client(
            SetMode, '/mavros/set_mode'
        )
        # ^ Service client to change flight mode (e.g., GUIDED)

        #'CommandTOL' is the service type for takeoff/landing
        #'/mavros/cmd/takeoff' is the name of the take
        self.takeoff_client = self.create_client(
            CommandTOL, '/mavros/cmd/takeoff'
        )
        # ^ Service client to command takeoff

        #'CommandTOL' is the service type for takeoff/landing
        #'/mavros/cmd/land' is the name of the landing
        self.land_client = self.create_client(
            CommandTOL, '/mavros/cmd/land'
        )
        # ^ Service client to command landing

        self.timer = self.create_timer(2.0, self.start_mission)
        # ^ Create a timer that fires every 2 seconds
        #   Each time it fires, start_mission() is called

        self.phase = 0
        # ^ State variable that tracks which step of the mission we are in

    def start_mission(self):
        # ^ Mission state machine: executes one phase at a time

        if not self.current_state.connected:
            self.get_logger().info('Waiting for MAVROS connection...')
            return

        if self.phase == 0:
            # ^ Phase 0: switch the drone into GUIDED mode

            self.get_logger().info('Setting mode to GUIDED...')
            # ^ Log message to the terminal

            req = SetMode.Request()
            # ^ Create a request object for the SetMode service

            req.custom_mode = 'GUIDED'
            # ^ Specify the desired flight mode

            self.set_mode_client.wait_for_service(timeout_sec=1.0)
            self.set_mode_client.call_async(req)
            # ^ Send the mode change request asynchronously

            self.phase += 1
             # ^ Advance to the next phase

        elif self.phase == 1:
            # ^ Phase 1: arm the drone

            self.get_logger().info('Arming the drone...')

            req = CommandBool.Request()
             # ^ Create arming request

            req.value = True
            # ^ True = arm, False = disarm

            self.arm_client.call_async(req)
            # ^ Send arming command

            self.phase += 1
            # ^ Advance to the next phase

        elif self.phase == 2:
            # ^ Phase 2: take off

            self.get_logger().info('Taking off...')

            req = CommandTOL.Request()
            # ^ Create takeoff request

            req.altitude = 5.0 
            # Take off to 5 meters

            self.takeoff_client.call_async(req)
            # ^ Send takeoff command

            self.phase += 1
            # ^ Advance to the next phase

        elif self.phase == 3:
            # ^ Phase 3: fly forward

            self.get_logger().info('Flying forward...')

            twist = Twist()
             # ^ Create a velocity command message

            twist.linear.x = 1.0
             # ^ Move forward at 1 meter per second (body frame)

            self.vel_timer = self.create_timer(0.1, self.publish_velocity)
                # ^ Publish the velocity command to MAVROS

            self.create_timer(5.0, self.land)
             # ^ After 5 seconds, call land()

            self.phase += 1
            # ^ Prevent this phase from repeating

    def land(self):
        # ^ Final phase: land the vehicle

        self.get_logger().info('Landing...')

        req = CommandTOL.Request() 
         # ^ Create landing request

        self.land_client.call_async(req)
        # ^ Send landing command

    def state_callback(self, msg):
        # ^ Callback function to update the current state

        self.current_state = msg
        # ^ Store the latest state message

    def publish_velocity(self):
        twist = Twist()
        twist.linear.x = 1.0
        self.velocity_publisher.publish(twist)


def main(args=None):
    # ^ Entry point for the program

    rclpy.init()
    # ^ Initialize ROS 2 communications

    node = MyDroneControllerNode()
    # ^ Create an instance of our mission node

    rclpy.spin(node)
    # ^ Keep the node alive and processing callbacks

    rclpy.shutdown()
    # ^ Cleanly shut down ROS 2 when the node exits


if __name__ == '__main__':
    # ^ Standard Python pattern to run main()

    main()
     # ^ Start the node