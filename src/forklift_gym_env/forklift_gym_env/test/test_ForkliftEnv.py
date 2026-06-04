import importlib
import os

import pytest

from forklift_gym_env.paths import get_test_config_path


pytestmark = pytest.mark.forklift_env


def _runtime_tests_enabled():
    return os.environ.get("RUN_FORKLIFT_ENV_TESTS") == "1"


def _make_forklift_env():
    pytest.importorskip("rclpy", reason="ForkliftEnv integration tests require ROS 2.")
    module = importlib.import_module("forklift_gym_env.envs.Forklift_env")
    forklift_env_cls = getattr(module, "ForkliftEnv")
    config_path = get_test_config_path("config_pytest_forklift_env.yaml")
    return forklift_env_cls(config_path=config_path, use_GoalEnv=False)


@pytest.mark.skipif(
    not _runtime_tests_enabled(),
    reason="Set RUN_FORKLIFT_ENV_TESTS=1 with ROS 2/Gazebo available to run ForkliftEnv integration tests.",
)
def test_forklift_env_constructs_from_test_config():
    env = _make_forklift_env()

    assert env.config["env_type"] == "forklift"
    assert env.action_space is not None
    assert env.observation_space is not None
