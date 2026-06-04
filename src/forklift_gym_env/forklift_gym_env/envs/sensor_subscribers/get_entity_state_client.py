import rclpy
from rclpy.node import Node
import argparse

from gazebo_msgs.srv import GetEntityState


class GetEntityStateClient(Node):

    def __init__(self, service_name='/gazebo/get_entity_state', service_wait_timeout_sec=1.0, max_wait_attempts=30):
        super().__init__('get_entity_state_client')
        self.service_name = service_name
        self.service_wait_timeout_sec = service_wait_timeout_sec
        self.max_wait_attempts = max_wait_attempts

        use_sim_time_parameter = rclpy.parameter.Parameter('use_sim_time', rclpy.parameter.Parameter.Type.BOOL, True)
        self.set_parameters([use_sim_time_parameter])

        self.cli = self.create_client(GetEntityState, self.service_name)


    def wait_for_service(self):
        for _ in range(self.max_wait_attempts):
            if self.cli.wait_for_service(timeout_sec=self.service_wait_timeout_sec):
                return
            self.get_logger().info(f'{self.service_name} service not available, waiting again...')
        raise TimeoutError(f'{self.service_name} service was not available after {self.max_wait_attempts} attempts.')


    def get_entity_state(self, name, reference_frame):
        self.wait_for_service()
        
        req = GetEntityState.Request()
        req.name = name
        req.reference_frame = reference_frame
        future = self.cli.call_async(req)
        rclpy.spin_until_future_complete(self, future)

        return future.result()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    rclpy.init()
    node = GetEntityStateClient()
    try:
        for i in range(5): 
            result = node.get_entity_state("fork_base_link", "world")
            if args.debug:
                print(result)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()

    rclpy.shutdown()

if __name__ == "__main__":
    main()
