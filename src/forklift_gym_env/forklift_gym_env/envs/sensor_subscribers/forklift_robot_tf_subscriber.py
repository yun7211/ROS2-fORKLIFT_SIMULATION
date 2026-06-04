import rclpy
from rclpy.node import Node
from tf2_msgs.msg import TFMessage
from rclpy.qos import qos_profile_sensor_data

class ForkliftRobotTfSubscriber(Node):

    def __init__(self, cb=None):
        """
        cb is the callback function passed as subscriber callback.
        """
        super().__init__('forklift_robot_tf_subscriber')
        # Set ros node's clock to use simulation time (gazebo time)
        use_sim_time_parameter = rclpy.parameter.Parameter('use_sim_time', rclpy.parameter.Parameter.Type.BOOL, True)
        self.set_parameters([use_sim_time_parameter])
        self.latest_tf_message = None
        callback = cb if cb is not None else self.listener_callback


        self.subscription = self.create_subscription(
            TFMessage,
            '/tf',
            callback,
            qos_profile = qos_profile_sensor_data
            )
        self.subscription  # prevent unused variable warning


    def listener_callback(self, msg):
        self.latest_tf_message = msg


def main(args=None):
    rclpy.init(args=args)

    tf_subscriber = ForkliftRobotTfSubscriber()

    rclpy.spin(tf_subscriber)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    tf_subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
