from importlib import resources
from pathlib import Path


def get_config_path(config_name):
    """Return an installed package config file path."""
    config_path = resources.files("forklift_gym_env").joinpath("config", config_name)
    if not config_path.is_file():
        raise FileNotFoundError(f"Forklift config file not found: {config_name}")
    return Path(str(config_path))


def get_test_config_path(config_name):
    """Return an installed package test config file path."""
    config_path = resources.files("forklift_gym_env").joinpath("test", config_name)
    if not config_path.is_file():
        raise FileNotFoundError(f"Forklift test config file not found: {config_name}")
    return Path(str(config_path))
