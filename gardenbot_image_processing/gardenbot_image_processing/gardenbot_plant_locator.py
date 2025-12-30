import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32MultiArray

import cv2
from ultralytics import YOLO
import numpy as np
from PIL import Image

def sort_plants_left_to_right(input_xyxy):
    index_dict = {}
    indexer = 0

    for i in input_xyxy:
        i_x_pos = (i[0] + i[2])/2
        index_dict[i_x_pos] = indexer
        indexer = indexer + 1

    sorted_xyxy = []

    for i in range(len(input_xyxy)):
        smallest_i_x = min(list(index_dict.keys()))
        sorted_xyxy.append(input_xyxy[index_dict[smallest_i_x]])
        del index_dict[smallest_i_x]
    
    return sorted_xyxy

        
    

class GardenbotPlantLocator(Node):
    def __init__(self):
        super().__init__('gardenbot_plant_locator')

        self.coords_publisher = self.create_publisher(Float32MultiArray, "plant_locations", 10)

        self.data_folder_location = '/home/nate/gardenbot_data'
        self.model = YOLO(self.data_folder_location + "/models/plant_detection_model.pt")
        self.garden_image_folder = self.data_folder_location + '/images/gardens/'

        self.output_message = Float32MultiArray()

        self.continue_program = True

    def relay_plant_locations(self):
        self.input_image_name = input("Name of input image: ")
        self.input_image_location = self.garden_image_folder + self.input_image_name
        self.input_image = cv2.imread(self.input_image_location)

        self.image_height, self.image_width, blank = self.input_image.shape
        self.results = self.model.predict(source = self.input_image, conf = 0.25,)[0]
        
        self.print_plot = self.results.plot()
        cv2.namedWindow('Predictions', cv2.WINDOW_NORMAL)
        cv2.imshow('Predictions',self.print_plot)
        cv2.resizeWindow('Predictions',600,400)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


        self.plant_bounding_boxes = self.results.boxes.xyxy.tolist()

        self.plant_bounding_boxes_sorted = sort_plants_left_to_right(self.plant_bounding_boxes)

        
        for plant in self.plant_bounding_boxes_sorted:
            print('Hit enter to move to next plant')
            input()
            self.image_x_center = self.image_width - ((plant[0] + plant[2]) / 2)
            self.image_y_center = self.image_height - ((plant[1] + plant[3]) / 2)

            self.image_x_center_normalized = self.image_x_center / self.image_width
            self.image_y_center_normalized = self.image_y_center / self.image_height

            #print(self.image_x_center)
            #print(self.image_y_center)

            self.output_x = (self.image_y_center_normalized * 4) + 0.75
            self.output_z = (self.image_x_center_normalized * 10) - 5
            self.output_message.data = [float(self.output_z),float(self.output_x)]
            self.coords_publisher.publish(self.output_message)

def main(args=None):
    rclpy.init(args = args)

    gardenbot_plant_locator = GardenbotPlantLocator()

    while gardenbot_plant_locator.continue_program == True:
        gardenbot_plant_locator.relay_plant_locations()
        continue_things = input("Continue program Y/N: ")
        if continue_things == "n" or continue_things == "N":
            gardenbot_plant_locator.continue_program = False
    rclpy.shutdown()

if __name__ == '__main___':
    main()
