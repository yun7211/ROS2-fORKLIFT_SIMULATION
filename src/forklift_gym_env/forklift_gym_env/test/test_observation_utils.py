import importlib.util
from enum import Enum
from pathlib import Path
from types import SimpleNamespace
import sys
import types

import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[4]
OBSERVATION_UTILS_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "forklift_env_observations_utils.py"


class _ObservationType(Enum):
    FORK_POSITION = "fork_position"
    PALLET_POSITION = "pallet_position"
    TARGET_TRANSFORM = "target_tf"
    DEPTH_CAMERA_RAW_IMAGE = "depth_camera_raw_image"
    COLLISION_DETECTION = "collision_detection"
    LATEST_ACTION = "latest_action"


class _ActionType(Enum):
    DIFF_CONT = "differential_control"
    FORK_JOINT_CONT = "fork_joint_control"


class _FakeEnv:
    def __init__(self, use_goal_env):
        self.use_GoalEnv = use_goal_env
        self.obs_types = [
            _ObservationType.FORK_POSITION,
            _ObservationType.TARGET_TRANSFORM,
            _ObservationType.LATEST_ACTION,
            _ObservationType.COLLISION_DETECTION,
        ]
        self.config = {"action_types": ["differential_control"]}
        self._target_transform = np.array([3.0, 4.0])


def _load_observation_utils_module():
    stub_gym = types.ModuleType("gym")
    stub_gym.spaces = SimpleNamespace()
    stub_rclpy = types.ModuleType("rclpy")
    stub_utils = types.ModuleType("forklift_gym_env.envs.utils")
    stub_utils.ObservationType = _ObservationType
    stub_utils.ActionType = _ActionType

    previous_modules = {
        name: sys.modules.get(name)
        for name in ["gym", "rclpy", "forklift_gym_env.envs.utils"]
    }
    sys.modules["gym"] = stub_gym
    sys.modules["rclpy"] = stub_rclpy
    sys.modules["forklift_gym_env.envs.utils"] = stub_utils
    try:
        spec = importlib.util.spec_from_file_location("observation_utils_under_test", OBSERVATION_UTILS_FILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        for name, previous_module in previous_modules.items():
            if previous_module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = previous_module


def _pose_observation(x=0.0, y=0.0, orientation_z=0.0, orientation_w=1.0):
    return {
        "forklift_position_observation": {
            "chassis_bottom_link": {
                "pose": {
                    "position": SimpleNamespace(x=x, y=y),
                    "orientation": SimpleNamespace(z=orientation_z, w=orientation_w),
                }
            }
        },
        "target_transform_observation": np.array([3.0, 4.0]),
        "total_angle_difference_to_goal_in_degrees": 0.5,
        "latest_action": np.array([0.25, -0.75]),
        "collision_detection_observations": {
            "left_fork_link": {"states": [{"collision1_name": "a"}]},
            "right_fork_link": {"states": [{"collision1_name": "b"}, {"collision1_name": "c"}]},
        },
    }


def test_regular_env_flatten_includes_latest_action_and_collision_count():
    observation_utils = _load_observation_utils_module()
    env = _FakeEnv(use_goal_env=False)

    flattened = observation_utils.flatten_and_concatenate_observation(env, _pose_observation())

    assert flattened["observation"].tolist() == [0.5, 5.0, 0.25, -0.75, 3.0]


def test_goal_env_flatten_includes_latest_action_collision_and_goals():
    observation_utils = _load_observation_utils_module()
    env = _FakeEnv(use_goal_env=True)

    flattened = observation_utils.flatten_and_concatenate_observation(env, _pose_observation(x=1.0, y=2.0))

    assert flattened["observation"].tolist() == [0.0, 0.5, 0.25, -0.75, 3.0]
    assert flattened["achieved_goal"].tolist() == [1.0, 2.0]
    assert flattened["desired_goal"].tolist() == [3.0, 4.0]
