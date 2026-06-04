import importlib.util
from enum import Enum
from pathlib import Path
import sys
import types

import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[4]
REWARD_UTILS_FILE = PROJECT_ROOT / "src" / "forklift_gym_env" / "forklift_gym_env" / "envs" / "forklift_env_Rewards_utils.py"


class _RewardType(Enum):
    L2_DIST = "L2_distance"
    NAV_REWARD = "navigation_reward"
    COLLISION_PENALTY = "collision_penalty"
    BINARY = "binary"


class _FakeEnv:
    def __init__(self, use_goal_env):
        self.use_GoalEnv = use_goal_env

    def check_goal_achieved(self, achieved_goal, desired_goal=None, full_obs=False):
        return False


class _CollisionDetectionSubscriber:
    @staticmethod
    def get_non_ground_collisions(contactsState_msg):
        unique_non_ground_contacts = {}
        for state in contactsState_msg["states"]:
            if "forklift_bot" in state["collision1_name"]:
                foreign_contact_part_name = state["collision2_name"]
            else:
                foreign_contact_part_name = state["collision1_name"]
            if foreign_contact_part_name != "ground_plane::link::collision":
                unique_non_ground_contacts[foreign_contact_part_name] = state
        return unique_non_ground_contacts


def _load_reward_utils_module():
    stub_utils = types.ModuleType("forklift_gym_env.envs.utils")
    stub_utils.RewardType = _RewardType
    stub_collision_subscriber = types.ModuleType(
        "forklift_gym_env.envs.sensor_subscribers.collision_detection_subscriber"
    )
    stub_collision_subscriber.CollisionDetectionSubscriber = _CollisionDetectionSubscriber
    previous_utils = sys.modules.get("forklift_gym_env.envs.utils")
    previous_collision_subscriber = sys.modules.get(
        "forklift_gym_env.envs.sensor_subscribers.collision_detection_subscriber"
    )
    sys.modules["forklift_gym_env.envs.utils"] = stub_utils
    sys.modules[
        "forklift_gym_env.envs.sensor_subscribers.collision_detection_subscriber"
    ] = stub_collision_subscriber
    try:
        spec = importlib.util.spec_from_file_location("reward_utils_under_test", REWARD_UTILS_FILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if previous_utils is None:
            sys.modules.pop("forklift_gym_env.envs.utils", None)
        else:
            sys.modules["forklift_gym_env.envs.utils"] = previous_utils
        if previous_collision_subscriber is None:
            sys.modules.pop("forklift_gym_env.envs.sensor_subscribers.collision_detection_subscriber", None)
        else:
            sys.modules[
                "forklift_gym_env.envs.sensor_subscribers.collision_detection_subscriber"
            ] = previous_collision_subscriber


def test_l2_reward_returns_negative_distance_for_unachieved_goal_env_goal():
    reward_utils = _load_reward_utils_module()
    env = _FakeEnv(use_goal_env=True)
    info = {"observation": {"latest_action": np.array([0.2, -0.3]), "total_angle_difference_to_goal_in_degrees": 0.0}}

    reward = reward_utils.calc_reward_L2_dist(
        env,
        achieved_goal=np.array([1.0, 1.0]),
        desired_goal=np.array([4.0, 5.0]),
        info=info,
    )

    assert reward == -0.5


def test_collision_penalty_imports_collision_subscriber_dependency():
    reward_utils_text = REWARD_UTILS_FILE.read_text(encoding="utf-8")

    assert "from forklift_gym_env.envs.sensor_subscribers.collision_detection_subscriber import CollisionDetectionSubscriber" in reward_utils_text


def test_collision_penalty_accepts_dict_collision_observations():
    reward_utils = _load_reward_utils_module()
    env = _FakeEnv(use_goal_env=False)
    observation = {
        "collision_detection_observations": {
            "left_fork_link": {
                "states": [
                    {
                        "collision1_name": "forklift_bot::left_fork_link::collision",
                        "collision2_name": "ground_plane::link::collision",
                    },
                    {
                        "collision1_name": "forklift_bot::left_fork_link::collision",
                        "collision2_name": "pallet::link::collision",
                    },
                ]
            },
            "right_fork_link": {
                "states": [
                    {
                        "collision1_name": "forklift_bot::right_fork_link::collision",
                        "collision2_name": "pallet::link::collision",
                    }
                ]
            },
        }
    }

    assert reward_utils.calc_reward_collision_penalty(env, observation=observation) == -5


def test_goal_env_collision_penalty_factory_uses_info_observation():
    reward_utils = _load_reward_utils_module()
    env = _FakeEnv(use_goal_env=True)
    reward_func = reward_utils.calculate_reward_factory(env, [_RewardType.COLLISION_PENALTY])
    info = {
        "observation": {
            "collision_detection_observations": {
                "left_fork_link": {
                    "states": [
                        {
                            "collision1_name": "forklift_bot::left_fork_link::collision",
                            "collision2_name": "pallet::link::collision",
                        }
                    ]
                },
                "right_fork_link": {
                    "states": [
                        {
                            "collision1_name": "forklift_bot::right_fork_link::collision",
                            "collision2_name": "pallet::link::collision",
                        },
                        {
                            "collision1_name": "forklift_bot::right_fork_link::collision",
                            "collision2_name": "shelf::link::collision",
                        },
                    ]
                },
            }
        }
    }

    reward = reward_func(
        achieved_goal=np.array([0.0, 0.0]),
        desired_goal=np.array([1.0, 1.0]),
        info=info,
    )

    assert reward == -10


def test_collision_penalty_no_longer_marks_function_as_non_working():
    reward_utils_text = REWARD_UTILS_FILE.read_text(encoding="utf-8")

    assert "it won't work as it is" not in reward_utils_text


def test_collision_penalty_factory_no_longer_has_outdated_argument_todo():
    reward_utils_text = REWARD_UTILS_FILE.read_text(encoding="utf-8")

    assert "this should be updated to accept achieved_goal, desired_goal, info" not in reward_utils_text
