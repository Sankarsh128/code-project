import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from sensor_msgs.msg import Image
from std_msgs.msg import Float64
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import math
import time

class ImageLoadNode(Node):
    def __init__(self):
        super().__init__("ImageLoad")
        self.camera_sub = self.create_subscription(Image, "/camera_linefollower/image_raw", self.image_callback, 10)
        self.theta_vel = 0.05
        self.theta_rotated = 0
        self.theta_to_be_rotated = 0
        self.started_rotating = False
        self.bridge = CvBridge()
        self.get_logger().info('OpenCV node started. Subscribing to /camera/image_raw...')
        self.rotate_axle_pub = self.create_publisher(Float64, "/linefollower_v1/rotate_front_axle",10)
        self.cmd_vel = self.create_publisher(Twist, "/linefollower_v1/back_axle/cmd_vel",10)
        self.width = 330
        self.y = 300
        self.rate = self.create_rate(2.0)
        self.rotationDirec = None
    
    def image_callback(self, msg):
        try:
            # Convert ROS image to OpenCV format
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            x = 0
            x1 = 0
            for index,value in enumerate(frame[self.y]):
                if (value == np.array([ 0,0,0])).all():
                    if (x==0):
                        x1 = index
                    x+=1
            centre_x = x1 + round(x/2)
            if (60<centre_x<600) and (-1<self.theta_rotated<1):
                if (not (self.width-10< centre_x < self.width+10)) and  (not self.started_rotating):

                    change = centre_x - self.width
                    if (change<0):
                        change+=9
                    else :
                        change-=9
                    tanTheta = change/(360-self.y)
                    self.theta_to_be_rotated = math.atan(tanTheta)
                    self.started_rotating = True
                    if (60<centre_x<600) :
                        if self.theta_to_be_rotated > 0:
                            self.rotationDirec = "Right"
                        else:
                            self.rotationDirec = "Left"
                        self.get_logger().info(self.rotationDirec +" " +str(self.theta_to_be_rotated))
                    # angle_msg = Float64()
                    # angle_msg.data = theta
                    # self.rotate_axle_pub.publish(angle_msg)

                    # self.get_logger().info("@change centre " + str(centre_x) + " theta to be rotated " + str(self.theta_to_be_rotated))
                if (-0.785<self.theta_to_be_rotated<0.785):
                        self.y=270
                        self.theta_vel = 0.02
                        self.is_turning = False
                        self.publish_vel(0.1, 0.0)
                        if self.started_rotating:
                            if self.theta_to_be_rotated >= 0 :
                                self.theta_rotated += self.theta_vel
                                
                                if self.theta_rotated >= self.theta_to_be_rotated:
                                    self.started_rotating = False
                            elif self.theta_to_be_rotated <= 0  :
                                self.theta_rotated -= self.theta_vel
                                
                                if  self.theta_rotated <= self.theta_to_be_rotated:
                                    self.started_rotating = False
                            
                            self.angle_publish() 
                
                elif not (frame[0][centre_x] == np.array([ 0,0,0])).all():   
                    if self.theta_to_be_rotated > 0:
                        self.rotationDirec = "Right"
                    else:
                        self.rotationDirec = "Left"
                    self.publish_vel(0.0, 0.2)
                    self.started_rotating = False
                    self.theta_rotated  = 0
                    self.angle_publish()
                    
                else:
                    self.started_rotating = False
                    self.theta_rotated = 0
                    self.angle_publish() 
            else:
                if self.y <350:
                    self.y+=1
                
                if self.theta_to_be_rotated > self.theta_rotated or ( self.theta_to_be_rotated < 0  and self.rotationDirec == "Right"):
                    self.rotationDirec = "Right"
                else:
                    self.rotationDirec = "Left"
                self.publish_vel(0.0, 0.2)
                # self.get_clock().sleep_for(Duration(2,0))
                self.started_rotating = False
                self.theta_rotated = 0
                self.angle_publish() 
                self.is_turning = True
                    
            
            cv2.circle(frame, (centre_x, self.y), 2, (255, 255, 255), -1)
            # Display image using OpenCV
            cv2.imshow("Gazebo Camera", frame)
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f"Error: {e}")

    def angle_publish(self):
        angle_msg = Float64()
        angle_msg.data = np.float64(self.theta_rotated)
        self.rotate_axle_pub.publish(angle_msg)
    
    def publish_vel(self, x , z):
        msg=Twist()
        msg.linear.x = x
        if self.rotationDirec == "Right":
            msg.angular.z=-z
        else:
            msg.angular.z=z
        
        self.cmd_vel.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = ImageLoadNode()
    rclpy.spin(node) 

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
