from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[4]
LIDAR_SUBSCRIBER = PROJECT_ROOT / "src" / "forklift_robot" / "forklift_robot" / "lidar_scan_subscriber.py"
ODOM_SUBSCRIBER = PROJECT_ROOT / "src" / "forklift_robot" / "forklift_robot" / "odom_subscriber.py"
GET_ENTITY_STATE_CLIENT = (
    PROJECT_ROOT
    / "src"
    / "forklift_gym_env"
    / "forklift_gym_env"
    / "envs"
    / "sensor_subscribers"
    / "get_entity_state_client.py"
)
FORKLIFT_FRAME_LISTENER = (
    PROJECT_ROOT
    / "src"
    / "forklift_gym_env"
    / "forklift_gym_env"
    / "envs"
    / "sensor_subscribers"
    / "forklift_robot_frame_listener.py"
)
DEPTH_CAMERA_SUBSCRIBER = (
    PROJECT_ROOT
    / "src"
    / "forklift_gym_env"
    / "forklift_gym_env"
    / "envs"
    / "sensor_subscribers"
    / "depth_camera_raw_image_subscriber.py"
)
TF_SUBSCRIBER = (
    PROJECT_ROOT
    / "src"
    / "forklift_gym_env"
    / "forklift_gym_env"
    / "envs"
    / "sensor_subscribers"
    / "forklift_robot_tf_subscriber.py"
)
ROS_CLOCK_SUBSCRIBER = (
    PROJECT_ROOT
    / "src"
    / "forklift_gym_env"
    / "forklift_gym_env"
    / "envs"
    / "sensor_subscribers"
    / "forklift_robot_ros_clock_subscriber.py"
)


def test_lidar_subscriber_exposes_laserscan_message_conversion():
    lidar_text = LIDAR_SUBSCRIBER.read_text(encoding="utf-8")

    assert "def message_to_dict(msg):" in lidar_text
    assert "angle_min" in lidar_text
    assert "ranges" in lidar_text
    assert "TODO: implement this part" not in lidar_text


def test_odom_subscriber_exposes_odometry_message_conversion():
    odom_text = ODOM_SUBSCRIBER.read_text(encoding="utf-8")

    assert "def message_to_dict(msg):" in odom_text
    assert "position" in odom_text
    assert "orientation" in odom_text
    assert "linear" in odom_text
    assert "angular" in odom_text
    assert "TODO: implement this function further" not in odom_text


def test_get_entity_state_client_reuses_node_and_has_bounded_service_wait():
    client_text = GET_ENTITY_STATE_CLIENT.read_text(encoding="utf-8")

    assert "class GetEntityStateClient(Node):" in client_text
    assert "self.cli = self.create_client(GetEntityState, self.service_name)" in client_text
    assert "rclpy.create_node" not in client_text
    assert "max_wait_attempts" in client_text
    assert "raise TimeoutError" in client_text


def test_get_entity_state_debug_main_prints_only_when_requested():
    client_text = GET_ENTITY_STATE_CLIENT.read_text(encoding="utf-8")
    main_body = client_text.split("def main():", 1)[1]

    assert 'parser.add_argument("--debug", action="store_true")' in main_body
    assert "if args.debug:" in main_body
    assert "print(result)" in main_body


def test_frame_listener_uses_configurable_frames_without_odom_todo():
    frame_listener_text = FORKLIFT_FRAME_LISTENER.read_text(encoding="utf-8")

    assert 'def __init__(self, target_frame="world", source_frame="chassis_bottom_link"):' in frame_listener_text
    assert "self.source_frame = source_frame" in frame_listener_text
    assert 'self.target_frame = "odom"' not in frame_listener_text
    assert "TODO: this should replaced with the world frame" not in frame_listener_text


def test_depth_camera_subscriber_supports_env_optional_debug_mode_and_image_processing():
    depth_camera_text = DEPTH_CAMERA_SUBSCRIBER.read_text(encoding="utf-8")

    assert "def process_depth_camera_image(depth_camera_img, normalize_img=False, output_shape=None):" in depth_camera_text
    assert "def __init__(self, env=None, normalize_img=False, output_shape=None):" in depth_camera_text
    assert "observation_owner = env if env is not None else self" in depth_camera_text
    assert "process_depth_camera_image(" in depth_camera_text
    assert "DepthCameraRawImageSubscriber(normalize_img=True)" in depth_camera_text


def test_tf_subscriber_has_default_callback_and_valid_debug_main():
    tf_subscriber_text = TF_SUBSCRIBER.read_text(encoding="utf-8")

    assert "def __init__(self, cb=None):" in tf_subscriber_text
    assert "self.latest_tf_message = None" in tf_subscriber_text
    assert "def listener_callback(self, msg):" in tf_subscriber_text
    assert "self.latest_tf_message = msg" in tf_subscriber_text
    assert "callback = cb if cb is not None else self.listener_callback" in tf_subscriber_text
    assert "tf_subscriber = ForkliftRobotTfSubscriber()" in tf_subscriber_text
    assert "depth_camera_raw_image_subscriber" not in tf_subscriber_text


def test_ros_clock_subscriber_supports_optional_env_and_valid_node_name():
    ros_clock_text = ROS_CLOCK_SUBSCRIBER.read_text(encoding="utf-8")

    assert "def __init__(self, env=None):" in ros_clock_text
    assert "super().__init__('forklift_robot_ros_clock_subscriber')" in ros_clock_text
    assert "self.latest_ros_clock = None" in ros_clock_text
    assert "self.latest_ros_clock = msg.clock" in ros_clock_text
    assert "if env is not None:" in ros_clock_text
    assert "env.ros_clock = msg.clock" in ros_clock_text
    assert "ForkliftRobotRosClockSubscriber()" in ros_clock_text
    assert "forklift_robot_tf_subscriber" not in ros_clock_text
