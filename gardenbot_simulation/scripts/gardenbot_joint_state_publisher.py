#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32MultiArray
from std_msgs.msg import Header
from sensor_msgs.msg import JointState
import math


class GardenbotJointStatePublisher(Node):
    def __init__(self):
        super().__init__('gardenbot_joint_state_publisher')

        self.joint_publisher = self.create_publisher(JointState, 'joint_states', 10)
        self.rail_shoulder_elbow_subscriber = self.create_subscription(Float32MultiArray, 'rail_shoulder_elbow', self.send_to_model, 10)

        self.rail_joint_val = 0.0
        self.shoulder_joint_val = 0.0
        self.elbow_joint_val = 0.0
        self.wrist_joint_val = 0.0
        self.finger_joint_1_val = 0.0
        self.finger_joint_2_val = 0.0

        self.rail_shoulder_elbow_data = [0.0,0.0,0.0]

        self.output_message = JointState()
        self.output_message.header.stamp = self.get_clock().now().to_msg()
        self.output_message.header.frame_id = ''
        self.output_message.name = ['rail_joint',
                                    'shoulder_joint',
                                    'elbow_joint',
                                    'wrist_joint',
                                    'finger_joint_1',
                                    'finger_joint_2']
        self.output_message.position = [self.rail_joint_val,
                                        self.shoulder_joint_val,
                                        self.elbow_joint_val,
                                        self.wrist_joint_val,
                                        self.finger_joint_1_val,
                                        self.finger_joint_2_val]
        
        self.joint_publisher.publish(self.output_message)
    
    def send_to_model (self, msg):
        self.rail_shoulder_elbow_data = msg.data

        if self.rail_shoulder_elbow_data[0] < -5:
            self.rail_joint_val = -5.0
        elif self.rail_shoulder_elbow_data[0] > 5:
            self.rail_joint_val = 5.0
        else:
            self.rail_joint_val = self.rail_shoulder_elbow_data[0]

        if self.rail_shoulder_elbow_data[1] < -(math.pi/2):
            self.shoulder_joint_val = -(math.pi/2)
        elif self.rail_shoulder_elbow_data[1] > (math.pi/2):
            self.shoulder_joint_val = (math.pi/2)
        else:
            self.shoulder_joint_val = self.rail_shoulder_elbow_data[1]

        if self.rail_shoulder_elbow_data[2] < -2.5:
            self.elbow_joint_val = -2.5
        elif self.rail_shoulder_elbow_data[2] > 2.5:
            self.elbow_joint_val = 2.5
        else:
            self.elbow_joint_val = self.rail_shoulder_elbow_data[2]
        
        self.wrist_joint_val = (math.pi/2) - (self.shoulder_joint_val) - (self.elbow_joint_val)
        self.finger_joint_1_val = -1.0
        self.finger_joint_2_val = 1.0

        self.output_message.header.stamp = self.get_clock().now().to_msg()
        self.output_message.header.frame_id = ''
        self.output_message.position = [self.rail_joint_val,
                                        self.shoulder_joint_val,
                                        self.elbow_joint_val,
                                        self.wrist_joint_val,
                                        self.finger_joint_1_val,
                                        self.finger_joint_2_val]
        
        self.joint_publisher.publish(self.output_message)

def main(args=None):
    rclpy.init(args=args)

    gardenbot_joint_state_publisher = GardenbotJointStatePublisher()

    rclpy.spin(gardenbot_joint_state_publisher)

    gardenbot_joint_state_publisher.destroy_node()
    rclpy.shutdown()
    
if __name__ == '__main__':
    main()
        
