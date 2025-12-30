import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32MultiArray

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt
import torch.optim as optim
import pandas as pd
from torch.utils.data import Dataset, DataLoader
import time
import math

def heuristic_angle_find(input_x):
    input_y = 0.5
    arm_length = 2.5
    direct_line = math.sqrt(input_x**2+input_y**2)
    print("direct_line_dist: " + str(direct_line))
    camera_angle = math.acos(input_y/direct_line)
    arm_from_camera_angle = math.acos(direct_line/(2*arm_length))
    shoulder_angle = math.pi - camera_angle - arm_from_camera_angle
    elbow_angle = 2 * arm_from_camera_angle
    return shoulder_angle, elbow_angle

class ArmAngleNet (nn.Module):
    def __init__(self):
        super(ArmAngleNet, self).__init__()
        self.layer1 = nn.Linear(2,80)
        self.layer2 = nn.Linear(80,80)
        self.layer3 = nn.Linear(80,80)
        self.layer4 = nn.Linear(80,2)
    
    def forward(self, target):
        target = target.float()
        activation1 = F.relu(self.layer1(target))
        activation2 = F.relu(self.layer2(activation1))
        activation3 = F.relu(self.layer3(activation2))
        output = self.layer4(activation3)
        return output

class GardenbotAngleFinder(Node):
    def __init__(self):
        super().__init__('gardenbot_angle_finder')

        self.rail_shoulder_elbow_publisher = self.create_publisher(Float32MultiArray, 'rail_shoulder_elbow', 10)
        self.coords_subscriber = self.create_subscription(Float32MultiArray, 'plant_locations', self.calculate_angles, 10)
        self.input_x = 0
        self.input_y = 0
        self.input_z = 0

        self.output_message = Float32MultiArray()
        self.output_message.data = [0.0,0.0,0.0]
        self.rail_shoulder_elbow_publisher.publish(self.output_message)

        #self.arm_angle_model = ArmAngleNet()

    def calculate_angles(self, msg):
        self.input_coordinate = msg.data
        self.input_x = self.input_coordinate[1]
        self.input_y = 0
        self.input_z = self.input_coordinate[0]
        
        self.output_shoulder_angle, self.output_elbow_angle = heuristic_angle_find(self.input_x)
        self.output_rail_value = self.input_z

        self.output_message.data = [self.output_rail_value,
                                    self.output_shoulder_angle,
                                    self.output_elbow_angle]
        self.rail_shoulder_elbow_publisher.publish(self.output_message)

def main(args=None):
    rclpy.init(args=args)

    gardenbot_angle_finder = GardenbotAngleFinder()

    rclpy.spin(gardenbot_angle_finder)

    gardenbot_angle_finder.destroy_node()
    rclpy.shutdown()
    
if __name__ == '__main__':
    main()