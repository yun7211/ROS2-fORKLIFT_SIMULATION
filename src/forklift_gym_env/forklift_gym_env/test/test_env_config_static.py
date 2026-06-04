import ast
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[4]
UTILS_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "utils.py"
ACTION_UTILS_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "forklift_env_Actions_utils.py"
FORKLIFT_ENV_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "Forklift_env.py"
OBSERVATION_UTILS_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "forklift_env_observations_utils.py"
DDPG_TRAIN_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "rl" / "DDPG" / "train_DDPG.py"
SB3_TRAIN_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "rl" / "sb3_HER" / "train_sb3.py"
SIMULATION_CONTROLLER_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "simulation_controller.py"
CONFIG_DIR = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "config"


def _enum_values(enum_name):
    tree = ast.parse(UTILS_FILE.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == enum_name:
            return {
                assignment.targets[0].id: ast.literal_eval(assignment.value)
                for assignment in node.body
                if isinstance(assignment, ast.Assign)
            }
    raise AssertionError(f"No enum class named {enum_name} found in {UTILS_FILE}")


def test_action_type_enum_uses_documented_fork_joint_value():
    action_values = _enum_values("ActionType")

    assert action_values["FORK_JOINT_CONT"] == "fork_joint_control"
    assert "jork_joint_control" not in action_values.values()


def test_config_action_types_are_defined_in_action_type_enum():
    defined_action_types = set(_enum_values("ActionType").values())
    undefined_action_types = {}

    for config_file in CONFIG_DIR.glob("*.yaml"):
        config = yaml.safe_load(config_file.read_text(encoding="utf-8"))
        for action_type in config.get("action_types", []):
            if action_type not in defined_action_types:
                undefined_action_types.setdefault(config_file.name, []).append(action_type)

    assert undefined_action_types == {}


def test_action_space_factory_wires_fork_joint_action_type():
    action_utils_text = ACTION_UTILS_FILE.read_text(encoding="utf-8")

    assert "ActionType.FORK_JOINT_CONT" in action_utils_text


def test_forklift_env_step_does_not_discard_fork_joint_action():
    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    step_body = forklift_env_text.split("    def step(self, action):", 1)[1].split("    def compute_reward", 1)[0]

    assert "fork_joint_cont_msg.data = [0.0]" not in step_body
    assert "fork_joint_action" in step_body


def test_forklift_env_step_does_not_print_unconditionally():
    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    step_body = forklift_env_text.split("    def step(self, action):", 1)[1].split("    def compute_reward", 1)[0]

    assert "print(f'reward:" not in step_body
    assert "print('action:'" not in step_body


def test_forklift_env_metadata_declares_render_fps():
    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    metadata_body = forklift_env_text.split("    metadata = {", 1)[1].split("    }", 1)[0]

    assert '"render_fps": 4' in metadata_body
    assert "TODO: set this" not in metadata_body


def test_forklift_env_render_mode_parameter_overrides_config():
    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    init_body = forklift_env_text.split("    def __init__", 1)[1].split("        # --------------------", 1)[0]

    assert "configured_render_mode = render_mode if render_mode is not None else self.config[\"render_mode\"]" in init_body
    assert "if isinstance(configured_render_mode, str):" in init_body
    assert "configured_render_mode = [configured_render_mode]" in init_body
    assert "for x in configured_render_mode:" in init_body
    assert "self.render_mode = configured_render_mode" in init_body
    assert "self.render_mode = self.config['render_mode']" not in init_body


def test_collision_detection_observation_is_flattened():
    observation_utils_text = OBSERVATION_UTILS_FILE.read_text(encoding="utf-8")
    flatten_body = observation_utils_text.split("def flatten_and_concatenate_observation", 1)[1].split(
        "# -------------------------------------------------------------------------------------------", 1
    )[0]

    assert "collision detection case is missing here" not in flatten_body
    assert "def _flatten_collision_detection_observation" in observation_utils_text
    assert "ObservationType.COLLISION_DETECTION" in flatten_body


def test_regular_gym_env_flattens_latest_action_when_configured():
    observation_utils_text = OBSERVATION_UTILS_FILE.read_text(encoding="utf-8")
    regular_env_body = observation_utils_text.split("else: # Support regular gym.Env", 1)[1].split("obs_dict = {", 1)[0]
    latest_action_body = regular_env_body.split("if ObservationType.LATEST_ACTION in env.obs_types:", 1)[1].split(
        "if ObservationType.COLLISION_DETECTION in env.obs_types:", 1
    )[0]

    assert "\n            obs_flattened = torch.concat((obs_flattened.reshape(-1), tf_obs.reshape(-1)), dim=0)" in latest_action_body


def test_ddpg_proportional_actor_initialization_is_dimension_guarded():
    train_ddpg_text = DDPG_TRAIN_FILE.read_text(encoding="utf-8")

    assert "def initialize_proportional_actor_if_compatible(agent):" in train_ddpg_text
    assert "agent.actor.model_layers[1].weight.data[:] = torch.tensor([[0.0, 0.3], [1.5, 0.00]])" not in train_ddpg_text


def test_ddpg_training_uses_product_for_observation_and_action_dimensions():
    train_ddpg_text = DDPG_TRAIN_FILE.read_text(encoding="utf-8")

    assert "concatenated_obs_dim = int(np.prod(env.observation_space['observation'].shape))" in train_ddpg_text
    assert "concatenated_action_dim = int(np.prod(env.action_space.shape))" in train_ddpg_text
    assert "sum(env.observation_space['observation'].shape)" not in train_ddpg_text
    assert "sum(env.action_space.shape)" not in train_ddpg_text
    assert "ochange sum() with np.prod()" not in train_ddpg_text


def test_ddpg_training_logs_scalar_rewards_without_calling_copy_on_float():
    train_ddpg_text = DDPG_TRAIN_FILE.read_text(encoding="utf-8")

    assert "reward=reward.copy()" not in train_ddpg_text
    assert "reward=np.asarray(reward).copy()" in train_ddpg_text


def test_ddpg_training_loop_does_not_use_fixed_sleep_after_reset():
    train_ddpg_text = DDPG_TRAIN_FILE.read_text(encoding="utf-8")

    assert "import time" not in train_ddpg_text
    assert "time.sleep(" not in train_ddpg_text


def test_forklift_env_implements_gym_seed_method():
    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    train_ddpg_text = DDPG_TRAIN_FILE.read_text(encoding="utf-8")

    assert "from gym.utils import seeding" in forklift_env_text
    assert "def seed(self, seed=None):" in forklift_env_text
    assert "self.np_random, seed = seeding.np_random(seed)" in forklift_env_text
    assert "def reset(self, seed=None, options=None):" in forklift_env_text
    assert "env.seed(42) # TODO" not in train_ddpg_text


def test_sb3_tqc_her_loads_the_model_name_it_saves():
    train_sb3_text = SB3_TRAIN_FILE.read_text(encoding="utf-8")

    assert 'model.save("sb3_saved_model TQC_HER")' in train_sb3_text
    assert 'TQC.load("sb3_saved_model TQC_HER", env=env)' in train_sb3_text
    assert 'TQC.load("sb3_saved_model TQC", env=env)' not in train_sb3_text


def test_sb3_ddpg_branch_uses_forklift_env_not_pendulum_debug_stub():
    train_sb3_text = SB3_TRAIN_FILE.read_text(encoding="utf-8")
    ddpg_branch = train_sb3_text.split('elif rl_algorithm == "DDPG":', 1)[1].split(
        'elif rl_algorithm == "DDPG_HER":', 1
    )[0]

    assert "env = ForkliftEnv(config_path=config_path, use_GoalEnv=False)" in ddpg_branch
    assert "gym.make('Pendulum-v1'" not in ddpg_branch
    assert "read_yaml_config" not in ddpg_branch
    assert "AAAAAAAA" not in ddpg_branch
    assert "oooooooo" not in ddpg_branch


def test_sb3_training_entry_does_not_keep_fixed_sleep_workarounds():
    train_sb3_text = SB3_TRAIN_FILE.read_text(encoding="utf-8")

    assert "time.sleep(" not in train_sb3_text


def test_yaml_config_reader_uses_safe_load():
    utils_text = UTILS_FILE.read_text(encoding="utf-8")
    read_yaml_body = utils_text.split("def read_yaml_config(config_path):", 1)[1].split(
        "\n\nclass ObservationType", 1
    )[0]

    assert "yaml.safe_load(f)" in read_yaml_body
    assert "yaml.load(" not in read_yaml_body
    assert "FullLoader" not in read_yaml_body


def test_simulation_controller_entity_reset_does_not_use_fixed_sleep():
    simulation_controller_text = SIMULATION_CONTROLLER_FILE.read_text(encoding="utf-8")

    assert "from time import sleep" not in simulation_controller_text
    assert "sleep(" not in simulation_controller_text


def test_depth_camera_observation_shape_is_configurable_for_replay_buffer_size():
    for config_file in CONFIG_DIR.glob("*.yaml"):
        config = yaml.safe_load(config_file.read_text(encoding="utf-8"))
        assert "depth_camera_raw_image_dimensions" in config
        assert "depth_camera_raw_image_observation_shape" in config
        assert (
            config["depth_camera_raw_image_observation_shape"][0]
            * config["depth_camera_raw_image_observation_shape"][1]
            <= config["depth_camera_raw_image_dimensions"][0]
            * config["depth_camera_raw_image_dimensions"][1]
        )

    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    observation_utils_text = OBSERVATION_UTILS_FILE.read_text(encoding="utf-8")

    assert "depth_camera_raw_image_output_shape = self.config.get(" in forklift_env_text
    assert "output_shape=depth_camera_raw_image_output_shape" in forklift_env_text
    assert "def get_depth_camera_raw_image_observation_shape(env):" in observation_utils_text
    assert "depth_camera_raw_image_observation_shape" in observation_utils_text


def test_forklift_env_close_destroys_all_owned_ros_nodes_before_shutdown():
    forklift_env_text = FORKLIFT_ENV_FILE.read_text(encoding="utf-8")
    close_body = forklift_env_text.split("    def close(self):", 1)[1]
    before_shutdown = close_body.split("rclpy.shutdown()", 1)[0]

    for node_attr in [
        "get_ros_clock_client",
        "get_entity_state_client",
        "depth_camera_raw_image_subscriber",
        "diff_cont_cmd_vel_unstamped_publisher",
        "fork_joint_cont_cmd_publisher",
        "simulation_controller_node",
    ]:
        assert f"self.{node_attr}.destroy_node()" in before_shutdown


def test_depth_camera_replay_buffer_todo_removed_after_observation_resizing():
    observation_utils_text = OBSERVATION_UTILS_FILE.read_text(encoding="utf-8")

    assert "replay buffer cannot store images returned from camera" not in observation_utils_text
    assert "TODO: @fix" not in observation_utils_text
