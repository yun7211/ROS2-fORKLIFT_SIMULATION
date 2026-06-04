import rclpy
from rclpy.node import Node

from sensor_msgs.msg import LaserScan

class LidarScanSubscriber(Node):

    def __init__(self):
        super().__init__('lidar_scan_subscriber')
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning
        self.latest_scan = None

    def listener_callback(self, msg):
        self.latest_scan = self.message_to_dict(msg)
        self.get_logger().info(f'{self.latest_scan}')

    @staticmethod
    def message_to_dict(msg):
        return {
            "header": {
                "stamp": {
                    "sec": msg.header.stamp.sec,
                    "nanosec": msg.header.stamp.nanosec,
                },
                "frame_id": msg.header.frame_id,
            },
            "angle_min": msg.angle_min,
            "angle_max": msg.angle_max,
            "angle_increment": msg.angle_increment,
            "time_increment": msg.time_increment,
            "scan_time": msg.scan_time,
            "range_min": msg.range_min,
            "range_max": msg.range_max,
            "ranges": list(msg.ranges),
            "intensities": list(msg.intensities),
        }



def main(args=None):
    rclpy.init(args=args)

    lidar_scan_subscriber = LidarScanSubscriber()

    rclpy.spin(lidar_scan_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    lidar_scan_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
