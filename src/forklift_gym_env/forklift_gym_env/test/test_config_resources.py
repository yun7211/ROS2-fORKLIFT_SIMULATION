import ast
from pathlib import Path

import pytest

from forklift_gym_env.paths import get_config_path, get_test_config_path


PROJECT_ROOT = Path(__file__).resolve().parents[4]
FORKLIFT_GYM_SETUP = PROJECT_ROOT / "src" / "forklift_gym_env" / "setup.py"


def _setup_call_keywords(setup_path):
    tree = ast.parse(setup_path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "setup":
            return {keyword.arg: keyword.value for keyword in node.keywords}
    raise AssertionError(f"No setup(...) call found in {setup_path}")


def test_get_config_path_resolves_package_config_file():
    config_path = get_config_path("config_DDPG_forklift_env.yaml")

    assert config_path.name == "config_DDPG_forklift_env.yaml"
    assert config_path.exists()
    assert config_path.parent.name == "config"


def test_get_config_path_rejects_missing_config_file():
    with pytest.raises(FileNotFoundError):
        get_config_path("missing_config.yaml")


def test_get_test_config_path_resolves_package_test_config_file():
    config_path = get_test_config_path("config_pytest_forklift_env.yaml")

    assert config_path.name == "config_pytest_forklift_env.yaml"
    assert config_path.exists()
    assert config_path.parent.name == "test"


def test_forklift_gym_env_setup_includes_yaml_config_package_data():
    keywords = _setup_call_keywords(FORKLIFT_GYM_SETUP)
    package_data = ast.literal_eval(keywords["package_data"])

    assert "forklift_gym_env" in package_data
    assert "config/*.yaml" in package_data["forklift_gym_env"]
    assert "test/*.yaml" in package_data["forklift_gym_env"]
